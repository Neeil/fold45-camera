# CAD 工程建模目录（阶段二）

本目录用于存放第二阶段的 Python 参数化 CAD 源代码（推荐基于 `build123d` 或 `CadQuery`），所有尺寸统一从 `../config/params.json` 读取，确保单一数据源。

## 规划模块

- `common.py` — 读取 `params.json`、标准公差、M3/M4 沉头孔与消光迷宫特征辅助函数
- `rear_standard.py` — 4×5 国际后背框架、Graflok 滑锁、对焦屏框与 T-Distance (`5.00 mm`) 基准面
- `base_bed.py` — 碳纤维底板、Arca-Swiss 燕尾底板、双导轨与微调对焦机构
- `front_standard.py` — CNC 前组 U 型架、Linhof Technika 镜头板卡口、升降滑槽与轴向俯仰锁紧机构
- `bellows_frames.py` — 3D 打印前后皮腔安装卡框（PA12-CF / PETG-CF）
- `assembly.py` — 整机装配体生成、折叠/展开干涉校验及批量导出 `STEP` / `STL` / `DXF` 到 `../exports/`
