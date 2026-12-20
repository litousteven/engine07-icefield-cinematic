# 第六阶段 · 11 公里冰原发动机

打开 [写实工程](scenes/realism.blend)。[原分色](scenes/cinematic.blend) 和 [原灰模](scenes/clay.blend) 保留原始比例与五个外景镜头。三个文件均可独立打开。以下四个新镜头使用同一场景和同一组光照。渲染采用 Cycles、AgX、28 采样及降噪。切换相机时需同步调整输出画幅。

| 相机 | 参数 | 画幅 | 画面 |
|---|---|---|---|
| 01 Crosswind | summit | 1152 × 1584 | 越过前景工业区和高架线，观察腰部云带 |
| 02 Western approach | slope | 1600 × 1000 | 从西南侧的低空看海湾和支腿 |
| 03 Zenith | orbit | 1800 × 1440 | 垂直俯拍海岸、码头和七臂布局 |
| 04 Ice canyon | bay | 1080 × 1440 | 从环内冰谷仰视平台、塔冠与臂根 |

## 比例和编辑

主机的 1024 个网格保留原有集合。原工程底盘宽约 76.109 个场景单位，高约 21.246。按底盘 30 公里折算，原高度约 8.37 公里。写实工程每场景单位约 394.17 米，父对象 Engine | 30 km x 11 km 在 Z 向缩放约 1.314 倍，保留子对象原网格。检查记录见 checks/verify.txt。此方法也会拉长销轴等零件的竖向截面，适合本轮远景。需要原版机械特写请打开原分色工程。

60 Glacial coast 为三维冰架、山脊和深色水面。61 Districts and rail 按片区合并厂房、信标、高架、周边检修走廊、码头。普通厂房约高 11–32 米，部分塔楼和烟囱更高。62 Troposphere 包含近地雾、环腰云、侧云、散射层和太阳光。63 Survey cameras 为四台新相机。原相机可在场景根集合中找到，适配原分色工程的构图。

材质使用表面朝向、空间位置和环境遮蔽控制金属积霜、色差与粗糙度。参考图片仅用于构图对照，不参与模型或渲染。俯视参考的海岸与七臂关系用于布局，保留实体版闭合外环和冰盆，未重建图中的缺口或太空电梯基地。云层为程序化体积，地面建筑用于远景比例，未制作室内。镜头并非反求标定。尚未做全场碰撞或动画验证。

## 重建

在本目录用 Blender 5.3.1 执行。已有工程可直接从第三条 Blender 命令开始。前两条命令通过本目录 scripts/engine.py 在内存内重建主机。生成脚本会更新同名工程和出图，手工编辑请先另存。

    $b = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
    & $b -b --factory-startup --python-exit-code 1 -P scripts/icefield.py -- clay save
    & $b -b --factory-startup --python-exit-code 1 -P scripts/icefield.py -- save
    & $b -b --factory-startup --python-exit-code 1 -P scripts/realism.py
    & $b -b --factory-startup --python-exit-code 1 -P scripts/proof.py
    & $b -b --factory-startup --python-exit-code 1 -P scripts/verify.py
    python scripts/plates.py

realism.py 追加 -- draft summit 可试渲竖图，追加 -- save 只存工程。proof.py 用中性棚灯与材质覆盖渲染同机位灰模。plates.py 需要 Pillow、Windows Arial 和项目根目录 new_ref 中三张原参考。PNG 在 renders/realism，JPG 在 preview/realism，三联图在 comparisons/ref_realism_*.jpg。Git 仅收录工程、脚本、检查和不含原图的预览。

为控制远景的内存用量，realism.py 先出三张远景，再为 02 Ice 下的 Drift 00 添加近景细分、平滑、位移和表面材质，保存带近景细节的工程，最后渲染 bay。直接在保存的工程中重渲远景会保留该处细节。系统缩略图缓存写入受限，不影响项目 PNG 和工程打开。
