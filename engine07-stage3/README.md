# Engine 07 · 第三阶段

七臂实体版。clay.blend 用于检查几何，paint.blend 用于检查初步分色。两份工程自包含，不依赖参考目录。Blender 5.3.1 回读结果均为 614 个网格对象、398124 个基础面、16 台相机。

## 改动与依据

以外环上沿校准两张实物斜视照片，参考俯视与正面检查横向比例。侧重百叶下沿到门楣的高差、拱口和支腿肩部走势。试算 12、16、20、24 度。12、16 度的肩部较平，24 度使门楣在斜视中更低。本轮取 20 度作为建模估计，相机焦距同为估计。未从照片恢复精确实物尺寸。

- 20 Gallery 00 至 06，每组 34 个对象。主甲板在半径 13.10 至 16.68 从 Z 11.25 降至 9.947。设备井用局部切平面安装，油缸在两端耳座之间生成，门体保持直立。14 Curved bay 为弧梁、腹板与回接肋。
- 30 Arm 00 至 06，每臂 41 个对象。13.75 至 18.38 的肩部从斜甲板延伸，24.3 截面全宽由 4.86 改成 5.68，足端仍与原外环接合。
- 10 Drum、40 Compression、41 Crown、50 Injector 为塔鼓、压环、外舱和喷口。冠部横向尺寸取第二阶段的 85.6%，上沿最高 Z 约 22.18。01 Basin 和 02 Ice 保留原基座、外环与冰湾。
- 主要总成可直接选择，组合网格内部可在编辑模式以 L 选择连通件。重建前请另存手动修改。
  
## 复现

在本目录运行 PowerShell，按安装位置调整 Blender 路径。工程输出到 scenes，渲染输出到 renders。同名工程和渲染会更新。

    $b = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
    & $b -b --factory-startup --python-exit-code 1 -P scripts/engine.py -- clay amber blue front plan gallery hydraulic reverse overview arm saddle
    & $b -b --factory-startup --python-exit-code 1 -P scripts/engine.py -- paint overview blue
    foreach ($a in 12,16,20,24) { & $b -b --factory-startup --python-exit-code 1 -P scripts/engine.py -- "study$a" }
    & $b -b scenes/clay.blend --python-exit-code 1 -P scripts/verify.py
    & $b -b scenes/paint.blend --python-exit-code 1 -P scripts/verify.py

clay 后省略机位名可渲染全部。amber 和 blue 对应两张实物图，front 正面，plan 俯视，overview 斜上，gallery 平台，hydraulic 油缸，saddle 肩座，arm 侧舱，reverse 低机位，另有 refLow、refHigh、refVideo、refArm、valve、toe。study 只输出坡度试渲。仓库预览为 JPG，原始 PNG 按需生成。

## 尚需核实

前缘检修门比实物显宽，塔冠上沿在蓝芯机位仍略高。近景可见部分板件搭接和管路遮挡，拱肋与侧梁以实体交搭连接。未做逐件干涉、运动范围或水密性检验。冰湾、喷口细节与磨损未在本阶段重做。verify.py 只检查网格有效性、外部依赖、扇区数量与甲板坡度。
