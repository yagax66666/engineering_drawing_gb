# Chinese National Standards (GB/T) Core Reference

Authoritative lookup tables for Chinese mechanical/engineering drawings. All dimensions are in millimeters (mm) unless stated otherwise.

---

## 1. Drawing Sheet Sizes, Margins & Title Block (`GB/T 14689-2008`, `GB/T 10609.1/.2-2008`)

| Sheet | Size `B × L` (mm) | Binding Left `a` | Binding Other `c` | No-Binding All `e` | Title Block `GB/T 10609.1` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **A0** | `841 × 1189` | `25` | `10` | `20` | `180 × 56` mm |
| **A1** | `594 × 841` | `25` | `10` | `20` | `180 × 56` mm |
| **A2** | `420 × 594` | `25` | `10` | `10` | `180 × 56` mm |
| **A3** | `297 × 420` | `25` | `5` | `10` | `180 × 56` (or `180 × 40`) |
| **A4** | `210 × 297` | `25` | `5` | `10` | `180 × 56` (or `180 × 40`) |

- **Frame line**: Continuous thick solid (`d`). Include 4 centering marks at sheet edge midpoints extending 5 mm past frame.
- **Title block**: Bottom-right corner inside frame. 4 zones: 更改区 (changes), 签字区 (设计/制图/审核/批准), 其他区 (材料/重量/比例/共X张 第X张/第一角投影符号), 名称及代号区 (图样名称/图样代号/单位).
- **Academic simplified title block (高校制图简化标题栏, e.g. `座体 0507-01`)**: Homework/exam part drawings commonly use a compact `140 × 32 mm` (or `180 × 36 mm`) bottom-right block with `制图/描图/审核`, `比例/件数/重量/材料`, part name, drawing number, and school/unit (`gb_draw.GBDrawing.draw_title_block(..., style="student")`).
- **BOM table (`GB/T 10609.2-2008`, 明细栏)**: On assembly drawings, stacked **bottom-up** directly above the title block (item 1 at bottom).

---

## 2. Scales & Fonts (`GB/T 14690-1993`, `GB/T 14691-1993`)

- **Scales**:
  - Original: `1:1` (always prefer).
  - Enlargement: `2:1`, `5:1`, `10:1` (`2×10ⁿ:1`, `5×10ⁿ:1`, `10ⁿ:1`).
  - Reduction: `1:2`, `1:5`, `1:10` (`1:2×10ⁿ`, `1:5×10ⁿ`, `1:10ⁿ`).
  - **Iron rule**: Scale applies ONLY to drawn geometry — **dimension numbers ALWAYS display true physical size**.
- **Fonts**:
  - Nominal height series (`h`): `1.8, 2.5, 3.5, 5, 7, 10, 14, 20 mm` (ratio `√2`).
  - Chinese characters: 长仿宋体 (`FangSong` / `hyswlongfangsong.ttf`). Never use height `< 3.5 mm` for Chinese if avoidable.
  - Latin letters & digits: slanted right `75°` (or upright in CAD); examples: `R3`, `2×45°`, `M24×6H`, `58±0.1`, `φ90 H7/h6`.

---

## 3. Line Types, Widths & Junction Rules (`GB/T 17450-1998`, `GB/T 4457.4-2002`)

- **Width series (`d`)**: `0.13, 0.18, 0.25, 0.35, 0.5, 0.7, 1.0, 1.4, 2.0 mm`.
- **Mechanical ratio**: **Thick : Thin = `2 : 1`** (`d : d/2`). Preferred for A3/A4: **`d = 0.5 mm`, thin `0.25 mm`** (or `0.7 / 0.35 mm`).

| Code | Chinese Name | Width | Element Ratio (in line width `w`) | Typical mm (`d=0.5`) | Mechanical Usage |
| :--- | :--- | :---: | :--- | :---: | :--- |
| **01.2** | 粗实线 | `d` | Continuous | `0.50` | Visible outlines, outer-thread major dia, inner-thread minor dia, thread end, frame |
| **01.1** | 细实线 | `d/2` | Continuous | `0.25` | Dimension/extension lines, hatching, thread roots, leaders, transition lines |
| **01.1** | 波浪线 / 双折线 | `d/2` | Continuous | `0.25` | Break boundaries, local section boundaries |
| **02.1** | 细虚线 | `d/2` | Dash `12w` : Gap `3w` (`4:1`) | Dash `3–5`, Gap `1` (ratio `≈3:1–4:1`) | Hidden outlines & hidden edges |
| **02.2** | 粗虚线 | `d` | Dash `12w` : Gap `3w` | Dash `3–5`, Gap `1` | Permissible surface treatment zones |
| **04.1** | 细点画线 | `d/2` | Long `24w` : Gap `3w` : Dot `≤0.5w` : Gap `3w` | Long `10–20`, Gap `1.5–3`, Dot `≤1` | Axes, symmetry centerlines, pitch circles, half-section divider |
| **04.2** | 粗点画线 | `d` | Long `24w` : Gap `3w` : Dot `≤0.5w` : Gap `3w` | Long `15–20`, Gap `2–3`, Dot `≤1` | Limited-range requirement lines |
| **05.1** | 细双点画线 | `d/2` | `24w : 3w : 0.5w : 3w : 0.5w : 3w` | Long `15–20`, 2 dots | Adjacent parts, extreme positions, removed outlines during construction |

**Critical Junction Rules**:
1. **Centerlines (`04.1`)**: Must begin & end with **long dashes**, extending `2–5 mm` beyond contours. Circle centers MUST sit at **intersecting long dashes**. For small circles **`D ≤ 12 mm`**, replace dash-dot with **thin solid crosshairs** (`01.1`).
2. **Dashed lines (`02.1`)**: Intersect other dashed or solid lines at **dashes**. Exception: when a dashed line is a **collinear continuation** of a solid line, leave a **gap** at the transition.
3. **Overlap priority**: When lines coincide: `粗实线 > 细虚线 > 细点画线 > 细实线`.

---

## 4. First-Angle Projection Layout (`GB/T 17451-1998`, `GB/T 4458.1-2002`)

Define 3D right-handed coordinates: **`+X` right, `+Y` front (toward viewer), `+Z` up**.

| View | Position Relative to Front | Mapping from 3D `(X, Y, Z)` | Alignment Law |
| :--- | :--- | :--- | :--- |
| **主视图 (Front, V)** | Center | `(fx + X, fz + Z)` | Reference |
| **俯视图 (Top, H)** | **Below** Front | `(tx + X, ty - Y)` | 长对正 (`X` matches V); **Back `Y<0` is UP**, Front `Y>0` is DOWN |
| **左视图 (Left, W)** | **Right** of Front | `(ly + Y, lz + Z)` | 高平齐 (`Z` matches V); **Back `Y<0` is LEFT**, Front `Y>0` is RIGHT |
| **右视图 (Right)** | Left of Front | `(-Y, Z)` | 高平齐 with V |
| **仰视图 (Bottom)** | Above Front | `(X, +Y)` | 长对正 with V |
| **后视图 (Rear)** | Right of Left View | `(-X, Z)` | 高平齐 with W |

- **宽相等 (Width equality)**: Verify `Top` and `Left` via a `45°` miter line sloping down-right from the pivot `(ly, ty)` where `Y=0` meets `Y=0`.
- **Never confuse the asymmetric Y sign**: objects closer to the viewer (`+Y`) are **lower** in the Top View and **farther right** in the Left View.

---

## 5. Dimensioning Iron Rules (`GB/T 4458.4-2003`, `GB/T 16675.2`)

### Spacing & Arrows
- **Arrowhead**: Slender filled triangle, length **`≈ 6d`** (e.g., `3 mm` for `d=0.5`), included angle `15°–20°`.
- **Parallel dimension spacing**: **`7–10 mm`**; small dimensions **inside**, large dimensions **outside**; **no crossing** of dimension lines by extension/dimension lines.
- **Extension lines**: Thin solid, overhanging dimension line by **`2–3 mm`**.
- **Text orientation**: Horizontal lines -> **above line, head UP**. Vertical lines -> **left of line, head LEFT**. Inclined lines -> perpendicular normal, head UP/LEFT. **Avoid the `30°` forbidden zone** (left of vertical up-axis); use a horizontal leader if unavoidable. **Angular dimensions are ALWAYS horizontal**.
- **Unbroken text**: NO line (hatching, centerline, contour) may pass through a dimension digit — interrupt the line or use a white knockout.

### Mandatory Dimensioning Rules & Symbols
| Feature / Case | Rule | Example |
| :--- | :--- | :--- |
| Full circle / arc `> 180°` | Use **`φ`** | `φ26`, `φ12` |
| Arc `≤ 180°` / fillet | Use **`R`** | `R25`, `R3` |
| Identical holes | Include multiplier **`n×φD`** (NOT legacy `n-φD`) | `2×φ12`, `4×φ9` |
| Identical fillets / symmetric arcs | Chinese exam / `GB/T` norm: dimension **ONCE without `n×`** | `R25`, `R3` |
| Rounded end-cap plate | **NEVER dimension overall length!** Dimension center distance + `R` (reference overall length in `( )` only if needed). Exception: 4-corner filleted rectangular plate allows overall `L × W` + hole pitch + `R`. | `76`, `R25`, `(126)` |
| Half-section internal `φ` | **Single arrowhead** on sectioned side, line extends `5–10 mm` past centerline, **include `φ`**, text avoids centerline | `φ26H7` |
| Chamfer (`45°`) | Use **`C`** (no space) | `C2` (`= 2×45°`) |
| Depth / Counterbore / Countersink | Prefix directly before value (no space): `↧` depth, `⌴` counterbore/spotface, `⌵` countersink; stacked hole callouts put thread/through-hole on line 1 and drill depth or counterbore/spotface diameter (with optional depth) on line 2 | `φ10 ↧16`, `8×M10 ↧30 / ↧34`, `4×φ11 / ⌴φ30` |
| Slope / Taper | Symbol points **same direction** as physical slope/taper | `∠1:10`, `▷1:6` |
| Cut / intersection lines | **NEVER** place dimensions on截交线 or 相贯线 (dimension base solid + cutting position only) | — |
| Reference dimension | Enclose in parentheses | `(126)` |
| Arc length / chord | Arc length uses curve symbol over number | `⌒28` |

### Standard Simplified & Conventional Representations (`GB/T 16675.1`, Flash Ch.14 & Ch.16)
| Convention | Exact Drawing Rule |
| :--- | :--- |
| **对称符号 (Symmetry)** | Draw `1/2`, slightly `> 1/2`, or `1/4` of symmetric part; place **pairs of parallel thin solid ticks `⊥` symmetry axis** at both ends (`gb_draw.GBDrawing.symmetry_symbol()`). |
| **过渡线 (Transition line)** | Cast fillet intersection drawn as **thin solid line stopping short of outer contours** (`gb_draw.GBDrawing.transition_line()`); angle `≥ 60°` curves into small fillets, `< 45°` ends as straight line stopping short. |
| **均布孔 / 肋 / 轮辐旋转** | Uncut evenly spaced holes, ribs, and spokes on revolution solids automatically rotate into the cutting plane as if cut — **no label required**. |
| **折断画法 (Break)** | Uniform or linearly tapering long parts shorten via thin wavy/zigzag break lines (dimension stays true full length). |
| **滚花 (`GB/T 6403.3`)** | Straight/diamond knurl drawn locally in thin solid near edge or omitted with spec callout (e.g. `网纹 m0.3`). |
| **投影简化** | Circles/arcs inclined **`≤ 30°`** to projection plane may draw as circles/arcs; flats on revolution cylinders marked by **2 crossed thin diagonals (`×`)**; minor slopes draw **small end only**; small intersections/fillets omit lines (`锐边倒圆 R0.5`). |

---

## 6. Surface Texture (`GB/T 131-2006`, equiv. ISO 1302:2002)

- **3 Basic Symbols** (`60°` unequal-leg V, tip ALWAYS points **from outside material / air side** onto contour, extension line, or leader):
  1. **Basic V (`∨`)**: Process unspecified (can mean any process).
  2. **Material-removal-required** (closed `60°` triangle + horizontal bar): Machining (车/铣/磨/钻).
  3. **Material-removal-prohibited** (`60°` V with inscribed tangent circle + bar): Cast/forged/kept as-is.
- **Mandatory rules**:
  1. **ALWAYS write `Ra` + space + value**, omit unit `μm` (e.g., `Ra 1.6`, `Ra 3.2`, `Ra 25`).
  2. **Default 16% rule** (`GB/T 10610`): add `max` explicitly if strict maximum applies (e.g., `Ra 1.6 max`).
  3. **Upper-right majority rule**: **DO NOT write legacy `"其余"`**. Write `[majority symbol] Ra 25 ( [basic V] )` or list exception symbols inside `( )`.
  4. **Text reading direction**: Same as dimensioning (head UP / head LEFT).
- **Typical roughness guide**: Precision sliding/bearing bore `Ra 0.8–1.6`; mating flange/datum face `Ra 3.2`; non-critical machined face `Ra 6.3–12.5`; raw sand-cast surface `Ra 25–50`.

---

## 7. Limits & Fits (`GB/T 1800`, Hole-Basis Preferred Fits)

On assembly drawings: fraction `φ36 H7/s6`. On part drawings: tolerance band + deviations `φ26H7(+0.021 / 0)` or `φ25g6(-0.007 / -0.020)`. Base hole **`H`** has lower deviation **`EI = 0`**.

| Fit Class | Preferred Hole-Basis | Characteristics & Typical Applications |
| :--- | :---: | :--- |
| **Clearance (间隙)** | `H7/f7` | Medium clearance: general bearings, sliding gears |
| | `H7/g6` | Small clearance: precision guides, piston/cylinder, gear pump shaft |
| | `H7/h6` | Sliding / zero-line: dowel pins, infrequently disassembled locating sleeves |
| **Transition (过渡)** | `H7/js6` | Symmetric slight interference/clearance: couplings, pulleys, rolling bearing inner rings |
| | `H7/k6` | Tighter transition: rigid centering, rolling bearing outer rings |
| | `H7/m6`, `H7/n6` | Heavy transition: impellers, shock-loaded hubs |
| **Interference (过盈)** | `H7/p6` | Light press fit: cast-iron hubs, permanent gears |
| | `H7/r6` | Medium press fit: rod bushings |
| | `H7/s6` | Heavy press fit: keyless high-torque shafts/rotors |

---

## 8. Geometric Tolerances (`GB/T 1182-2018`) — All 14 Symbols

| Category | Count | Items & Symbols | Datum Required? |
| :--- | :---: | :--- | :---: |
| **Form (形状)** | 6 | 直线度 `－`, 平面度 `▱`, 圆度 `○`, 圆柱度 `⌭`, 线轮廓度 `⌒`, 面轮廓度 `⌓` | No (profile optional) |
| **Orientation (方向)** | 3 | 平行度 `∥`, 垂直度 `⊥`, 倾斜度 `∠` | Yes |
| **Location (位置)** | 3 | 位置度 `⊕`, 同轴度 `◎`, 对称度 `⌯` | Yes |
| **Run-out (跳动)** | 2 | 圆跳动 `↗`, 全跳动 `↗↗` | Yes |

- **Feature Control Frame**: `[Symbol | (φ)Tolerance | Primary Datum | Secondary | Tertiary]`.
- **Use `φ`** whenever the tolerance zone for a **derived axis** is cylindrical (e.g., `[ ⊥ | φ0.02 | A ]`, `[ ◎ | φ0.015 | A ]`).
- **Leader arrow alignment (critical rule)**:
  - **Axis / median plane tolerance**: Arrow MUST align **collinearly** with the size dimension line (e.g., `φ26H7`).
  - **Surface / line tolerance**: Arrow touches the contour line or extension line clearly **offset** from any dimension line.
- **Datum symbol**: Filled triangle + stem + square frame with capital letter (never use **`I`, `O`, `Q`**).
