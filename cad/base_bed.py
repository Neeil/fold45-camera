"""Carbon Fiber Base Bed (MGN7H-150 Ready), MJF Front Endcap, and Off-the-Shelf Reference Solids.

Local Bed Coordinate Frame:
  - Carbon fiber plate: X = [-86, 86], Y = [-2.5, 0], Z = [0, 172]
  - Standard MGN7-150 rails sit on top at X = ±58, Y = [0, 4.8], Z = [10, 160]
    (10x M2 mounting holes per rail at 15.0 mm pitch: Z = 17.5, 32.5, ..., 152.5)
  - Off-the-shelf 60 x 38 mm Arca-Swiss plate bolts underneath at Z = [42, 102]
"""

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
    extrude,
)

from cad.common import (
    M3_CLEARANCE_D,
    M3_HEATSET_D,
    M4_CLEARANCE_D,
    PartSpec,
    load_params,
)

M2_CLEARANCE_D = 2.4
MGN7_RAIL_Z_START = 10.0
MGN7_RAIL_LENGTH = 150.0
MGN7_HOLE_PITCH = 15.0
MGN7_END_OFFSET = 7.5


def build_base_bed_cf_plate(params: dict) -> PartSpec:
    """2.5 mm 3K carbon fiber drop-bed plate drilled for standard MGN7-150 rails & Arca plate."""
    bed = params["base_bed"]
    w = bed["width"]                    # 172.0 mm
    length = bed["length"]              # 172.0 mm
    thick = bed["cf_plate_thickness"]   # 2.5 mm
    rail_x = bed["rail_spacing"] / 2.0  # 58.0 mm

    # Exact HIWIN / standard MGN7-150 hole pattern: 10 holes @ 15 mm pitch starting 7.5 mm from rail end
    mgn7_z_holes = [MGN7_RAIL_Z_START + MGN7_END_OFFSET + i * MGN7_HOLE_PITCH for i in range(10)]
    endcap_holes = [(-70.0, 168.0), (-30.0, 168.0), (30.0, 168.0), (70.0, 168.0)]
    rear_block_holes = [(-10.0, 12.0), (10.0, 12.0)]
    # Standard generic 60x38 mm Arca-Swiss plate mounting holes (center 1/4"-20 + twin M4 anti-twist)
    arca_m4_holes = [(0.0, 56.0), (0.0, 88.0)]
    arca_1_4_hole = [(0.0, 72.0)]

    def draw_bed_2d():
        with Locations([(0, length / 2.0)]):
            RectangleRounded(w, length, radius=4.0)
        # 20x M2 clearance holes for twin MGN7-150 linear rails
        m2_pts = [(sx, z) for sx in (-rail_x, rail_x) for z in mgn7_z_holes]
        with Locations(m2_pts):
            Circle(M2_CLEARANCE_D / 2.0, mode=Mode.SUBTRACT)
        # M3 clearance holes for front endcap & rear leadscrew thrust block
        with Locations(endcap_holes + rear_block_holes):
            Circle(M3_CLEARANCE_D / 2.0, mode=Mode.SUBTRACT)
        # Standard Arca-Swiss plate mounting holes (1/4" center = Ø6.6 + twin M4 anti-twist)
        with Locations(arca_m4_holes):
            Circle(M4_CLEARANCE_D / 2.0, mode=Mode.SUBTRACT)
        with Locations(arca_1_4_hole):
            Circle(6.6 / 2.0, mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XY) as sk_2d:
        draw_bed_2d()

    bed_plane_pos = Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    with BuildPart() as bp:
        with BuildSketch(bed_plane_pos):
            draw_bed_2d()
        extrude(amount=thick)

    return PartSpec(
        name="base_bed_cf_plate",
        title="碳纤维下翻底板（适配标准 MGN7-150 导轨与通用 Arca 板）",
        material="3K 碳纤维板",
        process="2.5D CNC 铣切 / 水刀切割 (2.5mm)",
        qty=1,
        solid=bp.part,
        profile_2d=sk_2d.sketch,
    )


def build_bed_front_endcap(params: dict) -> PartSpec:
    """HP MJF PA12 front tie-bar endcap with coaxial Ø8.1 mm Tr8 leadscrew bearing bore."""
    bed = params["base_bed"]
    w = bed["width"]  # 172.0 mm

    p_front = Plane(origin=(0, 0.0, 164.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    with BuildPart() as bp:
        with BuildSketch(p_front):
            with Locations([(0, 4.5)]):
                RectangleRounded(w, 9.0, radius=1.5)
        extrude(amount=8.0)

        # Central Ø8.1 mm focusing leadscrew bearing/bushing bore (coaxial at Y = 4.5 mm)
        with BuildSketch(p_front):
            with Locations([(0, 4.5)]):
                Circle(4.05)
        extrude(amount=8.0, mode=Mode.SUBTRACT)

        # 4x M3 heat-set insert bores on bottom face
        bot_ref = Plane(origin=(0, 0.0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
        with BuildSketch(bot_ref):
            with Locations([(-70.0, 168.0), (-30.0, 168.0), (30.0, 168.0), (70.0, 168.0)]):
                Circle(M3_HEATSET_D / 2.0)
        extrude(amount=-5.5, mode=Mode.SUBTRACT)

    return PartSpec(
        name="bed_front_endcap",
        title="底板前端横梁（含丝杆轴承座，PA12 MJF 打印）",
        material="PA12-CF 3D打印",
        process="HP MJF / SLS 3D打印 (PA12)",
        qty=1,
        solid=bp.part,
    )


# ---------------------------------------------------------------------------
# Off-the-Shelf Reference Solids (for Assembly Visualization & 3D Clash Check)
# ---------------------------------------------------------------------------

def build_mgn7_rail_ref() -> object:
    """Reference solid for standard off-the-shelf MGN7-150 linear rail (7.0 x 4.8 x 150 mm)."""
    p = Plane(origin=(0, 2.4, MGN7_RAIL_Z_START), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    with BuildPart() as bp:
        with BuildSketch(p):
            Rectangle(7.0, 4.8)
        extrude(amount=MGN7_RAIL_LENGTH)
    return bp.part


def build_mgn7h_block_ref() -> object:
    """Reference solid for standard off-the-shelf MGN7H carriage block (17.0 x 6.5 x 30.8 mm).

    Sits at Y = [1.5, 8.0] with 7.2 x 3.5 mm underside rail channel so it clears MGN7 rail cleanly.
    """
    p = Plane(origin=(0, 4.75, -15.4), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    with BuildPart() as bp:
        with BuildSketch(p):
            Rectangle(17.0, 6.5)
            with Locations([(0.0, -1.55)]):
                Rectangle(7.2, 3.6, mode=Mode.SUBTRACT)
        extrude(amount=30.8)
    return bp.part


def build_arca_plate_ref(params: dict) -> object:
    """Reference solid for generic off-the-shelf 60 x 38 x 7.5 mm Arca-Swiss plate."""
    bed_t = params["base_bed"]["cf_plate_thickness"]
    p = Plane(origin=(0, -bed_t - 3.75, 42.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    with BuildPart() as bp:
        with BuildSketch(p):
            Rectangle(38.0, 7.5)
        extrude(amount=60.0)
    return bp.part


def build_all(params: dict | None = None) -> list[PartSpec]:
    params = params or load_params()
    return [
        build_base_bed_cf_plate(params),
        build_bed_front_endcap(params),
    ]


if __name__ == "__main__":
    for spec in build_all():
        print(f"{spec.name:24s} | bbox={spec.bbox_mm} | mass={spec.unit_mass_g:.1f} g")
