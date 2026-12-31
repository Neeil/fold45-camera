# Fold45 — 4×5 超轻量化折叠大画幅相机（0.96 kg · MGN7H 标准导轨版）

> 一款基于 **Python (`build123d` / OpenCASCADE) 全参数化 CAD** 设计的 **4×5 极简紧凑折叠大画幅相机**。
> 采用 **极简 3 件 CNC 6061 铝合金 + 3K 碳纤维板（5 件 DXF）+ 嘉立创 HP MJF PA12 尼龙（11 件 STL）+ 市售标准 MGN7H-150 微型滚珠导轨 + TC4 钛合金螺丝**，整机实测 CAD + 五金总重突破 1 kg 仅 **`~0.96 kg`**（不含镜头），整套 DIY 成本压至 **¥1,020 – ¥1,480**。

## 核心工程规格（v0.3.0-mgn7-value）

| 指标 | 参数 | 说明 |
| --- | --- | --- |
| **画幅与后背** | 4×5 英寸 · Graflok 国际旋转后背 | 精确 `5.00 ± 0.10 mm` ANSI T-Distance，支持 90° 横竖构图切换 |
| **镜头板标准** | Linhof Technika (`96 × 99 × 2.0 mm`) | 标配 Copal #0 碳纤维镜头板，兼容市售镜头板 |
| **对焦导轨与快装板** | **标准 MGN7H-150 双导轨 + 通用 60×38 Arca 板** | 滚珠零虚位顺滑对焦，直接省去 9 种非标 CNC 零件 |
| **折叠包络** | `174.5 × 173.0 × 56.0 mm`（主体盒厚 `46 mm`） | 2.5 mm 碳纤底板竖起即作硬质前保护盖 |
| **展开焦段范围** | 法兰距 `65 mm – 260 mm` | 支持 75 mm 广角至 240 mm 中长焦；中心 Tr8×2 丝杆微调对焦 |
| **前组移轴** | 升降 `+32 / -18 mm` · 中心轴俯仰 `±25°` | 整体 CNC U 型立架，双侧 TC4 钛合金滚花手拧锁紧 |
| **整机重量（不含镜头）** | **`962 g` (`0.96 kg`)** | CAD 自制件 `628.3 g` + 标准导轨/TC4 钛五金/光学/皮腔 `333.9 g` |
| **3D 干涉校验** | **0 处碰撞（PASS）** | OpenCASCADE 展开态 378 组 + 折叠态 190 组全量布尔校验通过 |

## 仓库目录结构

```text
lf45-camera/
├── config/params.json                 # 参数化单一数据源
├── cad/                               # Python (build123d) 参数化工程源码
│   ├── common.py                      # 公差基准、材料密度与导出辅助
│   ├── rear_standard.py               # 后组轻量化 CNC 主框架、碳纤后背、PA12-CF 毛玻璃框
│   ├── base_bed.py                    # 2.5mm 碳纤底板、双导轨、轻量化 Arca-Swiss 燕尾底板
│   ├── front_standard.py              # 轻量化双导轨滑台、U 型架、Linhof 镜头架与碳纤镜头板
│   ├── bellows_frames.py              # PA12-CF 前后皮腔消光迷宫卡框与旋钮
│   ├── mechanisms.py                  # 90° 折叠限位撑杆、顶部快拆锁扣、Graflok 滑锁
│   ├── focus_drive.py                 # Tr8×2 丝杆止推座、消隙螺母座、Ø24mm 对焦手轮
│   ├── assembly.py                    # 一键装配、BOM 报告与 STEP/STL/DXF 批量导出
│   └── verify.py                      # OpenCASCADE 3D 布尔干涉自动检测脚本
├── docs/
│   ├── design-spec.md                 # 总体工程设计规格书
│   ├── bom-procurement.md             # 可直接下单采购的标准件 BOM（含 TC4 钛螺丝）
│   ├── bom-procurement.csv            # 采购 BOM 表格版（Excel 可直接导入）
│   └── custom-manufacturing-spec.md   # 定制加工 RFQ 规格书（CNC / 碳板 / 3D打印 / 皮腔）
├── exports/
│   ├── step/                          # 22 个 STEP（20 个零件 + 展开/折叠双态装配体）
│   ├── stl/                           # 6 个 STL（PA12-CF 3D 打印件，0.05mm 公差）
│   ├── dxf/                           # 3 个 DXF（3K 碳纤维板 2.5D 切割图纸）
│   └── bom_report.md                  # CAD 自动生成的实测体积/质量与干涉校验报告
└── prototype/viewer.html              # 零依赖交互式 3D 折叠概念原型（浏览器直接打开）
```

## 快速复现与二次修改

```bash
python3 -m venv .venv
.venv/bin/pip install build123d
# 运行全量 3D 干涉校验并重新导出所有 STEP / STL / DXF 与 BOM 报告
.venv/bin/python -m cad.verify
```
