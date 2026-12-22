# Descriptive Geometry, Cuts, Intersections & Views Playbook

Compiled from Ch.1, Ch.3, Ch.4 of the 105-page CUMT 《工程制图习题集》 answer key and the 97-slide exam review deck.

---

## 1. Points, Lines & Planes (Ch.1 — 正投影法基础)

### Points & Coincident Points (重影点)
- 3D point `A(X, Y, Z)` projects as: `a'(X, Z)` in Front (`V`), `a(X, Y)` in Top (`H`), `a''(Y, Z)` in Left (`W`).
- Coordinate rules: `X` left+, `Y` front+, `Z` up+ (in descriptive geometry textbook convention; in CAD `ThreeViewLayout`, `+X` right, `+Y` front, `+Z` up — verify axis orientation per problem!).
- **Coincident points visibility**: When two points coincide in one view, compare their coordinate **along the line of sight** in another view; the **larger** coordinate (closer to viewer) is visible; enclose the hidden point in parentheses: `a''(c'')`, `b'(a')`, `d(c)`.
  - Front view (`V`) looks from front (`+Y`): larger `Y` is visible.
  - Top view (`H`) looks from above (`+Z`): larger `Z` is visible.
  - Left view (`W`) looks from left (`+X` in textbook / `-X` in CAD): point closer to viewer is visible.

### 7 Straight Line Positions
| Line Type | `V` (`a'b'`) | `H` (`ab`) | `W` (`a''b''`) | True Length & Angles |
| :--- | :--- | :--- | :--- | :--- |
| **水平线 (Horizontal)** | `∥ OX` | Inclined | `∥ OY` (`a''b'' ⊥ OZ`) | **H** = TL, angles `β, γ` |
| **正平线 (Frontal)** | Inclined | `∥ OX` | `⊥ OY` (`∥ OZ` axis) | **V** = TL, angles `α, γ` |
| **侧平线 (Profile)** | `⊥ OX` | `⊥ OX` | Inclined | **W** = TL, angles `α, β` |
| **铅垂线 (Vertical)** | `⊥ OX` | **Point** | `∥ OZ` | **V & W** = TL |
| **正垂线 (⊥ V)** | **Point** | `⊥ OX` | `⊥ OZ` | **H & W** = TL |
| **侧垂线 (⊥ W)** | `∥ OX` | `∥ OX` | **Point** | **V & H** = TL |
| **一般位置直线 (Oblique)** | Inclined | Inclined | Inclined | Use **直角三角形法** |

- **Iron Rules**:
  1. **Never confuse 水平线 and 正平线**: 水平线 has constant `Z` (`a'b' ∥ OX`, TL in Top View); 正平线 has constant `Y` (`ab ∥ OX`, TL in Front View).
  2. **Whenever you see a 侧平线**, immediately use **定比性 (constant ratio)** to locate points (and double-check endpoint proximity order!).
  3. **Right-triangle method (直角三角形法)** for oblique lines:
     - True length + `α` (angle to `H`): base = `|ab|`, height = `ΔZ`.
     - True length + `β` (angle to `V`): base = `|a'b'|`, height = `ΔY`.

### 7 Plane Positions
- **平行面** (水平面 / 正平面 / 侧平面): True shape in 1 view; accumulating straight line parallel to axis in the other 2 views.
- **垂直面** (铅垂面 / 正垂面 / 侧垂面): Inclined accumulating straight line in 1 view (shows true dihedral angle); similar foreshortened polygons in the other 2 views.
- **一般位置平面**: Foreshortened polygon in all 3 views.
- **Plane membership**: To construct a point or line lying in a plane, prefer **intersecting** lines first, then **parallel** lines — **NEVER** perpendicular lines.

### Parallelism, Perpendicularity & Intersection Visibility
- **Line `∥` Plane**: Line is parallel to at least one line in the plane.
- **Plane `∥` Plane**: Two intersecting lines in plane 1 are respectively parallel to two intersecting lines in plane 2.
  - **Iron rule**: Parallelism problems use **ONLY parallel construction lines** — parallel objects never intersect!
- **Line `⊥` Plane**: Front projection `⊥` front projection of a **正平线** in the plane **AND** top projection `⊥` top projection of a **水平线** in the plane.
- **直角投影定理 (Ch.3)**: Two perpendicular lines (intersecting OR skew) project as a right angle onto a plane **iff at least one of them is parallel to that projection plane**.
- **最大斜度线 (Line of Greatest Slope, Ch.4)**: Line inside a plane perpendicular to the plane's horizontal/frontal/profile line (`对H面 ⊥ 水平线`, `对V面 ⊥ 正平线`, `对W面 ⊥ 侧平线`). Its true inclination angle (via 直角三角形法) equals the plane's true dihedral angle (`α`, `β`, `γ`), and a single line of greatest slope uniquely defines the plane.
- **一般位置线面相交 (Auxiliary Plane Method, Ch.5)**: (1) Pass a special perpendicular plane (铅垂/正垂) through the line; (2) intersect that auxiliary plane with the given plane; (3) intersect the resulting line with the given line.
- **Skew-Line + Direction + Profile-Line Recipe (`一、1`, 5 pts)**: Given skew lines `AB` (侧平线) and `CD` (正垂/铅垂线) and direction `EF`: (1) from `CD`'s accumulating point draw `∥ EF` (`2 pts`); (2) transfer intersection onto **侧平线 `AB`** strictly via **定比性** (`divide_segment_proportional()`, `2 pts` — never direct vertical drop!); (3) draw `∥ EF` in the other view (`1 pt`).
- **Planar Polygon Diagonal Completion (`一、3`, 5 pts)**: Given a known `正平线/水平线` edge (`ab ∥ OX`) in a flat polygon, connect **intersecting diagonals** from known vertices to locate every remaining vertex without perpendiculars.
- **Plane-Plane Intersection (`KL` / `MN`)**:
  1. Start from the **accumulating projection** (积聚性) — or run two line-plane intersections for two general planes.
  2. Clip strictly to the **common overlap region** (take the smaller polygon inside the overlap!).
  3. The intersection line itself is **always visible**.
  4. Resolve hidden vs. visible segments of the two planes via **coincident points**.
  5. **Dash rule**: Draw hidden edges as **fine dashed lines (`02.1`)** — **double-dash-dot (`05.1`) is NOT dashed**!

### Change-of-Plane Method (换面法, Flash Ch.6)
Keep space geometry fixed and replace one projection plane with a new plane `⊥` the retained plane. **2 Iron Laws**: (1) connector between new & retained projections is **`⊥` new axis `X₁`**; (2) **new distance to `X₁` = old distance of replaced view to old axis `OX`** (`change_of_plane_project()`).

| Goal (6 Basic Problems) | Steps | New Axis Placement |
| :--- | :---: | :--- |
| General line → **parallel** (shows TL & true angle) | `1` | `X₁ ∥` retained projection (`ab` or `a'b'`) |
| Parallel line → **perpendicular** (point view) | `1` | `X₁ ⊥` true-length projection |
| General line → **perpendicular** (point view) | `2` | `X₁ ∥ ab` → `X₂ ⊥ a₁'b₁'` |
| General plane → **perpendicular** (edge view) | `1` | `X₁ ⊥` true-length line (`水平线`/`正平线`) in plane |
| Perpendicular plane → **parallel** (true shape) | `1` | `X₁ ∥` edge-view accumulating line |
| General plane → **parallel** (true shape) | `2` | `X₁ ⊥` 水平/正平线 → `X₂ ∥` edge view |

- **Compound applications**: Point-to-line distance & skew-line distance/common perpendicular → transform one line to a **point view** (2 steps); point-to-plane distance → transform plane to an **edge view** (1 step); true shape / plane circle → transform plane to **parallel** (2 steps).

---

## 2. Planar Cuts (截交线) of Solids (Ch.3)

During construction, temporarily show removed portions with thin double-dash-dot lines (`05.1`), then erase or finalize visible/hidden edges.

- **Polyhedra (棱柱/棱锥)**: Intersection is a closed polygon; find vertices by intersecting cutting plane with lateral edges.
  - **`45°`-Rotated Regular Pyramid Cut (`二、1`, 10 pts)**: Front and back lateral edges are **侧平线** — transfer cut points **`V → W` first, then `W → 45° miter → H`** (or horizontal latitude square), **never** direct `V → H`; clean erased outer contours (`轮廓 1分`).
- **Sphere (圆球)**: Any planar cut produces a **true circle** (projects as circle, straight line, or ellipse).
- **Cylinder (圆柱)**: `⊥` axis → circle; `∥` axis → rectangle; inclined → **ellipse**.
- **Cone (圆锥) — 5 Conic Sections**:
  1. Cutting plane `⊥` axis → **Circle**.
  2. Cutting plane intersects ALL generatrices → **Ellipse**.
  3. Cutting plane `∥` 1 outline generatrix (`θ = α`) → **Parabola**.
  4. Cutting plane `∥` axis or steeper than half-cone angle (`θ > α`) → **Hyperbola**.
  5. Cutting plane passes through apex → **Triangle** (2 straight lines).

### Auxiliary-Plane Selection Matrix (Exam Rule)
| Solid | Method | Usage Split | Resulting Auxiliary Curve |
| :--- | :--- | :---: | :--- |
| **圆球 (Sphere)** | Horizontal / Frontal / Profile cutting plane | `100%` | Circle |
| **圆锥 (Cone)** | `⊥` axis (**纬圆法**, latitude circle) | **`95%`** | Circle |
| **圆锥 (Cone)** | Through apex (**素线法**, generatrix) | **`5%`** | Straight lines |
| **圆柱 (Cylinder)** | `⊥` axis (circle) or `∥` axis (rectangle) | **`50% / 50%`** | Circle or Rectangle |

### Typical Cut Grading Rubric (10 pt benchmark)
- Arc / contour cut lines: `2 pt`
- Special points (extreme, outline-transition, tangency): `4 pt`
- General intermediate points + smooth spline: `1 pt`
- Hidden (dashed) lines for holes/slots: `2 pt`
- Outline cleanup (erase cut-away edges, thicken final contours): `1 pt`

---

## 3. Intersections (相贯线) of Solids (Ch.3)

### Exact Analytical Formula (Orthogonal Vertical Cylinder `R` + Horizontal Radial Hole `r` at `Z = z₀`)
- **Front View (looking along hole axis `Y`)**: Both outer (`R_out`) and inner (`R_in`) intersection curves project to the **same circle** `X² + (Z - z₀)² = r²`.
- **Top View (looking along `Z`)**: Both curves coincide with the `R_out` and `R_in` circles; hole walls appear as **dashed lines** at `X = ±r` between inner and outer circles.
- **Left View (`Y–Z` plane)**: Exact curve (bows **inward toward the larger cylinder's axis**):
  $$|Y| = \sqrt{R^2 - r^2 + (Z - z_0)^2}, \quad Z \in [z_0 - r,\; z_0 + r]$$
  - Endpoints: `(±R, z₀ ± r)`; Inward apex: `(±√(R² - r²), z₀)`.
  - For hollow cylinder: compute **outer curve with `R_out`** (thick solid) and **inner curve with `R_in`** (dashed if unsectioned, solid if exposed).

### Special Cases & GB/T 16675.1 Simplified Arc
1. **Equal-diameter orthogonal cylinders (hollow tee, `五、2`, 6 pts)**: BOTH outer cylinders (**thick `45°` straight lines**) AND equal-diameter inner cylindrical bores (**dashed `45°` straight lines**) intersect in straight `45°` lines meeting at the axis center (`draw_equal_dia_tee_front()`).
2. **Coaxial solids of revolution**: Intersection is a **circle `⊥` common axis** (projects as a **straight line** perpendicular to axis).
3. **Simplified circular arc (`GB/T 16675.1`)**: Replace cylinder-cylinder intersection curve with a circular arc of **radius = larger cylinder radius `R`**, curving **toward the larger cylinder's axis**, centered at `(±(R + √(R² - r²)), z₀)`.
4. **Cylinder with transverse square hole**: Produces **"井"-shaped** intersecting lines where vertical planes cut the cylinder into rectangular arches and horizontal planes cut circular arcs.
5. **Cone / Frustum ∩ Arch-Prism Split (`三、1`, 10 pts)**: Break the arch-prism profile into 3 primitive zones: top semicylinder (`纬圆法`), vertical sides (hyperbolas), and flat horizontal bottom (circular arc).
6. **Common-Sphere Theorem (共切同一球面定理, Flash Ch.11)**: When two revolution surfaces (e.g., cone & cylinder) **both circumscribe/envelop the same inscribed sphere (`外切于同一球面`)**, their intersection consists of **two plane ellipses** — projecting as **straight intersecting line segments** when both axes lie parallel to the projection plane.

### Auxiliary-Sphere Method (辅助球面法, Flash Ch.11)
**3 Mandatory Conditions (同心球法)**:
1. Both intersecting surfaces are **surfaces of revolution**.
2. Their axes **intersect** (center of spheres = axis intersection point).
3. At least one axis is **parallel to a projection plane** (when **both** axes are parallel to the projection plane, intersection circles appear as straight lines there).
- **4 Special Point Types**: 极限位置点, 轮廓转向点 (flips visibility **iff it lies on the visible side of the other solid**; closer solid's contour point governs!), 曲线特征点, 结合点 (3+ solids).
- **Ruled Surfaces & Helix (Flash Ch.9)**: Cylindrical helix (`圆柱螺旋线`) is traced by a point translating uniformly parallel to an axis while rotating uniformly about it. Standard ruled surfaces: 正螺旋柱状面 (two helix directrices, generatrix `⊥` axis), 单叶双曲回转面, 柱状面, 锥状面, 双曲抛物面. *(GB helical formula note: lead `P_h = n·P`, helix angle `tan φ = P_h / (πd)`.)*

---

## 4. Missing-Line 6-Point Audit & 3rd-View Method (Ch.4 — 组合体)

Always run this **6-point checklist** on every missing-line or third-view problem:
1. **Equal-diameter straight intersection**: Two equal cylinders meeting orthogonally → straight `45°` X-lines.
2. **Coaxial revolution straight line**: Step/shoulder between coaxial cylinder/cone/sphere → horizontal/vertical line perpendicular to axis.
3. **Vertical-plane similar polygon**: Inclined plane cut (`正垂面`/`铅垂面`/`侧垂面`) → similar polygon in the other two views.
4. **Tangency eliminates 1 line**: Where a curved surface meets a flat plane **tangentially**, **NO contour line exists** — draw no line! (Adding a line at a tangent seam is a top exam deduction.)
5. **Slot / hole dashed lines**: **EVERY** cylindrical hole, pocket, or slot cut into a solid **MUST produce hidden (dashed) lines** in unsectioned views! Distinguish hemisphere vs. cone blind holes carefully.
6. **Coplanar cut elimination**: When two adjacent faces become coplanar, erase the dividing seam line.

**3rd-View Construction Flow**: Shape analysis (**形体分析法**: divide regions → match primitives → assemble overall shape) → project bounding box via `长对正 / 高平齐 / 宽相等` → project cuts & intersections → for local complex cut-away solids switch to **线面分析法 (Flash Ch.13)** (label key vertices `1', 2', 3'`; exploit accumulating projections of perpendicular lines/parallel planes and similarity of inclined planes) → run 6-point audit → verify line priorities (`粗实 > 虚 > 点画 > 细实`).

**7 Dimensioning Pitfalls (`GB/T 16675.2-1996`, Flash Ch.13)**: (1) Never dimension on cut/intersection lines; (2) group each feature's dimensions together; (3) place dims on the feature-showing view; (4) place coaxial revolution diameters on **non-circular** views; (5) small inside, large outside, no crossing; (6) align chained dims along minimal lines & avoid closed dimension chains; (7) keep dims outside contours & avoid dimensioning on dashed lines.

### Official Exam Scoring Rubric & Sectioned Back-Slot Rule (`工程图学测验`, 100 pts)
- **Back-Slot Section Breakthrough (`五、1`, 15 pts)**: When a back rectangular through-slot (`Z_slot > Z_step`, `Z_bot = 0`, half-width `w/2`) is cut in half-section (`Y = 0`), **BOTH `Z_step` and `Z = 0` break open across `[0, w/2]`** (only draw to `X = +w/2`). In full-section left view (`X = 0`), draw all **3 vertical slot-wall intersections**: outer `R_out` (`Y = -√(R_out²-(w/2)²)`), upper bore `R_up`, and lower bore `R_lo` — plus horizontal roof step to `Y_SLOT_UP`.
- **Typical Point Allocations**: 侧平线定比 `2 pt` + 连线 `1 pt`; 轮廓整理 `1 pt`; 虚线 `1–2 pt`; 相贯线每处 `2 pt`; 正等轴测每处 `3 pt` + 整理 `1 pt`; 组合体尺寸每个 `1 pt` (e.g. `四、2`, 10 pts: `78`, `R13` no `2×`, `2×φ12`, no closed overall length!).

---

## 5. Axonometric Projections (Ch.3 & Ch.4)

| Type | Axis Angles | Simplified Scales | Key Use Case |
| :--- | :--- | :---: | :--- |
| **正等轴测图 (Isometric)** | `120° / 120° / 120°` (`Z` up) | **`p = q = r = 1`** | Standard default for 3D solids (`gb_draw.iso_project`) |
| **斜二等轴测图 (Oblique Dimetric)** | `X ⊥ Z` (`90°`), `Y` at **`45°`** | **`p = r = 1, q = 0.5`** | Front-facing circles/arcs stay **true circular shape** (`gb_draw.oblique_project`) |

**"抓大放小" Construction Rules**:
1. Draw the complete outer bounding prism first.
2. **Measure true lengths ONLY parallel to the 3 axonometric axes** — NEVER measure slanted edges directly; locate endpoints by axis coordinates and connect.
3. Start every cut from the face showing its **true/characteristic shape**.
4. Circles in isometric planes become ellipses drawn via the **4-center rhombus approximation** (major axis `⊥` corresponding normal axis).
5. Check bottom slot edges, erase removed construction edges, thicken final visible outlines.
