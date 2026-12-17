# ENGINE 07 · 冰原点火电影短片

独立 Blender 项目。以图 12 校准整机轮廓和比例，以图 01 校准雪原、云层和尺度感，图 13 只作为冠部细节参考。场景的网格、材质、机位与动画由程序化脚本创建，不依赖外部贴图。

## 当前版本

- Ignition.blend 是首轮场景，output/Ignition-v02.blend 是第二轮结构审查版，二者保留为独立版本。
- build.py 生成机体、相机、动画和场景集合。
- saucer.py 生成浅碟底座、环冠、八臂支撑、拱形维护舱和圆形发射网格。
- detail.py、truck.py、city.py、look.py 创建机臂、设备、运输车、远景工业设施和基础灯光材质。
- grade.py、exr.py、render.py、finish.py 负责深度 EXR、雾雪合成和视频编码。sound.py 生成原创机械环境音。
- review/ 存放不同角度的灰模检查图和尺寸审核记录。

## 结构核对

第二轮灰模尺寸为底座直径 104.8 m，高度 31.35 m，直径约为高度的 3.34 倍，符合目标板宽浅碟形的外轮廓。中央由一体式低环冠形成发动机顶部。没有添加细长塔身或第二级塔头。

八条支撑沿圆周分布，主梁与副梁交替。斜撑之间保留拱形开放维护舱，侧面能看见通透开口。冠部外翻肋板墙、X 形桁架、格栅和周向设备只用于发动机冠部。发射面由分层网格砖组成，光柱从其中心向上延伸。远景有五座按同一整机轮廓缩放的发动机。

目标板的白昼雪暴、雾层、云海和喷流反照由材质、灯光和 grade.py 分层合成。点火开始于第 286 帧。完整成片设定为 18 秒，24 fps，2.39:1 宽画幅。

## 镜头和验收

| 帧段 | 内容 | 结构检查 |
|---|---|---|
| 1–120 | 冰原高架桥贴地跟随履带车 | 车辆比例、桥梁、灯带、远景机组 |
| 121–240 | 沿维护坡道抬升并靠近冠部 | 冠环、交替主副撑、铰接设备和 X 撑 |
| 241–432 | 后撤至冰原全景并点火 | 整体轮廓、发射面、云层高度和远景尺度 |

## Metal 渲染

Blender 应用路径为 /Applications/Blender.app。此机器的 Cycles Metal 实测设备为 Apple M5 8 核 GPU，初始化日志确认 Using METAL layout，GPU 渲染可用。项目的 Cycles 渲染设备为 GPU。最终 GPU 渲染需要通过 metal.py 初始化 Metal 设备。默认的 run 脚本供预览与脚本检查使用。

/Applications/Blender.app/Contents/MacOS/Blender -b output/Ignition-v02.blend --python-exit-code 1 -P metal.py -P render.py -o //frames/f -s 1 -e 432 -a

渲染全片的连续帧后，用 FFmpeg 合成，并混入 Ignition.wav。孤立关键帧不构成完整短片。

## Git 版本

- 5f5bbd3 归档首轮 Blender 资产与输出脚本。
- 第二轮保持为新场景文件，并以单独提交管理模型与结构修订。
