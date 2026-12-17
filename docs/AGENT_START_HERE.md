# START HERE — WEE-07 执行交接

> **当前状态（以用户最新指令为准）：之前的错误建模、预览与动画已全部删除；尚未重建模型。** 先阅读 `docs/REFERENCE_CLASSIFICATION.md` 与本地 `references/classified/final_target_effect.jpg`。外观整机只以用户确认的 `01_planet_engine_poster_gaobei.jpg` + `12_engine_design_wenhui_a.jpg` 为准；`11` 是内部点火系统，`14` 是内部核心竖井，`13` 仅冠部细节，`04/06` 仅环境。确认目标效果后再从零建模。

你接手的是一个**全新的 Blender 项目**，不是上一张卫星站地图的续作。  
目标：在用户已有方向和参考素材的基础上，做出《流浪地球》风格的**动态**行星发动机战术地图。

> **2026-12-16 决策锁定：**
> 1. **主时刻 = 雪暴白昼**（阴天暴雪、亮灰蓝天空、雪地有层次、冷钢轮廓可读），不是蓝调极夜；
> 2. **交付物 = 动态地图**：8 张静帧 + 主动态短片 `preview_wee_dynamic_map.mp4`（30–45 s）+ 动态俯视图 `preview_wee_layout_dynamic.mp4`（10–15 s）；
> 3. **动画统一用 Blender 5.3.1 EEVEE 完成，不引入 Unity**；Unity 仅在后续明确需要实时交互版本时作为独立导出阶段考虑。
> 详细准备状态与 preflight 结果见 `docs/READINESS.md`。

## 位置

- 项目目录：`/Users/lixiangyu07/Documents/deepseek-harness/default-workspace/wandering-earth-engine`
- 项目已初始化独立 Git 仓库，分支 `main`；当前本地提交是初始交接状态，尚无远程。
- 不要修改父目录的 `blender/` 或父目录的 `.git`（那是已交付的卫星站项目）。
- 工作文件：`blender/wandering_earth_planetary_engine.blend`（当前是 starter 尺度脚手架）
- 参考素材：`references/images/`、`references/videos/`、`references/moodboard.jpg`（本地，未入 Git；版权参考）
- 设计/流程：
  - `docs/DESIGN_REQUIREMENTS.md` — 设计要求和验收标准
  - `docs/WORKFLOW.md` — 阶段流程及实现建议
  - `docs/REFERENCE_NOTES.md` — 参考图观察与设计对应
  - `docs/READINESS.md` — 决策、环境 preflight 和开工就绪检查
  - `docs/layout_plan.png` — 俯视布局图
  - `references/links.md` — 素材来源与版权说明

## 先读什么

1. 本文件
2. `docs/DESIGN_REQUIREMENTS.md`
3. `docs/READINESS.md`
4. `docs/REFERENCE_NOTES.md`
5. `docs/WORKFLOW.md`（至少看阶段总览、P1/P2/P4、P5.5 动态地图）
6. 看 `references/moodboard.jpg`；再打开 `references/videos/contact_bili_longtake.jpg`、`bili_longtake_000s/006s/029s/032s/080s.jpg`、`we1engine_01.jpg`、`12_engine_design_wenhui_a.jpg`、`11_engine_image_sina.jpg`、`we1engine_15.jpg`

## 当前 starter 里有什么

- `WEE_10_Engine`：R130 m 基座、+8 m 服务台、4 个斜撑占位、R45 塔身分段、R70 塔头、蓝白发光光柱（简单圆柱占位）。
- `WEE_11_DistantEngines`：5 座远景发动机占位。
- `WEE_00_Terrain`：平地 + 简单冰脊占位。
- `WEE_80_Cameras`：`WEE_Camera_Overview`、`WEE_Camera_GroundUp`、`WEE_Camera_Context`。
- `WEE_90_Layout`：A–G 区域色块、标签、1.8 m 人和 40 ft 集装箱参照；**渲染默认隐藏**，只是 guide，最终要清理/替换。
- `WEE_60_Lighting`：占位太阳光 + 青色等离子辉光。
- `scripts/00_starter_scene.py`：上述脚手架的可重复生成脚本。
- `docs/starter_overview.png` / `starter_ground.png` / `starter_context.png`：当前占位场景的试渲染，只用于理解尺度，不是美术目标（其夜景蓝调布光也不是最终主时刻）。

starter 的材质、光柱、地形和远景都是占位，**不要把它当成已经完成的设计**；可以替换/重做，但建议保留坐标、尺度和分区约定。
已新增本地参考（未入 Git）：`references/videos/we1we2_longtake_bili_BV1UV4y1y7g3_1920x864.mp4`、`contact_bili_longtake.jpg` 和 `references/videos/frames/bili_longtake_*.jpg`；它们是雪暴白昼与动态镜头的主要参照。

## 首要任务（按顺序）

### 1. 先做 P1：轮廓与布局，别急着做材质
- 用现有尺度：发动机中心 `(0,0)`，基座 R130 m / deck +8 m，塔顶约 620 m，光柱 2100 m+；场地 `x ±280, y -340…+200`。
- 把 starter 的“圆筒塔”改造成有**基座环圈 + 径向斜撑 + 分层塔身 + 宽塔头 + 等离子光柱**的行星发动机。
- 把 B 南检查站、C 冷却泵站、D 控制地堡、F 维修机库、G 撤离井的体块布好；先不要细节。
- 做 overview 和 ground 低采样渲染，确认“不靠材质也能认出是《流浪地球》发动机基地”。

### 2. 再做 P2：发动机 Hero
- 优先做玩家看得到的 0–250 m：基座、斜撑、环圈、检修平台、管束、灯、标识、近景倒角。
- 塔头/光柱/远景发动机原野决定第一眼；参考 02 号海报和 we1engine_01/15。
- **验收底线：没有材质和灯光，仅看剪影也要像行星发动机。**

### 3. 然后 P3/P4：基地室内 + 雪暴白昼氛围
- 三路：中央主栈桥、西线泵站、东线机库+地堡；A→B→C/D→E。
- 室内要有完整屋顶、门、楼梯和灯；用 `wee_level` 做剖切层。
- 冷暖：雪暴白昼灰蓝天空/雪地 + 青蓝光柱 + 橙白高温核心 + 琥珀工作灯；雪地高光保留层次，深色钢构/车辆可读，不要死白，也不要整屏橙。
- 合成器：薄雾 + Bloom + 轻微镜头效果；雪粒/雪幕/蒸汽适度。

### 4. P5/P5.5：细节 + 动态地图
- 标识、车辆、管线、雪帽、掩体、远景；车辆/吊车/泵组/雷达/灯等需保留可动画层级与正确原点。
- 动态元素至少 5 类：光柱脉动/流动、雪暴风雪、蒸汽/排气、车辆/机械运动、灯光/显示变化；加上动态俯视流线/目标脉冲。
- 产出 `preview_wee_dynamic_map.mp4`（1920×1080/24fps/30–45s）与 `preview_wee_layout_dynamic.mp4`（10–15s 可循环），全部用 Blender EEVEE，自包含可重复渲染。
- 动画脚本建议 `scripts/render_animation.py`；细节见 `docs/WORKFLOW.md` 的 P5.5。

### 5. P6–P7：QA 与收尾
- 玩法/视野/遮挡/可达性自检 + 动画抽帧 QA（穿模、穿帮、首尾循环、时长/分辨率/帧率）。
- 最终 8 张静帧 + 2 支 MP4 + 更新 README，提交并打 tag `v1.0`。

## 不能破坏的约定

- 新对象/材质/集合/相机用 `WEE_` 前缀；使用/保留现有集合分类。
- 不创建 `xxx_v2_final.blend` 之类的版本副本；用 Git commit/tag/branch。
- 不导入外部下载模型或贴图；不把参考截图/视频帧作为贴图、背景板或可分发资产。
- 不直接复制官方 Logo/字体/海报版式；用原创的 `ENGINE 07`、`行星发动机 07`、`UEG` 风格标识。
- 不重做整个卫星站项目；当前目录只做 WEE-07。
- 渲染主引擎 EEVEE；最终 `.blend` 不能依赖外部文件路径。
- 主时刻为雪暴白昼；动画管线只用 Blender EEVEE，不引入 Unity/外部实时引擎（除非用户后续明确要求）。
- 动画交付必须包含主动态地图与动态俯视 MP4，且动画自包含（无外部缓存/贴图，固定粒子 seed，可重复渲染）。
- 每次改完必须低采样渲染看一眼；看不顺眼不要靠“后期再修”，现场改。
- 保存前检查 `scene.camera`、分辨率、隐藏的 guide 集合、无用默认物体。
- `WEE_90_Layout` 在最终渲染隐藏或删除；不要把它当最终建筑。

## 可用工具

- Blender 5.3.1：`/Applications/Blender.app/Contents/MacOS/Blender`
- 后台生成/渲染命令示例：
  ```bash
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/00_starter_scene.py
  /Applications/Blender.app/Contents/MacOS/Blender -b blender/wandering_earth_planetary_engine.blend -P scripts/render_previews.py
  ```
- Python 图片处理可用 `uv run --python 3.12 --with pillow python ...`（本机 uv 在 `~/.local/bin/uv`）；视频抽帧/校验用 `uv run --python 3.12 --with av --with pillow python ...`（本机 PATH 无 ffmpeg；如 uv 缓存目录受限，设 `UV_CACHE_DIR=/tmp/uv-cache`）。
- `references/links.md` 有所有参考源；不需要再联网搜索，除非需要补参考。
- Preflight 已验证（2026-12-16）：Blender 5.3.1 / 唯一可用引擎 `BLENDER_EEVEE`；`scripts/00_preflight_check.py` 可复跑；合成器 NodeGroup + Glare Bloom + Mist、H.264 MP4 输出（先 `image_settings.media_type='VIDEO'` 再 `file_format='FFMPEG'`）、中文字体 Hiragino Sans GB/STHeiti 均可用；本机 **未安装 Unity**，也不需要为当前动画交付安装。

## 判定完成

- 通过 `docs/DESIGN_REQUIREMENTS.md` 第 8 节验收清单。
- 8 张必需静帧存在且与最终 `.blend` 一致。
- 2 支必需动态 MP4 存在、可播放、与 `.blend` 时间线一致，抽帧无穿帮；动态元素 ≥5 类，动态俯视可循环。
- `README.md` 更新。
- `git status` 干净；最终 tag `v1.0`。
- 交付说明里给出：做了什么、哪些是原创设计、已知限制、下一步可选方向。

## 当前已知限制

- starter 几何/材质全部是占位；没有真实地形、室内、车辆、标识、雪雾。
- 视角/相机只是初始构图；最终需要按场景重新构图。
- 当前还没有动画时间线；动态地图需要在 P5.5 制作；1080p 全场景动画帧耗时尚未实测（preflight 只验证了小场景）。
- 本机未安装 Unity；当前不引入 Unity。如未来要做实时交互版，需另开阶段（安装 Unity/导出 FBX/glTF/重做 shader）。
- 本机没有配置远程仓库；不要擅自 push。
- 参考素材版权归电影权利方，仅本地研究，未纳入 Git；请勿复制进最终场景或公开仓库。

开始吧。先花 5 分钟看 `references/moodboard.jpg`、`contact_bili_longtake.jpg` 和 `bili_longtake_000s/006s/032s/080s.jpg`，然后直接进入 P1（主时刻按雪暴白昼考虑，别再做蓝调夜景）。
