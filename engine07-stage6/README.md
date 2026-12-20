# 第六阶段（最终版）· 11 公里冰原发动机

[![第六阶段最终四机位组图](preview/realism/contact.jpg)](preview/realism/orbit.jpg)

**状态：最终版（Stage 6 Final）** · Blender 5.3.1 · Cycles · AgX · 28 采样并降噪 · 彩色成片与灰模同机位校验

第六阶段已确认为项目最终版。主交付是 [写实冰原工程](scenes/realism.blend)：在保留七臂主机 1024 个机械网格的基础上，把整机按 30 km × 11 km 重新定标，并加入三维冰架与海岸、工业片区、高架、码头、体积云和极地天光。最终成片为四个机位：`summit`、`slope`、`orbit`、`bay`。

## 打开工程

| 工程 | 定位 | 内容 |
|---|---|---|
| [realism.blend](scenes/realism.blend) | **最终版，主交付** | 1092 个对象；保留主机集合，新增 `60 Glacial coast`、`61 Districts and rail`、`62 Troposphere`、`63 Survey cameras` |
| [cinematic.blend](scenes/cinematic.blend) | 保留的原分色工程 | 原有比例和五个外景机位，材质分色；需要原版机械特写时打开这份 |
| [clay.blend](scenes/clay.blend) | 保留的原灰模工程 | 原有比例、五个外景机位和灰模校验光照 |

三个工程均可独立打开，`scripts/verify.py` 已检查没有缺失的外部依赖。写实工程加载的是 `cinematic.blend` 的副本，并替换其 60 及以上编号的冰原集合；两份保留工程不随最终写实光照改变。

## 最终四个机位

| 机位 | 参数名 | 画幅 | 画面 | 最终预览 |
|---|---|---|---|---|
| 01 Crosswind | `summit` | 1152 × 1584 | 越过前景工业区和高架线，观察腰部云带 | [summit.jpg](preview/realism/summit.jpg) |
| 02 Western approach | `slope` | 1600 × 1000 | 从西南侧低空看海湾、设施与支腿 | [slope.jpg](preview/realism/slope.jpg) |
| 03 Zenith | `orbit` | 1800 × 1440 | 垂直俯拍海岸、码头和七臂布局 | [orbit.jpg](preview/realism/orbit.jpg) |
| 04 Ice canyon | `bay` | 1080 × 1440 | 从环内冰谷仰视平台、塔冠与臂根 | [bay.jpg](preview/realism/bay.jpg) |

切换相机时需同步调整输出画幅；`scripts/realism.py` 已按上表逐机位设置。最终工程保存时相机停在 01 Crosswind，输出位置为 `//../renders/realism/`。

## 场景构成

- **60 Glacial coast**：程序化冰架、冰脊、冰盆与深色入海水道；`Shelf / folded firn` 提供可继续雕刻的地形网格。
- **61 Districts and rail**：19 组工业街区、双线货运高架、环周检修廊与四组港池码头。普通厂房约高 11–32 米，部分塔楼与烟囱更高；所有建筑为远景体量，未制作室内。
- **62 Troposphere**：定向天空 `Polar front`、主光 `Sunbreak` 与天光补光 `Sky bounce`，以及近地逆温雾、地形云带、东侧云团、高层卷云和大气透视体积。云为程序化体积，不是贴片。
- **63 Survey cameras**：`01 | Crosswind`、`02 | Western approach`、`03 | Zenith`、`04 | Ice canyon`。四机位共用同一场景、同一组灯光和材质。

原分色工程中的主机集合继续保留；`Engine | 30 km x 11 km` 以 Z 向非均匀缩放统一定标，并作为所有机械网格的父对象。

## 比例、材质与光照

- 主机的 1024 个网格保留原有集合与命名。原底盘宽约 76.109 个场景单位、高约 21.246；按底盘 30 km 折算，`1` 场景单位约为 `394.17 m`，原高约 `8.37 km`。
- `Engine | 30 km x 11 km` 在 Z 向缩放约 `1.3135` 倍，保留子对象原网格，得到 30 km × 30 km × 11 km 的最终包络。此方法也会拉长销轴等零件的竖向截面，面向远景表达；原版机械特写请用 [原分色工程](scenes/cinematic.blend)。
- 金属材质使用表面朝向、世界位置、噪声与环境遮蔽控制积霜、色差、粗糙度和法线细节；冰面与水体另有独立着色。材质由程序节点构成，不引用参考图。
- 渲染为 Cycles，`AgX - High Contrast`，曝光 `-0.18`，最终 28 采样并降噪。灰模证明另用中性世界光、灰色材质覆盖和 8 采样，与成片使用完全相同的相机和画幅。

## 重建与校验

在本目录用 Blender 5.3.1 执行。前两条命令在内存中重建主机并写出保留工程；`realism.py` 从 `cinematic.blend` 出发重建最终写实工程；生成脚本会更新同名工程和出图，手工编辑请先另存。已有工程时可直接从 `realism.py` 开始。

```powershell
$b = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $b -b --factory-startup --python-exit-code 1 -P scripts/icefield.py -- clay save
& $b -b --factory-startup --python-exit-code 1 -P scripts/icefield.py -- save
& $b -b --factory-startup --python-exit-code 1 -P scripts/realism.py
& $b -b --factory-startup --python-exit-code 1 -P scripts/proof.py
& $b -b --factory-startup --python-exit-code 1 -P scripts/verify.py
python scripts/plates.py
```

- `realism.py` 可追加 `-- draft summit` 试渲竖图，追加 `-- save` 只保存工程。为保证内存用量，脚本先出 `summit`、`slope`、`orbit`，再为 `02 Ice | Drift 00` 加上近景细分、平滑、位移和冰面材质，最后保存带近景细节的工程并渲染 `bay`。在保存的工程中重渲远景会保留该处细节。
- `proof.py` 用中性棚灯和材质覆盖渲染同机位的四张灰模证明 `clay_*.png`；可追加机位名只渲指定镜头。
- `plates.py` 需要 Pillow、Windows Arial 和项目根目录 `new_ref` 中的参考图。它把最终 PNG 写成 `preview/realism/*.jpg`，生成两张 2 × 2 总览 `contact.jpg`、`clay_contact.jpg`，并生成不随 Git 提交的本地参考三联图 `comparisons/ref_realism_*.jpg`。

检查记录：

- [checks/verify.txt](checks/verify.txt)：三个工程可打开、无缺失文件；保留工程各 1639 个对象、51 个集合；最终工程 1024 个主机网格、1092 个对象、四台最终相机；包围盒实测 `29999.999 × 29999.999 × 10999.999 m`。
- [checks/realism.txt](checks/realism.txt)：四组彩色 / 灰模成片的像素尺寸。
- [checks/renders.txt](checks/renders.txt)：保留的五个原外景机位及其灰模成片的尺寸与对比度记录。

## 目录与素材

| 路径 | 说明 |
|---|---|
| `scenes/` | 三份 Blender 工程，主交付为 `realism.blend` |
| `scripts/` | 主机、冰原、写实光照、灰模证明、校验和预览生成脚本 |
| `renders/realism/` | 本地原始 PNG：四张最终成片与四张灰模证明（PNG 不随 Git 提交） |
| `preview/realism/` | Git 收录的 JPG 预览：四张成片、四张灰模证明和两张总览 |
| `preview/`、`comparisons/` | 保留的第一版五机位预览与既有参考对照；新生成的 `ref_realism_*.jpg` 为本地参考对照，不随 Git 提交 |
| `checks/` | 最终校验与渲染记录 |
| `work/` | 草稿、试渲和日志，不随 Git 提交 |

![第六阶段灰模证明组图](preview/realism/clay_contact.jpg)

## 范围与已知边界

- 本阶段是静态最终版：完成了场景、材质、光照、成片与比例校验；未做绑定转向动画、运动范围或全场碰撞验证。
- 镜头并非反求标定，参考图片只用于构图对照，不参与模型或渲染；俯视参考中的海岸缺口与太空电梯基地未重建，保留实体闭合外环和冰盆。
- 工业片区和港口按远景比例原创，卷帘门封闭，没有室内、穿环隧道和完整城市级细节。近地云层、积霜与位移用于最终四个镜头，不是全场物理模拟。
