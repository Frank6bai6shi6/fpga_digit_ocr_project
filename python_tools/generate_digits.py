"""Generate dependency-free grayscale PGM images of standard seven-segment digits."""

from __future__ import annotations

import argparse
from pathlib import Path


WIDTH = 160
HEIGHT = 260
BACKGROUND = 245
FOREGROUND = 20

SEGMENTS_BY_DIGIT = {
    0: "abcdef",
    1: "bc",
    2: "abdeg",
    3: "abcdg",
    4: "bcfg",
    5: "acdfg",
    6: "acdefg",
    7: "abc",
    8: "abcdefg",
    9: "abcdfg",
}

# Rectangular segments keep the experiment deterministic and FPGA-friendly.
SEGMENT_RECTS = {
    "a": (45, 25, 115, 42),
    "b": (112, 38, 129, 125),
    "c": (112, 135, 129, 222),
    "d": (45, 218, 115, 235),
    "e": (31, 135, 48, 222),
    "f": (31, 38, 48, 125),
    "g": (45, 121, 115, 138),
}


def make_digit_pixels(digit: int) -> list[list[int]]:
    pixels = [[BACKGROUND for _ in range(WIDTH)] for _ in range(HEIGHT)]
    for segment in SEGMENTS_BY_DIGIT[digit]:
        x0, y0, x1, y1 = SEGMENT_RECTS[segment]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                pixels[y][x] = FOREGROUND
    return pixels


def write_pgm(path: Path, pixels: list[list[int]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    height = len(pixels)
    width = len(pixels[0])
    with path.open("w", encoding="ascii", newline="\n") as file:
        file.write(f"P2\n# Seven-segment synthetic digit\n{width} {height}\n255\n")
        for row in pixels:
            file.write(" ".join(map(str, row)) + "\n")


def generate_all(output_dir: Path) -> list[Path]:
    output_paths = []
    for digit in range(10):
        output_path = output_dir / f"digit_{digit}.pgm"
        write_pgm(output_path, make_digit_pixels(digit))
        output_paths.append(output_path)
    return output_paths


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=project_root / "data" / "synthetic_images",
    )
    args = parser.parse_args()

    paths = generate_all(args.output_dir)
    print(f"Generated {len(paths)} PGM images in {args.output_dir}")


if __name__ == "__main__":
    main()
