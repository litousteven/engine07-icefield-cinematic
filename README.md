# 行星发动机 · 第六阶段（最终版）

**11 公里冰原发动机** · Blender 5.3.1 · Cycles / AgX · 28 采样并降噪

[![第六阶段最终四机位组图](engine07-stage6/preview/realism/contact.jpg)](engine07-stage6/preview/realism/orbit.jpg)

第六阶段已确认为项目最终版。主交付为 [写实冰原工程](engine07-stage6/scenes/realism.blend)：在保留七臂主机 1024 个机械网格的基础上，把整机定标为 30 km × 11 km，并加入三维冰架与海岸、工业片区、高架、码头、体积云和极地天光。最终成片为四个机位，全部使用 Cycles、AgX、28 采样并降噪。

## 最终画面

| 01 Crosswind | 02 Western approach |
| :---: | :---: |
| [![越过前景工业区和高架线，观察腰部云带](engine07-stage6/preview/realism/summit.jpg)](engine07-stage6/preview/realism/summit.jpg) | [![从西南侧低空看海湾、设施与支腿](engine07-stage6/preview/realism/slope.jpg)](engine07-stage6/preview/realism/slope.jpg) |
| `summit` · 1152 × 1584 | `slope` · 1600 × 1000 |
| **03 Zenith** | **04 Ice canyon** |
| [![垂直俯拍海岸、码头和七臂布局](engine07-stage6/preview/realism/orbit.jpg)](engine07-stage6/preview/realism/orbit.jpg) | [![从环内冰谷仰视平台、塔冠与臂根](engine07-stage6/preview/realism/bay.jpg)](engine07-stage6/preview/realism/bay.jpg) |
| `orbit` · 1800 × 1440 | `bay` · 1080 × 1440 |

## 打开工程

- **[写实冰原工程](engine07-stage6/scenes/realism.blend) — 最终版**。1092 个对象、1024 个主机网格、四台最终相机；冰原、工业片区、体积云与最终光照都在这一份工程内。
- [原分色工程](engine07-stage6/scenes/cinematic.blend) — 保留原有比例、材质分色和五个外景机位；需要原版机械特写时使用。
- [原灰模工程](engine07-stage6/scenes/clay.blend) — 保留原有比例、五个外景机位和灰模光照。

三份文件均可独立打开，没有缺失的外部依赖。完整机位参数、集合结构、比例与材质说明见 [阶段 6 说明](engine07-stage6/README.md)。

## 交付要点

| 项目 | 最终值 |
|---|---|
| 包络 | 30 km × 30 km × 11 km（校验实测约 30000 × 30000 × 11000 m） |
| 主机 | 七臂布局，1024 个机械网格；`Engine`（30 km × 11 km）为父对象 |
| 场景 | `60 Glacial coast` / `61 Districts and rail` / `62 Troposphere` / `63 Survey cameras` |
| 镜头 | `summit` 竖幅云带、`slope` 西侧低空、`orbit` 垂直俯拍、`bay` 冰谷仰视 |
| 渲染 | Cycles · AgX High Contrast · 曝光 -0.18 · 28 采样 + 降噪 |
| 校验 | [工程与尺度](engine07-stage6/checks/verify.txt) · [成片尺寸](engine07-stage6/checks/realism.txt) · [保留机位](engine07-stage6/checks/renders.txt) |

![第六阶段灰模证明组图](engine07-stage6/preview/realism/clay_contact.jpg)

灰模证明与彩色成片共用同一组相机、画幅和构图，只替换为中性世界光、灰色材质覆盖和 8 采样，用于核对形体、遮挡和轮廓。对应 JPG 位于 `engine07-stage6/preview/realism/`，原始 PNG 在本地 `renders/realism/`（不随 Git 提交）。

## 目录

| 路径 | 内容 |
|---|---|
| `engine07-stage6/scenes/` | 三份 `.blend` 工程 |
| `engine07-stage6/scripts/` | 主机、冰原、写实光照、灰模证明、校验与预览脚本 |
| `engine07-stage6/preview/realism/` | 四张最终 JPG、四张灰模 JPG、`contact.jpg` 与 `clay_contact.jpg` 总览 |
| `engine07-stage6/comparisons/`、`preview/` | 保留的第一版五机位成片与参考对照 |
| `engine07-stage6/checks/` | 最终校验记录 |
| `engine07-stage6/README.md` | 最终版完整说明与重建步骤 |

## 重建

在 `engine07-stage6/` 目录用 Blender 5.3.1 执行；已有工程时可直接从第三条命令开始。`scripts/plates.py` 另需 Pillow、Windows Arial 和工作区同级 `new_ref` 中的参考图。

```powershell
$b = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $b -b --factory-startup --python-exit-code 1 -P scripts/icefield.py -- clay save
& $b -b --factory-startup --python-exit-code 1 -P scripts/icefield.py -- save
& $b -b --factory-startup --python-exit-code 1 -P scripts/realism.py
& $b -b --factory-startup --python-exit-code 1 -P scripts/proof.py
& $b -b --factory-startup --python-exit-code 1 -P scripts/verify.py
python scripts/plates.py
```

## 范围

最终版是静态场景：已完成建模、材质、光照、成片和比例校验，未做绑定转向动画、运动范围或全场碰撞验证。镜头为构图设计，并非反求标定；参考图只用于构图对照，不参与模型或渲染。工业片区与港口按远景比例原创，封闭且无室内；俯视参考中的海岸缺口和太空电梯基地未重建，保留实体闭合外环与冰盆。写实工程对主机做了 Z 向约 1.3135 倍缩放，原版机械特写请使用 [原分色工程](engine07-stage6/scenes/cinematic.blend)。
