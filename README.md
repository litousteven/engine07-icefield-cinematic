# EARTH ENGINE 07 — 行星发动机 · 冰原维护基地

《流浪地球》世界观粉丝向 Blender **动态地图**项目：一座 620 m 级行星发动机地面维护基地 + 三路战术攻防地图，主时刻为**雪暴白昼**。

当前状态：**Pre-production 已就绪（P0 完成）** —— 方向、参考、技术路线和验收标准已锁定，场景仍是 starter 尺度脚手架，等待 P1 执行。

## 已锁定决策（2026-12-16）

- **主时刻**：雪暴白昼（阴云暴雪、亮灰蓝天空、雪地有层次、深色钢构/车辆轮廓可读）；青白等离子光柱 + 橙白高温核心 + 琥珀工作灯。
- **交付形态**：动态地图 —— 8 张静帧 + `preview_wee_dynamic_map.mp4`（1920×1080 / 24 fps / 30–45 s）+ `preview_wee_layout_dynamic.mp4`（1920×1080 / 24 fps / 10–15 s，可循环）。
- **动画管线**：Blender 5.3.1 EEVEE 单一流程（相机动画、环境/机械动态、合成、H.264 MP4）。
- **Unity**：当前**不引入**（本机未安装；动画交付用 Blender 即可）。若未来明确需要实时第一人称/可交互版本，再开独立导出阶段。

完整就绪检查见 [`docs/READINESS.md`](docs/READINESS.md)。

## 当前状态

- 项目：独立 Git 仓库（`main` 分支，本地提交；尚无远程）
- 场景：`blender/wandering_earth_planetary_engine.blend` — **starter scaffold only**
  - R130 m 基座 / +8 m 服务台 / 4 个斜撑占位 / R45 塔身 / R70 塔头 / 620 m 顶 / 蓝白光柱占位
  - 5 座远景发动机占位
  - A–G 区域 guide 色块与标签（`WEE_90_Layout`，渲染默认隐藏）
  - 3 个占位相机；尚无动画时间线
- 设计文档：全部在 `docs/`（已更新为雪暴白昼 + 动态地图规格）
- 参考素材：`references/images/`（10 张图）、`references/videos/`（4 个本地参考视频 + 抽帧 + contact sheets）、`references/moodboard.jpg`、`references/links.md`
  - **raw 媒体为本地参考，已加入 .gitignore，不入库**
  - 版权归电影权利方，仅作本地美术研究；不要直接用作贴图/最终素材
  - 新增目标长镜头合辑：`references/videos/we1we2_longtake_bili_BV1UV4y1y7g3_1920x864.mp4`、`contact_bili_longtake.jpg`、`frames/bili_longtake_*.jpg`

## 快速入口

- **新 agent 从这里开始：** [`docs/AGENT_START_HERE.md`](docs/AGENT_START_HERE.md)
- 开工就绪检查： [`docs/READINESS.md`](docs/READINESS.md)
- 设计要求 / 验收： [`docs/DESIGN_REQUIREMENTS.md`](docs/DESIGN_REQUIREMENTS.md)
- 执行流程（含 P5.5 动态地图）： [`docs/WORKFLOW.md`](docs/WORKFLOW.md)
- 参考观察： [`docs/REFERENCE_NOTES.md`](docs/REFERENCE_NOTES.md)
- 俯视布局： [`docs/layout_plan.png`](docs/layout_plan.png)
- 素材来源与版权： [`references/links.md`](references/links.md)
- 本地参考板： `references/moodboard.jpg`；`references/videos/contact_bili_longtake.jpg`
- 当前脚手架预览：
  - `docs/starter_overview.png`
  - `docs/starter_ground.png`
  - `docs/starter_context.png`

## 项目一句话

雪暴白昼的冰原、620 m 级行星发动机、青白等离子光柱、橙白高温核心和基地的琥珀色检修灯：
南侧冰原 → A 冰原前哨 → B 南侧检查站 → C 冷却泵站（西）/ F 维修机库 + D 控制地堡（东）→ E 喷射控制环（+8 m 服务台）；三路进基地，五个目标点，整张地图“动起来”。

## 目录

```
wandering-earth-engine/
├── README.md
├── docs/
│   ├── AGENT_START_HERE.md
│   ├── READINESS.md
│   ├── DESIGN_REQUIREMENTS.md
│   ├── WORKFLOW.md
│   ├── REFERENCE_NOTES.md
│   ├── layout_plan.png
│   └── starter_*.png
├── blender/
│   └── wandering_earth_planetary_engine.blend
├── scripts/
│   ├── 00_preflight_check.py
│   ├── 00_starter_scene.py
│   └── render_starter_previews.py
├── references/          (raw media ignored)
│   ├── images/
│   ├── videos/
│   ├── moodboard.jpg
│   └── links.md
└── .gitignore
```

## 工具与命令

环境：Blender 5.3.1（`/Applications/Blender.app/Contents/MacOS/Blender`），Apple M5 / 16 GB；uv 在 `~/.local/bin/uv`；系统无 PATH 级 ffmpeg，可用 PyAV/uv 或 Blender 内置视频编码。

Preflight 自检（已验证合成器 Bloom/Mist、体积、中文文字、H.264 MP4 输出）：

```bash
cd /Users/lixiangyu07/Documents/deepseek-harness/default-workspace/wandering-earth-engine
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/00_preflight_check.py
```

重新生成 starter：

```bash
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

最终静帧渲染脚本 `scripts/render_previews.py` 与动画脚本 `scripts/render_animation.py` 将由执行 agent 在后续阶段完成。

## 核心尺寸速查

- 发动机中心 `(0, 0)`；基座 R130 m；服务台 +8 m；塔顶约 620 m；光柱 620→2100 m+
- 可玩区域：`x ∈ [-280, 280]`，`y ∈ [-340, 200]`（560 × 540 m）
- 目标点：A (0,-280)、B (0,-165)、C (-165,-85)、D (175,35)、E (0,-55,+8)
- 侧翼：F 维修机库 (180,-100)；G 撤离井 (0,160)
- 远景发动机：至少 5 座，1.5–4 km
- 动态镜头：24 fps；主序列 30–45 s（720–1080 帧）；动态俯视 10–15 s（240–360 帧）

## 参考来源

- 《流浪地球》/ The Wandering Earth（2019）
- 《流浪地球 2》/ The Wandering Earth 2（2023）
- B 站长镜头合辑：https://www.bilibili.com/video/BV1UV4y1y7g3 （本地参考，版权归原权利方）
- 逐图/逐视频来源、YouTube/B 站链接与版权说明见 [`references/links.md`](references/links.md)
- Wikipedia 背景： https://en.wikipedia.org/wiki/The_Wandering_Earth 、 https://en.wikipedia.org/wiki/The_Wandering_Earth_2

## 设计方向

雪暴白昼 + 冰原 + 青白等离子光柱 + 橙白高温核心 + 琥珀工作灯；圆形基座、径向斜撑、分层塔身、宽塔头；重工业外露桁架/管线/检修平台；人体尺度细节；原创标识，不复制官方 Logo/字体；动态元素包括光柱脉动、雪暴风雪、蒸汽、车辆/机械、灯光/显示与动态俯视流线。详见设计要求文档。

## 已知限制

- 当前 `.blend` 只有占位几何和占位灯光；没有可玩建筑/室内/地形/车辆/标识/天气/最终风格/动画时间线。
- 相机、材质、光柱、远景均为 starter 级别，且 starter 预览为夜景蓝调占位，不是最终雪暴白昼目标。
- 全场景 1080p 动画耗时尚未实测；preflight 仅验证小场景管线。
- 本机未安装 Unity，当前不引入。
- 参考媒体不入库；若在另一台机器上 clone，需要按 `references/links.md` 重新下载才能看到参考图/视频。
- 本地尚无远程仓库。
