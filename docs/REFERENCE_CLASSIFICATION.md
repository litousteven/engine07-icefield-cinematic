# 参考图片分类 / Reference Classification（以用户确认结论为准）

> 结论先行：**行星发动机外观的整机依据只有两张：`01_planet_engine_poster_gaobei.jpg` 与 `12_engine_design_wenhui_a.jpg`。**
> `11_engine_image_sina.jpg` 是发动机**内部点火系统结构**，不是外观；`14` 同属内部/核心竖井结构；`13` 只作为环冠/鼓座的外观细节；`04/06` 仅环境氛围；`02/03/07` 仅外观氛围与局部。
>
> 之前的建模已全部删除，不再沿用任何“高瘦塔身 / 上下两段式塔头”等错误理解。

## 分类目录（本地参考，Git 忽略）

`references/classified/`

| 目录 | 文件 | 分类与用途 |
|---|---|---|
| `01_engine_exterior_primary/` | `01_planet_engine_poster_gaobei.jpg` | **外观主参考（用户确认）**。仰视/云中巨构海报：用于体量、云层关系、环状/碟形主体、底部机械臂与灯火氛围。 |
| `01_engine_exterior_primary/` | `12_engine_design_wenhui_a.jpg` | **外观主参考（用户确认，整机外形与比例第一优先）**。雪原中的整机：宽浅碟形基座 + 放射状宽斜撑臂 + 中央环冠鼓座；顶部为圆形发光发射面；没有细长塔身。 |
| `02_engine_exterior_secondary/` | `02_planet_engine_city_poster_gaobei.jpg` | 外观辅助（夜景氛围）：夜间城市版海报，蓝白光柱与地面城市尺度；仅冷暖氛围参考。 |
| `02_engine_exterior_secondary/` | `03_planet_engine_portrait_gaobei.jpg` | 外观辅助（海报氛围）：仰视/云中巨构竖版海报；气势参考，结构优先级低于 01/12。 |
| `02_engine_exterior_secondary/` | `07_panorama_detail_sina_b.jpg` | 外观辅助（雪原斜坡场景）：发动机斜坡/工业体量与雪暴云层的关系，兼作地形尺度参考。 |
| `02_engine_exterior_secondary/` | `13_engine_design_wenhui_b.jpg` | **外观细节特写**：环冠/鼓座模型——锯齿裙墙、格栅法兰环、外翻肋板、X 形桁架、机械臂吊舱；只做 12 的表面细节，不改变整机比例。 |
| `03_engine_interior_ignition/` | `11_engine_image_sina.jpg` | **非外观：发动机内部点火系统结构**（用户明确指出）。仅用于点火核心/内部暖橙工业氛围。 |
| `03_engine_interior_ignition/` | `14_engine_design_wenhui_c.jpg` | **非外观：点火核心井俯视结构**（同心阶梯竖井 + 中央法兰柱 + 跨井桁架桥）。仅内部/核心参考。 |
| `04_environment_mood/` | `04_panorama_poster_zhihu.jpg` | 环境氛围：冰原/冰壁全景海报三联，不是发动机结构。 |
| `04_environment_mood/` | `06_panorama_detail_sina_a.jpg` | 环境氛围：雪原地表/废墟局部，不是发动机结构。 |

## 最终目标效果板

本地查看（版权参考，不进入 Git）：

- `references/classified/final_target_effect.jpg`
- `references/classified/00_reference_classification_sheet.jpg`

目标外观规则：

1. **整机轮廓**：宽浅碟形基座（直径远大于高度），外缘环带甲板；宽大的放射状斜撑臂从中央延伸到雪地，末端带锚固/锤头结构；基座被雪半埋。
2. **顶部环冠鼓座**：鼓座直接构成发动机顶部；底部梯形百叶块、发光环带、阶梯颈部、宽法兰与槽形格栅带、外翻杯形肋板墙、X 形桁架梁格、锯齿状装甲女儿墙、四周带关节的机械臂/检修吊舱。
3. **发射面与光柱**：顶部为圆形发光网格发射面，蓝白等离子光柱从发射面/中心向上进入低云与雪雾；不新增细长塔身或第二段塔头。
4. **主时刻**：雪暴白昼；冷灰蓝天空/雪地 + 冷钢/深色结构 + 暖橙检修灯 + 局部橙白高温核心；蓝调夜景不作主时刻。
5. **地图适配**：保留 A–G 目标点、三路与 C/D/F 室内等可玩地图结构；它们不改变外观参考。
6. **禁止混淆**：不把 `11`/`14` 当外观，不把 `04`/`06` 当结构，不把 `13` 的局部细节扩展成额外塔身。

## 视频抽帧用途（补充）

- `references/videos/frames/we1engine_01/15.jpg`、`bili_longtake_000s/006s/014s/021s.jpg`：雪暴/冰原中的发动机与基地外观氛围（远景、光柱、地面尺度）。
- `references/videos/frames/we1engine_04/05.jpg`、`bili_longtake_026s/029s/080s/082s.jpg`：内部/核心/点火与暖橙工业氛围，**不用于外观轮廓**；其中 032s/034s 等世界尺度光柱仅用于“远景光柱原野”的构图与密度。
- `bili_longtake_032s/034s.jpg`：世界尺度成排光柱，仅用于远景发动机原野的光柱密度与雾中层次。

> 版权说明：以上图片/视频仅本机美术研究使用，不导入 Blender 作为贴图/背景板，不进入最终仓库。


## 2026-12-18 最新优先级
- **`05_blueprint/planetary_engine_blueprint.png`（用户新给蓝图三视图）已成为建模唯一主依据**：直径约5000m、高约1200m（H/D=0.24），12径向臂、扁平碟形外轮廓、低矮反应堆冠+尖塔。其 Front/Side/Top/Main 四个面板为目标剪影。此前 01/02/07/12/13 仅作氛围/细节辅参。
