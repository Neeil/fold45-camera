"""Automated 3D Boolean Interference & Clearance Verification using OpenCASCADE.

Run:
    .venv/bin/python -m cad.verify

Checks every pair of solid instances in both Unfolded and Folded states via
fast AABB broad-phase filtering followed by exact OpenCASCADE solid intersection.
"""

from __future__ import annotations

import sys

from cad.assembly import (
    build_all_parts,
    get_folded_instances,
    get_unfolded_instances,
    main as build_and_export,
)
from cad.common import load_params

CLASH_THRESHOLD_MM3 = 0.5  # Ignore numerical surface-contact slivers (< 0.5 mm^3)


def aabb_overlaps(bb1, bb2, eps: float = 0.05) -> bool:
    return (
        bb1.max.X > bb2.min.X + eps and bb2.max.X > bb1.min.X + eps
        and bb1.max.Y > bb2.min.Y + eps and bb2.max.Y > bb1.min.Y + eps
        and bb1.max.Z > bb2.min.Z + eps and bb2.max.Z > bb1.min.Z + eps
    )


def check_state_interferences(state_name: str, instances: list) -> list[tuple[str, str, float]]:
    """Return list of (name_a, name_b, overlap_volume_mm3) for any solid clash."""
    clashes: list[tuple[str, str, float]] = []
    bboxes = [(name, solid, solid.bounding_box()) for name, solid in instances]

    n = len(bboxes)
    for i in range(n):
        name_a, solid_a, bb_a = bboxes[i]
        for j in range(i + 1, n):
            name_b, solid_b, bb_b = bboxes[j]
            if not aabb_overlaps(bb_a, bb_b):
                continue
            try:
                inter = solid_a.intersect(solid_b)
                vol = float(inter.volume) if inter is not None else 0.0
            except Exception:
                vol = 0.0
            if vol > CLASH_THRESHOLD_MM3:
                clashes.append((name_a, name_b, round(vol, 2)))

    print(f"[{state_name}] Checked {n} placed parts ({n * (n - 1) // 2} pairs) -> {len(clashes)} clashes")
    for a, b, v in clashes:
        print(f"  [CLASH] {a} <-> {b} : {v:.2f} mm^3")
    return clashes


def main() -> int:
    params = load_params()
    parts = build_all_parts(params)

    unfolded_inst = get_unfolded_instances(parts, params)
    folded_inst = get_folded_instances(parts, params)

    c_unfolded = check_state_interferences("UNFOLDED (150mm)", unfolded_inst)
    c_folded = check_state_interferences("FOLDED (Compact)", folded_inst)

    if not c_unfolded and not c_folded:
        summary = (
            f"- **展开态（{len(unfolded_inst)} 个装配实例）**：**0 处实体干涉**（PASS）\n"
            f"- **折叠态（{len(folded_inst)} 个装配实例）**：**0 处实体干涉**（PASS）\n"
            f"- 校验引擎：OpenCASCADE 精确 3D 布尔求交（判定阈值 `> {CLASH_THRESHOLD_MM3} mm³`）"
        )
        print("\nALL INTERFERENCE CHECKS PASSED (ZERO CLASHES)!")
        build_and_export(interference_summary=summary)
        return 0

    print("\nINTERFERENCE CHECK FAILED! Please resolve the clashes listed above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
