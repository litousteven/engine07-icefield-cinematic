# 行星发动机 07 · 七腿参考重建（M00–M09 已存档；**M10 阻断，未完成**）

本目录的 `Engine07-Rebuild.blend` 是按冻结参考剪影拟合的**七腿行星发动机**。上游 `Icefield.blend` 的八臂雪原电影场景未改；当前执行分支为 `refine/reference-driven`。从 Blender 5.2.0 更新到官方 **5.3.1** 后，先完成外形/主结构四轮迭代，再按 [DETAIL_PLAN.md](DETAIL_PLAN.md) 提交了 M00–M09 细节与材质阶段产物；这些产物是当前中间稿，不等同整机验收完成。

> **2026-12-19 复核更正：撤回“整项完成”结论。** 对照低机位参考，塔冠下方至臂根之间的**中层机械平台**在现稿中仍是薄壳/光滑大面，而不是参考中的多层环台、机械舱、通风总成、支架与管线。此前 M00–M09 的剪影与细节成果保留为中间稿证据，但验收没有覆盖这块内部大结构，不能据此宣布整体完成。当前首要目标是 [M10 复盘、补救方案与防漏验收流程](M10_PLATFORM_REMEDIATION.md)，逐区责任与状态见 [SURFACE_INVENTORY.md](SURFACE_INVENTORY.md)。只有 M10 的现状必败门槛、分区覆盖、几何审计、ID 可见性、负对照和人工签收全部通过后才允许重新写“完成”。
>
> M10.0 首段诊断门已运行：见 [平台门基线报告、热图与复现命令](rebuild/verification/platform/README.md)。M09 中间稿四个平台子区均 FAIL，NC-01..04 整门拒收；几何尚未改动，目标仍 active。

[当前中间稿 Blender 工程](rebuild/Engine07-Rebuild.blend) · [M10 补救流程与验收门](M10_PLATFORM_REMEDIATION.md) · [参考可见面清单](SURFACE_INVENTORY.md) · [细节计划及历史结果](DETAIL_PLAN.md) · [剪影验收](rebuild/verification/refinement-results.json) · [灰色几何细节诊断](rebuild/verification/grey/detail-results.json) · [M09 彩色外观诊断](rebuild/verification/detail-results.json) · [剪影历史](rebuild/refinement-history.jsonl) · [细节历史](rebuild/detail-history.jsonl)

下图是 M09 彩色中间稿存档，**其中部平台缺失正是 M10 阻断项**：

![M09彩色俯视存档](rebuild/renders/top-preview.png)

![M09彩色低机位近景存档](rebuild/renders/front-preview.png)

## 已存档的剪影与外观成果（仅作 M00–M09 阶段证据）

Blender 5.3.1 原生 Cycles 透明底图，冻结人工掩膜 alpha > 127，严格 IoU。下表只说明外轮廓及既有区域，不代表整机细节验收完成：

| 视角 | 分辨率 | 上游起点 | M09 中间稿 | 累计变化 | 剪影判定 |
|---|---:|---:|---:|---:|---|
| 俯视机体 | 1085×1080 | 90.7657% | **91.7853%** | +1.0196pp | PASS |
| 斜俯视机体 | 720×416 | 90.5071% | **90.4896%** | −0.0175pp | PASS |
| 低机位近景机体 | 1833×1146 | 94.8187% | **95.1343%** | +0.3156pp | PASS |
| **三视角均值** | | **92.0305%** | **92.4697%** | **+0.4392pp** | **PASS** |
| 俯视含底盘外廓 | 1085×1080 | 99.3324% | 99.3202% | −0.0122pp | 参考 |
| 斜俯视含底盘外廓 | 720×416 | 97.7673% | 97.7633% | −0.0040pp | 参考 |

- 主指标只有冻结剪影，不含颜色/纹理打分。[review_metrics.py](rebuild/review_metrics.py) 用 NumPy+Pillow 重新计算 IoU/Dice/Precision/Recall/面积误差并重画差异图。参考蒙版只读，相机未动。
- **灰模细节诊断**：用 `detail_metrics.py` 对本地同源低机位原图（`ref/4f589…jpg`）计算固定前景/ROI 亮度 Pearson r、Sobel 梯度余弦及边缘能量比。`--grey` 配色精确复现 M08 灰模像素，M09 灰模复验存档：全前景 raw r **0.3024**、σ=2 **0.3507**、σ=8 **0.4604**、梯度余弦 **0.3224**、边缘能量比 **0.596**；近臂甲板 raw r **0.1371**、梯度余弦 **0.3441**；冠部/肩区 raw r **0.1037**、梯度余弦 **0.3640**。这些值受灯光影响，只是辅助，不是几何真值，且已被证明不足以作整机完成依据。
- **M09 彩色外观诊断**（独立的外观记录，不是几何验收）：raw r **0.3055**、σ=2 **0.3560**、σ=8 **0.4676**、梯度余弦 **0.3920**、边缘能量比 **0.743**；模型前景平均亮度 **128.3**（参考 **104.0**，M09 前为 164.1）。色板、程序化材质和发光带来的变化不冒充新几何；因材质/灯光影响，颜色诊断不可与灰模数值混作几何还原率。
- **为何这些通过仍不能叫完成：** 剪影看不到内部平台；旧辅助诊断只做全前景/粗 ROI 相对提升，M00→M08 的 `crown_and_shoulder` 灰模 raw r 0.1058→0.1037、梯度余弦 0.3650→0.3640，却未形成硬失败。M09 彩色梯度提升含程序化微纹理贡献。M10 起按 [防漏验收流程](M10_PLATFORM_REMEDIATION.md) 改为逐区域绝对覆盖与负对照，M09 中间稿在平台门上必须判 FAIL。

## 细节里程碑（M00–M09）

| 提交 | 阶段 | 新增/改动 | 俯视 | 斜俯视 | 低机位 | 均值 |
|---|---|---|---|---:|---:|---:|---:|
| `2312404` | M00 | 固定 ROI 灰模细节诊断基线与工具 | 91.6625% | 90.4777% | 95.0103% | 92.3835% |
| `e9df98c` | M01 | 七臂顶面倒角装甲瓦、暗槽、脊盖、百叶散热槽、横锁杆/轴环、接线盒、批处理紧固件 | 91.6625% | 90.4777% | 95.0367% | 92.3923% |
| `f15049b` | M02 | 侧开舱：节点三角板/销、双管束、主拉杆/逆撑、小型液压缸、带框铰链检修门、真实百叶 | 91.6625% | 90.4777% | 95.0367% | 92.3923% |
| `b2c3fa0` | M03 | 肩根承力腹板与压力硬管、支管；腿腹双龙骨、6 横肋、双管线与底部维护格栅 | 91.6625% | 90.4777% | 95.0564% | 92.3989% |
| `24ca697` | M04 | 七臂端靴叠甲、垫床/暗缝、冠盖/趾盖、侧翼护甲、侧颊装甲和锁紧凸台 | 91.6625% | 90.4851% | 95.0732% | 92.4069% |
| `6164f71` | M05 | 七雪湾连续羽状冰脊高度场、分档雪冰材质；仅 `plinth` 组，不动机体 | 91.6625% | 90.4851% | 95.0732% | 92.4069% |
| `678941f` | M06 | 21 个中空梯形冷却罩、深槽、真实水平百叶和斜撑/X 撑 | **91.7853%** | 90.4887% | **95.1377%** | **92.4706%** |
| `3f0ac1d` | M07 | 冠部 7 主舱梯笼/双条/铜管 + 14 次舱仪表百叶罩 + 铆钉排；杯内 7+14 楔形叶、14 发射瓣、7 铜排、28 夹爪端帽 | 91.7853% | 90.4887% | 95.1343% | 92.4694% |
| `35839ca` | M08 | 外环内斜面 21 块分级装甲、检修拉手/暗槽、锚栓、7 个落脚鞍座与耐磨条/锁销 | 91.7853% | **90.4896%** | 95.1343% | 92.4697% |
| `6b0423d` | M09 | M09 PBR/程序化磨损材质、铜管与陶瓷/枪钢分色、分层蓝/青/白发光喷口、冻结灰模复验 | **91.7853%** | **90.4896%** | **95.1343%** | **92.4697%** |

M06 的纯剪影均值最高，比 M09 中间稿高 0.0009pp；M07 的外壁新增件收回已有包络后只让低机位变化 −0.0034pp（计划 ±0.005pp 容差内），以很小的剪影代价换来后续发射器和材质细节，M09 中间稿保留这些阶段实现。历史中的 `accepted:false` 和 `verification/iterations/` 保存被拒试验；没有隐藏负向读数：例如 M02–M03 新增明亮桁架曾让 raw r 从 M01 的 .3093 回落到 .3019，之后 M06/M07 才回升到 .3024；见 [detail-history.jsonl](rebuild/detail-history.jsonl)。**这些记录又被 M10 复核为：指标有改善不等于区域完整，见顶部更正。**

## 代码与场景

- `rebuild/geometry.py`：拟合影形基础、开放臂壳/内脊、肩座、冠部车削体；Builder 支持倒角/斜切棱柱、实体圆筒、平滑着色与批处理。
- `rebuild/arm_detail.py`：M01–M04，顶甲板、侧开舱、肩根/腿腹、端靴四个套件。
- `rebuild/icefield_detail.py`：M05，7 张确定性 156×184 节点雪湾高度场，13 条羽状主脊各带 13 对分支。
- `rebuild/tower_detail.py`：M06，21 组空心壳体/凹深板/百叶/斜撑。
- `rebuild/crown_detail.py`：M07，主次冠部舱段与杯内楔形发射硬件。
- `rebuild/rim_detail.py`：M08，外环内斜面装甲与落脚鞍座。
- `rebuild/blender_export.py`：M09，最终 `MATERIALS`（14 种，含 4 种发射材质）和 `GREY_MATERIALS` 冻结诊断色板；`--grey` 复现原始灰模。8 种金属/铜/陶瓷/雪材质使用程序化 Noise→ColorRamp→Principled 与 Bump；金属粗糙度/金属度分级，发射为蓝/青/白分层。文件自包含，无外部库/图片。
- `rebuild/review_metrics.py`、`detail_metrics.py`：分别验证投影与近景灰模/外观辅助指标；所有历史报告均在 `rebuild/verification/`。
- M09 中间稿 `.blend`：约 10.45 MB；俯视/斜俯视场景 4751 个网格对象，低机位场景 4552 个（不含 rim/plinth）；三台相机、三场景。无链接库/外部图片。M09 的 40 采样预览在 [renders](rebuild/renders)；冻结灰模诊断图在 [renders-grey](rebuild/renders-grey/README.md)，其 `front-preview.png` 的 RGBA 像素与 M08 提交逐字节像素相等（仅 PNG 容器字节不同）。

## 复现

需要 Blender 5.3.1 和带 NumPy、Pillow 的 Python。参考原图不随 Git 分发，冻结掩膜已提交；本地原始 JPEG 用于可选的亮度/梯度诊断。

```powershell
$repo = 'D:\litou\project\blender\engine\analysis\engine07-review\full'
$bl   = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
# M09 彩色材质存档、默认 40 采样
& $bl --background --factory-startup --disable-autoexec --python-exit-code 1 --python "$repo\rebuild\blender_export.py" -- `
  --render both --samples 40 --output "$repo\rebuild\Engine07-Rebuild.blend" --render-dir "$repo\rebuild\renders"
python "$repo\rebuild\review_metrics.py" --label my-final
python "$repo\rebuild\detail_metrics.py" --label my-final-color
# 灰色几何诊断（不覆盖最终彩色渲染）
& $bl --background --factory-startup --disable-autoexec --python-exit-code 1 --python "$repo\rebuild\blender_export.py" -- `
  --render both --samples 40 --grey --output "$env:TEMP\engine07-grey.blend" --render-dir "$repo\rebuild\renders-grey"
python "$repo\rebuild\detail_metrics.py" --render-dir "$repo\rebuild\renders-grey" --report-dir "$repo\rebuild\verification\grey" --label my-grey
```

`--history --accepted` 才追加历史。颜色材质与几何分开提交、分开评分；任何轮廓回退超过容差的试验均在历史中标为拒收，不混入当前中间稿。上述命令只复现 M00–M09 存档；平台修复及新验收按 [M10_PLATFORM_REMEDIATION.md](M10_PLATFORM_REMEDIATION.md) 执行。

> **M10 review bundle (not accepted):** current best visual WIP trial35 colour40 + self-contained .blend are under [rebuild/verification/platform/candidates/trial35](rebuild/verification/platform/candidates/trial35/README.md). It fails frozen v2 gates and is NOT the formal rebuild; provided for user review per request. Formal Engine07-Rebuild.blend remains M09 draft.




