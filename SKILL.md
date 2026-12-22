---
name: engineering-drawing-gb
description: Use when solving, auditing, or rendering Chinese GB/T engineering drawing problems, including descriptive geometry, three-view projections, sections, intersections, dimensioning, threads, gears, keyways, tolerances, surface roughness, or part and assembly drawings.
---

# Engineering Drawing (GB/T National Standards)

Solve engineering drawing problems analytically and render exact, visually verified `GB/T`-compliant SVG, DXF R12, and PNG answers using the bundled pure-Python engine (`scripts/gb_draw.py`, zero third-party packages).

## Quick Reference Routing

| Problem Type | Load Before Answering |
| :--- | :--- |
| Sheet, title block, line widths, First-Angle Y signs, dimensioning, `131-2006`, `1800`, `1182-2018`, `16675.1` | [references/gb-standards-core.md](references/gb-standards-core.md) |
| Points/lines/planes, `换面法`, `辅助球面法`, cuts, intersections, missing-line audit, axonometrics | [references/descriptive-geometry-and-views.md](references/descriptive-geometry-and-views.md) |
| Sections, threads, fasteners, pins, keyways, gears, bearings, springs, error-correction | [references/mechanical-elements-and-parts.md](references/mechanical-elements-and-parts.md) |
| Render SVG/DXF/PNG answer | `python scripts/gb_draw.py` (`GBDrawing`, `ThreeViewLayout`, `change_of_plane_project`, `divide_segment_proportional`, `draw_equal_dia_tee_front`, `draw_blind_tapped_hole`, `draw_bolt_connection`, `draw_stud_connection`, `draw_shaft_keyway_section`) |

## Required 4-Step Execution Contract

1. **Classify & Check Consistency**: Load the matching reference and verify input geometry (e.g., `hole_pitch + 2*R_end == L_base`, rib clearance) before computing coordinates.
2. **Compute Analytically First**: Set 3D `(X, Y, Z)` (`+X` right, `+Y` front, `+Z` up). Apply First-Angle `ThreeViewLayout`: Top `(fx+X, ty-Y)` (**back `Y<0` UP**); Left `(ly+Y, fz+Z)` (**back `Y<0` LEFT**). Compute cuts/intersections/visibility analytically.
3. **Audit GB/T Rules**: Verify applicable rules below before rendering.
4. **Render & Visually Verify**: Run `python` with `scripts/gb_draw.py` (**zero** third-party libs: no `numpy`/`svgwrite`/`matplotlib`/`shapely`/`cairosvg`). Inspect the PNG via `read_file` for line weights, alignment, hatching, arrows, text, and overlaps.

## Critical GB/T Pitfalls

| Area | Required Rule | Common Error |
| :--- | :--- | :--- |
| **Line widths** | `GB/T 4457.4`: thick:thin = `2:1` (`0.5`/`0.25` mm A3) | Uniform stroke width |
| **Small circles** | `D ≤ 12 mm`: thin solid crosshairs (`centerlines_circle`) | Broken dash-dot array |
| **Half-section** | Thin dash-dot divider; omit view-half dashed lines; single arrow `φ` past centerline | Dashed lines on view half |
| **Longitudinal cut** | Ribs, webs, shafts, fasteners, gear teeth **NOT hatched**; thick line separates rib | Hatching ribs or teeth |
| **Threads / Studs** | Hatch crosses major-dia to **thick minor-dia**; `120°` cone un-dimensioned; stud end **flush at mating face** | Stopping at major-dia or misaligned stud |
| **Gears (end view)** | Draw thin solid `d_f` in MOOC/exam problems (omissible on production sheets) | Omitting `d_f` on exam sheets |
| **Dimensioning** | Holes `n×φD`; fillets/arcs omit `n×`; rounded end-caps omit overall length | `2×R25` or closed overall length |
| **Ra / GD&T / Fits** | `GB/T 131-2006`: `Ra XX`, no `"其余"`, **smaller `Ra` = higher precision**; `1182-2018` axis arrow collinear with `φ`; decode fits with all 4 elements | `"其余"`, inverting `Ra`, offset arrow |
| **Tangency / Transition** | Tangency removes 1 line; cast `过渡线` stops short of outline; holes need dashed lines | Seam line or full-length `过渡线` |
| **Assembly / Process** | **Single contact face/direction**; through pin holes; `R_shaft < C_hole`; drill `90°` to face | Double-face contact, blind pin hole |
| **Exam Intersections** | Equal-dia tee: outer **thick `45°`** + inner **dashed `45°`**; `45°`-pyramid `V→W→H` via miter; back-slot breaks `Z_step`/`Z=0` | Missing inner `45°`, direct `V→H` |
