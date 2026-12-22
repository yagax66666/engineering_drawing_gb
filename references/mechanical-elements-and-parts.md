# Mechanical Elements, Sections, Threads, Gears & Assemblies Reference

Compiled from Ch.5–Ch.7 of the 105-page CUMT workbook answer key, the 97-slide review deck, and current GB/T standards.

---

## 1. Views & Section Rules (`GB/T 17452-1998`, `GB/T 4458.6-2002`)

### View Types
- **Basic 6 views** (First-Angle): 主/俯/左/右/仰/后.
- **向视图**: Relocated basic views labeled with upright capital letter + arrow.
- **局部视图 (Local view)**: Omit wavy break line when the local feature's outer contour is **closed and complete**.
- **斜视图 (Auxiliary view)**: True shape of inclined face projected perpendicular to the face; rotate upright with `↻` rotation symbol if needed.

### Section Views (剖视图)
| Section Type | Cutting Rule & Key Restrictions |
| :--- | :--- |
| **全剖 (Full)** | Cuts completely across part; omit unnecessary hidden lines. Label omitted if cutting plane coincides with symmetry plane in standard projection. |
| **半剖 (Half)** | **Dividing line = thin dash-dot centerline (`04.1`)**. Vertical axis: **left = view, right = section**. Horizontal axis: **top = view, bottom = section**. **Omit hidden lines on view half**. Avoid if a straight outline lies on the symmetry axis (use local section instead). |
| **局部剖 (Local)** | **Boundary = thin wavy line (`01.1`)** — must NEVER coincide with an outline/centerline, cross an empty void, or extend beyond the part contour. |
| **斜剖 (Oblique)** | Inclined cutting plane; project perpendicular to plane, may rotate with symbol. |
| **阶梯剖 (Stepped)** | Parallel offset cutting planes. **4 Error Checks (Flash Ch.14)**: (1) NO bend/corner line drawn; (2) bend must NOT coincide with outline; (3) NO incomplete features; (4) incomplete feature allowed ONLY when two features share a common symmetry centerline/axis. |
| **旋转剖 (Revolved)** | Intersecting cutting planes; rotate cut features into alignment **after** cutting. Features **behind** the cutting plane keep original unrotated projection! |

### Removed & Superimposed Sections (移出断面 / 重合断面)
- **Removed section**: Thick solid contour outside the view.
- **Superimposed section**: Thin solid contour overlaid directly on the view (do not interrupt view outlines).
- **Removed section label rules (Flash Ch.14)**: symmetric removed section placed on cutting-plane trace extension (or inside view break) omits ALL labels; on extension but asymmetric omits letter; off-extension symmetric/asymmetric sections **kept in projection alignment** omit arrows (keep letters).
- **Closed-contour iron rule**: When the cutting plane passes through the **axis of a hole or recess of revolution** (or splits the section into disconnected pieces), draw the removed section as a **complete closed contour** (drawn like a section view).
- **Local enlarged view (`局部放大图`)**: Ratio refers to **actual part size** (independent of parent view scale); when sectioned, **keep hatch spacing identical** to parent view; label with Roman numerals if multiple.

### Unhatched Longitudinal Rule (`GB/T 4458.6-2002`) — TOP EXAM RULE
When a cutting plane passes **longitudinally** through their mid-plane/axis, the following are **NOT hatched**:
- **Ribs / webs (肋板、轮辐)** — separate unhatched rib from adjacent hatched walls with **continuous thick solid lines**. (Transversely cut ribs/webs ARE hatched.)
- **Solid shafts, rods, pins, bolts, studs, screws, nuts, washers, keys, balls**.
- **Spur gear teeth** (axial section — root line drawn **thick solid**!).

---

## 2. Threads (`GB/T 4459.1-1995`, `GB/T 196`, `GB/T 193`, `GB/T 197`)

### Representation Rules
| Feature | Major Dia (`d` / `D`) | Minor Dia (`d₁ ≈ 0.85d`) | Thread End | Hatching & End View |
| :--- | :---: | :---: | :---: | :--- |
| **External (外螺纹)** | **Thick solid** | **Thin solid** (extends into chamfer) | **Thick solid** | End view: minor circle **`3/4` thin arc** (gap open in any non-axis quadrant; omit chamfer circle) |
| **Internal (内螺纹, sectioned)** | **Thin solid** | **Thick solid** | **Thick solid** | **Hatching MUST cross thin major-dia and stop at thick minor-dia!** End view: major circle `3/4` thin arc (gap not centered on axis) |
| **Blind drilled hole** | Thin to `thread_depth` | Thick to `drill_depth` | Thick across hole | **Drill tip = `120°` cone** in thick lines (**do NOT dimension `120°`**!). Drill depth **excludes cone**. Dimension arrows point to **major dia `d`**. |
| **Assembled engagement (旋合)** | **Drawn as external thread!** | — | — | Only unengaged inner/outer portions follow their own rule. |

### Callout Grammar
- **Coarse metric (`M`)**: Omit pitch — `M24-5g6g` (external lowercase), `M12-6H` (internal uppercase).
- **Fine metric (`M`)**: Include pitch — `M12×1.5-6H`, `M24×2-5g6g`.
- **Trapezoidal (`Tr`)**: `Tr28×10(P5)LH` = double-start (`10/5 = 2`), lead `10`, pitch `5`, left-hand (`LH`).
- **Pipe thread (`G`)**: Non-sealing cylindrical pipe thread — **MUST use leader line** pointing to major dia, e.g. `G1/2`.

### Standard Coarse Metric Thread Table (`GB/T 196`)
| Size | `M6` | `M8` | `M10` | `M12` | `M16` | `M20` | `M24` | `M30` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Coarse Pitch `P` (mm)** | `1.0` | `1.25` | `1.5` | `1.75` | `2.0` | `2.5` | `3.0` | `3.5` |
| **Theoretical Minor `d₁`** (`d - 1.082532P`) | `4.917` | `6.647` | `8.376` | `10.106` | `13.835` | `17.294` | `20.752` | `26.211` |
| **Drawing Minor (`≈ 0.85d`)** | `5.1` | `6.8` | `8.5` | `10.2` | `13.6` | `17.0` | `20.4` | `25.5` |

*(Medium engagement length `N` and right-hand single-start are omitted by default.)*

---

## 3. Standard Fasteners & Proportional Ratios (`Ch.6–Ch.7`)

- Common standards: `GB/T 5782` hex bolt, `GB/T 899/897` double-end stud, `GB/T 68` countersunk screw, `GB/T 75` set screw, `GB/T 6170` hex nut, `GB/T 97.1` flat washer, `GB/T 93` spring washer, `GB/T 65` slotted cheese screw.
- **Assembly proportional drawing ratios** (in nominal diameter `d`):
  - Through clearance hole: **`1.1d`** (always draw **2 parallel lines** showing radial gap!).
  - Hex nut across-corners width: **`2d`** (3-face simplified front view widths **`0.5d : 1d : 0.5d`**); height `0.8d` (bolt head `0.7d`).
  - Flat washer OD: **`2.2d`** (`> 2d` nut corner width!); thickness `0.15d`.
  - Spring washer OD: **`1.5d`** (`< 2d`!); `60°` split slot width **`0.2d`**.
  - Adjacent contact parts: **opposite `45°` hatch directions** (or different spacing for 3+ touching parts).
- **Bolt Connection (螺栓连接, MOOC8) — Complete Checklist**:
  - Both connected plates have `1.1d` through clearance holes with opposite `45°` hatching; solid bolt/nut/washer **NOT hatched**.
  - Bolt shank unthreaded inside lower plate; threaded end (thin minor-dia `0.85d` running into `45°` chamfer) **terminates inside upper plate** (`~0.35t₁` above interface) and protrudes `~0.25d` above nut.
  - **Top view**: thick top/bottom plate edges, wavy left/right break lines, outer `2.2d` washer circle, `2d` regular hexagon (**vertices left-right on horizontal centerline**), major circle `d` + **`3/4` thin minor-dia arc** (open in non-axis quadrant).
- **Double-End Stud Connection (双头螺柱连接, MOOC8) — Complete Checklist**:
  - Upper thin plate (`1.1d` clearance hole) + washer (`2.2d × 0.15d`) + hex nut (`2d × 0.8d`), opposite hatching to lower thick body; **nut-end** thread termination inside upper plate.
  - **Engagement-end termination line is STRICTLY FLUSH with the mating face** (`y_interface`).
  - Engaged depth `bm` (typically steel `d`, cast iron `1.25d`–`1.5d`, aluminum `2d`) drawn as **external thread** ending with a `45°` chamfer; below it leave **`0.5d` unengaged internal thread** (thin major-dia, thick minor-dia, thick horizontal end line — **hatch crosses thin major-dia and stops at thick minor-dia!**) + **`0.5d` unthreaded drill reserve + `120°` thick drill cone**.
  - **Top view**: identical convention to bolt connection (wavy side breaks, `2.2d` washer, `2d` hex vertices left-right, `3/4` thin minor-dia arc).
- **Exam Trick Connection (MOOC12)**: Distinguish standard bolt-and-nut connections from **“用螺栓代替螺钉的螺钉连接”** (a hex-head bolt threaded directly into a tapped housing hole without a nut, functioning as a cap screw).

---

## 4. Parallel Keys & Keyways (`GB/T 1095-2003`, `GB/T 1096-2003`)

Callout example (Type A rounded ends omit `A`): `GB/T 1096 键 16×10×100`. Type B square ends: `键B16×10×100`.

| Shaft Dia `d` (mm) | Key `b × h` | Shaft Depth `t₁` | Hub Depth `t₂` | `t₁` / `t₂` Tol |
| :--- | :---: | :---: | :---: | :---: |
| **`> 12 ~ 17`** | `5 × 5` | `3.0` | `2.3` | `+0.1 / 0` |
| **`> 17 ~ 22`** | `6 × 6` | `3.5` | `2.8` | `+0.1 / 0` |
| **`> 22 ~ 30`** | `8 × 7` | `4.0` | `3.3` | `+0.2 / 0` |
| **`> 30 ~ 38`** | `10 × 8` | `5.0` | `3.3` | `+0.2 / 0` |
| **`> 38 ~ 44`** | `12 × 8` | `5.0` | `3.3` | `+0.2 / 0` |
| **`> 44 ~ 50`** | `14 × 9` | `5.5` | `3.8` | `+0.2 / 0` |
| **`> 50 ~ 58`** | `16 × 10` | `6.0` | `4.3` | `+0.2 / 0` |
| **`> 58 ~ 65`** | `18 × 11` | `7.0` | `4.4` | `+0.2 / 0` |

- **Dimensioning**: Shaft keyway depth = **`d - t₁`**; Hub keyway depth = **`d + t₂`**.
- **Typical tolerances**: Key width `h8`; shaft slot width **`N9`** (or `P9`); hub slot width **`JS9`** (or `D10`).
- **Type A Shaft Keyway & Removed Section (MOOC9)**:
  - **Front view**: draw rounded-end slot with **2 semicircular-arc centerlines** + horizontal axis centerline; dimension **end-to-end total slot length** (e.g., `38`) and **end offset** from shaft shoulder/end face (e.g., `8`); show broken solid shaft end with S-curve thin break line + partial `45°` hatch loop.
  - **Removed cross-section (`移出断面`)**: notched circle hatched `45°` (thick outer contour + notched keyway floor/walls); dimension keyway width **`b`** (e.g., `8`) and remaining shaft thickness **`d - t₁`** (e.g., `φ25` → `t₁ = 4.0` → **`21`**). Use `draw_shaft_keyway_section()`.

### Pin Connections (销连接, Flash Ch.15)
- **Cylindrical pin (`GB/T 119`)**: e.g. `A10×30` (35 steel, 28–38 HRC).
- **Taper pin (`GB/T 117`)**: e.g. `A10×60` (standard taper `1:50`).
- **Cotter pin (`GB/T 91`)**: e.g. `5×50` (anti-loosening with slotted hex nut `GB/T 6178`).
- **Uses**: positioning, joining, anti-loosening, or overload shear element. **Key exam rule (Flash Ch.17)**: locating pin holes should be **through-holes**, NOT blind holes (easy removal!).

---

## 5. Spur Gears, Bearings & Springs (`GB/T 4459.2 / .4 / .7`)

### Standard Spur Gear (`GB/T 4459.2`)
- **Formulas**: Pitch dia **`d = mz`**, Addendum dia **`d_a = m(z + 2)`**, Root dia **`d_f = m(z - 2.5)`**, Standard center distance **`a = m(z₁ + z₂)/2`**, Tooth depth `h = 2.25m`, Addendum `h_a = m`, Dedendum `h_f = 1.25m`.
- **Line types**:
  - **Addendum circle/line (`d_a`)**: **Thick solid (`01.2`)**.
  - **Pitch circle/line (`d`)**: **Thin dash-dot (`04.1`)**.
  - **Root circle/line (`d_f`)**: Axial section = **thick solid**! End view = **thin solid (`01.1`)** in **MOOC / university “补画视图 / 补漏线” exams** (always draw it explicitly on exam problems!); `GB/T 4459.2` allows omitting `d_f` in production part drawings.
  - **Bore chamfer circle (end view)**: Draw the chamfer rim as a thin solid circle **broken at the keyway slot** (MOOC9 worked check: `m=4, z=25` → `d=100`, `d_a=108`, `d_f=90`).
- **Axial section**: **Teeth are NOT hatched**; hatch only web/hub/rim below the thick root line.
- **Meshing zone (section)**: One gear's addendum line drawn **thick solid**, the other **thin dashed** (or omitted); shared **thin dash-dot** pitch line; both root lines **thick solid**; **opposite hatch directions** on mating gears.
- **6 Mandatory Part-Drawing Dimensions**: `d_a`, `d` (or shown in parameter table), keyway width `b`, hub keyway `d_bore + t₂`, bore `φ_bore` (with fit e.g. `H7`), face width `B` — plus **parameter table** (modulus `m`, teeth `z`, pressure angle `α=20°`, etc.) in upper-right corner.

### Rolling Bearings (`GB/T 4459.7`, Flash Ch.15)
- Last 2 digits = bore `d`: `00→10`, `01→12`, `02→15`, `03→17`, `≥04` → `×5` (e.g. `6305` → `25 mm`, `6202` → `15 mm`). Type code: `6` deep-groove ball (`GB/T 276`), `3` tapered roller (`GB/T 297`), `5` thrust ball (`GB/T 301`).
- **Conventional construction (`A = (D - d)/2`)**: deep-groove & thrust ball bearings draw ball dia `A/2` at `(A/2, B/2 or T/2)` with `60°` lines forming ring shoulders; tapered roller draws `15°` inclined axis with `A/2` / `A/4` taper contour.

### Helical Compression Springs (`GB/T 4459.4`, Flash Ch.15)
- Free height: `H = nt + (n₀ - 0.5)d`; mean dia `D_mid = D_out - d`. Include developed length `L` and winding direction.
- **4 Rules**: (1) draw right-hand by default, **always add `"左"` for left-hand**; (2) when active coils `> 4`, middle coils may be omitted & shortened; (3) hide structure behind spring in assemblies; (4) **fill wire cross-section solid black if drawn wire dia `≤ 2 mm`**.

---

## 6. Typical Part Drawings & Assembly Extraction (`Ch.6–Ch.7`)

- **4 Part Classes**:
  1. **轴 (Shaft)**: Horizontal main view along axis (machining orientation) + removed cross-sections for keyways/holes + undercuts (e.g. `2×1.5`), chamfers (`C1`/`C2`), center holes.
  2. **端盖 (End cover)**: Axial half/full section + end view showing bolt-circle holes (`n×φ`).
  3. **支架 (Bracket)**: Working/natural front view + rib/arm thickness via removed section or local view.
  4. **座体 (Housing/Body)**: Natural upright front view + multiple section views (stepped/half/local) + casting fillets `R2–R3`.
- **Part-Drawing Reading Checklist (MOOC10–11)**:
  - Enumerate every view by full name (e.g., `全剖视的主视图`、`移出断面`、`局部放大图`、`局部剖的主视图`、`局部剖的左视图`).
  - Undercut (`退刀槽`) callout reads **width × fillet radius × root diameter** (e.g., `4 mm`, `R0.5 mm`, `φ93 mm`).
  - **Surface roughness precision trap**: **Smaller `Ra` = higher precision / finer finish** (e.g., `Ra 1.6` is the **highest** requirement; `Ra 12.5` is the **lowest** requirement — never invert them!).
  - Stacked simplified hole callouts (e.g., `座体 0507-01`): `8×M10 ↧30 / ↧34` (thread depth `30`, drill depth `34` excluding `120°` cone); `4×φ11 / ⌴φ30` (4 through holes `φ11` with `φ30` spotface/counterbore).
- **Assembly Drawing Reading — MOOC Full-Score Template (铣刀头 23-pt rubric)**:
  1. **Counts & Expression**: State total part types (`9`), standard part types (`3`), **`2` section views + `1` single-part directional view** (`A-A` 旋转剖 for main assembly axis/keys/screws/bearings; 局部剖 for housing + **拆卸画法** to avoid occlusion; single-part directional view `件6 B向视图` isolating mounting-flange geometry).
  2. **Special Drawing Conventions**: Explicitly identify **假想画法** (`05.1` thin double-dash-dot for mating pulley/cutter), **拆卸画法** (removed cover/bolt hiding inner detail), and **简化画法**.
  3. **Connections, Materials & Functions**: Name fasteners & trick connections (e.g., “**用螺栓代替螺钉的螺钉连接**”), material grades (e.g., `35` 号钢, `毛毡圈`), and roles (调节轴承间隙 / 密封).
  4. **4 Dimension Categories**: **总体尺寸** (envelope, e.g. `407`), **安装尺寸** (mounting, e.g. `155`), **性能规格尺寸** (e.g. `115±0.10`, may double as installation), and **装配尺寸** (fits, e.g. `φ80H8/f8`).
  5. **4-Element Fit Decoding Template**: For `φ28H8/f8` state ALL 4 parts: **基本尺寸** (`28`) + **基准制** (`基孔制`) + **配合性质** (`间隙配合`) + **孔/轴公差带代号** (`孔 H8`, `轴 f8`).
  6. **Item Callouts & BOM**: Leader dot on solid / arrow on edge, horizontal underline with upright item number aligned without crossing + bottom-up **BOM table (`GB/T 10609.2`)**.
- **Part Extraction (拆画零件图, e.g. `座体 0507-01`)**: Restore complete views (e.g., `A-A` revolved section + `B-B` local section), un-simplify omitted fillets/chamfers/undercuts, keep assembly-given fit dimensions unchanged, add full manufacturing dimensions, GD&T, surface roughness, and standard or university simplified title block (`style="student"`).
- **Item Callout 7 Rules (Flash Ch.17)**: (1) number outside contour on underline/circle; (2) dot on solid / arrow on edge; (3) never cross leaders; (4) at most **1 bend** per leader; (5) common leader allowed for fastener group; (6) **1 unique number per part type**; (7) align horizontally/vertically in clockwise/counter-clockwise order.

### Part & Assembly Manufacturability Error-Correction Rules (Flash Ch.16–17)
- **Part Manufacturability (Ch.16)**: Casting draft (`拔模斜度`) & uniform wall thickness; matching cast fillets + **thin transition lines stopping short of outline** (`≥ 60°` filleted ends, `< 45°` straight ends); thread/grinding undercuts (`退刀槽`/`砂轮越程槽`); coplanar machined bosses (`凸台`) to minimize machining passes; **drill entry face strictly `90°` to drill axis** (prevent drill walk); hole-basis preferred & **hole tolerance 1 grade looser than shaft** (e.g. `H7/g6`).
- **Assembly Error-Correction Iron Rules (Ch.17)**:
  1. **Single contact face per direction**: Two mating parts contact on **ONE face** in any axial/vertical direction (`a₁ > a₂`, never simultaneous double-face contact!).
  2. **Clearance line rule**: Contact surfaces = **1 thick line**; non-contact clearance surfaces = **2 parallel lines**.
  3. **Fastener & wrench clearance**: Leave wrench swing space & bolt insertion/removal clearance; enclosed cavities add hand-hole or switch to **double-end stud**; `1.1d` through hole + flat/recessed boss under bolt head/nut.
  4. **Locating pins**: Use **through-holes**, NOT blind holes.
  5. **Bearing locking & anti-loosening**: Lock via shaft shoulder, snap ring, end plate, sleeve, or locknut + tab washer; anti-loosening via double nut, spring washer, **cotter pin + slotted nut**, or lock plate.
  6. **Shaft-to-hole corner clearance**: Ensure mating shaft fillet clears hole chamfer (standard good practice: `R_shaft < C_hole` or relief groove) so shoulder seats flush.
