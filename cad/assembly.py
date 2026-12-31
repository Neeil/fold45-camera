"""Full Fold45 4x5 Folding Camera Assembly, Verification, and Manufacturing Export Script.

Run:
    .venv/bin/python -m cad.assembly

Outputs:
    exports/step/*.step           - Individual CNC/CF/printed parts + unfolded & folded assemblies
    exports/stl/*.stl             - High-res 3D-printable meshes (PA12-CF / PETG-CF)
    exports/dxf/*.dxf             - 2D cutting profiles for 3K carbon fiber plates
    exports/bom_report.md         - Full CAD BOM + real mass + standard hardware procurement list
"""

from __future__ import annotations

import math
from pathlib import Path

from build123d import Compound, Location, Part, Rotation, export_step

from cad import base_bed, bellows_frames, focus_drive, front_standard, mechanisms, rear_standard
from cad.common import EXPORTS_DIR, PartSpec, ensure_export_dirs, export_part_files, load_params

# Standard off-the-shelf hardware & optical procurement BOM (MGN7H + TC4 Titanium Value Edition)
HARDWARE_BOM: list[tuple[str, str, int, float, str]] = [
    ("MGN7H-150 微型精密直线导轨 + 加长滑块", "导轨 7×4.8×150mm (15mm孔距) + MGN7H 滑块", 2, 94.0, "双滚珠导轨精密对焦，零虚位且免 CNC 铣轨"),
    ("通用 60×38 mm 轻量化 Arca-Swiss 快装板", "38mm 标准燕尾，带 1/4\"-20 中心槽", 1, 32.0, "直装碳纤底板下方，免 CNC 铣燕尾与英制攻丝"),
    ("Tr8×2 7075-T6 铝合金硬质氧化梯形丝杆", "Ø8 mm × 180 mm，导程 2 mm（可选 TC4 钛丝杆）", 1, 21.0, "底座中心精密微调对焦传动"),
    ("Ø8×12×6 POM/自润滑铜套 或 688ZZ 轴承", "内径 8 mm，外径 12/16 mm", 2, 10.0, "底板前横梁与后端止推座丝杆支撑"),
    ("Ø4×18 mm TC4(Gr5) 钛合金圆柱定位销", "DIN 6325 / m6 精度，PVD 黑色", 4, 4.0, "底板主铰链 ×2 + 前组 U 型架铰链 ×2"),
    ("M2×6 mm TC4 钛合金 / 304 发黑杯头螺丝", "DIN 912（含 M2 螺母 ×20，建议买 35 套）", 28, 3.8, "MGN7 导轨固定 ×20 + MGN7H 滑块锁桥接座 ×8"),
    ("M3×8 mm TC4(Gr5) 钛合金杯头内六角螺丝", "DIN 912 PVD 哑光黑（备品建议买 25 颗）", 18, 6.2, "皮腔卡框、前横梁、螺母座、止推座、顶部锁扣固定"),
    ("M3×6 mm TC4(Gr5) 钛合金凹端紧定螺钉", "DIN 916 钛本色/黑钛", 5, 0.9, "调焦手轮与锁紧旋钮锁轴"),
    ("M4×10/12 mm TC4(Gr5) 钛合金内六角螺丝", "DIN 7991 沉头×6 + DIN 912 杯头×4，PVD 黑", 10, 6.0, "Arca 防转×2 + 限位撑杆×4 + 分体铰链座×4"),
    ("M6×16 mm TC4(Gr5) 钛合金滚花手拧锁紧螺丝", "配尼龙防刮垫片，阳极氧化钛金/黑", 2, 11.5, "前组 U 型架两侧升降与中心轴俯仰锁紧"),
    ("4×5 硼硅酸毛玻璃 + 超薄菲涅尔增亮屏", "127.0 × 101.6 × 2.0 mm（磨砂面朝前）", 1, 58.0, "精确贴合 5.00 mm ANSI T-Distance 基准面"),
    ("定制 4×5 锥形超薄防漏光皮腔", "后端 138×138 mm → 前端 86×86 mm，拉伸 260 mm / 压缩 ≤18 mm", 1, 82.0, "双层超轻防漏光合成布，粘接于前后 PA12 卡框"),
    ("1.0 mm 黑色植绒消光遮光条", "宽 4 mm × 长 1.2 m 背胶", 1, 4.5, "贴合镜头板槽与旋转后背迷宫缝防漏光"),
]


def build_all_parts(params: dict) -> dict[str, PartSpec]:
    """Build every manufacturable part from config/params.json."""
    parts: list[PartSpec] = []
    parts.extend(rear_standard.build_all(params))
    parts.extend(base_bed.build_all(params))
    parts.extend(front_standard.build_all(params))
    parts.extend(bellows_frames.build_all(params))
    parts.extend(mechanisms.build_all(params))
    parts.extend(focus_drive.build_all(params))
    return {p.name: p for p in parts}


def get_unfolded_instances(parts: dict[str, PartSpec], params: dict) -> list[tuple[str, Part | Compound]]:
    """Return all placed (label, solid) instances for the unfolded shooting state (150 mm flange)."""
    hinge_z = 27.0
    rail_x = params["base_bed"]["rail_spacing"] / 2.0  # 58.0 mm
    flange = params["kinematics"]["extension_default_mm"]  # 150.0 mm
    front_z = flange - 5.0  # Z = 145 mm

    ident = Location()
    bed_loc = Location((0, 0, hinge_z))
    front_loc = Location((0, 0, front_z))

    mgn7_rail = base_bed.build_mgn7_rail_ref()
    mgn7h_block = base_bed.build_mgn7h_block_ref()
    arca_plate = base_bed.build_arca_plate_ref(params)

    strut_deg = math.degrees(math.atan2(3.0 - 62.0, 86.0 - 0.0))

    return [
        # Rear Standard & International Back
        ("rear_cnc_frame", parts["rear_cnc_frame"].solid.moved(ident)),
        ("rear_hinge_block_L", parts["rear_hinge_block"].solid.moved(Location((-68.0, 0.0, 0.0)))),
        ("rear_hinge_block_R", parts["rear_hinge_block"].solid.moved(Location(( 68.0, 0.0, 0.0)))),
        ("graflok_back_plate", parts["graflok_back_plate"].solid.moved(ident)),
        ("ground_glass_frame", parts["ground_glass_frame"].solid.moved(ident)),
        ("rear_bellows_frame", parts["rear_bellows_frame"].solid.moved(ident)),
        ("top_folding_latch", parts["top_folding_latch"].solid.moved(ident)),
        ("graflok_lock_top", parts["graflok_slide_lock"].solid.moved(Location((0, 148.0, -15.5)))),
        ("graflok_lock_bot", parts["graflok_slide_lock"].solid.moved(Location((0,  20.0, -15.5)))),
        # Base Bed, Standard MGN7-150 Rails, Generic Arca Plate & Focus Drive
        ("base_bed_cf_plate", parts["base_bed_cf_plate"].solid.moved(bed_loc)),
        ("mgn7_rail_L_ref", mgn7_rail.moved(bed_loc * Location((-rail_x, 0, 0)))),
        ("mgn7_rail_R_ref", mgn7_rail.moved(bed_loc * Location(( rail_x, 0, 0)))),
        ("arca_plate_ref", arca_plate.moved(bed_loc)),
        ("bed_front_endcap", parts["bed_front_endcap"].solid.moved(bed_loc)),
        ("leadscrew_rear_block", parts["leadscrew_rear_block"].solid.moved(bed_loc)),
        ("focus_drive_wheel", parts["focus_drive_wheel"].solid.moved(bed_loc)),
        # Twin 3K Carbon Folding Bed Struts
        ("folding_strut_L", parts["folding_bed_strut"].solid.moved(Location((-87.5, 62.0, 0.0)) * Rotation(-strut_deg, 0, 0))),
        ("folding_strut_R", parts["folding_bed_strut"].solid.moved(Location(( 84.5, 62.0, 0.0)) * Rotation(-strut_deg, 0, 0))),
        # Front Standard & MGN7H Carriage Blocks
        ("mgn7h_block_L_ref", mgn7h_block.moved(front_loc * Location((-rail_x, 0, 0)))),
        ("mgn7h_block_R_ref", mgn7h_block.moved(front_loc * Location(( rail_x, 0, 0)))),
        ("front_carriage", parts["front_carriage"].solid.moved(front_loc)),
        ("leadscrew_nut_block", parts["leadscrew_nut_block"].solid.moved(front_loc)),
        ("front_u_frame", parts["front_u_frame"].solid.moved(front_loc)),
        ("front_lens_carrier", parts["front_lens_carrier"].solid.moved(front_loc)),
        ("lens_board_linhof_copal0", parts["lens_board_linhof_copal0"].solid.moved(front_loc)),
        ("front_bellows_frame", parts["front_bellows_frame"].solid.moved(front_loc)),
        ("tilt_knob_L", parts["focus_lock_knob"].solid.moved(front_loc * Location((-62.5, 84, 0)) * Rotation(0, -90, 0))),
        ("tilt_knob_R", parts["focus_lock_knob"].solid.moved(front_loc * Location(( 62.5, 84, 0)) * Rotation(0,  90, 0))),
    ]


def get_folded_instances(parts: dict[str, PartSpec], params: dict) -> list[tuple[str, Part | Compound]]:
    """Return all placed (label, solid) instances for the compact folded transport state."""
    hinge_z = 27.0
    rail_x = params["base_bed"]["rail_spacing"] / 2.0

    ident = Location()
    bed_folded = Location((0, 0, hinge_z)) * Rotation(-90, 0, 0)
    front_tucked = Location((0, 0, 13.5))

    mgn7_rail = base_bed.build_mgn7_rail_ref()
    arca_plate = base_bed.build_arca_plate_ref(params)

    return [
        # Rear Standard
        ("rear_cnc_frame", parts["rear_cnc_frame"].solid.moved(ident)),
        ("rear_hinge_block_L", parts["rear_hinge_block"].solid.moved(Location((-68.0, 0.0, 0.0)))),
        ("rear_hinge_block_R", parts["rear_hinge_block"].solid.moved(Location(( 68.0, 0.0, 0.0)))),
        ("graflok_back_plate", parts["graflok_back_plate"].solid.moved(ident)),
        ("ground_glass_frame", parts["ground_glass_frame"].solid.moved(ident)),
        ("rear_bellows_frame", parts["rear_bellows_frame"].solid.moved(ident)),
        ("top_folding_latch", parts["top_folding_latch"].solid.moved(ident)),
        ("graflok_lock_top", parts["graflok_slide_lock"].solid.moved(Location((0, 148.0, -15.5)))),
        ("graflok_lock_bot", parts["graflok_slide_lock"].solid.moved(Location((0,  20.0, -15.5)))),
        # Folded vertical carbon base bed (with MGN7-150 rails & generic Arca plate)
        ("base_bed_cf_plate", parts["base_bed_cf_plate"].solid.moved(bed_folded)),
        ("mgn7_rail_L_ref", mgn7_rail.moved(bed_folded * Location((-rail_x, 0, 0)))),
        ("mgn7_rail_R_ref", mgn7_rail.moved(bed_folded * Location(( rail_x, 0, 0)))),
        ("arca_plate_ref", arca_plate.moved(bed_folded)),
        ("bed_front_endcap", parts["bed_front_endcap"].solid.moved(bed_folded)),
        ("leadscrew_rear_block", parts["leadscrew_rear_block"].solid.moved(bed_folded)),
        # Twin Carbon Struts folded vertically along rear frame sides
        ("folding_strut_L", parts["folding_bed_strut"].solid.moved(Location((-87.5, 160.0, 2.0)) * Rotation(90, 0, 0))),
        ("folding_strut_R", parts["folding_bed_strut"].solid.moved(Location(( 84.5, 160.0, 2.0)) * Rotation(90, 0, 0))),
        # Front lens carrier + U-frame stowed cleanly inside cavity
        ("front_u_frame", parts["front_u_frame"].solid.moved(front_tucked)),
        ("front_lens_carrier", parts["front_lens_carrier"].solid.moved(front_tucked)),
        ("front_bellows_frame", parts["front_bellows_frame"].solid.moved(front_tucked)),
    ]


def assemble_unfolded(parts: dict[str, PartSpec], params: dict) -> Compound:
    instances = get_unfolded_instances(parts, params)
    return Compound(label="Fold45_Unfolded_Assembly", children=[s for _, s in instances])


def assemble_folded(parts: dict[str, PartSpec], params: dict) -> Compound:
    instances = get_folded_instances(parts, params)
    return Compound(label="Fold45_Folded_Assembly", children=[s for _, s in instances])


def write_bom_report(
    parts: dict[str, PartSpec],
    unfolded_bb: tuple[float, float, float],
    folded_bb: tuple[float, float, float],
    file_counts: dict[str, int],
    interference_summary: str | None = None,
) -> Path:
    """Write markdown BOM, real CAD mass, and standard hardware procurement report."""
    report_path = EXPORTS_DIR / "bom_report.md"

    total_cad_mass = sum(p.total_mass_g for p in parts.values())
    total_hw_mass = sum(m for _, _, _, m, _ in HARDWARE_BOM)
    total_estimated_g = total_cad_mass + total_hw_mass

    lines = [
        "# Fold45 参数化 CAD 制造清单、采购 BOM 与质量报告",
        "",
        "本报告由 `cad/assembly.py` 基于 OpenCASCADE 实心几何体积自动计算生成。",
        "",
        "## 1. 整机装配体包络验证",
        "",
        "| 装配状态 | 实测包络尺寸 (W × H × D) | 设计基准 | 说明 |",
        "| --- | --- | --- | --- |",
        f"| **折叠收纳态** | `{folded_bb[0]:.1f} × {folded_bb[1]:.1f} × {folded_bb[2]:.1f} mm` | 主体盒厚 `48 mm`（含外凸 Arca 板与毛玻璃框） | 碳纤维底板竖起封盖，顶部锁扣扣紧，前组收纳于皮腔腔体内 |",
        f"| **展开拍摄态 (150mm)** | `{unfolded_bb[0]:.1f} × {unfolded_bb[1]:.1f} × {unfolded_bb[2]:.1f} mm` | 150 mm 标头工作态 | 含 90° 限位撑杆、Tr8 精密丝杆与调焦手轮 |",
        "",
    ]

    if interference_summary:
        lines.extend([
            "## 2. OpenCASCADE 3D 布尔干涉校验结果",
            "",
            interference_summary,
            "",
        ])

    lines.extend([
        "## 3. 自制加工零件清单（CNC / 碳纤维切割 / 3D 打印）",
        "",
        "| 零件代号 | 中文名称 | 材料 | 工艺 | 数量 | 外形尺寸 (mm) | 单件质量 (g) | 小计 (g) |",
        "| --- | --- | --- | --- | ---: | --- | ---: | ---: |",
    ])

    for p in parts.values():
        bx, by, bz = p.bbox_mm
        lines.append(
            f"| `{p.name}` | {p.title} | {p.material} | {p.process} | {p.qty} | "
            f"`{bx:.1f}×{by:.1f}×{bz:.1f}` | {p.unit_mass_g:.1f} | **{p.total_mass_g:.1f}** |"
        )

    lines.extend([
        "",
        "## 4. 外购标准五金与光学件采购清单（Hardware BOM）",
        "",
        "| 物料名称 | 规格与公差要求 | 数量 | 预估总重 (g) | 装配用途 |",
        "| --- | --- | ---: | ---: | --- |",
    ])

    for name, spec_str, qty, mass_g, usage in HARDWARE_BOM:
        lines.append(f"| {name} | {spec_str} | {qty} | {mass_g:.1f} | {usage} |")

    lines.extend([
        "",
        "## 5. 整机重量汇总（轻量化后）",
        "",
        f"- **CAD 自制结构件实测总重**（{len(parts)} 种 / {sum(p.qty for p in parts.values())} 件）：`{total_cad_mass:.1f} g`",
        f"- **标准五金与光学/皮腔采购件总重**：`{total_hw_mass:.1f} g`",
        f"- **整机预计总重（不含镜头）**：**`{total_estimated_g:.1f} g` ({total_estimated_g / 1000:.2f} kg)**",
        "",
        "## 6. 导出制造文件统计",
        "",
        f"- `exports/step/`：**{file_counts['step']}** 个 `.step` 文件（含所有加工零件 + 展开/折叠双态整机装配体）",
        f"- `exports/stl/`：**{file_counts['stl']}** 个 `.stl` 文件（PA12-CF / PETG-CF 3D 打印件，公差 0.05 mm）",
        f"- `exports/dxf/`：**{file_counts['dxf']}** 个 `.dxf` 文件（3K 碳纤维板 2.5D CNC / 水刀切割轮廓）",
    ])

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report_path


def main(interference_summary: str | None = None) -> None:
    params = load_params()
    dirs = ensure_export_dirs()

    print("Building all parametric CAD parts from config/params.json...")
    parts = build_all_parts(params)

    counts = {"step": 0, "stl": 0, "dxf": 0}
    for spec in parts.values():
        exported = export_part_files(spec, dirs)
        for p in exported:
            ext = p.suffix.lstrip(".")
            if ext in counts:
                counts[ext] += 1
        print(
            f"  [OK] {spec.name:26s} | qty={spec.qty} | "
            f"bbox={spec.bbox_mm} | mass={spec.total_mass_g:6.1f} g"
        )

    print("\nBuilding full assemblies (unfolded & folded)...")
    unfolded = assemble_unfolded(parts, params)
    folded = assemble_folded(parts, params)

    unfolded_path = dirs["step"] / "fold45_assembly_unfolded.step"
    folded_path = dirs["step"] / "fold45_assembly_folded.step"
    export_step(unfolded, str(unfolded_path))
    export_step(folded, str(folded_path))
    counts["step"] += 2

    ubb = unfolded.bounding_box()
    fbb = folded.bounding_box()
    unfolded_bb = (round(ubb.size.X, 1), round(ubb.size.Y, 1), round(ubb.size.Z, 1))
    folded_bb = (round(fbb.size.X, 1), round(fbb.size.Y, 1), round(fbb.size.Z, 1))

    report = write_bom_report(parts, unfolded_bb, folded_bb, counts, interference_summary)

    print(f"  [OK] Unfolded assembly bbox: {unfolded_bb} mm -> {unfolded_path.name}")
    print(f"  [OK] Folded assembly bbox:   {folded_bb} mm -> {folded_path.name}")
    print(f"\nExported: {counts['step']} STEP, {counts['stl']} STL, {counts['dxf']} DXF")
    print(f"BOM report written to: {report}")


if __name__ == "__main__":
    main()
