"""Generate deterministic augmented seven-segment digit images.

The goal is to create a small but useful visual-algorithm benchmark before
adding machine-learning models.  The generated images keep the original PGM
format so the existing scanline pipeline can read them directly.
"""

from __future__ import annotations

import argparse
import random
from pathlib import Path

from generate_digits import HEIGHT, WIDTH, make_digit_pixels, write_pgm


BACKGROUND = 245
FOREGROUND = 20


def clamp_gray(value: int) -> int:
    return max(0, min(255, value))


def shift_pixels(pixels: list[list[int]], dx: int, dy: int) -> list[list[int]]:
    shifted = [[BACKGROUND for _ in range(WIDTH)] for _ in range(HEIGHT)]
    for y, row in enumerate(pixels):
        ny = y + dy
        if ny < 0 or ny >= HEIGHT:
            continue
        for x, value in enumerate(row):
            nx = x + dx
            if 0 <= nx < WIDTH:
                shifted[ny][nx] = value
    return shifted


def adjust_contrast(
    pixels: list[list[int]], foreground: int, background: int
) -> list[list[int]]:
    return [
        [foreground if value < 128 else background for value in row]
        for row in pixels
    ]


def add_salt_pepper(
    pixels: list[list[int]], probability: float, seed: int
) -> list[list[int]]:
    rng = random.Random(seed)
    noisy = [row[:] for row in pixels]
    for y in range(HEIGHT):
        for x in range(WIDTH):
            roll = rng.random()
            if roll < probability / 2:
                noisy[y][x] = 0
            elif roll < probability:
                noisy[y][x] = 255
    return noisy


def add_occlusion(
    pixels: list[list[int]], x0: int, y0: int, x1: int, y1: int
) -> list[list[int]]:
    occluded = [row[:] for row in pixels]
    for y in range(max(0, y0), min(HEIGHT, y1)):
        for x in range(max(0, x0), min(WIDTH, x1)):
            occluded[y][x] = BACKGROUND
    return occluded


def augmented_variants(digit: int) -> list[tuple[str, list[list[int]]]]:
    base = make_digit_pixels(digit)
    variants: list[tuple[str, list[list[int]]]] = [
        ("clean", base),
        ("shift_left", shift_pixels(base, -5, 0)),
        ("shift_right", shift_pixels(base, 5, 0)),
        ("shift_up", shift_pixels(base, 0, -5)),
        ("shift_down", shift_pixels(base, 0, 5)),
        ("low_contrast", adjust_contrast(base, foreground=85, background=190)),
        ("high_contrast", adjust_contrast(base, foreground=0, background=255)),
        ("noise_light", add_salt_pepper(base, probability=0.004, seed=digit * 17 + 1)),
        ("noise_heavy", add_salt_pepper(base, probability=0.018, seed=digit * 17 + 2)),
        ("center_occlusion", add_occlusion(base, 72, 118, 88, 142)),
    ]
    return variants


def generate_dataset(output_dir: Path) -> list[Path]:
    output_paths = []
    for digit in range(10):
        for variant_name, pixels in augmented_variants(digit):
            output_path = output_dir / f"digit_{digit}_{variant_name}.pgm"
            write_pgm(output_path, pixels)
            output_paths.append(output_path)
    return output_paths


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=project_root / "data" / "augmented_images",
    )
    args = parser.parse_args()

    paths = generate_dataset(args.output_dir)
    print(f"Generated {len(paths)} augmented PGM images in {args.output_dir}")


if __name__ == "__main__":
    main()
