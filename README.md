# WEE-07 行星发动机 · 蓝图三视图重建 v3

当前版本：**v3（2026-12-18，按新给蓝图重新建模）**

主参考：[`references/classified/05_blueprint/planetary_engine_blueprint.png`](references/classified/05_blueprint/planetary_engine_blueprint.png)（1919×820，用户新给的蓝图三视图）。旧版所有几何（高塔、蘑菇伞冠、圆顶旧蓝图）已从当前场景/脚本/根目录预览中移除并归档到 `legacy_v2/`；v3 为全新程序化建模。

## 关键数字（来自蓝图，不靠目测）
- 蓝图规格：直径 ≈5000 m、高 ≈1200 m → **总高/直径 = 0.240**；顶部核心亮区半径 ≈外半径的 **0.075**；中带角向主频 **12 次/周** → 12 条径向臂。
- 模型按比例取半径 **R=132 m**、总高 **H=63.36 m**（H/D=0.240）。蓝图真实尺寸等价为 R2500 m×H1200 m。
- 模型几何要点：裙面/穹顶由 38 个实测高度层 + 7 个肩部收口层放样的椭圆截面的连续壳；12 条径向臂；7 个开敞设备湾 + 5 片装甲花瓣；低矮反应堆鼓座（外半径≈26.8 m，顶 z≈59.6 m）；中心发光网格发射盘 R9.8 m；**5 根高尖塔**，塔尖 z≈62.9 m。
- 模型当前规模：17 个对象 / 7 个网格 / 6 个发动机主体网格 / 约 7.12 万三角面 / 7 个审阅相机 / 3 盏灯。

## 剪影相似度（必达 ≥90%，四角度全部通过）
定义：IoU=|A∩B|/|A∪B|；Dice=2|A∩B|/(|A|+|B|)。

| 视角 | 蓝图面板 H/W | 模型 H/W | **IoU** | **Dice** | 校准镜头后原始 IoU |
|---|---:|---:|---:|---:|---:|
| Front elevation | 0.2330 | 0.2387 | **0.9487** | **0.9737** | 0.9346 |
| Side elevation | 0.2739 | 0.2740（校准像素纵横比） | **0.9406** | **0.9694** | 0.9406 |
| Top view | 0.9646 | 1.0000 | **0.9773** | **0.9885** | 0.9721 |
| Main 3/4（正交） | 0.4329 | 0.4334（校准像素纵横比） | **0.9171** | **0.9568** | 0.9167 |

- 主 3/4 镜头：正投影，俯角 **18°**、方位 **-102°**（正南大臂偏西12°），ortho_scale=335，pixel_aspect_x=1.0241。
- Side 镜头：正投影，ortho_scale=310，pixel_aspect_x=1.1474（匹配蓝图 Side 面板自身 0.2739 的 H/W；蓝图 Front/Side 两个手绘面板宽高比并不一致，这里明确记录并分别校准，不把未校准的 Side 0.8707 混入通过值）。
- 详细像素提取、残差与复现命令见 **[docs/BLUEPRINT_MATCH.md](docs/BLUEPRINT_MATCH.md)**；数据见 `docs/blueprint_silhouette_metrics.json`、`docs/blueprint_targets/`、`docs/blueprint_silhouettes/`。

## 交付文件
- **Blender 场景**：[`blender/wandering_earth_planetary_engine.blend`](blender/wandering_earth_planetary_engine.blend)（v3 蓝图模型 + 简化雪原 + 7 个审阅相机）。
- **1920×1080 审阅效果图（64 samples）**：
  - [`preview_bp_hero.png`](preview_bp_hero.png) — 近景高位主视角（12臂/设备湾/反应堆冠）
  - [`preview_bp_main.png`](preview_bp_main.png) — 蓝图主视图对应 3/4 正交机位（18°/-102°）
  - [`preview_bp_front.png`](preview_bp_front.png)、[`preview_bp_side.png`](preview_bp_side.png)、[`preview_bp_top.png`](preview_bp_top.png) — 三视图正交审阅
  - [`preview_bp_crown.png`](preview_bp_crown.png) — 反应堆冠/尖塔细节
  - [`preview_bp_low.png`](preview_bp_low.png) — 地面低机位看扁平侧影
- **剪影数据/叠加图**：`docs/blueprint_silhouettes/overlay_{front,side,top,main}.png`、`model_*.png`、`docs/blueprint_silhouette_metrics.json`。
- **目标掩膜**：`docs/blueprint_targets/{front,side,top,main}.png`（由原始蓝图程序化提取）。
- **归档旧版**：`legacy_v2/`（旧圆顶/伞冠/高塔相关脚本、11张静帧、2支MP4；不属于 v3 当前交付）。

## 复现
```bash
uv run --python 3.12 --with opencv-python-headless --with numpy python scripts/blueprint_targets.py
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/render_blueprint_silhouettes.py -- /tmp/wee_blueprint
uv run --python 3.12 --with opencv-python-headless --with numpy python scripts/blueprint_metrics.py
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/preview_blueprint_engine.py -- --outdir "$PWD" --samples 64 --res 1920x1080 --save-blend
```

## 已知范围
- 当前交付为**发动机本体重建模**；场景只保留简化雪原与审阅灯光/相机，旧基地设施、室内 E 环形点火井、战术覆盖层与动态地图动画未在 v3 中重建，旧资产已归档在 `legacy_v2/`。
- 四视角剪影相似度全部 ≥91.7% IoU（≥95.7% Dice）；内部线稿细节为程序化中低模表达，未宣称电影级写实。
