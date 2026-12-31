"""Mechanical Sub-Components: 3K Carbon Fiber 90-deg Struts & Graflok Locks + MJF PA12 Top Latch."""

from __future__ import annotations

from build123d import (
    BuildPart,
    BuildSketch,
    Circle,
    Locations,
    Mode,
    Plane,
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
    """2.5 mm 3K carbon fiber 90-degree drop-bed limiting strut (qty 2, DXF cuttable)."""
    length = 116.0
    width = 11.0
    thick = 2.5

    def draw_2d():
        with Locations([(length / 2.0, 0.0)]):
            RectangleRounded(length, width, radius=4.5)
        with Locations([(6.0, 0.0)]):
            Circle(M4_CLEARANCE_D / 2.0, mode=Mode.SUBTRACT)
        with Locations([(64.0, 0.0)]):
            SlotOverall(width=82.0, height=M4_CLEARANCE_D, mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XY) as sk_2d:
        draw_2d()

    p_side = Plane(origin=(0, 0, 0), x_dir=(0, 0, 1), z_dir=(1, 0, 0))
    with BuildPart() as bp:
        with BuildSketch(p_side):
            draw_2d()
        extrude(amount=thick)

    return PartSpec(
        name="folding_bed_strut",
        title="3K 碳纤维底板 90° 展开限位撑杆（2.5mm DXF 切割）",
        material="3K 碳纤维板",
        process="2.5D CNC 铣切 / 水刀切割 (2.5mm)",
        qty=2,
        solid=bp.part,
        profile_2d=sk_2d.sketch,
    )


def build_top_folding_latch(params: dict) -> PartSpec:
    """HP MJF PA12 spring-detent top folding latch mounted on top of rear_cnc_frame."""
    width = 28.0
    depth = 38.0
    thick = 5.0

    p_bot = Plane(origin=(0, 168.0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    with BuildPart() as bp:
        with BuildSketch(p_bot):
            with Locations([(0.0, 7.0)]):
                RectangleRounded(width, depth, radius=2.5)
            with Locations([(-8.0, -7.0), (8.0, -7.0)]):
                Circle(M3_CLEARANCE_D / 2.0, mode=Mode.SUBTRACT)
        extrude(amount=-thick)

        p_hook = Plane(origin=(0, 168.0, 26.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
        with BuildSketch(p_hook):
            with Locations([(0.0, -2.0)]):
                RectangleRounded(18.0, 8.0, radius=1.5)
        extrude(amount=4.5)

    return PartSpec(
        name="top_folding_latch",
        title="顶部折叠快拆锁扣（PA12 MJF 打印）",
        material="PA12-CF 3D打印",
        process="HP MJF / SLS 3D打印 (PA12)",
        qty=1,
        solid=bp.part,
    )


def build_graflok_slide_lock(params: dict) -> PartSpec:
    """2.5 mm 3K carbon fiber Graflok international back sliding lock bar (qty 2, DXF cuttable)."""
    length = 96.0
    height = 8.5
    thick = 2.5

    def draw_2d():
        RectangleRounded(length, height, radius=2.0)
        with Locations([(-35.0, 0.0), (35.0, 0.0)]):
            SlotOverall(width=11.0, height=M3_CLEARANCE_D, mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XY) as sk_2d:
        draw_2d()

    p_back = Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    with BuildPart() as bp:
        with BuildSketch(p_back):
            draw_2d()
        extrude(amount=thick)

    return PartSpec(
        name="graflok_slide_lock",
        title="3K 碳纤维 Graflok 国际后背滑锁压条（2.5mm DXF 切割）",
        material="3K 碳纤维板",
        process="2.5D CNC 铣切 / 水刀切割 (2.5mm)",
        qty=2,
        solid=bp.part,
        profile_2d=sk_2d.sketch,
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
