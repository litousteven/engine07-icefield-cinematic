# EARTH ENGINE 07 — 行星发动机 · 冰原维护基地

《流浪地球》世界观粉丝向 Blender **动态地图**项目：雪暴白昼中的行星发动机维护基地 + 三路战术攻防地图。

当前状态：**v2.0 已彻底取消外挑伞冠并整体压扁重做**。用户在 v1.5 指出“完全没改”，因此不再保留任何长伞冠/大飞碟盖：原来的 R68 伞冠盘已删除，改为仅比上鼓座略宽的**紧凑机加工法兰环 R58.8**；上鼓座压成 **R42–45.2、高 28 m** 的矮胖鼓体，顶部约 **113 m**（v1.4 为 158 m，高度降约 28%）；基座裙面约 **28°** 线性楔形，整机高宽比约 **0.43**。外观仍以 01/12 为整机依据、02/07 为侧向剪影参考、13 仅冠部细节、11/14 仅内部点火系统。

## 外观参考依据（用户确认）

- **整机外观唯一主参考**：`01_planet_engine_poster_gaobei.jpg`、`12_engine_design_wenhui_a.jpg`。
- **仅外观细节**：`13_engine_design_wenhui_b.jpg`（环冠/鼓座结构特写）。
- **仅外观氛围/局部**：`02`（夜景城市海报）、`03`（竖版仰视海报）、`07`（雪原斜坡场景）。
- **发动机内部点火系统，不是外观**：`11_engine_image_sina.jpg`；**内部核心竖井**：`14_engine_design_wenhui_c.jpg`。
- **仅环境氛围**：`04`、`06`。

完整分类、本地整理目录与目标规则见 [`docs/REFERENCE_CLASSIFICATION.md`](docs/REFERENCE_CLASSIFICATION.md)。本地参考（Git 忽略）：`references/classified/`，最终目标效果板 `references/classified/final_target_effect.jpg`。

## 最终外观实现（对齐目标效果板：01 / 12 整机，13 仅细节）

- **宽浅碟形基座**：R132 m 外缘裙板与低矮机加工唇环；3 片完整装甲花瓣（中心方位 30°/150°/330°，每片 8 圈径向 × 2–3 列曲面装甲板，带接缝、暗色通风格栅、检修盖板、雪帽）；2 个露空机械检修湾（90°/210°，上部弧形盖板 + 下部外露柱网/桁架/管廊/储罐/走道/暖色工作灯）；6 条圆滑截面的放射状主斜撑臂（0°/60°/120°/180°/240°/300°），末端带锚固锤头，南侧 240–300° 之间为开放式 E 点火检修湾。
- **扁平侧向剪影（v2.1，数值校准）**：宽浅碟形基座（R132，裙面 **23.51°**：`z=8+(128−r)×0.435`）为主导 → 短收颈 → **紧凑法兰环 R48.53**（不再有任何外挑伞冠）→ **矮胖上花冠 R42→45.2、最大外径 91.88、可见叠层高/宽≈0.292** → 圆形发光盘 R29.0 → 光柱。整机实体最高点约 106.16 m，高宽比约 0.402。数值依据见 `docs/reference_measurements/REPORT.md`。
- **中央环冠鼓座直接作为整机顶部**（无细长塔身、无第二段塔头）：底部 20 组梯形百叶 + 发光低环带、阶梯机加工肩环、短收颈（44 肋 + 12 通风槽）、紧凑法兰环（60 段外缘装甲/通风槽/雪尘 + 36 根顶面径向肋）、矮胖上鼓座 36 个竖向分区 × 4 层曲面装甲/外露 X 形桁架梁格、3 道水平箍带、36 块低位锯齿装甲女儿墙（带格栅槽/檐口/雪尘/信标）、6 组带关节与液压杆的机械臂吊舱。
- **圆形发光网格发射面**：R32.9 m 发光圆盘 + 6 道同心金属环 + 48 根放射格栅 + 中心轮毂 + 外圈机加工环；蓝白等离子光柱从发射面（z≈107.6 m）升起至约 2450 m，进入低云与雪雾。
- **E 喷射控制环**（内部点火系统结构参考 14/11，位于南侧检修湾 +8 m）：R26 m 同心阶梯竖井（外/中/内三重环壁与径向肋）、中央法兰发光柱、跨井双跨桁架桥 + 中心环平台、控制柜、阀门、管线与人物尺度；两侧斜撑臂内壁新增竖肋/管廊/照明面板。
- **远景发动机**：8 座，约 2.3–3.7 km；剪影同样为“宽碟形基座 + 放射斜撑臂 + 中央环冠鼓座 + 顶部发光面 + 光柱”，主视角可见多座。
- **周边环境**：新增 NW / NE / SE 三组小型预制建筑聚落、储罐、管廊与灯杆；原有 A 冰原前哨、B 南侧检查站、C 冷却泵站、D 控制地堡、F 维修机库、G 撤离井、三路连接与 +8 m 服务台/坡道保留。
- **主时刻**：雪暴白昼，冷灰蓝天空/雪地 + 冷钢/深色结构 + 少量暖橙检修灯与红色信标。

## 交付物（项目根目录）

### 静帧（1920×1080，64 samples，EEVEE）

| 文件 | 画面 |
|---|---|
| `preview_wee_overview.png` | 3/4 俯瞰：碟形基座、放射斜撑臂、中央环冠鼓座、发射光柱、远景发动机原野与基地建筑 |
| `preview_wee_hero_engine.png` | 低角度仰视：整机外观目标——宽碟形基座 + 环冠鼓座 + 顶部发射面 + 光柱 |
| `preview_wee_ground_checkpoint.png` | 人眼高度：B 南侧检查站、卡车、岗亭与身后压来的发动机 |
| `preview_wee_engine_base.png` | 南侧检修湾：E 喷射控制环、同心点火竖井、中央发光柱与跨井桁架桥 |
| `preview_wee_interior_control.png` | D 控制地堡指挥室：屏幕墙、观察窗外的发动机基座斜面 |
| `preview_wee_interior_pump.png` | C 冷却泵站：3 台泵组、管廊、夹层、蒸汽与工作灯 |
| `preview_wee_service_hangar.png` | F 维修机库：履带维护车、行车吊钩、夹层与通向基地的大门 |
| `preview_wee_layout_top.png` | 俯视战术图：A–G 目标、中央/西/东三路流线、出生点与图例 |

### 侧向/审阅镜头（1920×1080，额外验收视图）

| 文件 | 画面 |
|---|---|
| `preview_wee_side_profile.png` | 正交侧视剪影（v2.1）：约 23.5° 宽裙底 → 短收颈 → 紧凑法兰环 R48.53 → 矮胖上花冠 R45.2 → 光柱；无外挑伞冠 |
| `preview_wee_side_ground.png` | 地面人眼侧视：街道/检查站视角看低矮法兰环与上鼓座、雪暴与光柱 |
| `preview_wee_three_quarter.png` | 3/4 中低机位：低矮鼓座、机械臂吊舱、扁平碟形基座与舱室细节 |

### 动态地图（1920×1080，24 fps，H.264 MP4）

> ⚠️ 当前磁盘上的两支 MP4 仍为 v1.5 旧几何版本；v2.1 先交付数值测量、静帧和侧向审阅图，动画待比例确认后重渲染。


| 文件 | 规格 | 内容 |
|---|---|---|
| `preview_wee_dynamic_map.mp4` | 30 s / 720 帧 | 7 镜头：航拍建置 → 地面检查站 → E 点火控制环 → 泵站 → 机库 → 地堡 → 仰视 Hero；真实相机运动 + 持续环境动态 |
| `preview_wee_layout_dynamic.mp4` | 12 s / 288 帧，可循环 | 动态俯视战术图：A–G 目标脉冲、三路流动发光线、车队移动、蒸汽/机械动态、自建标识 |

动态元素：发射面/主光柱/远景光柱流动与明暗脉动、雪暴粒子（约 1.8 万实例）、蒸汽体积上升、泵组飞轮旋转、D 雷达旋转、机库行车小车移动、雪地运输车沿中央路线行驶、警示灯闪烁、琥珀灯轻闪、屏幕与战术流线/目标环脉动。

### Blender 场景

- `blender/wandering_earth_planetary_engine.blend`
  - 199 个对象 / 116 个网格 / 54 个程序化材质 / 64 盏灯 / 19 个相机 / 约 34.3 万三角面（全场景预算 < 80 万）
  - 全部对象/材质/世界/合成器 `WEE_` 前缀，位于 `WEE_PlanetaryEngine07` 下的分类集合
  - `wee_level`：屋顶/夹层为 1，其余为 0
  - `WEE_90_Layout` 已清空隐藏；俯视战术叠加层 `WEE_95_LayoutOverlay` 默认隐藏，仅布局渲染启用
  - 时间线 1–720 帧 @24 fps；7 个时间线标记绑定 `WEE_CamSeq_*` 镜头相机
  - 文字全部转 Mesh；无外部贴图/字体/库/模拟缓存依赖
  - 合成器 `WEE_Compositor_Main`：Mist 雾 + Glare Bloom + Lens Distortion + 饱和度/对比

## 快速入口

- 开工/接手说明：[`docs/AGENT_START_HERE.md`](docs/AGENT_START_HERE.md)
- **参考分类与最终目标规则**：[`docs/REFERENCE_CLASSIFICATION.md`](docs/REFERENCE_CLASSIFICATION.md)
- 就绪与 preflight：[`docs/READINESS.md`](docs/READINESS.md)
- 设计要求/验收：[`docs/DESIGN_REQUIREMENTS.md`](docs/DESIGN_REQUIREMENTS.md)
- 执行流程：[`docs/WORKFLOW.md`](docs/WORKFLOW.md)
- 参考观察：[`docs/REFERENCE_NOTES.md`](docs/REFERENCE_NOTES.md)
- 布局图：[`docs/layout_plan.png`](docs/layout_plan.png)
- 素材来源/版权：[`references/links.md`](references/links.md)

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
├── docs/（含 REFERENCE_CLASSIFICATION.md）
├── scripts/
│   ├── wee_common.py / wee_materials.py / wee_terrain.py
│   ├── wee_engine.py（碟形基座 + 环冠鼓座 + 顶部发射面 + E 点火控制环）
│   ├── wee_structures.py / wee_props.py / wee_vfx.py / wee_anim.py
│   ├── 10_build_wee07.py
│   ├── render_previews.py
│   ├── render_side_views.py
│   ├── render_animation.py
│   ├── encode_video.py
│   ├── 00_preflight_check.py
│   └── 00_starter_scene.py / render_starter_previews.py（历史 starter）
└── references/（原始参考与 classified/ 本地整理，Git 忽略；links.md 跟踪）
```

## 重新生成 / 渲染命令

环境：Blender 5.3.1（`/Applications/Blender.app/Contents/MacOS/Blender`），Apple M5 / 16 GB；uv 在 `~/.local/bin/uv`；视频编码使用 Blender 内置或 PyAV。

```bash
cd /Users/lixiangyu07/Documents/deepseek-harness/default-workspace/wandering-earth-engine

# 1) 从空场景重建完整 .blend
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/10_build_wee07.py

# 2) 渲染 8 张静帧（1920×1080 / 64 samples）
/Applications/Blender.app/Contents/MacOS/Blender -b blender/wandering_earth_planetary_engine.blend \
  -P scripts/render_previews.py -- --samples 64 --res 1920x1080

# 3) 渲染主动态地图 PNG 序列并编码 MP4（可续渲；已存在帧自动跳过）
/Applications/Blender.app/Contents/MacOS/Blender -b blender/wandering_earth_planetary_engine.blend \
  -P scripts/render_animation.py -- --mode main --frames-dir /tmp/wee_frames_main --samples 16 --res 1920x1080
UV_CACHE_DIR=/tmp/uv-cache uv run --python 3.12 --with av --with pillow \
  python scripts/encode_video.py --frames-dir /tmp/wee_frames_main --output preview_wee_dynamic_map.mp4 --fps 24

# 4) 动态俯视战术图
/Applications/Blender.app/Contents/MacOS/Blender -b blender/wandering_earth_planetary_engine.blend \
  -P scripts/render_animation.py -- --mode layout --frames-dir /tmp/wee_frames_layout --samples 16 --res 1920x1080
UV_CACHE_DIR=/tmp/uv-cache uv run --python 3.12 --with av --with pillow \
  python scripts/encode_video.py --frames-dir /tmp/wee_frames_layout --output preview_wee_layout_dynamic.mp4 --fps 24

# 5) 管线 preflight 自检
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/00_preflight_check.py
```

## 核心尺寸速查

- 发动机中心 `(0, 0)`；碟形基座外缘 R130 m；+8 m 服务台；主斜撑臂外伸至 R166 m；环冠鼓座顶部约 164 m；发射面约 151 m；光柱到 2450 m
- 可玩区域：`x ∈ [-280, 280]`，`y ∈ [-340, 200]`（560 × 540 m）
- 目标点：A (0,-280)、B (0,-165)、C (-165,-85)、D (175,35)、E (0,-55,+8)；F 维修机库 (180,-100)、G 撤离井 (0,160)
- 动态序列：720 帧 @24 fps = 30 s；动态俯视：288 帧 @24 fps = 12 s

## 已知限制

- 美术为程序化中低模重工业风格：外形轮廓、比例、环冠细节与雪暴白昼氛围对齐参考 01/12/13，但不追求电影级写实细节密度；人物为 1.8 m 剪影占位，车辆为低模。
- 动态地图为 EEVEE 成片动画（1920×1080 / 24 fps，动画 16 samples），不是可实时交互的第一人称程序；未引入 Unity/Unreal。
- 参考素材版权归原权利方，仅本地研究，不进入 Git、不导入场景作贴图/背景板。
- 本机无远程仓库，未 push。
