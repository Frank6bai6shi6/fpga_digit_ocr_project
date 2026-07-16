"""Run grayscale, binarization, and scanline feature extraction."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


THRESHOLD = 128
ROI = (20, 15, 140, 245)  # x0, y0, x1, y1; end coordinates are exclusive.
SCANLINES = {
    "upper_horizontal": ("horizontal", 80),
    "lower_horizontal": ("horizontal", 180),
    "middle_vertical": ("vertical", 80),
}
SIDE_BALANCED = 0
SIDE_LEFT = 1
SIDE_RIGHT = 2
SIDE_LABELS = {
    SIDE_BALANCED: "balanced",
    SIDE_LEFT: "left",
    SIDE_RIGHT: "right",
}


def read_pgm(path: Path) -> list[list[int]]:
    tokens: list[str] = []
    for line in path.read_text(encoding="ascii").splitlines():
        tokens.extend(line.split("#", 1)[0].split())
    if tokens[0] != "P2":
        raise ValueError(f"{path} is not an ASCII PGM (P2) image")
    width, height, max_value = map(int, tokens[1:4])
    if max_value != 255:
        raise ValueError(f"{path} must use max gray value 255")
    values = list(map(int, tokens[4:]))
    if len(values) != width * height:
        raise ValueError(f"{path} has incomplete pixel data")
    return [values[row * width : (row + 1) * width] for row in range(height)]


def grayscale(pixels: list[list[int]]) -> list[list[int]]:
    # PGM input is already grayscale; copy it to make the processing stage explicit.
    return [row[:] for row in pixels]


def binarize(pixels: list[list[int]], threshold: int = THRESHOLD) -> list[list[int]]:
    # Object/segment pixels are black (1), background pixels are white (0).
    return [[1 if value < threshold else 0 for value in row] for row in pixels]


def scanline_values(
    binary: list[list[int]], orientation: str, coordinate: int
) -> list[int]:
    x0, y0, x1, y1 = ROI
    if orientation == "horizontal":
        return binary[coordinate][x0:x1]
    return [binary[y][coordinate] for y in range(y0, y1)]


def transition_count(values: list[int]) -> int:
    # Include ROI boundaries as white background so every object crossing has two edges.
    padded = [0, *values, 0]
    return sum(left != right for left, right in zip(padded, padded[1:]))


def horizontal_side_bias(binary: list[list[int]], y: int) -> tuple[int, int, int]:
    x0, _, x1, _ = ROI
    middle = (x0 + x1) // 2
    left_pixels = sum(binary[y][x] for x in range(x0, middle))
    right_pixels = sum(binary[y][x] for x in range(middle, x1))
    if left_pixels > right_pixels:
        return SIDE_LEFT, left_pixels, right_pixels
    if right_pixels > left_pixels:
        return SIDE_RIGHT, left_pixels, right_pixels
    return SIDE_BALANCED, left_pixels, right_pixels


def extract_feature(binary: list[list[int]]) -> tuple[int, int, int, int, int]:
    counts = []
    for orientation, coordinate in SCANLINES.values():
        counts.append(transition_count(scanline_values(binary, orientation, coordinate)))
    upper_bias, _, _ = horizontal_side_bias(binary, SCANLINES["upper_horizontal"][1])
    lower_bias, _, _ = horizontal_side_bias(binary, SCANLINES["lower_horizontal"][1])
    return (*counts, upper_bias, lower_bias)  # type: ignore[return-value]


def feature_rows(image_dir: Path) -> list[dict[str, object]]:
    rows = []
    for digit in range(10):
        source = image_dir / f"digit_{digit}.pgm"
        binary = binarize(grayscale(read_pgm(source)))
        feature = extract_feature(binary)
        upper_bias, upper_left, upper_right = horizontal_side_bias(
            binary, SCANLINES["upper_horizontal"][1]
        )
        lower_bias, lower_left, lower_right = horizontal_side_bias(
            binary, SCANLINES["lower_horizontal"][1]
        )
        rows.append(
            {
                "digit": digit,
                "upper_horizontal_transitions": feature[0],
                "lower_horizontal_transitions": feature[1],
                "middle_vertical_transitions": feature[2],
                "upper_left_pixels": upper_left,
                "upper_right_pixels": upper_right,
                "upper_side_bias": SIDE_LABELS[upper_bias],
                "lower_left_pixels": lower_left,
                "lower_right_pixels": lower_right,
                "lower_side_bias": SIDE_LABELS[lower_bias],
                "feature_vector": (
                    f"({feature[0]},{feature[1]},{feature[2]},"
                    f"{feature[3]},{feature[4]})"
                ),
            }
        )
    return rows


def write_feature_csv(rows: list[dict[str, object]], output_path: Path) -> None:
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
        default=project_root / "data" / "synthetic_images",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=project_root / "data" / "digit_scanline_features.csv",
    )
    args = parser.parse_args()

    rows = feature_rows(args.image_dir)
    write_feature_csv(rows, args.output)
    for row in rows:
        print(f"digit {row['digit']}: {row['feature_vector']}")
    print(f"Feature table written to {args.output}")


if __name__ == "__main__":
    main()
