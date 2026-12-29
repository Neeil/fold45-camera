"""Rear Standard & 4x5 International Graflok Back CAD module.

Coordinate frame (world assembly coordinates, mm):
  - Rear CNC Frame occupies Z = [-14, 0], X = [-84, 84], Y = [0, 168]
  - Optical axis at (X = 0, Y = 84)
  - Hinge pin axis at (Y = 0, Z = 27)
  - ANSI 4x5 T-Distance (ground glass frosted plane to film holder seat) = 5.00 mm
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
    FIT_CLEARANCE,
    HINGE_PIN_REAM_D,
    LIGHT_TRAP_STEP,
    M3_CLEARANCE_D,
    M3_TAP_D,
    M4_CLEARANCE_D,
    M4_TAP_D,
    PartSpec,
    load_params,
)


def build_rear_cnc_frame(params: dict) -> PartSpec:
    """Main CNC 6061-T6 aluminum rear frame with Graflok pocket, light-trap, and hinge ears."""
    rs = params["rear_standard"]
    ow = rs["outer_width"]       # 168.0
    oh = rs["outer_height"]      # 168.0
    depth = 12.0                 # Slimmed from 14.0 -> 12.0 mm (Z = -12..0)
    cy = oh / 2.0                # 84.0
    clear_w = 136.0
    clear_h = 136.0

    plane_rear = Plane(origin=(0, cy, -depth), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    plane_front = Plane(origin=(0, cy, 0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))

    with BuildPart() as bp:
        # 1. Main frame body (Z = -14..0)
        with BuildSketch(plane_rear):
            RectangleRounded(ow, oh, radius=5.0)
            RectangleRounded(clear_w, clear_h, radius=4.0, mode=Mode.SUBTRACT)
        extrude(amount=depth)

        # 2. Front light-trap registration pocket for 3D-printed rear bellows frame
        #    146.4 x 146.4 x 1.5 mm deep from Z = 0 toward -Z
        with BuildSketch(plane_front):
            RectangleRounded(146.0 + 2 * FIT_CLEARANCE, 146.0 + 2 * FIT_CLEARANCE, radius=3.5)
        extrude(amount=-LIGHT_TRAP_STEP, mode=Mode.SUBTRACT)

        # 3. Rear reversible 90-deg Graflok back pocket (148 x 148 x 2.5 mm from Z = -14 toward +Z)
        with BuildSketch(plane_rear):
            RectangleRounded(148.0, 148.0, radius=3.5)
        extrude(amount=2.5, mode=Mode.SUBTRACT)

        # 4. 8x M3 tapped holes on front face for rear bellows frame
        bellows_bolt_pts = [
            (-69.5, -69.5), (0.0, -69.5), (69.5, -69.5),
            (-69.5,   0.0),               (69.5,   0.0),
            (-69.5,  69.5), (0.0,  69.5), (69.5,  69.5),
        ]
        with BuildSketch(plane_front):
            with Locations(bellows_bolt_pts):
                Circle(M3_TAP_D / 2.0)
        extrude(amount=-8.0, mode=Mode.SUBTRACT)

        # 5. 4x M4 tapped holes on rear face for Graflok quick-release corner locks
        graflok_pts = [(-77.0, -77.0), (77.0, -77.0), (77.0, 77.0), (-77.0, 77.0)]
        with BuildSketch(plane_rear):
            with Locations(graflok_pts):
                Circle(M4_TAP_D / 2.0)
        extrude(amount=9.0, mode=Mode.SUBTRACT)

        # 6. Twin forward-protruding bottom hinge ears (X = ±68, Z = 0..32, Y = -5..8)
        for sx in (-68.0, 68.0):
            ear_plane = Plane(origin=(sx, 1.5, 0.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
            with BuildSketch(ear_plane):
                RectangleRounded(14.0, 13.0, radius=2.5)
            extrude(amount=32.0)

        # 7. Cross-drilled H7 reamed Ø4.02 mm hinge pin bores at (Y = 0, Z = 27)
        pin_plane = Plane(origin=(-84.0, 0.0, 27.0), x_dir=(0, 0, 1), z_dir=(1, 0, 0))
        with BuildSketch(pin_plane):
            Circle(HINGE_PIN_REAM_D / 2.0)
        extrude(amount=168.0, mode=Mode.SUBTRACT)

        # 8. Top folding latch mounting recess & 2x M3 tap holes
        top_plane = Plane(origin=(0, oh, -7.0), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
        with BuildSketch(top_plane):
            with Locations([(-8.0, 0.0), (8.0, 0.0)]):
                Circle(M3_TAP_D / 2.0)
        extrude(amount=-8.0, mode=Mode.SUBTRACT)

        # 9. CNC Weight-Reduction Pockets (leaves >=2.0mm walls & solid bolt bosses)
        #    a) Outer perimeter pockets milled 8.5 mm deep from front face (Z = 0 -> -8.5)
        side_pocket_y = [-54.0, -20.0, 20.0, 54.0]
        tb_pocket_x = [-42.0, -14.0, 14.0, 42.0]
        with BuildSketch(plane_front):
            with Locations([(sx, py) for sx in (-78.5, 78.5) for py in side_pocket_y]):
                RectangleRounded(6.6, 28.0, radius=2.5)
            with Locations([(px, 78.5) for px in (-48.0, -22.0, 22.0, 48.0)]):
                RectangleRounded(22.0, 6.6, radius=2.5)
            with Locations([(px, -78.5) for px in tb_pocket_x]):
                RectangleRounded(22.0, 6.6, radius=2.5)
        extrude(amount=-8.5, mode=Mode.SUBTRACT)

        #    b) Rear Graflok seat relief pockets (Z = -9.5 -> -3.5, depth 6.0 mm)
        plane_seat = Plane(origin=(0, cy, -9.5), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
        with BuildSketch(plane_seat):
            with Locations([(sx, py) for sx in (-70.5, 70.5) for py in (-48.0, -20.0, 20.0, 48.0)]):
                RectangleRounded(5.2, 22.0, radius=2.0)
            with Locations([(px, sy) for sy in (-70.5, 70.5) for px in (-48.0, -20.0, 20.0, 48.0)]):
                RectangleRounded(22.0, 5.2, radius=2.0)
        extrude(amount=6.0, mode=Mode.SUBTRACT)

    return PartSpec(
        name="rear_cnc_frame",
        title="后组 CNC 极致轻量化主框架（12mm厚，含减重槽、Graflok 口与铰链耳）",
        material="CNC 6061-T6 铝合金",
        process="3轴 CNC 铣削 + 硬质阳极氧化黑",
        qty=1,
        solid=bp.part,
    )


def build_graflok_back_plate(params: dict) -> PartSpec:
    """Reversible 90-degree 3K carbon fiber 4x5 back plate (2.5 mm thick, DXF cuttable)."""
    std = params["standards"]
    rs = params["rear_standard"]
    plate_size = 147.6           # Fits 148.0 mm pocket with 0.2 mm/side clearance
    thick = rs["cf_plate_thickness"]  # 2.5 mm
    img_w = std["film_image_width"]   # 121.0 mm
    img_h = std["film_image_height"]  # 96.0 mm

    with BuildSketch(Plane.XY) as sk_2d:
        RectangleRounded(plate_size, plate_size, radius=3.3)
        RectangleRounded(img_w, img_h, radius=2.0, mode=Mode.SUBTRACT)
        with Locations([(-66.0, -66.0), (66.0, -66.0), (66.0, 66.0), (-66.0, 66.0)]):
            Circle(M3_CLEARANCE_D / 2.0, mode=Mode.SUBTRACT)
        with Locations([(-35.0, 64.0), (35.0, 64.0), (-35.0, -64.0), (35.0, -64.0)]):
            Circle(M4_CLEARANCE_D / 2.0, mode=Mode.SUBTRACT)

    with BuildPart() as bp:
        with BuildSketch(Plane(origin=(0, 84.0, -12.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))):
            RectangleRounded(plate_size, plate_size, radius=3.3)
            RectangleRounded(img_w, img_h, radius=2.0, mode=Mode.SUBTRACT)
            with Locations([(-66.0, -66.0), (66.0, -66.0), (66.0, 66.0), (-66.0, 66.0)]):
                Circle(M3_CLEARANCE_D / 2.0, mode=Mode.SUBTRACT)
            with Locations([(-35.0, 64.0), (35.0, 64.0), (-35.0, -64.0), (35.0, -64.0)]):
                Circle(M4_CLEARANCE_D / 2.0, mode=Mode.SUBTRACT)
        extrude(amount=thick)

    return PartSpec(
        name="graflok_back_plate",
        title="4×5 旋转国际后背碳纤维基板",
        material="3K 碳纤维板",
        process="2.5D CNC 铣切 / 水刀切割 (2.5mm)",
        qty=1,
        solid=bp.part,
        profile_2d=sk_2d.sketch,
    )


def build_ground_glass_frame(params: dict) -> PartSpec:
    """Ultra-light PA12-CF ground glass frame calibrated to ANSI 5.00 mm T-Distance."""
    std = params["standards"]
    rs = params["rear_standard"]
    gg_w = rs["ground_glass_width"]   # 127.0 mm
    gg_h = rs["ground_glass_height"]  # 101.6 mm
    t_dist = std["ansi_t_distance"]   # 5.00 mm
    outer_w = 139.0
    outer_h = 113.0
    frame_d = 7.0                     # 5.00 mm registration boss + 2.0 mm glass pocket

    p_seat = Plane(origin=(0, 84.0, -12.0 - frame_d), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    p_front = Plane(origin=(0, 84.0, -12.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))

    with BuildPart() as bp:
        with BuildSketch(p_seat):
            RectangleRounded(outer_w, outer_h, radius=3.0)
            RectangleRounded(std["film_image_width"] - 2.0, std["film_image_height"] - 2.0, radius=1.5, mode=Mode.SUBTRACT)
        extrude(amount=frame_d)

        # Recessed ground glass seat so matte surface sits exactly T-Distance (5.00 mm)
        with BuildSketch(p_front):
            Rectangle(gg_w + 0.4, gg_h + 0.4)
        extrude(amount=-(frame_d - t_dist), mode=Mode.SUBTRACT)

        # 4x M3 clearance holes for retaining clips
        with BuildSketch(p_seat):
            with Locations([(-64.0, -50.0), (64.0, -50.0), (64.0, 50.0), (-64.0, 50.0)]):
                Circle(M3_CLEARANCE_D / 2.0)
        extrude(amount=frame_d, mode=Mode.SUBTRACT)

    return PartSpec(
        name="ground_glass_frame",
        title="4×5 轻量化毛玻璃对焦屏框架（精确 5.00mm T-Distance）",
        material="PA12-CF 3D打印",
        process="SLS / FDM 3D打印 (PA12-CF)",
        qty=1,
        solid=bp.part,
    )


def build_all(params: dict | None = None) -> list[PartSpec]:
    params = params or load_params()
    return [
        build_rear_cnc_frame(params),
        build_graflok_back_plate(params),
        build_ground_glass_frame(params),
    ]


if __name__ == "__main__":
    for spec in build_all():
        print(f"{spec.name:24s} | bbox={spec.bbox_mm} | mass={spec.unit_mass_g:.1f} g")
