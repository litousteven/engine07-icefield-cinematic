# Engine 07 · 第五阶段

在 codex/engine07-stage3 分支内独立保存。Blender 5.3.1，两个版本各 47 个集合、1024 个网格对象、495724 个基础面和 28 台相机。clay.blend 检查体积与连接，paint.blend 检查材质分区。两者不依赖本地参考目录。保留七臂与 20° 平台，塔冠最高点约 21.25 个场景单位。

## 查找总成

- 25 Rocker 00 到 06。每组 14 个对象，包括滑座、下叉、斜罩、上箱梁、主销、双缸、回管与端部格栅。rocker 看外侧，grille 看端部，refYoke 对应 52280 低机位特写。
- 40 Compression 与 41 Crown 00 到 13。7 组主散热舱和 7 组双检修舱交错，梯架和仪表架分别接到上下压环。tower 和 crown 为整腰和外舱近景。
- 50 Injector 为点火井与分层芯轴。51 Petal 00 到 06 每组 8 个对象，每瓣含主副导流件、分段底床、12 个环形发射座、分叉汇流管与支座。mouth、injector、petal 分别用于斜视、俯视和局部。
- refCup 参考 85828 的八分区镜头，比较杯内进深与连接。按照实物保持七分区。实物 436271 的正面与蓝芯斜视、042ba7、20261218173023 以及 4f58938、765da13 灰模沿用上一阶段机位。均为估算透视，未做像素级校准。额外近景对比取左右相同画幅范围。

## 重建与检查

工程输出到 scenes，渲染输出到 renders。同名文件会更新。手工修改请另存。PowerShell 示例

    $b = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
    & $b -b --factory-startup --python-exit-code 1 -P scripts/engine.py -- clay tower crown rocker grille mouth injector petal refCup refYoke overview blue front plan refLow refHigh amber
    & $b -b --factory-startup --python-exit-code 1 -P scripts/engine.py -- paint overview tower mouth rocker
    & $b -b scenes/clay.blend --python-exit-code 1 -P scripts/verify.py
    & $b -b scenes/clay.blend --python-exit-code 1 -P scripts/audit.py -- all
    & $b -b scenes/clay.blend --python-exit-code 1 -P scripts/audit.py -- all bevel

省略机位名输出全部。渲染和建模仅需 Blender。可选的 python scripts/compare.py 本地参考目录路径 使用 Pillow 和 Windows Arial 字体生成并排图。含参考照片的并排图保留在本地交付包内。

## 结果与局限

checks/checks.txt 记录基础网格和求值后检查。静态 BVH 表面接触容差 0.00005，排除冰雪。共 25899 个网格块连入主体。摇臂缸体接触 14 组耳座对象，未检出与其他对象交叉。另检查端部格栅与外舱、斜罩与塔鼓、喷孔与主隔梁、点火轴与主隔梁、汇流管与喷孔。

静态连接包括承力结构的相交搭接。检测不能排除所有内嵌穿插，未验证运动范围。塔冠主副舱排列、喷孔数量、点火井深度和遮挡区走管按多张参考估算。没有绑定转向动画，材质仍为初步分色。
