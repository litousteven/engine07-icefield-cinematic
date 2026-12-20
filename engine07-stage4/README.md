# Engine 07 · 第四阶段

当前分支 codex/engine07-stage3 中单独的 engine07-stage4 目录。使用 Blender 5.3.1 打开 scenes/clay.blend 和 paint.blend。两个版本都内置网格、程序材质与相机。整机有 810 个网格对象、434972 个基础面、19 台相机。

## 参考与区域

- 20261218173023 的俯视与 042ba7 暖光实物用于定位双轨、横向散热片、菱形锁架、端部导轨。参看 30 Arm 00 至 06，每臂 63 个对象。12 至 19 为分段顶甲和端靴，10E 至 10H 为侧舱伺服、检修盖与回管。
- 4f58938 低机位、765da13 高机位灰模用于判断侧舱层级与框梁。436271 的正面和蓝芯斜视用于检查塔冠与平台。不同版本仍有细节差别。按七臂直立实体版取舍。
- 20 Gallery 00 至 06 每组 40 个对象。保留 20 度坡面。04、05 为后移的窄门和框，06 为检修通道，08 系列为液压与阀井，14 为弧形边梁。门体背箱宽 3.40 调至 2.52。40、41 和 50 分别为压环、塔冠和杯内件。最高点 Z 由 22.18 调到 21.39，单位均为 Blender 相对单位。
- 小件按功能装入独立对象，编辑模式 L 可选择连通件。preview 为模型渲染。原始照片只用于本地并排图。实物机位沿用第三阶段相机标定，实际焦距与镜头畸变未知。

## 复现

将手工修改另存后在本目录运行 PowerShell。engine.py 会更新同名工程和预览，省略机位列表则渲染全部。

    $b = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
    & $b -b --factory-startup --python-exit-code 1 -P scripts/engine.py -- clay overview amber blue gallery hydraulic reverse arm armor coupler port saddle plan front refLow refHigh
    & $b -b --factory-startup --python-exit-code 1 -P scripts/engine.py -- paint overview blue armor
    & $b -b scenes/clay.blend --python-exit-code 1 -P scripts/verify.py
    & $b -b scenes/clay.blend --python-exit-code 1 -P scripts/audit.py -- all
    & $b -b scenes/clay.blend --python-exit-code 1 -P scripts/audit.py -- all bevel

可选的 compare.py 使用系统 Python、Pillow、Windows Arial 字体以及本地参考目录。在阶段目录运行 python scripts/compare.py 跟参考目录路径生成对照图。工程建模与渲染仅需 Blender。

## 静态检查

audit.py 用 BVH 表面相交建立连通图，容差 0.00005，排除冰雪集合。基础网格与求值后网格均有 22594 个独立网格块，所有块均与主体连通。平台和侧舱的两组活塞杆各有 14 组对象与指定座体相接，未检出它们与其他对象交叉。摇臂与弧梁、门扇与弧梁均未检出交叉。详见 checks/checks.txt。

这项检查允许销轴、法兰、支脚和相邻装甲静态交搭。表面相交不能区分每一处有意搭接和穿模，也不能排除实体完全包覆或运动中的干涉。侧舱内层回管走向、阀组数量、检修井背部和端靴细节仍有推定。未做活动机构与打印水密性验收。
