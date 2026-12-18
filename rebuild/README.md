# 行星发动机 07 参考图重建

[Blender 工程](Engine07-Rebuild.blend) · [机器可读验收数据](verification/results.json) · [拟合相机与几何参数](fit.json) · [迭代记录](iterations.jsonl)

四张原图保存在项目本地的 refs/rebuild，文件名为 image-1.png 至 image-4.png。已逐张校验 SHA-256。图 2 与图 4 字节一致，代表同一个相机角度。图 3 是低机位局部近景，机体超出画框的部分无法从该图测量。[原图校验清单](reference-sha256.txt)

| 来源 | Blender 场景 | 机体 IoU | 外廓 IoU | 机体差异图 |
| --- | --- | ---: | ---: | --- |
| 图 1 | 01 · Overhead | 90.77% | 99.33% | [查看](verification/top-machine.png) |
| 图 2、4 | 02 · Three-quarter | 90.51% | 97.77% | [查看](verification/oblique-machine.png) |
| 图 3 | 03 · Low close view | 94.82% | — | [查看](verification/front-machine.png) |

## 测量方法

先在原图上固定人工标注轮廓。机体剪影计入外环、七条支撑臂、冠部和机械构件，从俯视和斜俯视中分别扣除可见的地面、雪地和阴影。外廓单独测量包含底盘投影的整体边界。低机位画框内仅测量可辨认的机体，参考中没有可追踪的外环边缘。近景使用同一个机体网格和独立的匹配相机。

按原图分辨率渲染 Blender 透明背景 PNG，把 alpha 大于 127 的像素记作机体。IoU 为两张二值图的交集像素数除以并集像素数。验收时使用原图像素网格，直接对比渲染结果。差异图中，灰色为交集，红色为参考中有而渲染中缺少的像素，青色为渲染多出的像素。

早期实际渲染的斜俯视机体 IoU 为 89.55%。调整外环剖面、支撑臂位置与高度、拱口及相机后达到 90.51%。iterations.jsonl 还记录了拟合时快速投影的分数。表内成绩和验收 JSON 均采用 Blender 实渲。剪影分数只衡量投影形状。装甲分件、管线和纹理的复刻精度未计分。

## 复现

从项目根目录运行 Blender 和含 NumPy 的 Python。Git 中保留了验收所用的标注、蒙版、工程和对比图。标注脚本另外依赖 Pillow。

    shasum -a 256 -c rebuild/reference-sha256.txt
    ./run --python-exit-code 1 -P rebuild/blender_export.py -- --render both --samples 40
    ./py rebuild/measure_export.py rebuild/renders

渲染脚本从 fit.json 读取已经标定的参数。measure_export.py 会生成像素计数和对比图。任何一项低于 90% 时会返回非零退出码。

[俯视渲染](renders/top-preview.png) · [斜俯视渲染](renders/oblique-preview.png) · [低机位渲染](renders/front-preview.png)
