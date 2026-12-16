# EARTH ENGINE 07 — 行星发动机 · 冰原维护基地

《流浪地球》世界观粉丝向 Blender 场景项目：一座 620 m 级行星发动机地面维护基地 + 三路战术攻防地图。  
当前是 **pre-production 交接包**：尺度脚手架、参考素材、设计要求和执行流程已就绪，等待新 agent 执行建模。

## 当前状态

- 项目：独立 Git 仓库（`main` 分支，本地提交；尚无远程）
- 场景：`blender/wandering_earth_planetary_engine.blend` — **starter scaffold only**
  - R130 m 基座 / +8 m 服务台 / 4 个斜撑占位 / R45 塔身 / R70 塔头 / 620 m 顶 / 蓝白光柱占位
  - 5 座远景发动机占位
  - A–G 区域 guide 色块与标签（`WEE_90_Layout`，渲染前默认隐藏）
  - 3 个占位相机
- 设计文档：全部在 `docs/`
- 参考素材：`references/images/`（10 张图）、`references/videos/`（3 个视频 + 抽帧 + contact sheets）、`references/moodboard.jpg`、`references/links.md`
  - **raw 媒体为本地参考，已加入 .gitignore，不入库**
  - 版权归电影权利方，仅作本地美术研究；不要直接用作贴图/最终素材

## 快速入口

- **新 agent 从这里开始：** [`docs/AGENT_START_HERE.md`](docs/AGENT_START_HERE.md)
- 设计要求 / 验收： [`docs/DESIGN_REQUIREMENTS.md`](docs/DESIGN_REQUIREMENTS.md)
- 执行流程： [`docs/WORKFLOW.md`](docs/WORKFLOW.md)
- 参考观察： [`docs/REFERENCE_NOTES.md`](docs/REFERENCE_NOTES.md)
- 俯视布局： [`docs/layout_plan.png`](docs/layout_plan.png)
- 素材来源与版权： [`references/links.md`](references/links.md)
- 本地参考板： `references/moodboard.jpg`
- 当前脚手架预览：
  - `docs/starter_overview.png`
  - `docs/starter_ground.png`
  - `docs/starter_context.png`

## 项目一句话

冷蓝的冰原、千米级行星发动机、蓝白等离子光柱和基地的琥珀色检修灯：  
南侧冰原 → A 冰原前哨 → B 南侧检查站 → C 冷却泵站（西）/ F 维修机库 + D 控制地堡（东）→ E 喷射控制环（+8 m 服务台）；三路进基地，五个目标点。

## 目录

```
wandering-earth-engine/
├── README.md
├── docs/
│   ├── AGENT_START_HERE.md
│   ├── DESIGN_REQUIREMENTS.md
│   ├── WORKFLOW.md
│   ├── REFERENCE_NOTES.md
│   ├── layout_plan.png
│   └── starter_*.png
├── blender/
│   └── wandering_earth_planetary_engine.blend
├── scripts/
│   └── 00_starter_scene.py
├── references/
│   ├── images/          (ignored)
│   ├── videos/          (ignored)
│   ├── moodboard.jpg    (ignored)
│   └── links.md
└── .gitignore
```

## 重新生成 starter

```bash
cd /Users/lixiangyu07/Documents/deepseek-harness/default-workspace/wandering-earth-engine
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/00_starter_scene.py
```

渲染 starter 相机（示例）：

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b blender/wandering_earth_planetary_engine.blend --python-expr "
import bpy
s=bpy.context.scene
s.eevee.taa_render_samples=32
s.camera=bpy.data.objects['WEE_Camera_Overview']
s.render.resolution_x=1400; s.render.resolution_y=788
s.render.filepath='docs/starter_overview.png'
bpy.ops.render.render(write_still=True)
"
```

最终预览渲染脚本将由执行 agent 在 `scripts/render_previews.py` 中完成。

## 核心尺寸速查

- 发动机中心 `(0, 0)`；基座 R130 m；服务台 +8 m；塔顶约 620 m；光柱 630→2100 m+
- 可玩区域：`x ∈ [-280, 280]`，`y ∈ [-340, 200]`（560 × 540 m）
- 目标点：A (0,-280)、B (0,-165)、C (-165,-85)、D (175,35)、E (0,-55,+8)
- 侧翼：F 维修机库 (180,-100)；G 撤离井 (0,160)
- 远景发动机：至少 5 座，1.5–4 km

## 参考来源

- 《流浪地球》/ The Wandering Earth（2019）
- 《流浪地球 2》/ The Wandering Earth 2（2023）
- 逐图来源、YouTube 链接与版权说明见 [`references/links.md`](references/links.md)
- Wikipedia 背景： https://en.wikipedia.org/wiki/The_Wandering_Earth 、 https://en.wikipedia.org/wiki/The_Wandering_Earth_2

## 设计方向

冷蓝夜景 + 冰原 + 蓝白等离子光柱 + 琥珀色工作灯；圆形基座、径向斜撑、分层塔身、宽塔头；重工业外露桁架/管线/检修平台；人体尺度细节；原创标识，不复制官方 Logo/字体。详见设计要求文档。

## 已知限制

- 当前 `.blend` 只有占位几何和占位灯光；没有可玩建筑/室内/地形/车辆/标识/天气/最终风格。
- 相机、材质、光柱、远景均为 starter 级别。
- 参考媒体不入库；若在另一台机器上 clone，需要按 `references/links.md` 重新下载才能看到参考图/视频。
- 本地尚无远程仓库。
