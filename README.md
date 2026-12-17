# EARTH ENGINE 07 — 行星发动机 · 冰原维护基地

《流浪地球》世界观粉丝向 Blender **动态地图**项目。

## 当前状态（重要）

- **之前的建模、预览图和动画已全部删除**（包括错误的高瘦塔身/两段式塔头方案），不再作为交付物保留；`blender/` 中当前没有最终 `.blend` 文件。
- 已按用户确认重新整理参考图片并区分用途，详见 [`docs/REFERENCE_CLASSIFICATION.md`](docs/REFERENCE_CLASSIFICATION.md)。
- 已制作“最终目标效果图”供确认：`references/classified/final_target_effect.jpg`（本地参考拼板，因版权不进入 Git）。
- 参考分类总览：`references/classified/00_reference_classification_sheet.jpg`（本地）。
- **下一步：等待确认最终目标效果图后，严格按外观主参考 `01_planet_engine_poster_gaobei.jpg` + `12_engine_design_wenhui_a.jpg` 从零重建模型；在此之前不再开始建模。**

## 参考结论

- **行星发动机外观主参考（唯一整机依据）**：`01_planet_engine_poster_gaobei.jpg`、`12_engine_design_wenhui_a.jpg`。
- **外观细节特写（仅细节）**：`13_engine_design_wenhui_b.jpg`（环冠/鼓座：锯齿裙墙、格栅法兰、外翻肋板、X 桁架、机械臂吊舱）。
- **外观氛围/局部**：`02`（夜景城市海报）、`03`（仰视海报）、`07`（雪原斜坡场景）。
- **行星发动机内部点火系统，不是外观**：`11_engine_image_sina.jpg`；`14_engine_design_wenhui_c.jpg`（核心竖井/点火核心）。
- **仅环境氛围**：`04`、`06`。

整理后的本地分类目录：`references/classified/01_engine_exterior_primary/`、`02_engine_exterior_secondary/`、`03_engine_interior_ignition/`、`04_environment_mood/`（原始 `references/images/` 保持不变）。

## 最终目标外观（摘要）

- 宽浅碟形基座（直径远大于高度）+ 放射状宽斜撑臂，基座半埋雪中；
- 中央环冠鼓座**直接作为发动机顶部**：梯形百叶、发光环带、阶梯颈部、宽法兰格栅带、外翻肋板杯壁、X 形桁架梁格、锯齿裙墙、机械臂吊舱；
- 顶部圆形发光网格发射面，蓝白等离子光柱向上射入低云与雪雾；
- 雪暴白昼主时刻，冷灰蓝/雪白 + 深钢/冷钢 + 暖橙检修灯；
- 不再使用细长火箭塔或上下两段式塔头。

## 目录（当前）

```
wandering-earth-engine/
├── README.md
├── docs/
│   ├── REFERENCE_CLASSIFICATION.md   # 本次新增：参考图分类与目标规则
│   ├── REFERENCE_NOTES.md
│   ├── DESIGN_REQUIREMENTS.md
│   ├── WORKFLOW.md
│   ├── READINESS.md
│   ├── AGENT_START_HERE.md
│   └── layout_plan.png / starter_*.png
├── scripts/
│   ├── 00_starter_scene.py           # 原始 starter 生成脚本（保留，尚未重做模型）
│   ├── render_starter_previews.py
│   └── 00_preflight_check.py
├── references/
│   ├── images/                       # 原始图片（本地，忽略）
│   ├── videos/                       # 视频与抽帧（本地，忽略）
│   ├── links.md
│   └── classified/                   # 本次整理：分类副本 + 分类总览 + 最终目标效果图（本地，忽略）
└── .gitignore
```

## 已知限制 / 待办

- 最终场景与动态交付物尚未重做；在目标效果板确认前不进入建模阶段。
- 参考媒体版权归原权利方，仅本地研究；不进入 Git、不导入场景作贴图。
