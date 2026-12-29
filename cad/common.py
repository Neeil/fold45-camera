"""Shared parametric utilities, material densities, and export helpers for Fold45 CAD."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from build123d import Compound, ExportDXF, Part, Sketch, export_step, export_stl

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PARAMS_PATH = PROJECT_ROOT / "config" / "params.json"
EXPORTS_DIR = PROJECT_ROOT / "exports"

# Standard hardware & manufacturing tolerances (mm)
M3_CLEARANCE_D = 3.4
M3_TAP_D = 2.5
M3_CBORE_D = 6.0
M3_CBORE_DEPTH = 3.2
M3_HEATSET_D = 4.2

M4_CLEARANCE_D = 4.4
M4_TAP_D = 3.3
M4_CBORE_D = 7.6
M4_CBORE_DEPTH = 4.2

M6_CLEARANCE_D = 6.4
HINGE_PIN_REAM_D = 4.02

TRIPOD_1_4_TAP_D = 5.1   # 1/4"-20 UNC tap drill
TRIPOD_3_8_TAP_D = 8.5   # 3/8"-16 UNC tap drill
COPAL_0_BORE_D = 34.8    # Standard Copal #0 shutter mounting bore

LIGHT_TRAP_STEP = 1.5
FIT_CLEARANCE = 0.2      # CNC slip-fit clearance per side

# Material densities (g / cm^3)
DENSITIES: dict[str, float] = {
    "CNC 6061-T6 铝合金": 2.70,
    "3K 碳纤维板": 1.55,
    "PA12-CF 3D打印": 1.15,
    "硼硅毛玻璃": 2.23,
}


@dataclass
class PartSpec:
    """Metadata and CAD solid for a manufacturable component."""
    name: str
    title: str
    material: str
    process: str
    qty: int
    solid: Part | Compound
    profile_2d: Sketch | None = None

    @property
    def volume_mm3(self) -> float:
        return float(self.solid.volume)

    @property
    def unit_mass_g(self) -> float:
        density = DENSITIES.get(self.material, 1.5)
        return (self.volume_mm3 / 1000.0) * density

    @property
    def total_mass_g(self) -> float:
        return self.unit_mass_g * self.qty

    @property
    def bbox_mm(self) -> tuple[float, float, float]:
        bb = self.solid.bounding_box()
        return (
            round(bb.size.X, 2),
            round(bb.size.Y, 2),
            round(bb.size.Z, 2),
        )


def load_params() -> dict[str, Any]:
    """Load parametric dimensions from config/params.json."""
    with PARAMS_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def ensure_export_dirs() -> dict[str, Path]:
    """Create organized export subdirectories for STEP, STL, and DXF."""
    dirs = {
        "step": EXPORTS_DIR / "step",
        "stl": EXPORTS_DIR / "stl",
        "dxf": EXPORTS_DIR / "dxf",
    }
    for d in dirs.values():
        d.mkdir(parents=True, exist_ok=True)
    return dirs


def export_part_files(spec: PartSpec, dirs: dict[str, Path]) -> list[Path]:
    """Export a PartSpec to STEP, plus STL (if 3D printed) and DXF (if 2D plate)."""
    exported: list[Path] = []

    step_path = dirs["step"] / f"{spec.name}.step"
    export_step(spec.solid, str(step_path))
    exported.append(step_path)

    if "3D打印" in spec.process:
        stl_path = dirs["stl"] / f"{spec.name}.stl"
        export_stl(spec.solid, str(stl_path), tolerance=0.05, angular_tolerance=0.1)
        exported.append(stl_path)

    if spec.profile_2d is not None:
        dxf_path = dirs["dxf"] / f"{spec.name}.dxf"
        dxf_exporter = ExportDXF()
        dxf_exporter.add_shape(spec.profile_2d)
        dxf_exporter.write(str(dxf_path))
        exported.append(dxf_path)

    return exported
