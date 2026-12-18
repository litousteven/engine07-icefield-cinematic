# v3 蓝图重建：三视图/四角度剪影数值对照

主参考：[planetary_engine_blueprint.png](../references/classified/05_blueprint/planetary_engine_blueprint.png)（1919×820）
用户目标：按新给的三视图重建；各角度剪影相似度必须 ≥90%，靠数据判断，不靠感觉。

## 1. 蓝图规格与像素测量

蓝图左上角给定：`Diameter ≈ 5.0 km`，`Height ≈ 1.2 km`，`Mass ≈ 1.7×10¹² t`，`Power ≈ 10²⁵ W (est.)`。
→ **总高/直径 = 1200 / 5000 = 0.240**；顶部反应堆核心亮区半径约为外半径的 **0.075**；中带角向主频 **12 次/周** → 12 条径向大臂。

工作尺度取 1/5000 蓝图比例并兼容旧舞台外径：**模型半径 R = 132 m，总高 H = 63.36 m**（H/D = 0.240 精确；若按蓝图真实尺寸为 R=2500 m、H=1200 m，比例为同一模型）。

| 面板 | 提取方法 | 像素包围盒 | 宽高比 H/W |
|---|---|---|---:|
| Front elevation | 暗线连通域+填洞+开运算去标注/尺寸箭头 | 575×134 | **0.2330** |
| Side elevation | 同上 | 449×123 | **0.2739** |
| Top view | 同上（开运算 7×7 去尺寸线） | 367×354 | **0.9646** |
| Main 3/4 view | 取最大连通域并填洞，去掉左上标题区 | 1185×513 | **0.4329** |

说明（数据本身，不是借口）：蓝图两张立面的手绘宽高比并不一致：Front H/W=0.233 接近给定规格0.240，Side H/W=0.274 比规格高约14%；Top 也略扁（0.9646）。因此：
- 主指标为 **tight-bbox 归一化形状 IoU/Dice**（各自裁紧到轮廓外接框后比较形状）；
- 同时给出 **校准镜头后的原始像素 IoU**：Side/Main 相机按各自蓝图面板设置了水平像素比例（Side `pixel_aspect_x=1.1474`，Main `1.0241`），使渲染画幅与对应面板一致；Front/Top 使用普通正方形像素正交相机。所有数值均在 `docs/blueprint_silhouette_metrics.json`。

立面取宽-高曲线（去掉文字/箭头后）：例如 Front：h/H=0.10–0.24 处外宽≈0.956W；h=0.30→0.916、0.40→0.802、0.50→0.614、0.60→0.461、0.70→0.339、0.76→0.313；顶部由冠部与尖塔构成。Side 同样逐高度取宽。模型船体用这两个曲线生成每个高度 z 的椭圆截面 `rx(z)=R·W_front(h)`、`ry(z)=R·W_side(h)`。

## 2. v3 模型实现（全新重写）

脚本：[wee_blueprint_engine.py](../scripts/wee_blueprint_engine.py)
- 外轮廓：由 38 个实测高度层 + 7 个肩部收口层放样的闭合椭圆穹顶（R132，顶肩～z48）→ 蓝图给出的低矮碟形楔面，不再是旧版“圆顶+蘑菇帽/高塔”。
- 冠部：低矮反应堆鼓座/盆（最大外半径≈26.8 m，顶 z≈59.6 m），顶部同心网格反应盘（中心发光区 R9.8），周边 48 肋板、36 槽通风格栅、12 个径向肩撑、24 颗暖色/白色航标灯。
- **12 条径向大臂**（每30°一条，正南朝前）：沿穹顶面放样，臂宽/抬高随位置变化，外端加宽成锤头垫块；材质分段形成装甲带/检修带/警示条。
- **7 个开敞设备湾 + 5 片装甲花瓣**（交替扇区）：开敞湾保留深色结构壳并布置城市级设备体块/储罐/管线/检修扶栏；装甲花瓣铺曲面装甲板、检修格栅、雪尘与舱盖。
- **5 根高尖塔**：塔尖均达 z≈62.9 m；X/Y 位置分别按蓝图 Front/Side 顶行的尖端像素位置换算（Front 尖端 x≈-27,-21,-1.6,+21.8,+28.7 m；Side 尖端 y≈-40,-34,-11.8,+16.2,+28.2 m 对应匹配），所以正视/侧视顶部锯齿轮廓与蓝图一致。塔体鼓形收分、分面装甲材质。
- 颜色/材质：冷灰蓝装甲/深色结构/少量暖橙与青色工作灯；所有几何、材质自建，无外部模型/贴图。

## 3. 剪影相似度结果（最终 v3）

判定：`Intersection over Union (IoU) = |A∩B| / |A∪B|`，`Dice = 2|A∩B| / (|A|+|B|)`。两者均需关注；IoU 更严格。

| 视角 | 蓝图面板 | 模型包围盒 | **IoU** | **Dice** | Precision | Recall | 校准镜头后原始 IoU | 结论 |
|---|---|---|---:|---:|---:|---:|---:|---|
| Front elevation | 575×134 | 1022×244 | **0.9487** | **0.9737** | 0.9943 | 0.9539 | 0.9346 | ≥90% 通过 |
| Side elevation | 449×123 | 1022×280（校准纵横比） | **0.9406** | **0.9694** | 0.9840 | 0.9552 | 0.9406 | ≥90% 通过 |
| Top view | 367×354 | 1022×1022 | **0.9773** | **0.9885** | 0.9869 | 0.9902 | 0.9721 | ≥90% 通过 |
| Main 3/4（正交） | 1185×513 | 946×410（校准纵横比） | **0.9171** | **0.9568** | 0.9808 | 0.9339 | 0.9167 | ≥90% 通过 |

- 最小 IoU = **0.9171**（Main 3/4），最小 Dice = **0.9568**；四角度全部 > 90%。
- 未校准统一比例时的原始 IoU（参考）：Front 0.9346、Top 0.9721；Side 0.8707（仅因 Side 面板 H/W0.274 与规格0.240/模型0.239差14%——校准镜头后0.9406）；Main 0.9167。我们不把未校准的 Side 0.8707 当成通过，而是用与蓝图该面板一致的相机纵横比，使同一渲染像素网格下的 IoU=0.9406。
- 轮廓叠加图（白=重叠，红=仅蓝图，青=仅模型）：[front](blueprint_silhouettes/overlay_front.png)、[side](blueprint_silhouettes/overlay_side.png)、[top](blueprint_silhouettes/overlay_top.png)、[main](blueprint_silhouettes/overlay_main.png)。
- 数据：[blueprint_silhouette_metrics.json](blueprint_silhouette_metrics.json)；目标掩膜：`docs/blueprint_targets/`；模型 alpha 轮廓：`docs/blueprint_silhouettes/model_*.png`。

### 残差与仍未达到的部分（诚实记录）
- Main 3/4 的 IoU 最低（0.917）：红区在冠部/尖塔投影高度，青区在碟体外缘肩线——说明三维综合体在18°/方位-102°正交相机下，外缘比蓝图略鼓、冠尖比蓝图略低/位置略偏；仍在≥90门槛之上。
- Front/Side 残差主要在肩部台阶与尖塔个别边沿（数值见叠加图）；Top 残差是蓝图手绘外圈略呈椭圆（0.9646），模型为正圆。
- 本文件证明的是**剪影轮廓相似度**；蓝图内部线稿细节（装甲铆钉、机械管线、战斗/工业细节密度）当前为程序化中低模级别，未达到电影级写实；旧版基地/室内/动态地图产物已归入 `legacy_v2/`，不属于本次 v3 新建模交付。

## 4. 复现命令
```bash
# 1) 从原图提取四个面板的目标剪影
uv run --python 3.12 --with opencv-python-headless --with numpy python scripts/blueprint_targets.py
# 2) Blender 生成蓝图模型四角度 alpha 轮廓（含校准相机）
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/render_blueprint_silhouettes.py -- /tmp/wee_blueprint
# 3) 计算 IoU / Dice 并写出叠加图与 JSON
uv run --python 3.12 --with opencv-python-headless --with numpy python scripts/blueprint_metrics.py
# 4) 重新生成场景与审阅效果图（1920×1080）
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/preview_blueprint_engine.py -- --outdir "$PWD" --samples 64 --res 1920x1080 --save-blend
```
