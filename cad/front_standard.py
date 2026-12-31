"""Front Standard CAD module: Sliding Rail Carriage, CNC U-Frame, Linhof Carrier & Lens Board.

Local Front Standard Coordinate Frame:
  - Carriage sits on rails: Y = [4, 12], centered at X = 0, Z = 0
  - U-Frame pivots at (X = 0, Y = 10, Z = 0) and rises vertically to Y = 142
  - Optical axis sits at Y = 84 (matching Rear Standard center!)
  - Front Carrier holds standard 96 x 99 x 2.0 mm Linhof Technika lens board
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
    SlotOverall,
    extrude,
)

from cad.common import (
    COPAL_0_BORE_D,
    FIT_CLEARANCE,
    HINGE_PIN_REAM_D,
    LIGHT_TRAP_STEP,
    M3_TAP_D,
    M4_TAP_D,
    M6_CLEARANCE_D,
    PartSpec,
    load_params,
)


def build_front_carriage(params: dict) -> PartSpec:
    """HP MJF PA12 bridge plate bolted directly onto twin standard MGN7H linear carriage blocks.

    MGN7H block top face sits at Y = 8.0 mm with 4x M2 tapped holes (12.0 x 13.0 mm pattern)
    centered on each rail (X = ±58 mm). Bridge spans Y = [8.0, 12.5], Z = [-12, +12].
    """
    bed = params["base_bed"]
    rail_x = bed["rail_spacing"] / 2.0  # 58.0 mm
    y_bot = bed["mgn7_stack_height"]    # 8.0 mm (top of MGN7H carriage blocks)
    thick = 4.5                         # Y = 8.0..12.5
    width = 136.0
    depth = 24.0                        # Z = -12..+12

    # 1. Main bridge plate sitting flush on top of twin MGN7H blocks (Y = 8.0..12.5)
    p_bot = Plane(origin=(0, y_bot, 0.0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    with BuildPart() as bp:
        with BuildSketch(p_bot):
            RectangleRounded(width, depth, radius=2.0)
            # 8x M2 clearance holes (Ø2.4) matching twin MGN7H blocks (B=12.0 x C=13.0 mm)
            m2_pts = [
                (sx + dx, dz)
                for sx in (-rail_x, rail_x)
                for dx in (-6.0, 6.0)
                for dz in (-6.5, 6.5)
            ]
            with Locations(m2_pts):
                Circle(2.4 / 2.0, mode=Mode.SUBTRACT)
        extrude(amount=-thick)  # extrudes along +Y (8.0 -> 12.5)

        # 2. Central downward boss for front leadscrew_nut_block mounting (Z = 0..12, Y = 8.0..12.5)
        #    2x M3 heat-set insert bores on front face (Z = +12) at X = ±9.5, Y = 10.2
        p_front = Plane(origin=(0, 10.2, depth / 2.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
        with BuildSketch(p_front):
            with Locations([(-9.5, 0.0), (9.5, 0.0)]):
                Circle(4.2 / 2.0)
        extrude(amount=-6.0, mode=Mode.SUBTRACT)

        # 3. Twin pivot clevis ears on top for CNC U-frame folding hinge (X = ±62, Y = 12.5..19.0)
        for sx in (-62.0, 62.0):
            ear_p = Plane(origin=(sx, 15.75, -6.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
            with BuildSketch(ear_p):
                RectangleRounded(7.0, 6.5, radius=1.5)
            extrude(amount=12.0)

        # 4. Cross-drilled Ø4.02 mm hinge pin bores at Y = 15.0, Z = 0
        pin_p = Plane(origin=(-70.0, 15.0, 0.0), x_dir=(0, 0, 1), z_dir=(1, 0, 0))
        with BuildSketch(pin_p):
            Circle(HINGE_PIN_REAM_D / 2.0)
        extrude(amount=140.0, mode=Mode.SUBTRACT)

    return PartSpec(
        name="front_carriage",
        title="MGN7H 双滑块桥接座（含 U 型架铰链支耳，PA12 MJF）",
        material="PA12-CF 3D打印",
        process="HP MJF / SLS 3D打印 (PA12)",
        qty=1,
        solid=bp.part,
    )


def build_front_u_frame(params: dict) -> PartSpec:
    """Monolithic CNC 6061-T6 aluminum U-frame with vertical rise/fall slots (+32/-18 mm)."""
    fs = params["front_standard"]
    ow = fs["u_frame_outer_width"]  # 122.0 mm
    oh = fs["u_frame_height"]       # 132.0 mm (Y = 10..142)
    arm_w = 7.5
    thick = 8.0                     # Z = -4.0..+4.0

    p_back = Plane(origin=(0, 10.0, -thick / 2.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    with BuildPart() as bp:
        with BuildSketch(p_back):
            with Locations([(0, 4.0)]):
                RectangleRounded(ow, 7.5, radius=1.5)
            with Locations([(-(ow - arm_w) / 2.0, oh / 2.0), ((ow - arm_w) / 2.0, oh / 2.0)]):
                RectangleRounded(arm_w, oh, radius=2.0)
        extrude(amount=thick)

        # Twin vertical rise/fall + tilt clamping slots (M6 clearance, 56 mm total travel)
        slot_plane = Plane(origin=(-ow / 2.0 - 1.0, 91.0, 0.0), x_dir=(0, 0, 1), z_dir=(1, 0, 0))
        with BuildSketch(slot_plane):
            SlotOverall(width=56.0, height=M6_CLEARANCE_D, rotation=90.0)
        extrude(amount=ow + 2.0, mode=Mode.SUBTRACT)

        # Bottom folding hinge bores at Y = 15, Z = 0
        hinge_plane = Plane(origin=(-ow / 2.0 - 1.0, 15.0, 0.0), x_dir=(0, 0, 1), z_dir=(1, 0, 0))
        with BuildSketch(hinge_plane):
            Circle(HINGE_PIN_REAM_D / 2.0)
        extrude(amount=ow + 2.0, mode=Mode.SUBTRACT)

    return PartSpec(
        name="front_u_frame",
        title="CNC 轻量化前组 U 型立架（带 +32/-18mm 升降滑槽）",
        material="CNC 6061-T6 铝合金",
        process="3轴 CNC 铣削 + 硬质阳极氧化黑",
        qty=1,
        solid=bp.part,
    )


def build_front_lens_carrier(params: dict) -> PartSpec:
    """Lightweight CNC aluminum front lens carrier with Linhof Technika 96x99 mm pocket."""
    std = params["standards"]
    fs = params["front_standard"]
    cw = fs["carrier_width"]    # 106.0 mm
    ch = fs["carrier_height"]   # 109.0 mm
    cd = 7.5                    # Slimmed from 9.0 -> 7.5 mm (Z = -3.75..+3.75)
    lb_w = std["lens_board_width"]   # 96.0 mm
    lb_h = std["lens_board_height"]  # 99.0 mm
    lb_t = std["lens_board_thickness"]  # 2.0 mm

    cy = 84.0
    p_back = Plane(origin=(0, cy, -cd / 2.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    p_front = Plane(origin=(0, cy, cd / 2.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))

    with BuildPart() as bp:
        # 1. Main carrier frame with 84x84 mm clear optical aperture
        with BuildSketch(p_back):
            RectangleRounded(cw, ch, radius=3.5)
            RectangleRounded(84.0, 84.0, radius=4.0, mode=Mode.SUBTRACT)
        extrude(amount=cd)

        # 2. Front Linhof Technika 96x99 mm recessed lens board pocket (depth 2.2 mm)
        with BuildSketch(p_front):
            RectangleRounded(lb_w + 2 * FIT_CLEARANCE, lb_h + 2 * FIT_CLEARANCE, radius=2.5)
        extrude(amount=-(lb_t + 0.2), mode=Mode.SUBTRACT)

        # 3. Rear light-trap registration pocket for 3D-printed front bellows frame
        with BuildSketch(p_back):
            RectangleRounded(92.0 + 2 * FIT_CLEARANCE, 92.0 + 2 * FIT_CLEARANCE, radius=3.0)
        extrude(amount=LIGHT_TRAP_STEP, mode=Mode.SUBTRACT)

        # 4. 4x M3 tapped holes on rear face for front bellows frame
        with BuildSketch(p_back):
            with Locations([(-43.0, -43.0), (43.0, -43.0), (43.0, 43.0), (-43.0, 43.0)]):
                Circle(M3_TAP_D / 2.0)
        extrude(amount=5.5, mode=Mode.SUBTRACT)

        # 5. Left & Right M6 axis-tilt / rise threaded mounting bores at optical axis
        side_p = Plane(origin=(-cw / 2.0 - 1.0, cy, 0.0), x_dir=(0, 0, 1), z_dir=(1, 0, 0))
        with BuildSketch(side_p):
            Circle(5.0 / 2.0)
        extrude(amount=cw + 2.0, mode=Mode.SUBTRACT)

    return PartSpec(
        name="front_lens_carrier",
        title="CNC 轻量化前组镜头架（Linhof 96×99mm 卡口 + 消光迷宫）",
        material="CNC 6061-T6 铝合金",
        process="3轴 CNC 铣削 + 硬质阳极氧化黑",
        qty=1,
        solid=bp.part,
    )


def build_lens_board_linhof(params: dict) -> PartSpec:
    """Standard 96 x 99 x 2.0 mm Linhof Technika carbon fiber lens board (Copal #0 bore)."""
    std = params["standards"]
    w = std["lens_board_width"]      # 96.0 mm
    h = std["lens_board_height"]     # 99.0 mm
    t = std["lens_board_thickness"]  # 2.0 mm

    def draw_board_2d():
        RectangleRounded(w, h, radius=2.2)
        # Standard Copal #0 shutter bore (offset -3 mm Y per Linhof Technika convention)
        with Locations([(0.0, -3.0)]):
            Circle(COPAL_0_BORE_D / 2.0, mode=Mode.SUBTRACT)
        # Authentic Linhof bottom alignment notch
        with Locations([(0.0, -h / 2.0 + 1.5)]):
            Rectangle(6.0, 3.0, mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XY) as sk_2d:
        draw_board_2d()

    p_board = Plane(origin=(0, 84.0, 1.75), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    with BuildPart() as bp:
        with BuildSketch(p_board):
            draw_board_2d()
        extrude(amount=t)

    return PartSpec(
        name="lens_board_linhof_copal0",
        title="Linhof Technika 96×99mm 碳纤维镜头板 (Copal #0)",
        material="3K 碳纤维板",
        process="2.5D CNC 铣切 / 水刀切割 (2.0mm)",
        qty=1,
        solid=bp.part,
        profile_2d=sk_2d.sketch,
    )


def build_all(params: dict | None = None) -> list[PartSpec]:
    params = params or load_params()
    return [
        build_front_carriage(params),
        build_front_u_frame(params),
        build_front_lens_carrier(params),
        build_lens_board_linhof(params),
    ]


if __name__ == "__main__":
    for spec in build_all():
        print(f"{spec.name:26s} | bbox={spec.bbox_mm} | mass={spec.unit_mass_g:.1f} g")
