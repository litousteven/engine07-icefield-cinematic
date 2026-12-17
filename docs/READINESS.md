# WEE-07 开工就绪检查 / Readiness

> 检查日期：2026-12-16  
> 结论：**P0 就绪。方向、参考、技术路线和验收标准已锁定，可以进入 P1。**
>
> 更新：已按 02_engine_exterior_secondary 侧向剪影修正（宽底裙→收颈→外挑伞冠 R92→上鼓座 R48→光柱）并交付 **v1.4**；侧向审阅视图见 `preview_wee_side_profile.png` / `preview_wee_side_ground.png` / `preview_wee_three_quarter.png`。

## 1. 已锁定决策

| 决策项 | 结论 |
|---|---|
| 主时刻 | **雪暴白昼**：阴云暴雪、亮灰蓝天空、雪地保留高光层次、深色钢构/车辆轮廓压住前景；青白等离子光柱 + 橙白高温核心 + 琥珀工作灯 |
| 交付形态 | **动态地图**：8 张静帧 + `preview_wee_dynamic_map.mp4`（1920×1080 / 24 fps / 30–45 s）+ `preview_wee_layout_dynamic.mp4`（1920×1080 / 24 fps / 10–15 s，可循环） |
| 动画管线 | **Blender 5.3.1 EEVEE 单一流程**：相机动画、材质/灯光/机械关键帧、体积/粒子、合成器、H.264 MP4 都在 Blender 内完成 |
| 是否引入 Unity | **当前不引入**。本机未安装 Unity Hub/Editor；为“动画交付”引入 Unity 会增加安装、账号/许可、着色器迁移和双管线维护成本，且现有任务书要求最终 `.blend` 自包含。若未来明确要**实时第一人称/可交互地图**，再开独立阶段做 FBX/glTF 导出与 Unity 实时化 |
| 尺度/复刻边界 | 保持 620 m 压缩尺度与可玩布局；不 1:1 复刻电影镜头、字幕、Logo、贴图；参考素材仅本地研究 |

## 2. 环境与工具链

| 项目 | 检查结果 |
|---|---|
| 主机 | Apple M5，16 GB 内存，macOS 26.6，磁盘剩余约 390 GB |
| Blender | 5.3.1（`/Applications/Blender.app/Contents/MacOS/Blender`），后台模式可运行 |
| 渲染引擎 | `RenderSettings.engine` 可用枚举仅 `BLENDER_EEVEE` |
| 场景文件 | `blender/wandering_earth_planetary_engine.blend` 可正常打开：78 objects / 62 mesh / 14 placeholder materials；相机 `WEE_Camera_Overview`；`WEE_90_Layout` 已 `hide_render=True` |
| 色彩管理 | AgX + `AgX - Medium High Contrast` 可设置 |
| 中文字体 | Blender 可加载 `/System/Library/Fonts/Hiragino Sans GB.ttc`（Hiragino Sans GB W3）与 `/System/Library/Fonts/STHeiti Medium.ttc`；可创建中文 Text 对象。标准路径下未发现 PingFang/Noto CJK。**最终交付需转 Mesh 或打包字体** |
| Python / 媒体工具 | 系统 Python 3.9；`uv` 在 `~/.local/bin/uv`，可临时运行 Python 3.12 + Pillow/PyAV 做图片处理、视频抽帧与校验；工程环境无 PATH 级 ffmpeg/ffprobe |
| Unity | **未安装**（无 `/Applications/Unity*`、无 Unity Hub 数据）；当前不需要 |
| Git | 独立仓库，`main` 分支，本地无远程；就绪时工作区干净 |

## 3. 技术 Preflight（已验证）

可复跑脚本：`scripts/00_preflight_check.py`

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/00_preflight_check.py
```

脚本在系统临时目录 `/tmp/wee_preflight`（实际为系统 temp 下的 `wee_preflight/`）生成小测试场景与输出，不污染项目。2026-12-16 验证结果：

| 验证项 | 结果 |
|---|---|
| EEVEE 静帧渲染（960×540，16 samples，简单体积 + 发光体） | 成功，单帧约 4.5 s（含启动/首帧开销） |
| 合成器 NodeGroup（`scene.compositing_node_group`） | 成功 |
| Glare/Bloom（`CompositorNodeGlare`，`Type='Bloom'`，Quality/Threshold/Strength/Size 为输入 socket） | 成功 |
| Mist pass（**先** `view_layer.use_pass_mist=True`，**再**建 `CompositorNodeRLayers`） | 成功，RLayers 出现 `Mist` 输出 |
| 体积材质（Principled Volume）+ 发光体 | 成功 |
| 动画 → H.264 MP4 | 成功，4 帧 960×540 约 1.2 s，7.6 KB 可解码、像素非空；验证了必须先设 `image_settings.media_type='VIDEO'` 再设 `file_format='FFMPEG'` |
| 中文字体加载 | 成功（Hiragino Sans GB W3） |

**重要 API 记录（Blender 5.3.1）：**

- 没有 `scene.node_tree`；合成器用 `bpy.data.node_groups.new(..., 'CompositorNodeTree')` + 组输出 socket + `scene.compositing_node_group = tree`。
- `CompositorNodeComposite` 不存在；使用 `NodeGroupOutput` 并在 `tree.interface` 建 `OUTPUT` socket（`NodeSocketColor`）。
- `CompositorNodeGlare` 的参数是输入 socket，不是节点属性面板。
- 视频编码：`image_settings.media_type='VIDEO'` → `image_settings.file_format='FFMPEG'` → `render.ffmpeg.format='MPEG4'`、`codec='H264'`。
- 引擎枚举只有 `BLENDER_EEVEE`。

## 4. 参考与视觉目标

- 已加入本地参考（Git 忽略）：
  - `references/videos/we1we2_longtake_bili_BV1UV4y1y7g3_1920x864.mp4`（169 s，B 站长镜头合辑）
  - `references/videos/contact_bili_longtake.jpg`（每 4 s 缩略表）
  - `references/videos/frames/bili_longtake_*.jpg`（14 张精选帧）
- 已写入 `references/links.md` 来源记录与 `docs/REFERENCE_NOTES.md` 的镜头拆解/造型提炼。
- 现有参考覆盖：发动机原野/光柱（we1engine_01/15）、塔身仰视/内景（we1engine_04/05、11_engine_image_sina）、基座环形概念（12/13/14）、海报夜景（02 等）。
- 目标视频贡献：雪暴白昼地面/航拍（0–21 s）、橙白核心/喷口（26–29 s、80–84 s）、世界尺度成排光柱（32–34 s）和长镜头运动节奏。**不再需要追加更多完整视频**；若后续需要更清晰细节，只补干净的官方高码率片源即可。

## 5. 文档与验收是否 ready

- [x] `DESIGN_REQUIREMENTS.md` 更新为 v0.2：雪暴白昼色彩/光照、动画规格、动态交付物、验收清单。
- [x] `WORKFLOW.md` 更新：阶段总览含 P5.5 动态地图，含镜头建议、动态元素清单、动画/渲染规则与 Blender 5.3 API 提示。
- [x] `REFERENCE_NOTES.md` 加入 B 站长镜头拆解与雪暴白昼/动态提炼。
- [x] `AGENT_START_HERE.md` 更新交接指令、交付物和已知限制。
- [x] `references/links.md` 记录 B 站视频来源与本地文件。
- [x] 新增 `docs/READINESS.md`（本文件）与 `scripts/00_preflight_check.py`。
- [x] `README.md` 同步更新。
- [x] 场景基线可打开、可渲染；starter 仅为占位，P1 从轮廓开始。

## 6. 仍存在的风险与应对

| 风险 | 现有证据 | 应对 |
|---|---|---|
| 全场景 1080p 动画耗时未知 | preflight 只是 960×540 小场景 | P4/P5 实测单帧；用 16–32 samples 迭代；长渲染用 PNG 序列可续渲；按预算缩短过场/降 samples，不牺牲主镜头 |
| EEVEE 体积/雪暴性能 | 小体积测试成功，但 2 km 光束与雪幕未实测 | 光柱优先“发光体 + Bloom + 薄雾”，体积仅局部；雪用粒子/实例 + 局部体积，避免全屏高密度体积 |
| 雪暴白昼过曝/死白 | 方向已锁定，尚未做正式 lookdev | P4 先出一张 overview + ground lookdev；保护雪地高光、压暗前景轮廓；AgX Medium High Contrast + 曝光控制 |
| 动画穿模/循环接缝 | 尚未制作 | P5.5 先低分辨率抽帧检查运镜；动态俯视首尾帧一致；P6 抽帧 QA |
| Unity 迁移成本 | Unity 未安装；Blender 动画已验证 | 当前不做 Unity；如未来需要实时版，单独评估导出/LOD/shader |
| 版权/参考污染 | 参考素材含字幕/水印 | 仅观察，不贴图、不临摹字幕/水印/Logo；`references/` 不入 Git |

## 7. 下一步（按顺序，无阻塞）

1. 进入 **P1 Blockout**：按雪暴白昼主时刻重做发动机轮廓/基座/四斜撑/三路建筑体块。
2. **P2**：主发动机 0–250 m Hero + 塔头/光柱/远景原野。
3. **P3**：地形、栈桥、检查站、泵站/地堡/机库内外结构。
4. **P4**：雪暴白昼灯光/雾/雪/Bloom lookdev，checkpoint 出 overview 与 ground 图。
5. **P5**：标识、车辆、管线、可动画机械细节。
6. **P5.5**：制作并渲染主动态地图与动态俯视图。
7. **P6/P7**：QA、8 张静帧、2 支 MP4、README、`v1.0` tag。
