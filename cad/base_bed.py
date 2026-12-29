"""Carbon Fiber Base Bed, Dual CNC Linear Rails, and Integrated Arca-Swiss Tripod Plate.

Local Bed Coordinate Frame (unfolded horizontal orientation before hinge transform):
  - Hinge pin axis along X at (Y = 0, Z = 0) in bed-local coords
  - Carbon fiber plate occupies X = [-86, 86], Y = [-3, 0], Z = [0, 172]
  - Twin CNC linear rails sit on top at X = ±58, Y = [0, 6], Z = [8, 168]
  - Arca-Swiss tripod plate mounts underneath at Y = [-10.5, -3], Z = [38, 106]
"""

from __future__ import annotations

from build123d import (
    BuildLine,
    BuildPart,
    BuildSketch,
    Circle,
    Locations,
    Mode,
    Plane,
    Polyline,
    Rectangle,
    RectangleRounded,
    extrude,
    make_face,
)

from cad.common import (
    M3_CBORE_D,
    M3_CBORE_DEPTH,
    M3_CLEARANCE_D,
    M3_TAP_D,
    M4_CLEARANCE_D,
    M4_TAP_D,
    TRIPOD_1_4_TAP_D,
    TRIPOD_3_8_TAP_D,
    PartSpec,
    load_params,
)


def build_base_bed_cf_plate(params: dict) -> PartSpec:
    """3.0 mm 3K twill carbon fiber drop-bed plate (doubles as rigid front cover when folded)."""
    bed = params["base_bed"]
    w = bed["width"]                  # 172.0 mm
    length = bed["length"]            # 172.0 mm
    thick = bed["cf_plate_thickness"] # 3.0 mm
    rail_x = bed["rail_spacing"] / 2.0  # 58.0 mm

    rail_z_holes = [18.0, 48.0, 78.0, 108.0, 138.0, 160.0]
    side_z_holes = [24.0, 86.0, 148.0]
    arca_holes = [(-20.0, 50.0), (20.0, 50.0), (-20.0, 94.0), (20.0, 94.0)]
    endcap_holes = [(-70.0, 168.0), (-30.0, 168.0), (30.0, 168.0), (70.0, 168.0)]

    def draw_bed_2d():
        with Locations([(0, length / 2.0)]):
            RectangleRounded(w, length, radius=4.0)
        # Rail M3 clearance holes
        pts_m3 = []
        for sx in (-rail_x, rail_x):
            for z in rail_z_holes:
                pts_m3.append((sx, z))
        for sx in (-82.0, 82.0):
            for z in side_z_holes:
                pts_m3.append((sx, z))
        pts_m3.extend(endcap_holes)
        pts_m3.extend([(-10.0, 12.0), (10.0, 12.0)])  # leadscrew_rear_block mounts
        with Locations(pts_m3):
            Circle(M3_CLEARANCE_D / 2.0, mode=Mode.SUBTRACT)
        # Arca-Swiss tripod plate 4x M4 clearance holes
        with Locations(arca_holes):
            Circle(M4_CLEARANCE_D / 2.0, mode=Mode.SUBTRACT)

    # 2D DXF profile in XY plane (X = width, Y = length)
    with BuildSketch(Plane.XY) as sk_2d:
        draw_bed_2d()

    # 3D solid in bed-local coords (X = width, Z = length, Y = -thick..0)
    bed_plane = Plane(origin=(0, -thick, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    # Note: on this plane, local X = world X, local Y = -world Z -> use explicit y_dir=(0,0,1)
    # Wait: x_dir=(1,0,0), z_dir=(0,1,0) => y_dir = z cross x = (0,0,1)! Let's verify:
    # (0,1,0) x (1,0,0) = (0,0,-1). So to get local Y = +world Z, set z_dir=(0,-1,0) and extrude -thick!
    bed_plane_pos = Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    with BuildPart() as bp:
        with BuildSketch(bed_plane_pos):
            draw_bed_2d()
        extrude(amount=thick)  # extrudes along z_dir=(0,-1,0), i.e. Y = 0 to -3!

    return PartSpec(
        name="base_bed_cf_plate",
        title="碳纤维下翻底板（折叠兼作前保护盖）",
        material="3K 碳纤维板",
        process="2.5D CNC 铣切 / 水刀切割 (3.0mm)",
        qty=1,
        solid=bp.part,
        profile_2d=sk_2d.sketch,
    )


def build_linear_rail(params: dict) -> PartSpec:
    """Precision CNC 6061-T6 aluminum focusing linear rail (qty 2, left & right)."""
    bed = params["base_bed"]
    rw = bed["rail_width"]   # 10.0 mm
    rh = bed["rail_height"]  # 8.0 mm
    rlen = 160.0             # Z = 8..168

    # Cross-section in XY plane (extruded along +Z from Z=8 to Z=168)
    # Profile has top dovetail/stepped shoulder for zero-play carriage slide
    p_start = Plane(origin=(0, 0, 8.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    with BuildPart() as bp:
        with BuildSketch(p_start):
            with BuildLine():
                Polyline(
                    (-rw / 2.0, 0.0),
                    ( rw / 2.0, 0.0),
                    ( rw / 2.0, 3.0),
                    ( rw / 2.0 - 1.2, 4.2),
                    ( rw / 2.0, rh),
                    (-rw / 2.0, rh),
                    (-rw / 2.0 + 1.2, 4.2),
                    (-rw / 2.0, 3.0),
                    close=True,
                )
            make_face()
        extrude(amount=rlen)

        # 6x M3 counterbored mounting holes from top face (Y = rh -> 0)
        top_plane = Plane(origin=(0, rh, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
        rail_z_holes = [18.0, 48.0, 78.0, 108.0, 138.0, 160.0]
        with BuildSketch(top_plane):
            with Locations([(0.0, z) for z in rail_z_holes]):
                Circle(M3_CLEARANCE_D / 2.0)
        extrude(amount=rh, mode=Mode.SUBTRACT)

        with BuildSketch(top_plane):
            with Locations([(0.0, z) for z in rail_z_holes]):
                Circle(M3_CBORE_D / 2.0)
        extrude(amount=M3_CBORE_DEPTH, mode=Mode.SUBTRACT)

    return PartSpec(
        name="linear_rail",
        title="CNC 双直线对焦导轨（带燕尾防虚位槽）",
        material="CNC 6061-T6 铝合金",
        process="3轴 CNC 铣削 + 硬质阳极氧化",
        qty=2,
        solid=bp.part,
    )


def build_arca_tripod_plate(params: dict) -> PartSpec:
    """Integrated 38 mm Arca-Swiss dovetail tripod plate with CNC weight-reduction pockets."""
    std = params["standards"]
    bed_t = params["base_bed"]["cf_plate_thickness"]  # 2.5 mm
    arca_w = std["arca_swiss_width"]  # 38.0 mm
    plate_len = 68.0                  # Z = 38..106
    top_w = 50.0
    total_h = 7.5                     # Y = -(bed_t+total_h)..-bed_t

    p_start = Plane(origin=(0, -bed_t, 38.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    with BuildPart() as bp:
        with BuildSketch(p_start):
            with BuildLine():
                Polyline(
                    (-top_w / 2.0, 0.0),
                    ( top_w / 2.0, 0.0),
                    ( top_w / 2.0, -2.8),
                    ( arca_w / 2.0 - 3.8, -2.8),
                    ( arca_w / 2.0, -total_h),
                    (-arca_w / 2.0, -total_h),
                    (-arca_w / 2.0 + 3.8, -2.8),
                    (-top_w / 2.0, -2.8),
                    close=True,
                )
            make_face()
        extrude(amount=plate_len)

        top_ref = Plane(origin=(0, -bed_t, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
        with BuildSketch(top_ref):
            with Locations([(0.0, 72.0)]):
                Circle(TRIPOD_3_8_TAP_D / 2.0)
            with Locations([(0.0, 52.0), (0.0, 92.0)]):
                Circle(TRIPOD_1_4_TAP_D / 2.0)
        extrude(amount=total_h, mode=Mode.SUBTRACT)

        # 4x M4 tapped mounting holes matching carbon bed
        with BuildSketch(top_ref):
            with Locations([(-20.0, 50.0), (20.0, 50.0), (-20.0, 94.0), (20.0, 94.0)]):
                Circle(M4_TAP_D / 2.0)
        extrude(amount=total_h, mode=Mode.SUBTRACT)

        # CNC weight-reduction pockets milled 4.5 mm deep from top mating face
        with BuildSketch(top_ref):
            with Locations([(-12.5, 72.0), (12.5, 72.0)]):
                RectangleRounded(11.0, 26.0, radius=3.0)
        extrude(amount=4.8, mode=Mode.SUBTRACT)

    return PartSpec(
        name="arca_tripod_plate",
        title="轻量化 38mm Arca-Swiss 燕尾三脚架快装底板",
        material="CNC 6061-T6 铝合金",
        process="3轴 CNC 铣削 + 攻丝 (3/8 & 1/4)",
        qty=1,
        solid=bp.part,
    )


def build_bed_front_endcap(params: dict) -> PartSpec:
    """Front tie-bar endcap with central leadscrew bearing bore & folding latch striker."""
    bed = params["base_bed"]
    w = bed["width"]  # 172.0 mm

    p_front = Plane(origin=(0, 0.0, 164.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    with BuildPart() as bp:
        with BuildSketch(p_front):
            with Locations([(0, 4.5)]):
                RectangleRounded(w, 9.0, radius=1.5)
        extrude(amount=8.0)

        # Central Ø8.1 mm focusing leadscrew bearing bore (coaxial at Y = 4.5 mm)
        with BuildSketch(p_front):
            with Locations([(0, 4.5)]):
                Circle(4.05)
        extrude(amount=8.0, mode=Mode.SUBTRACT)

        # 4x M3 bottom tapped holes to bolt onto carbon bed
        bot_ref = Plane(origin=(0, 0.0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
        with BuildSketch(bot_ref):
            with Locations([(-70.0, 168.0), (-30.0, 168.0), (30.0, 168.0), (70.0, 168.0)]):
                Circle(M3_TAP_D / 2.0)
        extrude(amount=-6.0, mode=Mode.SUBTRACT)

    return PartSpec(
        name="bed_front_endcap",
        title="底板前端横梁（含丝杆轴承座）",
        material="CNC 6061-T6 铝合金",
        process="3轴 CNC 铣削",
        qty=1,
        solid=bp.part,
    )


def build_all(params: dict | None = None) -> list[PartSpec]:
    params = params or load_params()
    return [
        build_base_bed_cf_plate(params),
        build_linear_rail(params),
        build_arca_tripod_plate(params),
        build_bed_front_endcap(params),
    ]


if __name__ == "__main__":
    for spec in build_all():
        print(f"{spec.name:24s} | bbox={spec.bbox_mm} | mass={spec.unit_mass_g:.1f} g (x{spec.qty})")
