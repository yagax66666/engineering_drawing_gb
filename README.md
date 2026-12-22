# engineering-drawing-gb

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)

面向中国工程制图国家标准（GB/T）的 AI 解题与矢量出图技能。它把**画法几何解析建模**、**GB/T 规范审查**与**零第三方依赖的纯 Python 3 绘图引擎**结合在一起，支持在拿到文字题或题目照片后自动计算精确几何投影、生成符合国标的 **SVG / ASCII DXF R12 / 高清 PNG** 标准答案，并在交付前完成 PNG 视觉自检。

## 核心能力

- **解析优先**：显式定义 3D 坐标 `(X, Y, Z)`，严格执行第一角画法不对称 `Y` 符号（俯视后 `Y<0` 朝上、左视后 `Y<0` 朝左）及“长对正、高平齐、宽相等”。
- **几何一致性预检**：出图前自动核查尺寸冲突（例如圆弧端盖 `hole_pitch + 2*R_end == L_base`、肋板与安装孔干涉）。
- **零依赖纯标准库出图**：`scripts/gb_draw.py` 仅导入 Python 3 标准库（`math`、`os`、`pathlib`、`subprocess`、`tempfile`、`typing`、`xml`），无需安装 `numpy`、`matplotlib`、`svgwrite`、`shapely` 或 `cairosvg`。
- **强制视觉自检**：通过本机无头 Microsoft Edge 或 Chrome 将 SVG 栅格化为 PNG 后逐线检查线宽比、剖面线、箭头、字向和重叠问题。

## 目录结构

```text
engineering-drawing-gb/
├── SKILL.md                                     # 技能入口（触发条件、路由表与 4 步执行契约）
├── README.md                                    # 说明文档
├── LICENSE                                      # MIT + NO CLAUDE License (MITNC-1.0)
├── references/
│   ├── gb-standards-core.md                     # 图幅/标题栏、线型线宽、尺寸注法、131-2006、1800、1182-2018、16675.1
│   ├── descriptive-geometry-and-views.md        # 点线面、换面法、截交/相贯、辅助球面法、补漏线、轴测图与评分细则
│   └── mechanical-elements-and-parts.md         # 剖视/断面、螺纹紧固件、销、键槽、齿轮、轴承、弹簧、零件/装配工艺改错
└── scripts/
    └── gb_draw.py                               # 纯标准库 GB/T SVG / DXF R12 / PNG 绘图引擎
```

## 覆盖的国家标准与课程来源

### 中国国家标准（GB/T）
| 领域 | 覆盖标准 |
| :--- | :--- |
| 图幅、比例、字体、标题栏/明细栏 | `GB/T 14689-2008`、`GB/T 10609.1/.2-2008`、`GB/T 14690-1993`、`GB/T 14691-1993` |
| 图线与图样画法 | `GB/T 17450-1998`、`GB/T 4457.4-2002`（粗细比 `2:1`、`D ≤ 12 mm` 细实线十字）、`GB/T 17451/17452-1998`、`GB/T 4458.1/.6` |
| 尺寸注法与简化画法 | `GB/T 4458.4-2003`、`GB/T 16675.1/.2`（含 `GB/T 6403.3` 滚花） |
| 表面结构、公差配合、几何公差 | `GB/T 131-2006`（废除“其余”）、`GB/T 1800`、`GB/T 1182-2018`（14 项符号及 `I/O/Q` 禁用校验） |
| 常用件与标准件 | `GB/T 196`、`GB/T 4459.1/.2/.4/.7`、`GB/T 1095/1096-2003`、`GB/T 119/117/91` |

### 教学资料整合来源
- 中国矿业大学《工程制图习题集》全套参考答案（105 页，第 1–7 章）
- 《工图复习》考前重难点与评分细则 PPT（97 页）
- 《工程图学 MOOC 第七～九章（第 10–14 周）参考答案》（5 页：螺栓/双头螺柱连接、键槽移出断面、考题细实线齿根圆齿轮端视图、铣刀头 23 分装配图评分模板、座体 `0507-01` 拆画）
- 《画法几何和工程制图》电子教案 Flash 课件（978 个 SWF 文件，17 章完整提取，含换面法、辅助球面法与共切同一球面定理、线面分析法、规定/简化画法、零件与装配工艺合理性改错）
- 《工程图学》测验官方红线标准答案（3 页 100 分制评分细则）

## `scripts/gb_draw.py` 常用 API 速查

| 类 / 函数 | 用途 |
| :--- | :--- |
| `GBDrawing(sheet="A3", base_width=0.5, landscape=True)` | 创建毫米级物理画布（`+X` 向右、`+Y` 向上）；`draw_frame()`、`draw_title_block(..., style="student", qty=...)` |
| `ThreeViewLayout(dwg, front_origin, top_origin, left_origin)` | 强制校验“长对正/高平齐”，提供 `front(x, z)`、`top(x, y)`、`left(y, z)` 与 `draw_miter_line()` |
| `GBDrawing.line / polyline / rect / circle / arc / ellipse / wavy_line / text / centerlines_circle` | 基础图元与自适应点画线/小圆十字中心线 |
| `hatch_polygon_segments()` / `GBDrawing.hatch_polygon()` | 纯 Python 扫描线裁剪剖面线（支持凹多边形与任意内孔） |
| `dim_linear / dim_diameter / dim_radius / dim_leader / gdt_frame / datum_symbol / surface_roughness / majority_roughness` | `GB/T 4458.4` 尺寸、`1182-2018` 框格与基准、`131-2006` 表面结构标注 |
| `GBDrawing.symmetry_symbol()` / `GBDrawing.transition_line()` | `GB/T 16675.1` 对称符号与不到头铸造过渡线 |
| `cyl_cyl_intersection_yz()` / `cyl_cyl_simplified_arc()` | 正交圆柱-圆孔精确相贯线与 `GB/T 16675.1` 简化圆弧 |
| `draw_blind_tapped_hole()` | 盲螺孔剖视（`120°` 不标钻尖），返回排除多边形使剖面线越过大径止于粗实线小径 |
| `draw_bolt_connection()` / `draw_stud_connection()` | MOOC8 螺栓与双头螺柱连接简化比例画法（正剖 + 对齐俯视；螺柱旋入端平齐结合面） |
| `draw_shaft_keyway_section()` | 轴端键槽移出断面（`45°` 剖面线 + `b` / `d - t₁` 标注） |
| `change_of_plane_project()` / `divide_segment_proportional()` | 第 6 章换面法投影与侧平线定比性转移 |
| `draw_equal_dia_tee_front()` | 空心等径正交三通（外粗实 `45°` + 内虚线 `45°`） |
| `iso_project()` / `oblique_project()` | 正等轴测（`120°`, `p=q=r=1`）与斜二等轴测（`45°`, `q=0.5`） |
| `save_svg()` / `save_dxf()` / `render_png()` | 导出 SVG、ASCII DXF R12 与无头 Edge/Chrome 渲染 PNG |

### 最小可运行示例

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(r"C:\Users\yagax\.gemini\config\skills\engineering-drawing-gb\scripts")))
from gb_draw import GBDrawing, draw_equal_dia_tee_front

dwg = GBDrawing(sheet="A3", base_width=0.5, landscape=True)
dwg.draw_frame(binding=True)
dwg.draw_title_block(title="等径正交三通", drawing_no="DEMO-01", scale="1:1", style="student", qty="1")
draw_equal_dia_tee_front(dwg, cx=200.0, cy=165.0, R_out=24.0, R_in=15.0, half_len=44.0, down_len=42.0)

svg = dwg.save_svg("tee.svg")
dwg.save_dxf("tee.dxf")
dwg.render_png(svg, "tee.png", width_px=2400)
```

## 运行环境与使用方式

- **Python 3**（标准库即可运行 `gb_draw.py`）。
- **PNG 栅格化**：依赖本机已安装的 Microsoft Edge 或 Google Chrome（Windows 无头模式路径已内置于 `render_png()`）；SVG 与 DXF 导出无浏览器依赖。
- **使用流程**：直接向 AI 提供工程制图题目（文字或照片），技能会按 [SKILL.md](SKILL.md) 执行“题型分类与一致性检查 → 解析计算 → 国标审核 → 出图并视觉核验”。

## 许可证

本技能采用 **[MIT + NO CLAUDE License (MITNC-1.0)](LICENSE)**（`SPDX-License-Identifier: LicenseRef-MITNC-1.0`）。

- 这是一种自定义的源码可用（source-available）许可证（非 OSI 认证的传统开源许可证）：
  - 对非除外方授予常规 MIT 权限（使用、复制、修改、分发、再许可、商用等）；
  - 根据第 2 条（NO CLAUDE EXCLUSION），明确排除 Anthropic, PBC 及其关联方、员工/承包商以及 Claude / Claude Code / ClaudeBot 等模型与爬虫的使用、抓取、训练、评估和蒸馏权利。

