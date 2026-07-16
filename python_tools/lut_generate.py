"""Generate the scanline-feature LUT and collision report."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path

from scanline_feature_test import feature_rows


def build_lut(rows: list[dict[str, object]]) -> dict[str, list[int]]:
    lut: dict[str, list[int]] = defaultdict(list)
    for row in rows:
        lut[str(row["feature_vector"])].append(int(row["digit"]))
    return dict(lut)


def write_lut_csv(
    rows: list[dict[str, object]], lut: dict[str, list[int]], output_path: Path
) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "digit",
        "upper_horizontal_transitions",
        "lower_horizontal_transitions",
        "middle_vertical_transitions",
        "upper_left_pixels",
        "upper_right_pixels",
        "upper_side_bias",
        "lower_left_pixels",
        "lower_right_pixels",
        "lower_side_bias",
        "feature_vector",
        "lut_candidates",
        "is_unique",
    ]
    with output_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            candidates = lut[str(row["feature_vector"])]
            writer.writerow(
                {
                    **row,
                    "lut_candidates": "/".join(map(str, candidates)),
                    "is_unique": "yes" if len(candidates) == 1 else "no",
                }
            )


def write_python_lut(lut: dict[str, list[int]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        '"""Auto-generated LUT for scanline features."""',
        "",
        "# Feature key:",
        "# (upper_transitions, lower_transitions, middle_vertical_transitions,",
        "#  upper_side_bias, lower_side_bias)",
        "# side bias: 0 = balanced, 1 = left, 2 = right",
        "SCANLINE_LUT = {",
    ]
    for feature, candidates in sorted(lut.items()):
        tuple_key = feature.replace("(", "(").replace(")", ")")
        value = candidates[0] if len(candidates) == 1 else tuple(candidates)
        lines.append(f"    {tuple_key}: {value!r},")
    lines.extend(["}", ""])
    output_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--image-dir",
        type=Path,
        default=project_root / "data" / "synthetic_images",
    )
    parser.add_argument(
        "--csv-output",
        type=Path,
        default=project_root / "docs" / "实验记录" / "数字_特征向量_LUT映射表.csv",
    )
    parser.add_argument(
        "--python-output",
        type=Path,
        default=project_root / "data" / "scanline_lut.py",
    )
    args = parser.parse_args()

    rows = feature_rows(args.image_dir)
    lut = build_lut(rows)
    write_lut_csv(rows, lut, args.csv_output)
    write_python_lut(lut, args.python_output)

    collisions = {feature: digits for feature, digits in lut.items() if len(digits) > 1}
    print(f"Generated LUT with {len(lut)} distinct features for 10 digits")
    print(f"Collisions: {collisions or 'none'}")
    print(f"LUT table written to {args.csv_output}")
    if collisions:
        raise SystemExit("Feature collision remains; LUT is not ready for RTL mapping")


if __name__ == "__main__":
    main()
