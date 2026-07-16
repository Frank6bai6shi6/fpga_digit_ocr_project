"""Evaluate scanline OCR with confusion matrix and error analysis."""

from __future__ import annotations

import argparse
import csv
import re
from collections import defaultdict
from pathlib import Path

from scanline_feature_test import ROI, binarize, grayscale, read_pgm, transition_count


DIGIT_RE = re.compile(r"digit_(\d)(?:_(.+))?$")
SIDE_BALANCED = 0
SIDE_LEFT = 1
SIDE_RIGHT = 2
INVALID_LABEL = "invalid"
AMBIGUOUS_LABEL = "ambiguous"


def label_and_variant(path: Path) -> tuple[int, str]:
    match = DIGIT_RE.match(path.stem)
    if not match:
        raise ValueError(f"Cannot infer digit label from {path.name}")
    return int(match.group(1)), match.group(2) or "clean"


def horizontal_values(binary: list[list[int]], y: int) -> list[int]:
    x0, _, x1, _ = ROI
    return binary[y][x0:x1]


def vertical_values(binary: list[list[int]], x: int) -> list[int]:
    _, y0, _, y1 = ROI
    return [binary[y][x] for y in range(y0, y1)]


def horizontal_side_bias(binary: list[list[int]], y: int) -> int:
    x0, _, x1, _ = ROI
    middle = (x0 + x1) // 2
    left_pixels = sum(binary[y][x] for x in range(x0, middle))
    right_pixels = sum(binary[y][x] for x in range(middle, x1))
    if left_pixels > right_pixels:
        return SIDE_LEFT
    if right_pixels > left_pixels:
        return SIDE_RIGHT
    return SIDE_BALANCED


def extract_feature(
    binary: list[list[int]], upper_y: int, lower_y: int, middle_x: int
) -> tuple[int, int, int, int, int]:
    return (
        transition_count(horizontal_values(binary, upper_y)),
        transition_count(horizontal_values(binary, lower_y)),
        transition_count(vertical_values(binary, middle_x)),
        horizontal_side_bias(binary, upper_y),
        horizontal_side_bias(binary, lower_y),
    )


def image_paths(image_dir: Path) -> list[Path]:
    paths = sorted(image_dir.glob("digit_*.pgm"))
    if not paths:
        raise SystemExit(f"No digit_*.pgm files found in {image_dir}")
    return paths


def load_binary(path: Path, threshold: int) -> list[list[int]]:
    return binarize(grayscale(read_pgm(path)), threshold=threshold)


def majority_filter(binary: list[list[int]]) -> list[list[int]]:
    height = len(binary)
    width = len(binary[0])
    filtered = [[0 for _ in range(width)] for _ in range(height)]
    for y in range(height):
        for x in range(width):
            active = 0
            total = 0
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy = y + dy
                    xx = x + dx
                    if 0 <= yy < height and 0 <= xx < width:
                        total += 1
                        active += binary[yy][xx]
            filtered[y][x] = 1 if active >= ((total // 2) + 1) else 0
    return filtered


def preprocess(path: Path, threshold: int, denoise: bool) -> list[list[int]]:
    binary = load_binary(path, threshold)
    if denoise:
        return majority_filter(binary)
    return binary


def build_lut(
    train_paths: list[Path],
    threshold: int,
    upper_y: int,
    lower_y: int,
    middle_x: int,
    denoise: bool,
) -> dict[tuple[int, int, int, int, int], tuple[int, ...]]:
    feature_labels: dict[tuple[int, int, int, int, int], set[int]] = defaultdict(set)
    for path in train_paths:
        digit, _ = label_and_variant(path)
        binary = preprocess(path, threshold, denoise)
        feature = extract_feature(binary, upper_y, lower_y, middle_x)
        feature_labels[feature].add(digit)
    return {feature: tuple(sorted(labels)) for feature, labels in feature_labels.items()}


def predict(
    feature: tuple[int, int, int, int, int],
    lut: dict[tuple[int, int, int, int, int], tuple[int, ...]],
) -> int | str:
    candidates = lut.get(feature)
    if candidates is None:
        return INVALID_LABEL
    if len(candidates) > 1:
        return AMBIGUOUS_LABEL
    return candidates[0]


def evaluate(
    test_paths: list[Path],
    lut: dict[tuple[int, int, int, int, int], tuple[int, ...]],
    threshold: int,
    upper_y: int,
    lower_y: int,
    middle_x: int,
    denoise: bool,
) -> list[dict[str, object]]:
    rows = []
    for path in test_paths:
        expected, variant = label_and_variant(path)
        binary = preprocess(path, threshold, denoise)
        feature = extract_feature(binary, upper_y, lower_y, middle_x)
        predicted = predict(feature, lut)
        rows.append(
            {
                "file": str(path),
                "digit": expected,
                "variant": variant,
                "feature": feature,
                "predicted": predicted,
                "is_correct": predicted == expected,
            }
        )
    return rows


def summary_rows(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    groups: dict[tuple[str, object], list[dict[str, object]]] = defaultdict(list)
    groups[("all", "all")] = rows
    for row in rows:
        groups[("digit", row["digit"])].append(row)
        groups[("variant", row["variant"])].append(row)

    output = []
    for (group, value), group_rows in sorted(groups.items(), key=lambda item: str(item[0])):
        total = len(group_rows)
        correct = sum(1 for row in group_rows if row["is_correct"])
        invalid = sum(1 for row in group_rows if row["predicted"] == INVALID_LABEL)
        ambiguous = sum(1 for row in group_rows if row["predicted"] == AMBIGUOUS_LABEL)
        output.append(
            {
                "group": group,
                "value": value,
                "total": total,
                "correct": correct,
                "invalid": invalid,
                "ambiguous": ambiguous,
                "accuracy": f"{(correct / total if total else 0.0):.4f}",
                "invalid_rate": f"{(invalid / total if total else 0.0):.4f}",
            }
        )
    return output


def confusion_rows(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    output = []
    for digit in range(10):
        digit_rows = [row for row in rows if row["digit"] == digit]
        counts = {f"pred_{label}": 0 for label in range(10)}
        counts[f"pred_{INVALID_LABEL}"] = 0
        counts[f"pred_{AMBIGUOUS_LABEL}"] = 0
        for row in digit_rows:
            predicted = row["predicted"]
            if isinstance(predicted, int):
                counts[f"pred_{predicted}"] += 1
            else:
                counts[f"pred_{predicted}"] += 1
        output.append({"digit": digit, **counts})
    return output


def write_csv(rows: list[dict[str, object]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with output_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--train-dir",
        type=Path,
        default=project_root / "data" / "synthetic_images",
        help="Images used to build the feature LUT.",
    )
    parser.add_argument(
        "--test-dir",
        type=Path,
        default=project_root / "data" / "augmented_images",
        help="Images used for evaluation.",
    )
    parser.add_argument("--threshold", type=int, default=128)
    parser.add_argument("--upper-y", type=int, default=80)
    parser.add_argument("--lower-y", type=int, default=180)
    parser.add_argument("--middle-x", type=int, default=80)
    parser.add_argument(
        "--denoise",
        action="store_true",
        help="Apply a 3x3 binary majority filter before feature extraction.",
    )
    parser.add_argument(
        "--output-prefix",
        type=Path,
        default=project_root / "data" / "scanline_eval",
    )
    args = parser.parse_args()

    train_paths = image_paths(args.train_dir)
    test_paths = image_paths(args.test_dir)
    lut = build_lut(
        train_paths,
        threshold=args.threshold,
        upper_y=args.upper_y,
        lower_y=args.lower_y,
        middle_x=args.middle_x,
        denoise=args.denoise,
    )
    rows = evaluate(
        test_paths,
        lut,
        threshold=args.threshold,
        upper_y=args.upper_y,
        lower_y=args.lower_y,
        middle_x=args.middle_x,
        denoise=args.denoise,
    )

    predictions_path = args.output_prefix.with_name(args.output_prefix.name + "_predictions.csv")
    summary_path = args.output_prefix.with_name(args.output_prefix.name + "_summary.csv")
    confusion_path = args.output_prefix.with_name(args.output_prefix.name + "_confusion.csv")
    errors_path = args.output_prefix.with_name(args.output_prefix.name + "_errors.csv")

    write_csv(rows, predictions_path)
    write_csv(summary_rows(rows), summary_path)
    write_csv(confusion_rows(rows), confusion_path)
    write_csv([row for row in rows if not row["is_correct"]], errors_path)

    total = len(rows)
    correct = sum(1 for row in rows if row["is_correct"])
    invalid = sum(1 for row in rows if row["predicted"] == INVALID_LABEL)
    ambiguous = sum(1 for row in rows if row["predicted"] == AMBIGUOUS_LABEL)
    lut_collisions = sum(1 for labels in lut.values() if len(labels) > 1)

    print(f"Built LUT from {len(train_paths)} images; feature collisions={lut_collisions}")
    print(
        f"Evaluated {total} images: accuracy={correct / total:.4f}, "
        f"invalid={invalid}, ambiguous={ambiguous}"
    )
    print(f"Summary written to {summary_path}")
    print(f"Errors written to {errors_path}")


if __name__ == "__main__":
    main()
