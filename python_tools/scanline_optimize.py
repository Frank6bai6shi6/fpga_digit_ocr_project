"""Search scanline positions that maximize feature separability."""

from __future__ import annotations

import argparse
import csv
import re
from collections import defaultdict
from pathlib import Path

from scanline_feature_test import ROI, binarize, grayscale, read_pgm, transition_count


DIGIT_RE = re.compile(r"digit_(\d)")
SIDE_BALANCED = 0
SIDE_LEFT = 1
SIDE_RIGHT = 2


def label_from_path(path: Path) -> int:
    match = DIGIT_RE.search(path.stem)
    if not match:
        raise ValueError(f"Cannot infer digit label from {path.name}")
    return int(match.group(1))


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


def feature_at(
    binary: list[list[int]], upper_y: int, lower_y: int, middle_x: int
) -> tuple[int, int, int, int, int]:
    return (
        transition_count(horizontal_values(binary, upper_y)),
        transition_count(horizontal_values(binary, lower_y)),
        transition_count(vertical_values(binary, middle_x)),
        horizontal_side_bias(binary, upper_y),
        horizontal_side_bias(binary, lower_y),
    )


def score_candidate(
    samples: list[tuple[int, list[list[int]]]],
    upper_y: int,
    lower_y: int,
    middle_x: int,
) -> dict[str, object]:
    feature_digits: dict[tuple[int, int, int, int, int], set[int]] = defaultdict(set)
    digit_features: dict[int, set[tuple[int, int, int, int, int]]] = defaultdict(set)

    for digit, binary in samples:
        feature = feature_at(binary, upper_y, lower_y, middle_x)
        feature_digits[feature].add(digit)
        digit_features[digit].add(feature)

    collisions = sum(1 for digits in feature_digits.values() if len(digits) > 1)
    unique_features = sum(1 for digits in feature_digits.values() if len(digits) == 1)
    total_features = len(feature_digits)
    average_features_per_digit = sum(len(values) for values in digit_features.values()) / 10

    return {
        "upper_y": upper_y,
        "lower_y": lower_y,
        "middle_x": middle_x,
        "collisions": collisions,
        "unique_features": unique_features,
        "total_features": total_features,
        "avg_features_per_digit": f"{average_features_per_digit:.2f}",
        "score": unique_features - collisions * 10 - average_features_per_digit,
    }


def load_samples(image_paths: list[Path], threshold: int) -> list[tuple[int, list[list[int]]]]:
    samples = []
    for image_path in image_paths:
        digit = label_from_path(image_path)
        binary = binarize(grayscale(read_pgm(image_path)), threshold=threshold)
        samples.append((digit, binary))
    return samples


def write_rows(rows: list[dict[str, object]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--image-dir",
        type=Path,
        default=project_root / "data" / "augmented_images",
    )
    parser.add_argument("--threshold", type=int, default=128)
    parser.add_argument("--upper-start", type=int, default=55)
    parser.add_argument("--upper-stop", type=int, default=105)
    parser.add_argument("--lower-start", type=int, default=155)
    parser.add_argument("--lower-stop", type=int, default=205)
    parser.add_argument("--x-start", type=int, default=60)
    parser.add_argument("--x-stop", type=int, default=100)
    parser.add_argument("--step", type=int, default=5)
    parser.add_argument(
        "--output",
        type=Path,
        default=project_root / "data" / "scanline_search.csv",
    )
    args = parser.parse_args()

    image_paths = sorted(args.image_dir.glob("digit_*.pgm"))
    if not image_paths:
        raise SystemExit(f"No digit_*.pgm files found in {args.image_dir}")

    samples = load_samples(image_paths, threshold=args.threshold)
    rows = []
    for upper_y in range(args.upper_start, args.upper_stop + 1, args.step):
        for lower_y in range(args.lower_start, args.lower_stop + 1, args.step):
            if upper_y >= lower_y:
                continue
            for middle_x in range(args.x_start, args.x_stop + 1, args.step):
                rows.append(score_candidate(samples, upper_y, lower_y, middle_x))

    rows.sort(
        key=lambda row: (
            float(row["score"]),
            int(row["unique_features"]),
            -int(row["collisions"]),
        ),
        reverse=True,
    )
    write_rows(rows, args.output)

    best = rows[0]
    print(f"Evaluated {len(rows)} scanline candidates on {len(samples)} images")
    print(
        "Best candidate: "
        f"upper_y={best['upper_y']} lower_y={best['lower_y']} "
        f"middle_x={best['middle_x']} collisions={best['collisions']} "
        f"unique_features={best['unique_features']}"
    )
    print(f"Search report written to {args.output}")


if __name__ == "__main__":
    main()
