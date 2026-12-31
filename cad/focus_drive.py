"""Precision Tr8x2 Leadscrew Focus Drive Assembly (Coaxial at X = 0, Y = 4.5 mm in bed-local frame).

Components:
  - leadscrew_rear_block  : CNC 6061 aluminum rear thrust bearing block (Z = 8..16 mm on bed)
  - leadscrew_nut_block   : CNC/POM anti-backlash Tr8 nut carrier bolted to front_carriage
  - focus_drive_wheel     : Ø24 mm ergonomic fluted micro-focus handwheel at Z = 174..188 mm
"""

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
    M3_CLEARANCE_D,
    M3_HEATSET_D,
    M3_TAP_D,
    PartSpec,
    load_params,
)

SCREW_AXIS_Y = 4.5  # Coaxial centerline above carbon bed (Y = 0)
TR8_OD = 8.0


def build_leadscrew_rear_block(params: dict) -> PartSpec:
    """CNC aluminum rear thrust bearing block anchored to carbon base bed at Z = 8..16 mm."""
    w = 28.0
    h = 9.0    # Y = 0..9.0
    d = 8.0    # Z = 8..16.0

    p_back = Plane(origin=(0, h / 2.0, 8.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    with BuildPart() as bp:
        with BuildSketch(p_back):
            RectangleRounded(w, h, radius=1.5)
            # Ø8.1 mm bronze bushing / bearing bore centered at Y = 4.5
            Circle((TR8_OD + 0.1) / 2.0, mode=Mode.SUBTRACT)
        extrude(amount=d)

        # 2x M3 heat-set insert bores (X = ±10, Z = 12)
        p_bot = Plane(origin=(0, 0.0, 0.0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
        with BuildSketch(p_bot):
            with Locations([(-10.0, 12.0), (10.0, 12.0)]):
                Circle(M3_HEATSET_D / 2.0)
        extrude(amount=-5.5, mode=Mode.SUBTRACT)

    return PartSpec(
        name="leadscrew_rear_block",
        title="对焦丝杆后端止推轴承座（PA12 MJF 打印）",
        material="PA12-CF 3D打印",
        process="HP MJF / SLS 3D打印 (PA12)",
        qty=1,
        solid=bp.part,
    )


def build_leadscrew_nut_block(params: dict) -> PartSpec:
    """Anti-backlash Tr8x2 nut carrier bolted to front face of MGN7H bridge (Z = +12..+24)."""
    w = 26.0
    h = 12.0   # Y = 0.5..12.5 (clears carbon bed by 0.5 mm, flush with bridge top Y = 12.5)
    d = 12.0   # Z = 12.0..24.0 in front_carriage local coords

    p_back = Plane(origin=(0, 6.5, 12.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    with BuildPart() as bp:
        with BuildSketch(p_back):
            RectangleRounded(w, h, radius=1.5)
            # Tr8 leadscrew nut bore centered at Y = 4.5 (local Y = 4.5 - 6.5 = -2.0)
            with Locations([(0.0, SCREW_AXIS_Y - 6.5)]):
                Circle(TR8_OD / 2.0, mode=Mode.SUBTRACT)
            # 2x M3 mounting clearance holes at X = ±9.5, Y = 10.2 (local Y = 10.2 - 6.5 = 3.7)
            with Locations([(-9.5, 10.2 - 6.5), (9.5, 10.2 - 6.5)]):
                Circle(M3_CLEARANCE_D / 2.0, mode=Mode.SUBTRACT)
        extrude(amount=d)

    return PartSpec(
        name="leadscrew_nut_block",
        title="Tr8×2 消隙对焦螺母座（连接 MGN7H 桥接座）",
        material="PA12-CF 3D打印",
        process="HP MJF / SLS 3D打印 (PA12 / POM)",
        qty=1,
        solid=bp.part,
    )


def build_focus_drive_wheel(params: dict) -> PartSpec:
    """Ø24 mm ergonomic fluted micro-focus handwheel mounted at front of bed endcap."""
    outer_r = 12.0
    length = 14.0
    flutes = 16
    flute_r = 1.6

    p_start = Plane(origin=(0, SCREW_AXIS_Y, 173.0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))
    with BuildPart() as bp:
        with BuildSketch(p_start):
            Circle(outer_r)
            flute_pts = [
                ((outer_r + 0.4) * math.cos(2 * math.pi * i / flutes),
                 (outer_r + 0.4) * math.sin(2 * math.pi * i / flutes))
                for i in range(flutes)
            ]
            with Locations(flute_pts):
                Circle(flute_r, mode=Mode.SUBTRACT)
        extrude(amount=length)

        # Ø8.1 mm Tr8 shaft coupling bore (depth 11 mm)
        with BuildSketch(p_start):
            Circle((TR8_OD + 0.1) / 2.0)
        extrude(amount=11.0, mode=Mode.SUBTRACT)

        # Radial M3 set-screw / heat-set bore at Z = 179 mm
        p_side = Plane(origin=(0, SCREW_AXIS_Y, 179.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
        with BuildSketch(p_side):
            Circle(M3_HEATSET_D / 2.0)
        extrude(amount=outer_r + 1.0, mode=Mode.SUBTRACT)

    return PartSpec(
        name="focus_drive_wheel",
        title="Ø24mm 精密微调对焦手轮",
        material="PA12-CF 3D打印",
        process="SLS / FDM 3D打印 (PA12-CF)",
        qty=1,
        solid=bp.part,
    )


def build_all(params: dict | None = None) -> list[PartSpec]:
    params = params or load_params()
    return [
        build_leadscrew_rear_block(params),
        build_leadscrew_nut_block(params),
        build_focus_drive_wheel(params),
    ]


if __name__ == "__main__":
    for spec in build_all():
        print(f"{spec.name:24s} | bbox={spec.bbox_mm} | mass={spec.unit_mass_g:.1f} g")
