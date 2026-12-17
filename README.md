# 冰原点火 · ENGINE 07

[播放短片](output/Icefield.mp4) · [打开 Blender 工程](Icefield.blend) · [分镜回读](output/Contact.png) · [斜俯灰模](review/oblique.png)

![发射面预热](output/260.png)

## 交付

18 秒，24 fps，432 帧。Blender 5.3.1 Cycles 用 Apple M5 Metal 渲染原生 1920 × 804，多层 32 位 EXR，12 采样并降噪。MP4 采用 H.264 High 和 48 kHz 双声道 AAC。原创合成风雪、运输车低频、启机和延迟轰鸣。

| 帧 | 画面 |
| --- | --- |
| [80](output/80.png) | 雪地运输车沿进场桥驶向拱洞 |
| [216](output/216.png) | 侧移抬升，经过液压机构、格栅和冠部桁架 |
| [260](output/260.png) | 全景观察未点火的基座和网格面 |
| [336](output/336.png) | 蓝白喷流与环冠反照 |
| [415](output/415.png) | 后撤至雪原全景 |

## 工程

Icefield.blend 默认打开电影场景第 266 帧。帧 1、121、241 切换机位，第 286 帧起喷流升起。网格、相机、车辆、喷流与灯光均可编辑。最终雾雪、流动光纹、辉光和调色由 grade.py 使用深度层合成，Blender 直接渲染显示合成前底片。声音由 sound.py 生成，在输出时混入。

第二场景是从相邻 wandering-earth-engine 工程追加的原地图存档，保留其三路、A–G 和 C/D/F 室内。两个场景的机体相互独立。地图未参与短片渲染，未做游戏运行时测试。源工程未修改。

## 迭代检查

用图 12 对齐低环冠和浅碟轮廓，图 01 指导雪雾与体量，图 13 用于冠部设备。按直径约 100 个 Blender 单位归一，外端实测跨度 104.8，地表以上至冠顶约 24.35，坑底为 −7。比例为艺术估算。雾雪使用程序合成，未做流体模拟。

- 5f5bbd3 归档早期模型和流程。Ignition.blend、layout.blend 和 finish.py 为历史文件。
- ceab0d3 的拱顶与斜臂同轴，已标记 rejected-overlap。888c28e 撤回该布局，把承力臂偏转 22.5°，重建连续拱壳和锚座。见[顶视](review/top.png)、[侧视](review/side.png)和[冠部](review/crown.png)。灰模为结构阶段截图。
- f06e828 补充法兰紧固件、百叶、液压件和分组厂区。cb19972 限制点火闪光，后续为两侧增加低云和喷流纹理。
- [结构检查](review/packcheck.log)以射线抽查主承力网格上八个拱洞和八条斜撑，不代表全场景碰撞验证。[解码检查](review/test.log)核对所有帧、音频和五张关键帧。

## 重建

在此目录运行。run 指向本机 Blender，py 指向其带 NumPy 的 Python，ff 指向 FFmpeg。两个可执行文件的本机软链接不进 Git，在其他机器可建立同名链接。负片缓存及参考图不进 Git。下列步骤会重新生成对应文件。

    mkdir -p negative output review v3
    ./run --python-exit-code 1 -P build.py
    ./run Engine07.blend --python-exit-code 1 -P audit.py
    ./run Engine07.blend --python-exit-code 1 -P metal.py -P render.py -o //negative/f -s 1 -e 432 -a
    ./py sound.py
    ./py still.py
    sh finalize.sh
    ./py verify.py

build.py 调用 saucer.py、trim.py 和 district.py。若要重新打包原地图，需相邻原项目，再执行 ./run Engine07.blend --python-exit-code 1 -P package.py。交付工程本身已包含地图。
