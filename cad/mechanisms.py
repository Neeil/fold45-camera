"""Mechanical Sub-Components: 90-deg Folding Bed Struts, Top Folding Latch, and Graflok Slide Locks."""

from __future__ import annotations

from build123d import (
    BuildPart,
    BuildSketch,
    Circle,
    Locations,
    Mode,
    Plane,
    Rectangle,
    RectangleRounded,
    SlotOverall,
    extrude,
)

from cad.common import (
    M3_CLEARANCE_D,
    M4_CLEARANCE_D,
    PartSpec,
    load_params,
)


def build_folding_strut(params: dict) -> PartSpec:
    """CNC 6061-T6 aluminum 90-degree drop-bed limiting strut (qty 2, left & right).

    Connects rear frame side boss (Y = 62, Z = 0) to base bed side rail (Y = 3, Z = 86).
    Distance between pivots when unfolded = sqrt(59^2 + 86^2) ≈ 104.3 mm.
    Includes sliding guide slot so strut retracts cleanly alongside rear frame when folded.
    """
    length = 116.0
    width = 11.0
    thick = 3.0

    # Built in YZ plane (extruded along +X, thickness 3.0 mm)
    p_side = Plane(origin=(0, 0, 0), x_dir=(0, 0, 1), z_dir=(1, 0, 0))
    with BuildPart() as bp:
        with BuildSketch(p_side):
            with Locations([(length / 2.0, 0.0)]):
                RectangleRounded(length, width, radius=4.5)
            # Rear fixed pivot hole at Z = 6 mm (M4 shoulder bolt)
            with Locations([(6.0, 0.0)]):
                Circle(M4_CLEARANCE_D / 2.0, mode=Mode.SUBTRACT)
            # Long sliding stop slot for front bed pin (stops crisply at 104.3 mm -> 90 deg bed)
            with Locations([(64.0, 0.0)]):
                SlotOverall(width=82.0, height=M4_CLEARANCE_D, mode=Mode.SUBTRACT)
        extrude(amount=thick)

    return PartSpec(
        name="folding_bed_strut",
        title="CNC 底板 90° 展开限位撑杆（带滑槽锁止）",
        material="CNC 6061-T6 铝合金",
        process="3轴 CNC 铣削 + 阳极氧化",
        qty=2,
        solid=bp.part,
    )


def build_top_folding_latch(params: dict) -> PartSpec:
    """CNC aluminum spring-detent top folding latch mounted on top of rear_cnc_frame."""
    width = 28.0
    depth = 38.0    # Spans from rear frame top (Z = -12) forward to catch folded bed top (Z = +26)
    thick = 5.0

    # Base block in XZ plane (Y = 168..173), Z = -12..+26
    p_bot = Plane(origin=(0, 168.0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    with BuildPart() as bp:
        with BuildSketch(p_bot):
            with Locations([(0.0, 7.0)]):
                RectangleRounded(width, depth, radius=2.5)
            # 2x M3 mounting holes matching rear_cnc_frame top_plane (-8, -7) & (+8, -7)
            with Locations([(-8.0, -7.0), (8.0, -7.0)]):
                Circle(M3_CLEARANCE_D / 2.0, mode=Mode.SUBTRACT)
        extrude(amount=-thick)  # extrudes +Y (168 -> 173)

        # Downward hook lip at front (Z = +24..+28, Y = 165..173) to capture folded bed front edge
        p_hook = Plane(origin=(0, 168.0, 26.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
        with BuildSketch(p_hook):
            with Locations([(0.0, -2.0)]):
                RectangleRounded(18.0, 8.0, radius=1.5)
        extrude(amount=4.5)

    return PartSpec(
        name="top_folding_latch",
        title="顶部折叠快拆锁扣（锁紧碳纤底板前盖）",
        material="CNC 6061-T6 铝合金",
        process="3轴 CNC 铣削 + 阳极氧化/黄铜色",
        qty=1,
        solid=bp.part,
    )


def build_graflok_slide_lock(params: dict) -> PartSpec:
    """CNC aluminum Graflok international back sliding lock bar (qty 2, top & bottom)."""
    length = 96.0
    height = 8.0
    thick = 3.0

    p_back = Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    with BuildPart() as bp:
        with BuildSketch(p_back):
            RectangleRounded(length, height, radius=2.0)
            # 2x elongated M3 guide slots (8 mm slide travel for locking 4x5/6x12 roll-film backs)
            with Locations([(-35.0, 0.0), (35.0, 0.0)]):
                SlotOverall(width=11.0, height=M3_CLEARANCE_D, mode=Mode.SUBTRACT)
        extrude(amount=thick)

        # Finger thumb tab at right end
        with BuildSketch(Plane(origin=(0, 0, thick), x_dir=(1, 0, 0), z_dir=(0, 0, 1))):
            with Locations([(42.0, 0.0)]):
                Rectangle(8.0, height)
        extrude(amount=2.5)

    return PartSpec(
        name="graflok_slide_lock",
        title="Graflok 国际后背滑锁压条",
        material="CNC 6061-T6 铝合金",
        process="3轴 CNC 铣削 + 硬质阳极氧化",
        qty=2,
        solid=bp.part,
    )


def build_all(params: dict | None = None) -> list[PartSpec]:
    params = params or load_params()
    return [
        build_folding_strut(params),
        build_top_folding_latch(params),
        build_graflok_slide_lock(params),
    ]


if __name__ == "__main__":
    for spec in build_all():
        print(f"{spec.name:24s} | bbox={spec.bbox_mm} | mass={spec.unit_mass_g:.1f} g (x{spec.qty})")
