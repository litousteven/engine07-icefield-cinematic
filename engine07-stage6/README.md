# 第六阶段 · 冰原外景第一版

直接打开 [彩色工程](scenes/cinematic.blend) 或 [灰模工程](scenes/clay.blend)。两份文件各自包含完整主机和场景。灰模用视图层材质覆盖和原有棚灯，关闭气象集合的渲染。切换相机后按下表设置画幅，或用脚本指定镜头。

|机位|参数名|尺寸|检查内容|
|---|---|---|---|
|01 Icefield approach|approach|1080 × 1460|站房与塔冠的高低关系|
|02 Service crossing|under_arm|1440 × 960|冰湾内侧看向支腿根部和液压缸|
|03 South ridge|ridge|1080 × 1460|倾斜构图下的支腿上缘和腰部|
|04 Haul road|road|1600 × 900|沿路面看向装卸站与主机|
|05 Freight terminal|depot|1440 × 900|装卸站双门、路肩和稳定环|

## 集合和复现

沿用第五阶段七臂主机。60 Icefield 包含起伏地表、碎冰和道路。61 Surface facilities 包含 11 栋低层站房、4 座信标塔、路灯和一座独立装卸站。62 Weather and light 包含薄雾、云层和外景光。63 Cinematic cameras 包含上表五个机位。云层容器在实体视图以线框显示。

在本目录用 Blender 5.3.1 运行。第一条命令仅在需要重建上游工程时执行，会重写第五阶段 paint.blend，已有手工编辑请先另存。两条 icefield 命令分别重写本阶段工程和对应 PNG。参数末尾可以追加机位参数名。draft 仅写 work 低清试片，save 仅写工程。

    $b = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
    & $b -b --factory-startup --python-exit-code 1 -P ../engine07-stage5/scripts/engine.py -- paint skip_all_cameras
    & $b -b --factory-startup --python-exit-code 1 -P scripts/icefield.py -- clay
    & $b -b --factory-startup --python-exit-code 1 -P scripts/icefield.py
    & $b -b --factory-startup --python-exit-code 1 -P scripts/verify.py
    python scripts/compare.py

最后一步需 Pillow、Windows Arial 字体和项目根目录 new_ref 下三张原参考。preview 为 Git JPG 预览，renders 为本地原始 PNG。comparisons 中五张双联图使用一致相机，三张 ref_ 三联图对照海报用光与构图。海报的臂下视角、低角度侧坡与斜构图分别对应 under_arm、approach 和 ridge，未做原摄影机反求。

## 仍待深化

外景建筑按场景比例原创，卷帘门封闭，未建室内和穿环隧道。保留实体模型的外环与冰盆，海报中的高空云海和冰裂谷没有完整复刻。低云较薄，装甲只加朝上积霜与粗糙度变化。主机结构沿用第五阶段，非对称舱体、遮挡区走管与喷口排布仍见 [待核查项](../engine07-stage5/NEXT.md)。检查覆盖打开、依赖、集合、机位及画面，未做全场景碰撞或运动验证。
