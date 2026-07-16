"""Evaluate scanline OCR robustness across binarization thresholds."""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "data"))

from scanline_lut import SCANLINE_LUT  # noqa: E402
from scanline_feature_test import binarize, extract_feature, grayscale, read_pgm  # noqa: E402


DIGIT_RE = re.compile(r"digit_(\d)")


def label_from_path(path: Path) -> int:
    match = DIGIT_RE.search(path.stem)
    if not match:
        raise ValueError(f"Cannot infer digit label from {path.name}")
    return int(match.group(1))


def evaluate_threshold(image_paths: list[Path], threshold: int) -> dict[str, object]:
    correct = 0
    invalid = 0
    total = 0
    per_digit_total = {digit: 0 for digit in range(10)}
    per_digit_correct = {digit: 0 for digit in range(10)}

    for image_path in image_paths:
        expected = label_from_path(image_path)
        binary = binarize(grayscale(read_pgm(image_path)), threshold=threshold)
        feature = extract_feature(binary)
        predicted = SCANLINE_LUT.get(feature)
        total += 1
        per_digit_total[expected] += 1
        if predicted is None:
            invalid += 1
        elif predicted == expected:
            correct += 1
            per_digit_correct[expected] += 1

    accuracy = correct / total if total else 0.0
    invalid_rate = invalid / total if total else 0.0
    return {
        "threshold": threshold,
        "total": total,
        "correct": correct,
        "invalid": invalid,
        "accuracy": f"{accuracy:.4f}",
        "invalid_rate": f"{invalid_rate:.4f}",
        "per_digit_accuracy": " ".join(
            f"{digit}:{(per_digit_correct[digit] / per_digit_total[digit]):.3f}"
            if per_digit_total[digit]
            else f"{digit}:nan"
            for digit in range(10)
        ),
    }


def write_rows(rows: list[dict[str, object]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--image-dir",
        type=Path,
        default=PROJECT_ROOT / "data" / "augmented_images",
    )
    parser.add_argument("--start", type=int, default=40)
    parser.add_argument("--stop", type=int, default=220)
    parser.add_argument("--step", type=int, default=10)
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / "data" / "threshold_eval.csv",
    )
    args = parser.parse_args()

    image_paths = sorted(args.image_dir.glob("digit_*.pgm"))
    if not image_paths:
        raise SystemExit(f"No digit_*.pgm files found in {args.image_dir}")

    rows = [
        evaluate_threshold(image_paths, threshold)
        for threshold in range(args.start, args.stop + 1, args.step)
    ]
    write_rows(rows, args.output)

    best = max(rows, key=lambda row: (float(row["accuracy"]), -float(row["invalid_rate"])))
    print(f"Evaluated {len(image_paths)} images")
    print(
        "Best threshold "
        f"{best['threshold']}: accuracy={best['accuracy']} invalid={best['invalid_rate']}"
    )
    print(f"Threshold report written to {args.output}")


if __name__ == "__main__":
    main()
