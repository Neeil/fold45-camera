"""3D-Printed PA12-CF Functional Parts: Rear & Front Bellows Light-Trap Frames + Focus Knob."""

from __future__ import annotations

import math

from build123d import (
    BuildPart,
    BuildSketch,
    Circle,
    Locations,
    Mode,
    Plane,
    RectangleRounded,
    extrude,
)

from cad.common import (
    LIGHT_TRAP_STEP,
    M3_CBORE_D,
    M3_CBORE_DEPTH,
    M3_CLEARANCE_D,
    M3_HEATSET_D,
    PartSpec,
    load_params,
)


def build_rear_bellows_frame(params: dict) -> PartSpec:
    """3D-printed PA12-CF rear bellows mounting frame with 1.5 mm stepped light-trap."""
    cy = params["rear_standard"]["outer_height"] / 2.0  # 84.0
    outer = 146.0
    inner = 132.0
    flange_d = 4.0      # Z = 0..4 (protrudes forward for bellows attachment)
    labyrinth_d = LIGHT_TRAP_STEP  # Z = -1.5..0 (seats into rear CNC frame rebate)

    p_zero = Plane(origin=(0, cy, 0.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    p_front = Plane(origin=(0, cy, flange_d), x_dir=(1, 0, 0), z_dir=(0, 0, 1))

    bolt_pts = [
        (-69.5, -69.5), (0.0, -69.5), (69.5, -69.5),
        (-69.5,   0.0),               (69.5,   0.0),
        (-69.5,  69.5), (0.0,  69.5), (69.5,  69.5),
    ]

    with BuildPart() as bp:
        # Rear labyrinth seating boss (Z = -1.5..0)
        with BuildSketch(p_zero):
            RectangleRounded(outer, outer, radius=3.3)
            RectangleRounded(inner, inner, radius=3.0, mode=Mode.SUBTRACT)
        extrude(amount=-labyrinth_d)

        # Forward bellows gluing flange (Z = 0..4)
        with BuildSketch(p_zero):
            RectangleRounded(outer, outer, radius=3.3)
            RectangleRounded(inner, inner, radius=3.0, mode=Mode.SUBTRACT)
        extrude(amount=flange_d)

        # 8x M3 clearance + counterbore holes from front face
        with BuildSketch(p_front):
            with Locations(bolt_pts):
                Circle(M3_CLEARANCE_D / 2.0)
        extrude(amount=-(flange_d + labyrinth_d), mode=Mode.SUBTRACT)

        with BuildSketch(p_front):
            with Locations(bolt_pts):
                Circle(M3_CBORE_D / 2.0)
        extrude(amount=-2.2, mode=Mode.SUBTRACT)

    return PartSpec(
        name="rear_bellows_frame",
        title="后皮腔消光迷宫卡框",
        material="PA12-CF 3D打印",
        process="SLS / FDM 3D打印 (PA12-CF)",
        qty=1,
        solid=bp.part,
    )


def build_front_bellows_frame(params: dict) -> PartSpec:
    """3D-printed PA12-CF front bellows mounting frame mating into front_lens_carrier."""
    cy = params["rear_standard"]["outer_height"] / 2.0  # 84.0
    outer = 92.0
    inner = 80.0
    flange_d = 3.5      # Z = -8.0..-4.5 (protrudes rearward for bellows attachment)
    labyrinth_d = LIGHT_TRAP_STEP  # Z = -4.5..-3.0 (seats into front carrier rebate)

    p_mate = Plane(origin=(0, cy, -3.75), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    p_rear = Plane(origin=(0, cy, -3.75 - flange_d), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    bolt_pts = [(-43.0, -43.0), (43.0, -43.0), (43.0, 43.0), (-43.0, 43.0)]

    with BuildPart() as bp:
        # Labyrinth boss mating forward into front carrier
        with BuildSketch(p_mate):
            RectangleRounded(outer, outer, radius=2.8)
            RectangleRounded(inner, inner, radius=2.5, mode=Mode.SUBTRACT)
        extrude(amount=labyrinth_d)

        # Rearward bellows gluing flange
        with BuildSketch(p_mate):
            RectangleRounded(outer, outer, radius=2.8)
            RectangleRounded(inner, inner, radius=2.5, mode=Mode.SUBTRACT)
        extrude(amount=-flange_d)

        # 4x M3 clearance holes
        with BuildSketch(p_rear):
            with Locations(bolt_pts):
                Circle(M3_CLEARANCE_D / 2.0)
        extrude(amount=flange_d + labyrinth_d, mode=Mode.SUBTRACT)

    return PartSpec(
        name="front_bellows_frame",
        title="前皮腔消光迷宫卡框",
        material="PA12-CF 3D打印",
        process="SLS / FDM 3D打印 (PA12-CF)",
        qty=1,
        solid=bp.part,
    )


def build_focus_knob(params: dict) -> PartSpec:
    """Ergonomic fluted focusing & locking knob (PA12-CF 3D printed, qty 4)."""
    outer_r = 9.0
    height = 12.0
    flutes = 12
    flute_r = 1.6

    with BuildPart() as bp:
        with BuildSketch(Plane.XY):
            Circle(outer_r)
            # 12 ergonomic grip flutes around perimeter
            flute_pts = [
                ((outer_r + 0.4) * math.cos(2 * math.pi * i / flutes),
                 (outer_r + 0.4) * math.sin(2 * math.pi * i / flutes))
                for i in range(flutes)
            ]
            with Locations(flute_pts):
                Circle(flute_r, mode=Mode.SUBTRACT)
        extrude(amount=height)

        # Central Ø6.2 mm shaft bore (depth 9 mm)
        with BuildSketch(Plane.XY):
            Circle(3.1)
        extrude(amount=9.0, mode=Mode.SUBTRACT)

        # Radial M3 heat-set / set-screw bore at Z = 5 mm
        side_p = Plane(origin=(0, 0, 5.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
        with BuildSketch(side_p):
            Circle(M3_HEATSET_D / 2.0)
        extrude(amount=outer_r + 1.0, mode=Mode.SUBTRACT)

    return PartSpec(
        name="focus_lock_knob",
        title="人体工学防滑调焦/锁紧旋钮（适配 M3 紧定螺钉）",
        material="PA12-CF 3D打印",
        process="SLS / FDM 3D打印 (PA12-CF)",
        qty=4,
        solid=bp.part,
    )


def build_all(params: dict | None = None) -> list[PartSpec]:
    params = params or load_params()
    return [
        build_rear_bellows_frame(params),
        build_front_bellows_frame(params),
        build_focus_knob(params),
    ]


if __name__ == "__main__":
    for spec in build_all():
        print(f"{spec.name:24s} | bbox={spec.bbox_mm} | mass={spec.unit_mass_g:.1f} g (x{spec.qty})")
