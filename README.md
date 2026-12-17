# EARTH ENGINE 07 — 行星发动机 · 冰原维护基地

《流浪地球》世界观粉丝向 Blender **动态地图**项目：一座 620 m 级行星发动机地面维护基地 + 三路战术攻防地图，主时刻为**雪暴白昼**。

当前状态：**v1.1 已按原参考图重做交付**。发动机外观依据 `01_planet_engine_poster_gaobei.jpg`、`12_engine_design_wenhui_a.jpg`、`13_engine_design_wenhui_b.jpg` 重建，E 喷射控制环依据 `14_engine_design_wenhui_c.jpg` 的点火核心竖井/中心柱/跨井桁架桥重做，`11_engine_image_sina.jpg` 仅作为发动机**内部点火系统结构**参考（不是外观）。最终场景、8 张静帧、主动态地图短片与动态俯视战术图均已重新生成；全部几何与材质为自建程序化内容，未导入外部模型/贴图/参考截图。

## 已锁定决策（2026-12-16）

- **主时刻**：雪暴白昼（阴云暴雪、冷灰蓝天空、雪地保留高光层次）；青白等离子光柱 + 橙白高温核心 + 琥珀工作灯 + 红色信标。
- **交付形态**：动态地图 —— 8 张静帧 + `preview_wee_dynamic_map.mp4`（1920×1080 / 24 fps / 30 s）+ `preview_wee_layout_dynamic.mp4`（1920×1080 / 24 fps / 12 s，可循环）。
- **动画管线**：Blender 5.3.1 EEVEE 单一流程（相机动画、环境/机械动态、合成、H.264 MP4）。
- **Unity**：未引入（本机未安装；动画交付用 Blender 完成）。如未来需要实时第一人称/可交互版本，另开导出阶段评估。

## 最终交付物

### 静帧（项目根目录，1920×1080，64 samples，EEVEE）

| 文件 | 画面 |
|---|---|
| `preview_wee_overview.png` | 3/4 俯瞰：雪暴白昼中的 620 m 发动机、基座、光柱与远景发动机原野（7 座可视） |
| `preview_wee_hero_engine.png` | 低角度仰视：塔身、塔头、等离子光柱与雪暴天空 |
| `preview_wee_ground_checkpoint.png` | 人眼高度：B 南侧检查站、岗亭、卡车、标牌与身后压来的发动机 |
| `preview_wee_engine_base.png` | 基座服务台 +8 m：E 喷射控制环、橙白高温核心、检修行架与塔身管束 |
| `preview_wee_interior_control.png` | D 控制地堡：指挥室、屏幕墙、观察窗外的发动机基座 |
| `preview_wee_interior_pump.png` | C 冷却泵站：3 台 P-01/P-02/P-03 泵组、管廊、夹层与蒸汽 |
| `preview_wee_service_hangar.png` | F 维修机库：履带维护车、行车吊钩、夹层、储位与通向基地的大门 |
| `preview_wee_layout_top.png` | 俯视战术图：A–G 目标、中央/西/东三路流线、出生点与图例 |

### 动态地图（项目根目录，1920×1080，24 fps，H.264 MP4）

| 文件 | 规格 | 内容 |
|---|---|---|
| `preview_wee_dynamic_map.mp4` | 30 s / 720 帧 | 7 镜头：航拍建置 → 地面检查站 → 基座 E 控制环 → 泵站 → 机库 → 地堡 → 仰视 Hero；真实相机运动 + 持续环境动态 |
| `preview_wee_layout_dynamic.mp4` | 12 s / 288 帧，可循环 | 动态俯视战术图：A–G 目标脉冲、三路流动发光线、车队移动、蒸汽/机械动态、自建标识 |

动态元素：主/远景光柱流动与明暗脉动、雪暴粒子（约 1.8 万粒子实例）、蒸汽体积上升与噪声漂移、泵组飞轮旋转、D 雷达旋转、机库行车小车移动、雪地运输车沿中央路线行驶、警示灯闪烁、琥珀灯轻闪、屏幕与战术流线/目标环脉动。

### Blender 场景

- `blender/wandering_earth_planetary_engine.blend`
  - 196 个对象 / 116 个网格 / 45 个程序化材质 / 64 盏灯 / 约 29.4 万三角面（全场景预算 < 80 万）
  - 发动机（按参考图重建）：宽碟形基座 + 3 片带板缝/格栅/雪帽的斜面装甲花瓣 + 4 条对角主斜撑（R→170 m）+ 3 条次级径向肋；z≈60–170 m 的下层环冠鼓座（梯形百叶块、发光环带、阶梯颈部、宽法兰槽形格栅带、外翻杯形肋板墙、X 形桁架梁格、锯齿女儿墙、6 组关节检修臂吊舱）；z≈164–470 m 塔身（重型环箍/管束/桁架脊柱/梯道）；z≈470–624 m 杯形塔头（百叶、格栅法兰、肋板杯壁、桁架梁格、锯齿顶、4 组检修臂、喷口）；E 喷射控制环为同心阶梯竖井 + 中央法兰柱 + 跨井桁架桥
  - 全部对象/材质/世界/合成器使用 `WEE_` 前缀，组织在 `WEE_PlanetaryEngine07` 下的分类集合中
  - 自定义属性 `wee_level`：屋顶/夹层对象为 1，其余为 0
  - 旧布局 guide 集合 `WEE_90_Layout` 已清空并隐藏；战术图使用独立集合 `WEE_95_LayoutOverlay`（默认 `hide_render=True`）
  - 时间线：1–720 帧 @24 fps；时间线标记绑定 7 个镜头相机 `WEE_CamSeq_*`
  - 文字全部转为 Mesh；无外部贴图、无外部字体依赖、无外部模拟缓存
  - 合成器：`WEE_Compositor_Main` NodeGroup（Mist 雾 + Glare Bloom + Lens Distortion + 饱和度/对比）

## 快速入口

- 开工/接手说明： [`docs/AGENT_START_HERE.md`](docs/AGENT_START_HERE.md)
- 就绪与 preflight 记录： [`docs/READINESS.md`](docs/READINESS.md)
- 设计要求 / 验收： [`docs/DESIGN_REQUIREMENTS.md`](docs/DESIGN_REQUIREMENTS.md)
- 执行流程： [`docs/WORKFLOW.md`](docs/WORKFLOW.md)
- 参考观察： [`docs/REFERENCE_NOTES.md`](docs/REFERENCE_NOTES.md)
- 俯视布局： [`docs/layout_plan.png`](docs/layout_plan.png)
- 素材来源与版权： [`references/links.md`](references/links.md)
- 本地参考板： `references/moodboard.jpg`；`references/videos/contact_bili_longtake.jpg`
- starter 历史预览（仅历史占位）： `docs/starter_overview.png` / `starter_ground.png` / `starter_context.png`

## 目录

```
wandering-earth-engine/
├── README.md
├── preview_wee_overview.png
├── preview_wee_hero_engine.png
├── preview_wee_ground_checkpoint.png
├── preview_wee_engine_base.png
├── preview_wee_interior_control.png
├── preview_wee_interior_pump.png
├── preview_wee_service_hangar.png
├── preview_wee_layout_top.png
├── preview_wee_dynamic_map.mp4
├── preview_wee_layout_dynamic.mp4
├── blender/
│   └── wandering_earth_planetary_engine.blend
├── docs/
│   ├── AGENT_START_HERE.md
│   ├── READINESS.md
│   ├── DESIGN_REQUIREMENTS.md
│   ├── WORKFLOW.md
│   ├── REFERENCE_NOTES.md
│   ├── layout_plan.png
│   └── starter_*.png
├── scripts/
│   ├── wee_common.py            # 共享 bmesh/材质/相机/合成器辅助
│   ├── wee_materials.py         # 程序化材质
│   ├── wee_terrain.py           # 雪原、道路、冰脊、远景发动机
│   ├── wee_engine.py            # 主发动机、基座/斜撑/环圈/塔身/塔头/光柱/E 控制环
│   ├── wee_structures.py        # 栈桥坡道、检查站、C/D/F、G、A 前哨
│   ├── wee_props.py             # 集装箱、掩体、人物、灯杆、车辆
│   ├── wee_vfx.py               # 世界/太阳/灯光/蒸汽/雪暴/合成器
│   ├── wee_anim.py              # 相机、战术叠加层、关键帧与时间线标记
│   ├── 10_build_wee07.py        # 幂等重建完整场景并保存 .blend
│   ├── render_previews.py       # 渲染 8 张最终静帧
│   ├── render_animation.py      # 可续渲的 PNG 序列渲染（main/layout）
│   ├── encode_video.py          # PyAV 将 PNG 序列编码为 H.264 MP4
│   ├── 00_preflight_check.py    # 管线 preflight 自检
│   ├── 00_starter_scene.py      # 初始 starter（历史）
│   └── render_starter_previews.py
├── references/                  # 本地参考媒体（ignored；见 references/links.md）
└── .gitignore
```

## 重新生成 / 渲染命令

环境：Blender 5.3.1（`/Applications/Blender.app/Contents/MacOS/Blender`），Apple M5 / 16 GB；uv 在 `~/.local/bin/uv`。系统无 PATH 级 ffmpeg，视频编码使用 Blender 内置或 PyAV。

幂等重建完整场景（从空工厂场景生成，约 2.4 s）：

```bash
cd /Users/lixiangyu07/Documents/deepseek-harness/default-workspace/wandering-earth-engine
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/10_build_wee07.py
```

渲染 8 张静帧（1920×1080 / 64 samples）：

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b blender/wandering_earth_planetary_engine.blend \
  -P scripts/render_previews.py -- --samples 64 --res 1920x1080
```

渲染主动态地图 PNG 序列并编码 MP4（可续渲；已存在帧自动跳过）：

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b blender/wandering_earth_planetary_engine.blend \
  -P scripts/render_animation.py -- --mode main --frames-dir /tmp/wee_frames_main --samples 16 --res 1920x1080
UV_CACHE_DIR=/tmp/uv-cache uv run --python 3.12 --with av --with pillow \
  python scripts/encode_video.py --frames-dir /tmp/wee_frames_main --output preview_wee_dynamic_map.mp4 --fps 24
```

渲染动态俯视战术图：

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b blender/wandering_earth_planetary_engine.blend \
  -P scripts/render_animation.py -- --mode layout --frames-dir /tmp/wee_frames_layout --samples 16 --res 1920x1080
UV_CACHE_DIR=/tmp/uv-cache uv run --python 3.12 --with av --with pillow \
  python scripts/encode_video.py --frames-dir /tmp/wee_frames_layout --output preview_wee_layout_dynamic.mp4 --fps 24
```

Preflight 自检（已验证合成器 Bloom/Mist、体积、中文文字、H.264 MP4 输出管道）：

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/00_preflight_check.py
```

## 核心尺寸速查

- 发动机中心 `(0, 0)`；基座 R130 m；服务台 +8 m；塔顶约 620 m；光柱 620→2450 m
- 可玩区域：`x ∈ [-280, 280]`，`y ∈ [-340, 200]`（560 × 540 m）
- 目标点：A (0,-280)、B (0,-165)、C (-165,-85)、D (175,35)、E (0,-55,+8)
- 侧翼：F 维修机库 (180,-100)；G 撤离井 (0,160)
- 远景发动机：8 座，约 2.3–3.7 km；主视角可见 7 座；剪影同样采用宽碟形基座 + 环冠 + 细塔身 + 宽杯形塔头
- 动态序列：720 帧 @24 fps = 30 s；俯视动态：288 帧 @24 fps = 12 s

## 设计方向

雪暴白昼 + 冰原 + 青白等离子光柱 + 橙白高温核心 + 琥珀工作灯；圆形基座、径向斜撑、分层塔身、宽塔头；重工业外露桁架/管线/检修平台；人体尺度细节；原创标识（`ENGINE 07` / `行星发动机 07` / `UEG 联合政府`）；动态元素包括光柱脉动、雪暴风雪、蒸汽、车辆/机械、灯光/显示与动态俯视流线。参考素材仅作本地研究，未用作贴图或最终资产。

## 参考来源与版权

- 《流浪地球》/ The Wandering Earth（2019）；《流浪地球 2》/ The Wandering Earth 2（2023）
- B 站长镜头合辑：https://www.bilibili.com/video/BV1UV4y1y7g3 （本地参考，版权归原权利方）
- 逐图/逐视频来源与版权说明见 [`references/links.md`](references/links.md)
- Wikipedia 背景： https://en.wikipedia.org/wiki/The_Wandering_Earth 、 https://en.wikipedia.org/wiki/The_Wandering_Earth_2

## 已知限制

- 美术为程序化中低模重工业风格，轮廓、尺度与氛围成立，但不追求电影级写实细节；人物为 1.8 m 尺度剪影占位，车辆为低模体块。
- 预算所限，动画与静帧为 EEVEE 风格化渲染；动态地图为**成片动画**，不是可实时交互的第一人称程序。
- 未引入 Unity/Unreal；如未来需要实时交互版本，可作为独立阶段导出。
- 参考媒体不入库（受版权保护，仅本地研究）；另一台机器 clone 后按 `references/links.md` 重新获取即可查看参考。
- 本机没有配置远程仓库，未 push。
