# 行星发动机 07 · 参考图重建与迭代修改

[Icefield.blend](Icefield.blend) 是八臂雪原电影场景；本目录的 `Engine07-Rebuild.blend` 是**七腿实体参考**的相机拟合重建。当前工作分支为 `refine/reference-driven`，从上游 `d8ed5b7` 开始留痕。

[Blender 工程](rebuild/Engine07-Rebuild.blend) · [细节补充计划](DETAIL_PLAN.md) · [最终机器可读验收](rebuild/verification/refinement-results.json) · [上游格式验收](rebuild/verification/results.json) · [逐次历史](rebuild/refinement-history.jsonl) · [迭代记录 JSON](rebuild/verification/iterations/)

![最终俯视灰模](rebuild/renders/top-preview.png)

## 最终结果（Blender 5.3.1 实渲，原尺寸 alpha > 127）

| 视角 | 冻结参考 ROI | 5.3.1 基线 | 本次最终稿 | 变化 | 判定 |
|---|---:|---:|---:|---:|---|
| 俯视总平面 / 机体 | 1085 × 1080 | 90.7657% | **91.6625%** | +0.8968pp | PASS |
| 斜俯视 / 机体 | 720 × 416 | 90.5071% | **90.4777%** | −0.0294pp | PASS |
| 低机位近景 / 机体 | 1833 × 1146 | 94.8187% | **95.0103%** | +0.1916pp | PASS |
| **三视角平均 IoU** | | **92.0305%** | **92.3835%** | **+0.3530pp** | **PASS** |
| 俯视 / 含底盘外廓 | 1085 × 1080 | 99.3324% | 99.3202% | −0.0122pp | 参考 |
| 斜俯视 / 含底盘外廓 | 720 × 416 | 97.7673% | 97.7662% | −0.0011pp | 参考 |

- **主要指标是人工冻结剪影的严格 IoU（交并比）**，脚本 [review_metrics.py](rebuild/review_metrics.py) 只用 NumPy 与 Pillow，不依赖商用求解器或手填分数。参考掩膜只读，从未参与改写。
- Prec / Recall / 面积误差、并集像素与逐视角差异图都在 `rebuild/verification/`；差异图灰=重合、红=参考有模型缺、青=模型有参考无。
- **剪影 IoU 只验证投影，不证明内部装甲、轴销和管线的还原精度。** 三个参考机位里，只有低机位近景有本地同源的原始参考 JPEG（`ref/4f589…jpg`，即重建任务中的 image-3）。因此只对它附一个辅助诊断：在双方重叠且模型不透明的前景内，白化亮度 Pearson r（原图 / 高斯 σ=2 / σ=8）由 **0.2801 / 0.3239 / 0.4128** 变为 **0.2922 / 0.3383 / 0.4398**，Sobel 梯度余弦由 **0.3061** 变为 **0.3131**。它受材质、灯光和相机采光影响，**不是几何正确率，也不是验收线**；其余两视角的原图不在此仓库，不能伪造同指标。

## 每一版改了什么，分数怎样变

下表均为 Blender 5.3.1 原生透明背景 Cycle 实渲；`samples` 只影响预览着色，机体蒙版由脚本固定用 8 采样发光覆盖渲染。历史中的 `accepted:false` 是实测后未提交的回撤试验。

| Git | 步骤 | 俯视机体 | 斜俯视机体 | 低机位机体 | 三视角均值 |
|---|---|---:|---:|---:|---:|
| `c50d89c` | 5.3.1 复渲基线 + 验收脚本 | 90.7657% | 90.5071% | 94.8187% | 92.0305% |
| `eb2a232` | 开放桁架臂 + 逐臂逐站宽度/弯曲拟合 | **91.5886%** | 90.4996% | 94.8846% | 92.3243% |
| `ad87a2c` | 铰轴贯穿销、轴承环、分段液压缸 | 91.5942% | 90.4997% | 94.9701% | 92.3547% |
| `f938f80` | 喷口杯内瓣肋/导向环 + 冠部加强桁架 + 冠形回调 | 91.6625% | **90.4796%** | 95.0103% | **92.3842%** |
| `f4d30d6` | 外环 168 道径向肋槽（最终稿） | 91.6625% | 90.4777% | 95.0103% | 92.3835% |

1. **step01 — 把“贴花桁架”改成真正可透视的臂侧舱。** 原来每条臂是全实心石墨壳，侧面的弦杆和斜杆只是贴在外壁上的细条。现在改为薄装甲顶板壳 + 薄底板 + 内缩承力脊梁，外侧是贯通的立体桁架舱。同时给每条臂新增 8 个站位的独立宽度和沿跨中鼓出的弯曲参数；以三视角联合目标做坐标搜索，159 次改动被接受。首版仅开放桁架、未拟合臂形时实测斜俯视 90.4260%（均值 92.0099%）低于基线，故及时回调并拟合轮廓后再提交。
2. **step02 — 肩部机构有真实体积。** 七个肩座的贯穿销、端部轴环、载荷头枢轴均为闭口圆筒；原方截面液压杆改为后耳环、缸筒、压盖、活塞杆、杆端眼依次连接，并加厚拉/压板。低机位近景 IoU +0.0855pp，近景灰模亮度/梯度辅助指标也改善。
3. **step03 — 原来只是一张暗色平盘的喷口杯。** 新建 56 道径向内壁厚/薄瓣肋、3 道阶梯导向环、14 道径向底板筋和带锁环的中心点火毂；冠部三角撑、立柱和顶端 5 对女墙肋加厚，补王柱和柱脚节点。未调轮廓时低机位 IoU 微降 0.0044pp（92.3532% vs 92.3547% 的均值），记入历史 `accepted:false`；回调冠高、外径、环顶/环内参数后均值升至 92.3842%，是纯剪影均值最高的一版。
4. **step04 — 外环不再是一圈光面。** 外环斜壁加 168 道嵌入式矩形截面的径向肋（24 粗锁石肋 + 72 钢肋 + 72 深色细槽），并用独立 `rim` 分组避免污染本来不含外环的低机位近景。第一次把环截面整体重拟合虽然俯视 +0.1327pp、均值微升，但斜俯视实渲回退 0.1179pp，未接受；随后仅保留低浮雕肋槽。最终该步俯视/近景完全不变，斜俯视少 0.0019pp（约 3 个剪影像素），均值 −0.0009pp，属于细节层的等价轮廓改动：用可忽略的像素抖动换取外环肋槽的结构还原。如果只认数值极大值，`f938f80` 的 92.3842% 是最高的；两者差别仅约两个边界像素，终稿保留更接近参考外环的 `f4d30d6`。

## 工程与边界

- 重建主体是程序化网格，分 `Engine | Drum and seven structural arms`、`Engine | Plating, braces and conduits`、`Engine | Retaining ring`、`Engine | Recessed display floor` 等组；三台 `Reference camera` 共享同一套发动机，视角不同、机位独立。`Icefield.blend` 的八臂电影场景没有动。
- `rebuild/Engine07-Rebuild.blend` 默认打开 `02 · Three-quarter`；另有 `01 · Overhead`、`03 · Low close view`。
- 剪影仍非任意角度三维准确：俯视 Recall 93.37% / Precision 98.05%，参考覆盖率不足；斜俯视 Recall 97.89% / Precision 92.28%，模型在该机位仍多出 6.09% 前景面积。误差图显示俯视残留红区集中在拱肩根部的非径向过渡，斜俯视残留主要在前景外环与塔肩外轮廓。低机位细节密度和原电影级灰模仍相差很大，本轮没改材质/灯光，也未把 90% 线当作全模型达到参考精度的声明。

## 复现

需要 Blender 5.3.1（本机位于 `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`）以及含 NumPy、Pillow 的 Python。参考图不随 Git 分发；冻结掩膜已在仓库中，前视原始 JPEG 仅本机有。

```powershell
$repo = 'D:\litou\project\blender\engine\analysis\engine07-review\full'
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' --background --factory-startup --disable-autoexec --python-exit-code 1 `
  --python "$repo\rebuild\blender_export.py" -- --render both --samples 40 `
  --output "$repo\rebuild\Engine07-Rebuild.blend" --render-dir "$repo\rebuild\renders"
python "$repo\rebuild\review_metrics.py" --label my-check
```

`review_metrics.py` 会重算 IoU/Dice/Precision/Recall/面积误差、重绘逐视角差异、更新 `verification/results.json` 与 `refinement-results.json`；`--history --accepted` 才会追加历史。上游旧脚本 `measure_export.py`、`blender_export.py` 和 `fit.json` 保留了参数化来源；`fit.json` 的 shape 新增的是每臂各站位宽度与弯曲项，三台相机没有再移动。
