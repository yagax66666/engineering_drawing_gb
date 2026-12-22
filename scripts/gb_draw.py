#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.0
"""
Pure-Python GB/T Engineering Drawing Vector (SVG), CAD (DXF R12), and PNG Engine.
Zero third-party dependencies — uses Python 3 standard library only.

Coordinate System:
  - Millimeters (mm), true physical scale (e.g. A3 landscape: 420 x 297 mm).
  - Origin (0, 0) at bottom-left of sheet; +X right, +Y UP.
  - SVG output transforms Y -> sheet_h - Y automatically.
  - DXF R12 output preserves +Y UP natively.

Compliant with:
  - GB/T 14689-2008 (Sheet sizes & margins)
  - GB/T 10609.1-2008 (Title block 180x56 standard / 180x40 compact / 140x32 student)
  - GB/T 17450-1998 & GB/T 4457.4-2002 (Line types, 2:1 thick:thin width ratio)
  - GB/T 17451-1998 & GB/T 4458.1-2002 (First-Angle projection layout)
  - GB/T 4458.4-2003 (Dimensioning, arrows, text orientation)
  - GB/T 4458.6-2002 (Hatching, sections)
  - GB/T 4459.1-1995 (Thread convention, 120 deg drill cone)
  - GB/T 131-2006 (Surface texture symbols, NO legacy '其余')
  - GB/T 1182-2018 (GD&T feature control frames & datum symbols)
  - GB/T 16675.1 (Simplified cylinder-cylinder intersection arcs)
"""

from __future__ import annotations

import math
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Tuple
from xml.sax.saxutils import escape

Point = Tuple[float, float]

# GB/T 14689-2008 Sheet Sizes (width, height in mm, landscape default except A4)
SHEET_SIZES = {
    "A0": (1189.0, 841.0),
    "A1": (841.0, 594.0),
    "A2": (594.0, 420.0),
    "A3": (420.0, 297.0),
    "A4": (210.0, 297.0),
    "A4L": (297.0, 210.0),
}

# Margins: (a_binding_left, c_binding_other, e_no_binding_all)
SHEET_MARGINS = {
    "A0": (25.0, 10.0, 20.0),
    "A1": (25.0, 10.0, 20.0),
    "A2": (25.0, 10.0, 10.0),
    "A3": (25.0, 5.0, 10.0),
    "A4": (25.0, 5.0, 10.0),
    "A4L": (25.0, 5.0, 10.0),
}

FONT_STACK = "'FangSong', 'SimSun', 'Microsoft YaHei', sans-serif"

# DXF ACI color / linetype mapping per GB style
DXF_LAYER_DEFS = {
    "THICK": ("CONTINUOUS", 7),
    "THIN": ("CONTINUOUS", 8),
    "DASHED": ("DASHED", 5),
    "CENTER": ("CENTER", 1),
    "PHANTOM": ("PHANTOM", 6),
    "WAVY": ("CONTINUOUS", 3),
    "DIM": ("CONTINUOUS", 2),
    "HATCH": ("CONTINUOUS", 8),
    "TEXT": ("CONTINUOUS", 7),
    "FRAME": ("CONTINUOUS", 7),
}


def _rot(pt: Point, angle_rad: float) -> Point:
    c, s = math.cos(angle_rad), math.sin(angle_rad)
    return (pt[0] * c - pt[1] * s, pt[0] * s + pt[1] * c)


def _dist(p1: Point, p2: Point) -> float:
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])


def _fmt(v: float) -> str:
    return f"{v:.3f}".rstrip("0").rstrip(".") or "0"


def _subdivide_dash_pattern(
    length: float, pattern: Sequence[float]
) -> List[Tuple[float, float]]:
    """
    Generate symmetric (start, end) dash intervals along [0, length]
    guaranteeing the segment starts and ends with a dash (for GB/T centerlines
    and dashed lines). pattern = [dash, gap, dot, gap, ...].
    """
    if length <= 1e-6:
        return []
    dash0 = pattern[0]
    if length <= dash0 * 1.15:
        return [(0.0, length)]

    period = sum(pattern)
    # Try scaling pattern if segment is too short for one full cycle + trailing dash
    scale = 1.0
    if length < period + dash0:
        scale = max(0.32, length / (period + dash0 + 0.1))

    pat = [p * scale for p in pattern]
    p_sum = sum(pat)
    n_cycles = max(1, int(round((length - pat[0]) / p_sum)))
    total_nom = n_cycles * p_sum + pat[0]
    adj = length / total_nom

    intervals: List[Tuple[float, float]] = []
    pos = 0.0
    for _ in range(n_cycles):
        for idx, seg in enumerate(pat):
            seg_len = seg * adj
            if idx % 2 == 0:
                intervals.append((pos, min(length, pos + seg_len)))
            pos += seg_len
    intervals.append((pos, length))
    return intervals


def hatch_polygon_segments(
    outer_pts: Sequence[Point],
    holes: Optional[Sequence[Sequence[Point]]] = None,
    spacing: float = 3.0,
    angle_deg: float = 45.0,
    phase_offset: float = 0.0,
) -> List[Tuple[Point, Point]]:
    """
    Exact pure-Python scanline hatching with half-open edge interval rule.
    Supports arbitrary concave outer polygons and any number of hole loops.
    Returns list of ((x1, y1), (x2, y2)) clipped segments in math coords.
    """
    rad = math.radians(-angle_deg)
    inv_rad = math.radians(angle_deg)

    loops: List[List[Point]] = [[_rot(p, rad) for p in outer_pts]]
    if holes:
        for h in holes:
            if len(h) >= 3:
                loops.append([_rot(p, rad) for p in h])

    ys = [p[1] for p in loops[0]]
    ymin, ymax = min(ys), max(ys)
    if ymax - ymin < 1e-6 or spacing <= 1e-6:
        return []

    k_start = math.floor((ymin - phase_offset) / spacing)
    k_end = math.ceil((ymax - phase_offset) / spacing)

    segments: List[Tuple[Point, Point]] = []
    for k in range(k_start, k_end + 1):
        y = phase_offset + (k + 0.5) * spacing
        if y <= ymin + 1e-7 or y >= ymax - 1e-7:
            continue
        xs: List[float] = []
        for loop in loops:
            n = len(loop)
            for i in range(n):
                x1, y1 = loop[i]
                x2, y2 = loop[(i + 1) % n]
                # Half-open interval prevents double-counting vertices
                if (y1 <= y < y2) or (y2 <= y < y1):
                    t = (y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            xa, xb = xs[i], xs[i + 1]
            if xb - xa > 0.05:
                segments.append((_rot((xa, y), inv_rad), _rot((xb, y), inv_rad)))
    return segments


class GBDrawing:
    """Pure-Python GB/T mechanical drawing canvas exporting SVG, DXF R12, and PNG."""

    def __init__(
        self,
        sheet: str = "A3",
        base_width: float = 0.5,
        landscape: Optional[bool] = None,
    ):
        key = sheet.upper()
        if key not in SHEET_SIZES:
            raise ValueError(f"Unknown sheet '{sheet}'. Choose from {list(SHEET_SIZES)}.")
        w, h = SHEET_SIZES[key]
        if landscape is True and w < h:
            w, h = h, w
        elif landscape is False and w > h:
            w, h = h, w

        self.sheet_name = key
        self.width = w
        self.height = h
        self.d = float(base_width)  # thick line width (e.g. 0.5 or 0.7 mm)
        self.thin_d = self.d / 2.0  # strict 2:1 ratio per GB/T 4457.4-2002
        self.scale_k = self.d / 0.5

        self.frame_box: Tuple[float, float, float, float] = (0.0, 0.0, w, h)
        self._svg_elems: List[str] = []
        self._dxf_entities: List[str] = []

    def _sy(self, y: float) -> float:
        return self.height - y

    def _stroke_attrs(self, style: str, width_override: Optional[float] = None) -> str:
        if style == "thick":
            sw = width_override if width_override is not None else self.d
            return (
                f'stroke="#000" stroke-width="{_fmt(sw)}" fill="none" '
                f'stroke-linecap="round" stroke-linejoin="round"'
            )
        if style in ("thin", "dim", "hatch", "wavy"):
            sw = width_override if width_override is not None else self.thin_d
            if style == "hatch":
                sw = width_override if width_override is not None else self.thin_d * 0.85
            return (
                f'stroke="#000" stroke-width="{_fmt(sw)}" fill="none" '
                f'stroke-linecap="round" stroke-linejoin="round"'
            )
        if style == "dashed":
            sw = width_override if width_override is not None else self.thin_d
            da = f"{_fmt(3.5 * self.scale_k)},{_fmt(1.1 * self.scale_k)}"
            return (
                f'stroke="#000" stroke-width="{_fmt(sw)}" fill="none" '
                f'stroke-dasharray="{da}" stroke-linecap="butt"'
            )
        if style in ("center", "phantom"):
            sw = width_override if width_override is not None else self.thin_d
            return (
                f'stroke="#000" stroke-width="{_fmt(sw)}" fill="none" '
                f'stroke-linecap="round"'
            )
        raise ValueError(f"Unknown line style '{style}'")

    def _dxf_layer(self, style: str) -> str:
        return style.upper() if style.upper() in DXF_LAYER_DEFS else "THIN"

    def _dxf_line(self, p1: Point, p2: Point, layer: str) -> None:
        self._dxf_entities.append(
            f"0\nLINE\n8\n{layer}\n"
            f"10\n{p1[0]:.4f}\n20\n{p1[1]:.4f}\n"
            f"11\n{p2[0]:.4f}\n21\n{p2[1]:.4f}\n"
        )

    def _dxf_circle(self, cx: float, cy: float, r: float, layer: str) -> None:
        self._dxf_entities.append(
            f"0\nCIRCLE\n8\n{layer}\n"
            f"10\n{cx:.4f}\n20\n{cy:.4f}\n40\n{r:.4f}\n"
        )

    def _dxf_arc(self, cx: float, cy: float, r: float, a0: float, a1: float, layer: str) -> None:
        self._dxf_entities.append(
            f"0\nARC\n8\n{layer}\n"
            f"10\n{cx:.4f}\n20\n{cy:.4f}\n40\n{r:.4f}\n"
            f"50\n{a0:.4f}\n51\n{a1:.4f}\n"
        )

    def _dxf_text(self, x: float, y: float, text: str, h: float, angle: float = 0.0) -> None:
        clean = text.replace("\n", " ")
        self._dxf_entities.append(
            f"0\nTEXT\n8\nTEXT\n"
            f"10\n{x:.4f}\n20\n{y:.4f}\n40\n{h:.4f}\n"
            f"50\n{angle:.4f}\n1\n{clean}\n"
        )

    # ------------------------------------------------------------------
    # Primitives
    # ------------------------------------------------------------------
    def line(
        self,
        p1: Point,
        p2: Point,
        style: str = "thick",
        width: Optional[float] = None,
        layer: Optional[str] = None,
    ) -> None:
        dxf_lyr = layer or self._dxf_layer(style)
        if style in ("center", "phantom"):
            dist = _dist(p1, p2)
            if dist < 1e-6:
                return
            ux, uy = (p2[0] - p1[0]) / dist, (p2[1] - p1[1]) / dist
            s = self.scale_k
            pat = (
                [12.0 * s, 1.8 * s, 0.7 * s, 1.8 * s]
                if style == "center"
                else [12.0 * s, 1.6 * s, 0.7 * s, 1.6 * s, 0.7 * s, 1.6 * s]
            )
            intervals = _subdivide_dash_pattern(dist, pat)
            attrs = self._stroke_attrs(style, width)
            parts = []
            for t0, t1 in intervals:
                x0, y0 = p1[0] + ux * t0, p1[1] + uy * t0
                x1, y1 = p1[0] + ux * t1, p1[1] + uy * t1
                parts.append(f"M {_fmt(x0)} {_fmt(self._sy(y0))} L {_fmt(x1)} {_fmt(self._sy(y1))}")
            self._svg_elems.append(f'<path d="{" ".join(parts)}" {attrs}/>')
            self._dxf_line(p1, p2, dxf_lyr)
            return

        attrs = self._stroke_attrs(style, width)
        self._svg_elems.append(
            f'<line x1="{_fmt(p1[0])}" y1="{_fmt(self._sy(p1[1]))}" '
            f'x2="{_fmt(p2[0])}" y2="{_fmt(self._sy(p2[1]))}" {attrs}/>'
        )
        self._dxf_line(p1, p2, dxf_lyr)

    def polyline(
        self,
        pts: Sequence[Point],
        style: str = "thick",
        closed: bool = False,
        fill: Optional[str] = None,
        width: Optional[float] = None,
    ) -> None:
        if len(pts) < 2:
            return
        d_pts = " ".join(f"{_fmt(x)},{_fmt(self._sy(y))}" for x, y in pts)
        attrs = self._stroke_attrs(style, width)
        if fill is not None:
            attrs = attrs.replace('fill="none"', f'fill="{fill}"')
        tag = "polygon" if closed else "polyline"
        self._svg_elems.append(f'<{tag} points="{d_pts}" {attrs}/>')
        lyr = self._dxf_layer(style)
        n = len(pts) if closed else len(pts) - 1
        for i in range(n):
            self._dxf_line(pts[i], pts[(i + 1) % len(pts)], lyr)

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        style: str = "thick",
        fill: Optional[str] = None,
    ) -> None:
        self.polyline(
            [(x, y), (x + w, y), (x + w, y + h), (x, y + h)],
            style=style,
            closed=True,
            fill=fill,
        )

    def circle(
        self,
        cx: float,
        cy: float,
        r: float,
        style: str = "thick",
        fill: Optional[str] = None,
    ) -> None:
        if style == "center":
            circ = 2.0 * math.pi * r
            s = self.scale_k
            pat = [10.0 * s, 1.8 * s, 0.7 * s, 1.8 * s]
            n_cycles = max(4, int(round(circ / sum(pat))))
            scale_adj = circ / (n_cycles * sum(pat))
            pat_deg = [(p * scale_adj / r) * (180.0 / math.pi) for p in pat]
            ang = -pat_deg[0] / 2.0
            for _ in range(n_cycles):
                for idx, da in enumerate(pat_deg):
                    if idx % 2 == 0:
                        self.arc(cx, cy, r, ang, ang + da, style="thin")
                    ang += da
            return

        attrs = self._stroke_attrs(style)
        if fill is not None:
            attrs = attrs.replace('fill="none"', f'fill="{fill}"')
        self._svg_elems.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(self._sy(cy))}" r="{_fmt(r)}" {attrs}/>'
        )
        self._dxf_circle(cx, cy, r, self._dxf_layer(style))

    def arc(
        self,
        cx: float,
        cy: float,
        r: float,
        start_deg: float,
        end_deg: float,
        style: str = "thick",
        width: Optional[float] = None,
    ) -> None:
        """Draw circular arc counter-clockwise from start_deg to end_deg (math coords)."""
        delta = end_deg - start_deg
        if abs(delta) >= 359.999:
            self.circle(cx, cy, r, style=style)
            return
        if abs(delta) < 1e-4:
            return
        sr, er = math.radians(start_deg), math.radians(end_deg)
        p0 = (cx + r * math.cos(sr), cy + r * math.sin(sr))
        p1 = (cx + r * math.cos(er), cy + r * math.sin(er))
        # In math coords (+Y up), positive delta is CCW -> SVG sweep-flag = 0
        sweep_flag = 0 if delta > 0 else 1
        large_arc = 1 if abs(delta) > 180.0 else 0
        attrs = self._stroke_attrs(style, width)
        self._svg_elems.append(
            f'<path d="M {_fmt(p0[0])} {_fmt(self._sy(p0[1]))} '
            f'A {_fmt(r)} {_fmt(r)} 0 {large_arc} {sweep_flag} '
            f'{_fmt(p1[0])} {_fmt(self._sy(p1[1]))}" {attrs}/>'
        )
        a0, a1 = (start_deg, end_deg) if delta > 0 else (end_deg, start_deg)
        self._dxf_arc(cx, cy, r, a0 % 360.0, a1 % 360.0, self._dxf_layer(style))

    def ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        rot_deg: float = 0.0,
        style: str = "thick",
    ) -> None:
        attrs = self._stroke_attrs(style)
        tr = f' transform="rotate({_fmt(-rot_deg)} {_fmt(cx)} {_fmt(self._sy(cy))})"' if abs(rot_deg) > 1e-3 else ""
        self._svg_elems.append(
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(self._sy(cy))}" rx="{_fmt(rx)}" ry="{_fmt(ry)}"{tr} {attrs}/>'
        )
        # Approximate in DXF R12 as 64-segment polyline
        n = 64
        rr = math.radians(rot_deg)
        pts = [
            (cx + _rot((rx * math.cos(2 * math.pi * i / n), ry * math.sin(2 * math.pi * i / n)), rr)[0],
             cy + _rot((rx * math.cos(2 * math.pi * i / n), ry * math.sin(2 * math.pi * i / n)), rr)[1])
            for i in range(n)
        ]
        lyr = self._dxf_layer(style)
        for i in range(n):
            self._dxf_line(pts[i], pts[(i + 1) % n], lyr)

    def wavy_line(self, p1: Point, p2: Point, amplitude: float = 0.85, freq: float = 0.22) -> None:
        """Thin freehand wavy break line (波浪线, GB/T 4457.4-2002)."""
        dist = _dist(p1, p2)
        if dist < 1e-4:
            return
        ux, uy = (p2[0] - p1[0]) / dist, (p2[1] - p1[1]) / dist
        nx, ny = -uy, ux
        steps = max(12, int(dist * 3))
        pts: List[Point] = []
        for i in range(steps + 1):
            t = i / steps
            s = t * dist
            # Taper smoothly to endpoints
            env = math.sin(math.pi * t) ** 0.35 if 0 < t < 1 else 0.0
            off = amplitude * env * math.sin(2 * math.pi * freq * s + 0.4 * math.sin(freq * s * 1.7))
            pts.append((p1[0] + ux * s + nx * off, p1[1] + uy * s + ny * off))
        self.polyline(pts, style="wavy")

    def text(
        self,
        x: float,
        y: float,
        label: str,
        size: float = 3.5,
        anchor: str = "middle",
        rot_deg: float = 0.0,
        baseline: str = "alphabetic",
        bold: bool = False,
        italic: bool = False,
        bg_pad: float = 0.0,
    ) -> None:
        sx, sy = x, self._sy(y)
        if bg_pad > 0.0 and label:
            est_w = sum(size * (0.98 if ord(ch) > 127 else 0.58) for ch in label) + 2 * bg_pad
            if anchor == "middle":
                bx = x - est_w / 2.0
            elif anchor == "end":
                bx = x - est_w
            else:
                bx = x - bg_pad
            by = sy - size * 0.85 - bg_pad
            self._svg_elems.append(
                f'<rect x="{_fmt(bx)}" y="{_fmt(by)}" width="{_fmt(est_w)}" '
                f'height="{_fmt(size * 1.15 + 2 * bg_pad)}" fill="#fff" stroke="none"/>'
            )

        tr = f' transform="rotate({_fmt(-rot_deg)} {_fmt(sx)} {_fmt(sy)})"' if abs(rot_deg) > 1e-3 else ""
        fw = ' font-weight="bold"' if bold else ""
        fs = ' font-style="italic"' if italic else ""
        db = f' dominant-baseline="{baseline}"' if baseline != "alphabetic" else ""
        self._svg_elems.append(
            f'<text x="{_fmt(sx)}" y="{_fmt(sy)}" font-family="{FONT_STACK}" '
            f'font-size="{_fmt(size)}" text-anchor="{anchor}" fill="#000"{fw}{fs}{db}{tr}>'
            f'{escape(label)}</text>'
        )
        self._dxf_text(x, y, label, size, rot_deg)

    def centerlines_circle(
        self, cx: float, cy: float, r: float, overhang: float = 3.0
    ) -> None:
        """
        GB/T 4457.4-2002 circle centerlines:
        - D <= 12 mm -> thin solid crosshairs (avoids broken tiny dashes).
        - D > 12 mm -> thin dash-dot lines with LONG DASHES crossing at center.
        """
        ext = r + overhang
        if 2.0 * r <= 12.0:
            self.line((cx - ext, cy), (cx + ext, cy), style="thin", layer="CENTER")
            self.line((cx, cy - ext), (cx, cy + ext), style="thin", layer="CENTER")
            return

        # Guarantee symmetric long dash centered at (cx, cy)
        s = self.scale_k
        half_c = min(ext * 0.55, 6.0 * s)
        gap = 1.6 * s
        dot = 0.7 * s
        dash = 10.0 * s
        for dx, dy in ((1.0, 0.0), (0.0, 1.0)):
            # Central crossing dash
            self.line(
                (cx - dx * half_c, cy - dy * half_c),
                (cx + dx * half_c, cy + dy * half_c),
                style="thin",
                layer="CENTER",
            )
            for sign in (-1.0, 1.0):
                pos = half_c
                while pos + gap < ext:
                    pos += gap
                    if pos + dot >= ext:
                        break
                    self.line(
                        (cx + sign * dx * pos, cy + sign * dy * pos),
                        (cx + sign * dx * (pos + dot), cy + sign * dy * (pos + dot)),
                        style="thin",
                        layer="CENTER",
                    )
                    pos += dot + gap
                    if pos >= ext:
                        break
                    end_p = min(ext, pos + dash)
                    self.line(
                        (cx + sign * dx * pos, cy + sign * dy * pos),
                        (cx + sign * dx * end_p, cy + sign * dy * end_p),
                        style="thin",
                        layer="CENTER",
                    )
                    pos = end_p

    def hatch_polygon(
        self,
        outer_pts: Sequence[Point],
        holes: Optional[Sequence[Sequence[Point]]] = None,
        spacing: float = 3.0,
        angle_deg: float = 45.0,
        phase_offset: float = 0.0,
    ) -> None:
        """Render exact GB/T 4458.6-2002 hatching clipped to polygon minus holes."""
        segs = hatch_polygon_segments(
            outer_pts, holes=holes, spacing=spacing, angle_deg=angle_deg, phase_offset=phase_offset
        )
        for p1, p2 in segs:
            self.line(p1, p2, style="hatch", layer="HATCH")

    # ------------------------------------------------------------------
    # Sheet Frame & GB/T 10609.1-2008 Title Block
    # ------------------------------------------------------------------
    def draw_frame(self, binding: bool = True) -> Tuple[float, float, float, float]:
        """Draw sheet border, thick frame, and 4 centering marks (GB/T 14689-2008)."""
        a, c, e = SHEET_MARGINS[self.sheet_name]
        if binding:
            x0, y0, x1, y1 = a, c, self.width - c, self.height - c
        else:
            x0, y0, x1, y1 = e, e, self.width - e, self.height - e
        self.frame_box = (x0, y0, x1, y1)

        # Light sheet boundary
        self.rect(0, 0, self.width, self.height, style="thin", fill="#fff")
        # Thick inner drawing frame
        self.rect(x0, y0, x1 - x0, y1 - y0, style="thick")

        # 4 centering marks (extend 5 mm inward from sheet edge past frame)
        mx, my = self.width / 2.0, self.height / 2.0
        self.line((mx, y0 - 5.0), (mx, y0 + 5.0), style="thick")
        self.line((mx, y1 + 5.0), (mx, y1 - 5.0), style="thick")
        self.line((0.0 if binding else x0 - 5.0, my), (x0 + 5.0, my), style="thick")
        self.line((x1 + 5.0, my), (x1 - 5.0, my), style="thick")
        return self.frame_box

    def draw_title_block(
        self,
        title: str,
        drawing_no: str,
        scale: str = "1:1",
        material: str = "",
        unit: str = "GB/T 标准答案",
        author: str = "制图",
        reviewer: str = "审核",
        date: str = "2026-12",
        weight: str = "",
        sheet_idx: str = "共1张 第1张",
        compact: bool = False,
        style: Optional[str] = None,
        qty: Optional[str] = None,
    ) -> Tuple[float, float, float, float]:
        """Draw GB/T 10609.1-2008 title block (180x56 standard, 180x40 compact, or 140x32 student)."""
        _, fy0, fx1, _ = self.frame_box
        if style == "student":
            tw, th = 140.0, 32.0
            tx0, ty0 = fx1 - tw, fy0
            self.rect(tx0, ty0, tw, th, style="thick", fill="#fff")
            x_mid = tx0 + 72.0
            x_r = tx0 + 104.0
            self.line((x_mid, ty0), (x_mid, ty0 + th), style="thick")
            self.line((tx0, ty0 + 18.0), (fx1, ty0 + 18.0), style="thin")
            # Left bottom 3 rows: 制图 / 描图 / 审核 (6 mm each)
            for yy in (ty0 + 6.0, ty0 + 12.0):
                self.line((tx0, yy), (x_mid, yy), style="thin")
            for cx in (tx0 + 16.0, tx0 + 44.0):
                self.line((cx, ty0), (cx, ty0 + 18.0), style="thin")
            for r_idx, (role, nm, dt) in enumerate((("审核", reviewer, date), ("描图", "", ""), ("制图", author, date))):
                cy_t = ty0 + r_idx * 6.0 + 1.9
                self.text(tx0 + 8.0, cy_t, role, size=2.7)
                if nm:
                    self.text(tx0 + 30.0, cy_t, nm, size=2.5)
                if dt:
                    self.text(tx0 + 58.0, cy_t, dt, size=2.2)
            # Left top: part name
            self.text(tx0 + 36.0, ty0 + 23.0, title, size=5.4, bold=True)
            # Right middle column: 比例 / 件数 / 重量
            self.line((x_r, ty0 + 12.0), (x_r, ty0 + th), style="thin")
            self.line((tx0 + 86.0, ty0 + 12.0), (tx0 + 86.0, ty0 + th), style="thin")
            self.line((x_mid, ty0 + 25.0), (x_r, ty0 + 25.0), style="thin")
            self.line((x_mid, ty0 + 12.0), (fx1, ty0 + 12.0), style="thin")
            self.text(tx0 + 79.0, ty0 + 27.2, "比例", size=2.5)
            self.text(tx0 + 95.0, ty0 + 27.2, scale, size=3.0, bold=True)
            self.text(tx0 + 79.0, ty0 + 20.2, "件数", size=2.5)
            self.text(tx0 + 95.0, ty0 + 20.2, qty if qty is not None else (sheet_idx if len(sheet_idx) <= 4 else "1"), size=2.8)
            self.text(tx0 + 79.0, ty0 + 13.8, "重量", size=2.5)
            self.text(tx0 + 95.0, ty0 + 13.8, weight or "—", size=2.5)
            # Right far box: drawing number + material
            self.line((tx0 + 118.0, ty0 + 12.0), (tx0 + 118.0, ty0 + 18.0), style="thin")
            self.text((x_r + fx1) / 2.0, ty0 + 23.2, drawing_no, size=4.0, bold=True)
            self.text(tx0 + 111.0, ty0 + 13.8, "材料", size=2.5)
            self.text((tx0 + 118.0 + fx1) / 2.0, ty0 + 13.8, material or "—", size=2.8, bold=True)
            # Right bottom: unit / school name
            self.text((x_mid + fx1) / 2.0, ty0 + 4.3, unit, size=4.2, bold=True)
            return (tx0, ty0, fx1, ty0 + th)

        if style == "compact":
            compact = True

        tw = 180.0
        th = 40.0 if compact else 56.0
        tx0, ty0 = fx1 - tw, fy0
        self.rect(tx0, ty0, tw, th, style="thick", fill="#fff")

        # Right 92 mm = material / scale / name & drawing no zone
        # Left 88 mm = change / signature zone
        x_mid = tx0 + 88.0
        self.line((x_mid, ty0), (x_mid, ty0 + th), style="thick")

        row_h = th / 8.0 if not compact else th / 5.0
        if not compact:
            # 8 rows of 7 mm each on left (change zone top 4 rows, sign zone bottom 4 rows)
            for i in range(1, 8):
                yy = ty0 + i * row_h
                self.line((tx0, yy), (x_mid, yy), style="thin")
            self.line((tx0, ty0 + 4 * row_h), (x_mid, ty0 + 4 * row_h), style="thick")

            # Change zone columns (width 88: 12,12,16,24,14,10)
            cx_cols = [tx0 + 12, tx0 + 24, tx0 + 40, tx0 + 64, tx0 + 78]
            for cx in cx_cols:
                self.line((cx, ty0 + 4 * row_h), (cx, ty0 + th), style="thin")
            headers = [("标记", 6), ("处数", 18), ("分区", 32), ("更改文件号", 52), ("签名", 71), ("年 月 日", 83)]
            for lbl, dx in headers:
                self.text(tx0 + dx, ty0 + 4.35 * row_h, lbl, size=2.4)

            # Signature zone columns (width 88: 16, 20, 16, 16, 20)
            sx_cols = [tx0 + 16, tx0 + 36, tx0 + 52, tx0 + 68]
            for cx in sx_cols:
                self.line((cx, ty0), (cx, ty0 + 4 * row_h), style="thin")
            sign_rows = [
                (3, "设计", author, date),
                (2, "制图", author, date),
                (1, "审核", reviewer, date),
                (0, "批准", "", ""),
            ]
            for r_idx, role, name, dt in sign_rows:
                cy_txt = ty0 + (r_idx + 0.35) * row_h
                self.text(tx0 + 8, cy_txt, role, size=2.7)
                if name:
                    self.text(tx0 + 26, cy_txt, name, size=2.6)
                if dt:
                    self.text(tx0 + 78, cy_txt, dt, size=2.2)

            # Right zone (x_mid .. fx1, width 92)
            # Bottom 32 mm split: top-left material (50x24 -> wait: simple clear GB layout)
            self.line((x_mid, ty0 + 28.0), (fx1, ty0 + 28.0), style="thick")
            self.line((x_mid, ty0 + 42.0), (fx1, ty0 + 42.0), style="thin")
            self.line((x_mid + 50.0, ty0 + 28.0), (x_mid + 50.0, ty0 + th), style="thin")
            self.line((x_mid, ty0 + 14.0), (fx1, ty0 + 14.0), style="thin")
            self.line((x_mid + 44.0, ty0), (x_mid + 44.0, ty0 + 14.0), style="thin")

            # Material
            self.text(x_mid + 25.0, ty0 + 49.0, "材 料", size=2.6)
            self.text(x_mid + 25.0, ty0 + 33.5, material or "—", size=3.5, bold=True)
            # Weight / Scale / Sheet
            self.line((x_mid + 50.0, ty0 + 49.0), (fx1, ty0 + 49.0), style="thin")
            self.line((x_mid + 70.0, ty0 + 28.0), (x_mid + 70.0, ty0 + th), style="thin")
            self.text(x_mid + 60.0, ty0 + 51.3, "重量", size=2.3)
            self.text(x_mid + 81.0, ty0 + 51.3, "比例", size=2.3)
            self.text(x_mid + 60.0, ty0 + 44.3, weight or "—", size=2.8)
            self.text(x_mid + 81.0, ty0 + 44.3, scale, size=3.2, bold=True)
            # Right zone sub-box: [x_mid+50 .. x_mid+70] = First-Angle symbol, [x_mid+70 .. fx1] = Sheet count
            self.text(x_mid + 81.0, ty0 + 33.8, sheet_idx, size=2.45)

            # Part Name & Drawing Number
            self.text(x_mid + 46.0, ty0 + 19.2, title, size=5.2, bold=True)
            self.text(x_mid + 22.0, ty0 + 5.2, drawing_no, size=3.8)
            self.text(x_mid + 68.0, ty0 + 5.2, unit, size=2.8)
            # First-angle projection symbol neatly centered in its own cell
            self._draw_first_angle_symbol(x_mid + 60.0, ty0 + 35.0, s=0.78)
        else:
            # Compact 180 x 40 mm
            for i in range(1, 5):
                self.line((tx0, ty0 + i * 8.0), (x_mid, ty0 + i * 8.0), style="thin")
            for cx in (tx0 + 18, tx0 + 44, tx0 + 66):
                self.line((cx, ty0), (cx, ty0 + th), style="thin")
            for r_idx, role, nm, dt in ((3, "制图", author, date), (2, "审核", reviewer, date), (1, "材料", material, ""), (0, "比例", scale, "")):
                self.text(tx0 + 9, ty0 + (r_idx + 0.35) * 8.0, role, size=2.7)
                self.text(tx0 + 31, ty0 + (r_idx + 0.35) * 8.0, nm, size=2.8)
                if dt:
                    self.text(tx0 + 77, ty0 + (r_idx + 0.35) * 8.0, dt, size=2.3)
            self.line((x_mid, ty0 + 18.0), (fx1, ty0 + 18.0), style="thin")
            self.text(x_mid + 46.0, ty0 + 27.0, title, size=5.2, bold=True)
            self.text(x_mid + 46.0, ty0 + 7.2, f"{drawing_no}   {unit}", size=3.3)

        return (tx0, ty0, fx1, ty0 + th)

    def _draw_first_angle_symbol(self, cx: float, cy: float, s: float = 1.0) -> None:
        """Compact GB/T First-Angle projection symbol (truncated cone left, circles right)."""
        # Trapezoid on left
        pts = [
            (cx - 8 * s, cy - 1.6 * s),
            (cx - 3.5 * s, cy - 3.0 * s),
            (cx - 3.5 * s, cy + 3.0 * s),
            (cx - 8 * s, cy + 1.6 * s),
        ]
        self.polyline(pts, style="thin", closed=True)
        self.line((cx - 9.2 * s, cy), (cx + 4.5 * s, cy), style="center")
        # Concentric circles on right
        ccx = cx + 0.8 * s
        self.circle(ccx, cy, 3.0 * s, style="thin")
        self.circle(ccx, cy, 1.6 * s, style="thin")
        self.line((ccx, cy - 4.0 * s), (ccx, cy + 4.0 * s), style="thin")

    # ------------------------------------------------------------------
    # GB/T 4458.4-2003 Dimensioning, Symbols, GD&T & Surface Roughness
    # ------------------------------------------------------------------
    def arrow(self, tip: Point, into_dir: Point, length: Optional[float] = None) -> None:
        """
        Draw slender filled GB/T arrowhead whose apex is at `tip` and pointing
        along `into_dir` (i.e. tail is behind tip in `-into_dir`).
        """
        L = length if length is not None else max(3.0, 6.0 * self.d)
        hw = L * 0.16
        mag = math.hypot(into_dir[0], into_dir[1])
        if mag < 1e-9:
            return
        ux, uy = into_dir[0] / mag, into_dir[1] / mag
        nx, ny = -uy, ux
        b1 = (tip[0] - ux * L + nx * hw, tip[1] - uy * L + ny * hw)
        b2 = (tip[0] - ux * L - nx * hw, tip[1] - uy * L - ny * hw)
        pts = f"{_fmt(tip[0])},{_fmt(self._sy(tip[1]))} {_fmt(b1[0])},{_fmt(self._sy(b1[1]))} {_fmt(b2[0])},{_fmt(self._sy(b2[1]))}"
        self._svg_elems.append(f'<polygon points="{pts}" fill="#000" stroke="none"/>')
        self._dxf_line(b1, tip, "DIM")
        self._dxf_line(b2, tip, "DIM")

    def dim_linear(
        self,
        p1: Point,
        p2: Point,
        offset: float,
        text: Optional[str] = None,
        single_arrow: bool = False,
        extend_past: float = 0.0,
        text_shift: float = 0.0,
        text_size: float = 3.5,
        ext_gap: float = 0.0,
        ext_overhang: float = 2.5,
        arrows_outside: bool = False,
        draw_ext1: bool = True,
        draw_ext2: bool = True,
        text_bg_pad: float = 0.0,
    ) -> Tuple[Point, Point]:
        """
        GB/T 4458.4 linear dimensioning.
        - `offset` is signed perpendicular distance from p1->p2 (CCW normal = left).
        - For horizontal dims, positive offset places dim line ABOVE.
        - For vertical dims, positive offset places dim line LEFT (going bottom->top).
        - `single_arrow=True`: arrow only at p2, extending `extend_past` past p1
          (mandatory for internal diameter φ on half-section views!).
        """
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        span = math.hypot(dx, dy)
        if span < 1e-6:
            return (p1, p2)
        ux, uy = dx / span, dy / span
        # Left normal
        nx, ny = -uy, ux
        sgn = 1.0 if offset >= 0 else -1.0

        d1 = (p1[0] + nx * offset, p1[1] + ny * offset)
        d2 = (p2[0] + nx * offset, p2[1] + ny * offset)

        # Extension lines
        if draw_ext1 and not single_arrow:
            e1a = (p1[0] + nx * sgn * ext_gap, p1[1] + ny * sgn * ext_gap)
            e1b = (d1[0] + nx * sgn * ext_overhang, d1[1] + ny * sgn * ext_overhang)
            self.line(e1a, e1b, style="dim")
        if draw_ext2:
            e2a = (p2[0] + nx * sgn * ext_gap, p2[1] + ny * sgn * ext_gap)
            e2b = (d2[0] + nx * sgn * ext_overhang, d2[1] + ny * sgn * ext_overhang)
            self.line(e2a, e2b, style="dim")

        # Dimension line
        l_start = (d1[0] - ux * extend_past, d1[1] - uy * extend_past) if single_arrow else d1
        if arrows_outside and not single_arrow:
            l_a = (d1[0] - ux * 6.0, d1[1] - uy * 6.0)
            l_b = (d2[0] + ux * 6.0, d2[1] + uy * 6.0)
            self.line(l_a, l_b, style="dim")
            self.arrow(d1, (ux, uy))
            self.arrow(d2, (-ux, -uy))
        else:
            self.line(l_start, d2, style="dim")
            if not single_arrow:
                self.arrow(d1, (-ux, -uy))
            self.arrow(d2, (ux, uy))

        # Text placement & GB/T orientation (head UP or head LEFT)
        label = text if text is not None else _fmt(span)
        ang = math.degrees(math.atan2(uy, ux))
        # Normalize so text is never upside-down: (-90, 90]
        if ang > 90.0:
            ang -= 180.0
        elif ang <= -90.0:
            ang += 180.0
        # Rotate normal upward/leftward corresponding to normalized text direction
        tr = math.radians(ang)
        tnx, tny = -math.sin(tr), math.cos(tr)
        tux, tuy = math.cos(tr), math.sin(tr)

        mid = ((d1[0] + d2[0]) / 2.0, (d1[1] + d2[1]) / 2.0)
        tx = mid[0] + tux * text_shift + tnx * 1.65
        ty = mid[1] + tuy * text_shift + tny * 1.65
        self.text(tx, ty, label, size=text_size, rot_deg=ang, bg_pad=text_bg_pad)
        return (d1, d2)

    def dim_diameter(
        self,
        cx: float,
        cy: float,
        r: float,
        angle_deg: float = 45.0,
        text: Optional[str] = None,
        outside_len: float = 12.0,
        horiz_len: float = 10.0,
        text_size: float = 3.5,
        inside_arrows: bool = True,
    ) -> None:
        """GB/T diameter callout (φD) pointing through circle center."""
        rad = math.radians(angle_deg)
        ux, uy = math.cos(rad), math.sin(rad)
        p1 = (cx - ux * r, cy - uy * r)
        p2 = (cx + ux * r, cy + uy * r)
        p_out = (p2[0] + ux * outside_len, p2[1] + uy * outside_len)
        label = text if text is not None else f"φ{_fmt(2 * r)}"

        if inside_arrows and r >= 6.5:
            self.line(p1, p_out, style="dim")
            self.arrow(p1, (-ux, -uy))
            self.arrow(p2, (ux, uy))
        else:
            p_in = (p1[0] - ux * 5.0, p1[1] - uy * 5.0)
            self.line(p_in, p_out, style="dim")
            self.arrow(p1, (ux, uy))
            self.arrow(p2, (-ux, -uy))

        sgn = 1.0 if ux >= 0 else -1.0
        p_end = (p_out[0] + sgn * horiz_len, p_out[1])
        self.line(p_out, p_end, style="dim")
        tx = (p_out[0] + p_end[0]) / 2.0
        self.text(tx, p_out[1] + 1.15, label, size=text_size, bg_pad=0.3)

    def dim_radius(
        self,
        cx: float,
        cy: float,
        r: float,
        angle_deg: float = 45.0,
        text: Optional[str] = None,
        outside_len: float = 0.0,
        horiz_len: float = 0.0,
        text_size: float = 3.5,
        from_outside: bool = False,
    ) -> None:
        """GB/T radius callout (Rxx) with single arrowhead touching arc."""
        rad = math.radians(angle_deg)
        ux, uy = math.cos(rad), math.sin(rad)
        p_arc = (cx + ux * r, cy + uy * r)
        label = text if text is not None else f"R{_fmt(r)}"

        if from_outside:
            p_out = (p_arc[0] + ux * max(outside_len, 10.0), p_arc[1] + uy * max(outside_len, 10.0))
            self.line(p_arc, p_out, style="dim")
            self.arrow(p_arc, (-ux, -uy))
            if horiz_len > 0:
                sgn = 1.0 if ux >= 0 else -1.0
                p_end = (p_out[0] + sgn * horiz_len, p_out[1])
                self.line(p_out, p_end, style="dim")
                self.text((p_out[0] + p_end[0]) / 2.0, p_out[1] + 1.15, label, size=text_size, bg_pad=0.3)
            else:
                ang = angle_deg
                if ang > 90:
                    ang -= 180
                elif ang <= -90:
                    ang += 180
                self.text(
                    (p_arc[0] + p_out[0]) / 2.0 - math.sin(math.radians(ang)) * 1.3,
                    (p_arc[1] + p_out[1]) / 2.0 + math.cos(math.radians(ang)) * 1.3,
                    label,
                    size=text_size,
                    rot_deg=ang,
                    bg_pad=0.3,
                )
        else:
            p_tail = (cx + ux * r * 0.15, cy + uy * r * 0.15)
            p_end = (p_arc[0] + ux * outside_len, p_arc[1] + uy * outside_len)
            self.line(p_tail, p_end, style="dim")
            self.arrow(p_arc, (ux, uy))
            if horiz_len > 0:
                sgn = 1.0 if ux >= 0 else -1.0
                p_h = (p_end[0] + sgn * horiz_len, p_end[1])
                self.line(p_end, p_h, style="dim")
                self.text((p_end[0] + p_h[0]) / 2.0, p_end[1] + 1.15, label, size=text_size, bg_pad=0.3)
            else:
                ang = angle_deg
                if ang > 90:
                    ang -= 180
                elif ang <= -90:
                    ang += 180
                mid = ((p_tail[0] + p_arc[0]) / 2.0, (p_tail[1] + p_arc[1]) / 2.0)
                self.text(
                    mid[0] - math.sin(math.radians(ang)) * 1.3,
                    mid[1] + math.cos(math.radians(ang)) * 1.3,
                    label,
                    size=text_size,
                    rot_deg=ang,
                    bg_pad=0.3,
                )

    def dim_leader(
        self,
        target: Point,
        elbow: Point,
        lines: Sequence[str] | str,
        horiz_len: float = 18.0,
        direction: int = 1,
        text_size: float = 3.2,
    ) -> None:
        """Draw leader line with arrow and horizontal landing holding 1+ text lines."""
        text_lines = [lines] if isinstance(lines, str) else list(lines)
        dx, dy = target[0] - elbow[0], target[1] - elbow[1]
        self.line(elbow, target, style="dim")
        self.arrow(target, (dx, dy))
        p_end = (elbow[0] + direction * horiz_len, elbow[1])
        self.line(elbow, p_end, style="dim")
        tx = elbow[0] + direction * (horiz_len / 2.0)
        self.text(tx, elbow[1] + 1.5, text_lines[0], size=text_size, bg_pad=0.0)
        for idx, extra in enumerate(text_lines[1:], start=1):
            self.text(tx, elbow[1] - 0.8 - idx * (text_size + 0.8), extra, size=text_size * 0.92, bg_pad=0.0)

    def gdt_frame(
        self,
        x: float,
        y: float,
        symbol: str,
        tolerance: str,
        datums: Sequence[str] = (),
        h: float = 6.8,
        leader_pts: Optional[Sequence[Point]] = None,
        arrow_tip: Optional[Point] = None,
    ) -> float:
        """Draw GB/T 1182-2018 geometric tolerance feature control frame."""
        widths = [h] + [max(h, len(tolerance) * 2.35 + 3.2)] + [h * 0.95 for _ in datums]
        total_w = sum(widths)
        self.rect(x, y, total_w, h, style="thin", fill="#fff")
        cx = x
        for w in widths[:-1]:
            cx += w
            self.line((cx, y), (cx, y + h), style="thin")

        contents = [symbol, tolerance] + list(datums)
        cx = x
        for w, txt in zip(widths, contents):
            self.text(cx + w / 2.0, y + h * 0.30, txt, size=3.3)
            cx += w

        if leader_pts and len(leader_pts) >= 2:
            self.polyline(leader_pts, style="dim")
            if arrow_tip is not None:
                prev = leader_pts[-2]
                self.arrow(arrow_tip, (arrow_tip[0] - prev[0], arrow_tip[1] - prev[1]))
        return total_w

    def datum_symbol(
        self,
        x: float,
        y: float,
        letter: str,
        direction: str = "down",
        stem: float = 5.0,
        box: float = 6.0,
    ) -> None:
        """GB/T 1182-2018 datum triangle + stem + square frame touching (x, y)."""
        if letter.upper() in ("I", "O", "Q"):
            raise ValueError(f"GB/T 1182-2018 forbids datum letter '{letter}' (do not use I, O, Q).")
        tw = 2.0
        th = 2.6
        if direction == "down":
            tri = [(x - tw, y), (x + tw, y), (x, y - th)]
            s_end = (x, y - stem)
            bx, by = x - box / 2.0, s_end[1] - box
        elif direction == "up":
            tri = [(x - tw, y), (x + tw, y), (x, y + th)]
            s_end = (x, y + stem)
            bx, by = x - box / 2.0, s_end[1]
        elif direction == "left":
            tri = [(x, y - tw), (x, y + tw), (x - th, y)]
            s_end = (x - stem, y)
            bx, by = s_end[0] - box, y - box / 2.0
        else:  # right
            tri = [(x, y - tw), (x, y + tw), (x + th, y)]
            s_end = (x + stem, y)
            bx, by = s_end[0], y - box / 2.0

        pts_str = " ".join(f"{_fmt(px)},{_fmt(self._sy(py))}" for px, py in tri)
        self._svg_elems.append(f'<polygon points="{pts_str}" fill="#000" stroke="none"/>')
        self.line((x, y), s_end, style="thin")
        self.rect(bx, by, box, box, style="thin", fill="#fff")
        self.text(bx + box / 2.0, by + box * 0.28, letter, size=3.6, bold=True)

    def surface_roughness(
        self,
        x: float,
        y: float,
        ra_text: str = "",
        kind: str = "machined",
        point_dir: str = "down",
        bar_len: float = 11.0,
        h: float = 3.2,
    ) -> None:
        """
        GB/T 131-2006 surface texture symbol with tip touching (x, y) from outside material.
        kind: 'machined' (closed triangle + bar), 'unmachined' (V + circle + bar), 'basic' (V).
        point_dir: 'down' (on top face), 'up' (on bottom face), 'right' (on left face), 'left' (on right face).
        """
        # Local coords: tip at (0, 0), opening UPWARD toward +Y
        # Short leg 120 deg up-left, long leg 60 deg up-right
        h1 = h * 1.15
        h2 = h * 2.25
        p_s = (-h1 * 0.5, h1 * 0.866)
        p_l = (h2 * 0.5, h2 * 0.866)
        p_b = (p_l[0] + (bar_len if ra_text else 0.0), p_l[1])

        def xform(pt: Point) -> Point:
            if point_dir == "down":
                return (x + pt[0], y + pt[1])
            if point_dir == "up":
                return (x + pt[0], y - pt[1])
            if point_dir == "right":
                return (x - pt[1], y + pt[0])
            # left
            return (x + pt[1], y + pt[0])

        self.line(xform((0, 0)), xform(p_s), style="thin")
        self.line(xform((0, 0)), xform(p_l), style="thin")
        if kind == "machined":
            p_close = (p_s[0] + h1, p_s[1])  # horizontal closing bar on 60 deg triangle
            self.line(xform(p_s), xform(p_close), style="thin")
        elif kind == "unmachined":
            r_c = h1 * 0.42
            cc = xform((0.0, r_c * 2.02))
            self.circle(cc[0], cc[1], r_c, style="thin")

        if ra_text:
            self.line(xform(p_l), xform(p_b), style="thin")
            if point_dir == "down":
                tx, ty = x + (p_l[0] + p_b[0]) / 2.0, y + p_l[1] + 0.75
                self.text(tx, ty, ra_text, size=2.9)
            elif point_dir == "up":
                tx, ty = x + (p_l[0] + p_b[0]) / 2.0, y - p_l[1] - 3.0
                self.text(tx, ty, ra_text, size=2.9)
            elif point_dir == "right":
                tx, ty = x - p_l[1] - 1.1, y + (p_l[0] + p_b[0]) / 2.0
                self.text(tx, ty, ra_text, size=2.9, rot_deg=90.0)
            else:
                tx, ty = x + p_l[1] + 3.2, y + (p_l[0] + p_b[0]) / 2.0
                self.text(tx, ty, ra_text, size=2.9, rot_deg=90.0)

    def majority_roughness(
        self,
        ra_text: str,
        kind: str = "unmachined",
        extra_symbols: Sequence[Tuple[str, str]] = (),
        offset_right: float = 14.0,
        offset_top: float = 14.0,
    ) -> None:
        """
        GB/T 131-2006 upper-right simplified majority-surface callout.
        Replaces legacy '其余' with: [symbol] Ra 25 ( [basic V] ).
        """
        _, _, fx1, fy1 = self.frame_box
        extra_w = (12.0 if not extra_symbols else len(extra_symbols) * 18.5 + 8.0)
        x = fx1 - offset_right - 22.0 - extra_w
        y = fy1 - offset_top - 4.0
        self.surface_roughness(x, y, ra_text=ra_text, kind=kind, point_dir="down", bar_len=12.0, h=3.4)
        px = x + 19.5
        self.text(px, y + 3.4, "(", size=5.8)
        if not extra_symbols:
            self.surface_roughness(px + 5.0, y + 0.8, ra_text="", kind="basic", point_dir="down", h=2.9)
            self.text(px + 10.5, y + 3.4, ")", size=5.8)
        else:
            cx = px + 6.5
            for ek, etxt in extra_symbols:
                self.surface_roughness(cx, y + 0.8, ra_text=etxt, kind=ek, point_dir="down", bar_len=10.5, h=2.6)
                cx += 18.0
            self.text(cx + 0.5, y + 3.4, ")", size=5.8)

    def section_cut_mark(
        self, p1: Point, p2: Point, view_dir: Point, label: str = "A", mark_len: float = 6.5
    ) -> None:
        """Draw cutting-plane thick end dashes, viewing arrows, and upright letter labels."""
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        L = math.hypot(dx, dy)
        if L < 1e-6:
            return
        ux, uy = dx / L, dy / L
        mag = math.hypot(view_dir[0], view_dir[1])
        vx, vy = view_dir[0] / mag, view_dir[1] / mag
        self.line(p1, (p1[0] + ux * mark_len, p1[1] + uy * mark_len), style="thick", width=self.d * 1.6)
        self.line(p2, (p2[0] - ux * mark_len, p2[1] - uy * mark_len), style="thick", width=self.d * 1.6)
        for pt, off in ((p1, 0.0), (p2, 0.0)):
            arr_start = (pt[0] - vx * 7.0, pt[1] - vy * 7.0)
            self.line(arr_start, pt, style="thin")
            self.arrow(pt, (vx, vy))
            self.text(arr_start[0] - vx * 2.5, arr_start[1] - vy * 2.5 - 1.2, label, size=4.2, bold=True)

    def view_label(self, x: float, y: float, label: str, size: float = 4.5) -> None:
        self.text(x, y, label, size=size, bold=True)

    def symmetry_symbol(
        self,
        cx: float,
        cy: float,
        axis_angle_deg: float = 90.0,
        tick_len: float = 3.6,
        gap: float = 1.2,
    ) -> None:
        """
        GB/T 4458.1 / 16675.1 symmetry symbol: two parallel thin solid ticks
        perpendicular to the symmetry centerline at a half/quarter-view end.
        """
        ar = math.radians(axis_angle_deg)
        ux, uy = math.cos(ar), math.sin(ar)  # along symmetry axis
        nx, ny = -uy, ux                     # perpendicular ticks
        for sgn in (-0.5, 0.5):
            mx, my = cx + sgn * gap * ux, cy + sgn * gap * uy
            self.line(
                (mx - 0.5 * tick_len * nx, my - 0.5 * tick_len * ny),
                (mx + 0.5 * tick_len * nx, my + 0.5 * tick_len * ny),
                style="thin",
            )

    def transition_line(self, p1: Point, p2: Point, inset: float = 1.6) -> None:
        """
        GB/T 4458.1 / Flash Ch.16 cast-fillet transition line (过渡线):
        thin solid line stopping short of outer contours by `inset` at both ends.
        """
        dist = _dist(p1, p2)
        if dist <= 2.0 * inset + 0.2:
            return
        ux, uy = (p2[0] - p1[0]) / dist, (p2[1] - p1[1]) / dist
        self.line(
            (p1[0] + ux * inset, p1[1] + uy * inset),
            (p2[0] - ux * inset, p2[1] - uy * inset),
            style="thin",
        )

    # ------------------------------------------------------------------
    # Exporters (SVG, DXF R12, Headless Edge PNG)
    # ------------------------------------------------------------------
    def to_svg_string(self) -> str:
        header = (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{_fmt(self.width)}mm" height="{_fmt(self.height)}mm" '
            f'viewBox="0 0 {_fmt(self.width)} {_fmt(self.height)}">\n'
            f'<rect x="0" y="0" width="{_fmt(self.width)}" height="{_fmt(self.height)}" fill="#fff"/>\n'
        )
        return header + "\n".join(self._svg_elems) + "\n</svg>\n"

    def save_svg(self, path: str | os.PathLike) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(self.to_svg_string(), encoding="utf-8")
        return p

    def save_dxf(self, path: str | os.PathLike) -> Path:
        """Export valid ASCII DXF R12 with GB/T layers and linetypes."""
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n0\nENDSEC\n",
            "0\nSECTION\n2\nTABLES\n",
            "0\nTABLE\n2\nLTYPE\n70\n4\n",
            "0\nLTYPE\n2\nCONTINUOUS\n70\n0\n3\nSolid\n72\n65\n73\n0\n40\n0.0\n",
            "0\nLTYPE\n2\nDASHED\n70\n0\n3\nDashed\n72\n65\n73\n2\n40\n4.6\n49\n3.5\n49\n-1.1\n",
            "0\nLTYPE\n2\nCENTER\n70\n0\n3\nCenter\n72\n65\n73\n4\n40\n16.3\n49\n12.0\n49\n-1.8\n49\n0.7\n49\n-1.8\n",
            "0\nLTYPE\n2\nPHANTOM\n70\n0\n3\nPhantom\n72\n65\n73\n6\n40\n18.2\n49\n12.0\n49\n-1.6\n49\n0.7\n49\n-1.6\n49\n0.7\n49\n-1.6\n",
            "0\nENDTAB\n",
            f"0\nTABLE\n2\nLAYER\n70\n{len(DXF_LAYER_DEFS)}\n",
        ]
        for lname, (lt, color) in DXF_LAYER_DEFS.items():
            lines.append(f"0\nLAYER\n2\n{lname}\n70\n0\n62\n{color}\n6\n{lt}\n")
        lines.append("0\nENDTAB\n0\nENDSEC\n")
        lines.append("0\nSECTION\n2\nENTITIES\n")
        lines.extend(self._dxf_entities)
        lines.append("0\nENDSEC\n0\nEOF\n")
        p.write_text("".join(lines), encoding="utf-8")
        return p

    def render_png(
        self,
        svg_path: str | os.PathLike,
        png_path: str | os.PathLike,
        width_px: int = 2400,
    ) -> Path:
        """
        Rasterize an SVG file to a crisp PNG via headless Microsoft Edge.
        Automatically preserves exact sheet aspect ratio.
        """
        edge_candidates = [
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        ]
        browser = next((c for c in edge_candidates if os.path.exists(c)), None)
        if not browser:
            raise FileNotFoundError("Microsoft Edge or Chrome not found for headless PNG rendering.")

        svg_p = Path(svg_path).resolve()
        png_p = Path(png_path).resolve()
        png_p.parent.mkdir(parents=True, exist_ok=True)
        height_px = max(100, int(round(width_px * self.height / self.width)))

        with tempfile.TemporaryDirectory(prefix="gb_draw_") as tmpdir:
            html_p = Path(tmpdir) / "render.html"
            svg_raw = svg_p.read_text(encoding="utf-8")
            html = (
                "<!DOCTYPE html><html><head><meta charset='utf-8'>"
                "<style>"
                "html,body{margin:0;padding:0;width:100vw;height:100vh;overflow:hidden;background:#fff;}"
                "svg{display:block;width:100vw;height:100vh;}"
                "</style></head><body>"
                f"{svg_raw}"
                "</body></html>"
            )
            html_p.write_text(html, encoding="utf-8")
            user_data = Path(tmpdir) / "profile"
            user_data.mkdir(exist_ok=True)

            cmd = [
                browser,
                "--headless",
                "--disable-gpu",
                "--no-sandbox",
                "--hide-scrollbars",
                "--force-device-scale-factor=1",
                f"--user-data-dir={user_data}",
                f"--window-size={width_px},{height_px}",
                f"--screenshot={png_p}",
                html_p.as_uri(),
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
            if not png_p.exists() or png_p.stat().st_size == 0:
                raise RuntimeError(
                    f"Headless browser failed to produce PNG (rc={proc.returncode}).\n"
                    f"stdout: {proc.stdout}\nstderr: {proc.stderr}"
                )
        return png_p


# ----------------------------------------------------------------------
# First-Angle Projection Layout Engine (GB/T 17451-1998 / 4458.1-2002)
# ----------------------------------------------------------------------
class ThreeViewLayout:
    """
    Enforces GB/T First-Angle Projection (第一角画法) with explicit asymmetric Y sign:
      - 3D coords: X right+, Y front+ (toward viewer), Z up+.
      - Front View (主视图, X-Z): (front_x + x, front_y + z)
      - Top View   (俯视图, X-Y): (top_x   + x, top_y   - y)   [Back y<0 UP, Front y>0 DOWN]
      - Left View  (左视图, Y-Z): (left_x  + y, left_y  + z)   [Back y<0 LEFT, Front y>0 RIGHT]
    """

    def __init__(
        self,
        dwg: GBDrawing,
        front_origin: Point,
        top_origin: Point,
        left_origin: Point,
    ):
        self.dwg = dwg
        if abs(front_origin[0] - top_origin[0]) > 1e-6:
            raise ValueError("长对正 violated: front_origin.x must equal top_origin.x")
        if abs(front_origin[1] - left_origin[1]) > 1e-6:
            raise ValueError("高平齐 violated: front_origin.y must equal left_origin.y")
        self.fx, self.fz = front_origin
        self.tx, self.ty = top_origin
        self.ly, self.lz = left_origin

    def front(self, x: float, z: float) -> Point:
        return (self.fx + x, self.fz + z)

    def top(self, x: float, y: float) -> Point:
        return (self.tx + x, self.ty - y)

    def left(self, y: float, z: float) -> Point:
        return (self.ly + y, self.lz + z)

    def draw_miter_line(self, span: float = 45.0) -> None:
        """Draw thin 45-deg construction miter line coupling Top View (y) and Left View (y)."""
        # Pivot where Top y=0 meets Left y=0
        px, py = self.ly, self.ty
        self.dwg.line((px - span, py + span), (px + span, py - span), style="thin")


# ----------------------------------------------------------------------
# Analytical Intersection, Thread & Axonometric Helpers
# ----------------------------------------------------------------------
def cyl_cyl_intersection_yz(
    R_cyl: float, r_hole: float, z0: float, n: int = 61
) -> Tuple[List[Point], List[Point]]:
    """
    Exact Left-View (Y-Z) intersection curve between vertical cylinder (radius R_cyl, axis Z)
    and horizontal radial hole (radius r_hole, axis Y at Z=z0).
    Returns (pos_y_curve, neg_y_curve). Curves bow inward toward Z axis.
    """
    pos_c: List[Point] = []
    neg_c: List[Point] = []
    for i in range(n):
        z = (z0 - r_hole) + (2.0 * r_hole) * i / (n - 1)
        val = max(0.0, R_cyl * R_cyl - r_hole * r_hole + (z - z0) * (z - z0))
        y = math.sqrt(val)
        pos_c.append((y, z))
        neg_c.append((-y, z))
    return pos_c, neg_c


def cyl_cyl_simplified_arc(R_cyl: float, r_hole: float, z0: float) -> dict:
    """
    GB/T 16675.1 simplified circular-arc replacement for orthogonal cylinder intersection
    (radius = R_cyl, apex at Y = ±sqrt(R_cyl^2 - r_hole^2), curving toward Z axis).
    """
    y_apex = math.sqrt(max(0.0, R_cyl * R_cyl - r_hole * r_hole))
    yc = y_apex + R_cyl
    half_ang = math.degrees(math.asin(min(1.0, r_hole / R_cyl)))
    return {
        "radius": R_cyl,
        "pos_center": (yc, z0),
        "pos_angles": (180.0 - half_ang, 180.0 + half_ang),
        "neg_center": (-yc, z0),
        "neg_angles": (-half_ang, half_ang),
    }


def draw_blind_tapped_hole(
    dwg: GBDrawing,
    cx: float,
    top_y: float,
    nominal_d: float,
    thread_depth: float,
    drill_depth: float,
    minor_d: Optional[float] = None,
    scale: float = 1.0,
) -> List[Point]:
    """
    Draw a GB/T 4459.1 blind internal tapped hole in axial section.
    - Major diameter (nominal_d): thin solid line to thread_depth.
    - Minor diameter (default 0.85 * nominal_d): thick solid line to drill_depth.
    - Thread end line: thick solid horizontal line at thread_depth.
    - Drill bottom: thick solid 120 deg cone (un-dimensioned).
    Returns exact hole polygon (minor-dia + 120 deg cone) in drawing coords so
    hatch_polygon(..., holes=[poly]) hatches CROSSING thin major-dia and STOPPING
    at thick minor-dia.
    """
    d_maj = nominal_d * scale
    d_min = (minor_d if minor_d is not None else 0.85 * nominal_d) * scale
    t_dep = thread_depth * scale
    dr_dep = drill_depth * scale
    r_maj = d_maj / 2.0
    r_min = d_min / 2.0
    cone_h = r_min / math.tan(math.radians(60.0))  # 120 deg full tip angle

    y_thr = top_y - t_dep
    y_cyl = top_y - dr_dep
    y_tip = y_cyl - cone_h

    # Thin major diameter lines
    dwg.line((cx - r_maj, top_y), (cx - r_maj, y_thr), style="thin")
    dwg.line((cx + r_maj, top_y), (cx + r_maj, y_thr), style="thin")
    # Thick thread termination line
    dwg.line((cx - r_maj, y_thr), (cx + r_maj, y_thr), style="thick")
    # Thick minor diameter lines down to cylindrical drill depth
    dwg.line((cx - r_min, top_y), (cx - r_min, y_cyl), style="thick")
    dwg.line((cx + r_min, top_y), (cx + r_min, y_cyl), style="thick")
    # Thick 120 deg drill cone
    dwg.line((cx - r_min, y_cyl), (cx, y_tip), style="thick")
    dwg.line((cx + r_min, y_cyl), (cx, y_tip), style="thick")
    # Centerline
    dwg.line((cx, top_y + 3.0), (cx, y_tip - 3.0), style="center")

    # Return polygon for hatching exclusion (minor dia + cone only!)
    return [
        (cx - r_min, top_y + 0.5),
        (cx + r_min, top_y + 0.5),
        (cx + r_min, y_cyl),
        (cx, y_tip),
        (cx - r_min, y_cyl),
    ]


def _draw_hex_front(
    dwg: GBDrawing, cx: float, y_base: float, d: float, height: float, up: bool = True
) -> float:
    """Draw simplified GB/T 3-face hex nut/bolt-head profile (width 2d, splits 0.5d:1d:0.5d)."""
    sgn = 1.0 if up else -1.0
    y_top = y_base + sgn * height
    sag = 0.086 * d
    y_shoulder = y_top - sgn * sag
    # Flat base + outer vertical edges + internal prism crease lines
    dwg.line((cx - d, y_base), (cx + d, y_base), style="thick")
    for xf in (-d, -0.5 * d, 0.5 * d, d):
        dwg.line((cx + xf, y_base), (cx + xf, y_shoulder), style="thick")
    # Flat tangent top edge spanning outer side-face peaks
    dwg.line((cx - 0.75 * d, y_top), (cx + 0.75 * d, y_top), style="thick")
    # Center arc (radius 1.5d) tangent to y_top at x=cx, landing at y_shoulder at ±0.5d
    r_mid = 1.5 * d
    ha_mid = math.degrees(math.asin(0.5 / 1.5))
    if up:
        dwg.arc(cx, y_top - r_mid, r_mid, 90.0 - ha_mid, 90.0 + ha_mid, style="thick")
    else:
        dwg.arc(cx, y_top + r_mid, r_mid, 270.0 - ha_mid, 270.0 + ha_mid, style="thick")
    # Side arcs (chord 0.5d, sagitta 0.086d -> radius 0.406d) matching y_shoulder seamlessly
    r_side = (0.25 * d * 0.25 * d + sag * sag) / (2.0 * sag)
    ha_side = math.degrees(math.asin(min(1.0, 0.25 * d / r_side)))
    for x_mid in (-0.75 * d, 0.75 * d):
        if up:
            dwg.arc(cx + x_mid, y_top - r_side, r_side, 90.0 - ha_side, 90.0 + ha_side, style="thick")
        else:
            dwg.arc(cx + x_mid, y_top + r_side, r_side, 270.0 - ha_side, 270.0 + ha_side, style="thick")
    return y_top


def _draw_fastener_top_view(
    dwg: GBDrawing, cx: float, cy: float, d: float, plate_half_w: float, plate_half_h: float
) -> None:
    """Draw MOOC8/GB aligned Top View: wavy plate ends, 2.2d washer, 2d hex, 3/4 minor-dia arc."""
    dwg.line((cx - plate_half_w, cy + plate_half_h), (cx + plate_half_w, cy + plate_half_h), style="thick")
    dwg.line((cx - plate_half_w, cy - plate_half_h), (cx + plate_half_w, cy - plate_half_h), style="thick")
    dwg.wavy_line((cx - plate_half_w, cy - plate_half_h), (cx - plate_half_w, cy + plate_half_h), amplitude=0.6)
    dwg.wavy_line((cx + plate_half_w, cy - plate_half_h), (cx + plate_half_w, cy + plate_half_h), amplitude=0.6)
    # Flat washer OD = 2.2d
    dwg.circle(cx, cy, 1.1 * d, style="thick")
    # Hex nut across-corners = 2d (vertices on horizontal centerline)
    hex_pts = [
        (cx + d * math.cos(math.radians(60.0 * k)), cy + d * math.sin(math.radians(60.0 * k)))
        for k in range(6)
    ]
    dwg.polyline(hex_pts, style="thick", closed=True)
    # External thread major circle (thick) + exact 3/4 minor-dia arc (thin, Q4 open: 270°..360°)
    dwg.circle(cx, cy, 0.5 * d, style="thick")
    dwg.arc(cx, cy, 0.425 * d, 0.0, 270.0, style="thin")
    # Cross centerlines extending past plate contour
    dwg.line((cx - plate_half_w - 4.0, cy), (cx + plate_half_w + 4.0, cy), style="center")
    dwg.line((cx, cy - plate_half_h - 4.0), (cx, cy + plate_half_h + 4.0), style="center")


def draw_bolt_connection(
    dwg: GBDrawing,
    cx: float,
    y_interface: float,
    d: float = 16.0,
    t1: float = 18.0,
    t2: float = 18.0,
    plate_half_w: float = 26.0,
    top_view_cy: Optional[float] = None,
) -> dict:
    """
    Draw MOOC8/GB simplified proportional Bolt Connection (螺栓连接):
      - Upper plate (+45° hatch) & lower plate (-45° hatch), clearance hole 1.1d.
      - Washer 2.2d×0.15d, hex nut 2d×0.8d, bolt head 2d×0.7d (unhatched).
      - Thread termination inside upper plate; 0.25d protrusion with 45° chamfer.
      - Optional aligned Top View at (cx, top_view_cy).
    """
    r_maj = 0.5 * d
    r_min = 0.425 * d
    r_hole = 0.55 * d
    chamf = r_maj - r_min
    y_top1 = y_interface + t1
    y_bot2 = y_interface - t2

    # Opposite 45° hatching on connected plates (leaving 1.1d clearance hole)
    for sx in (-1.0, 1.0):
        x_in = cx + sx * r_hole
        x_out = cx + sx * plate_half_w
        xa, xb = min(x_in, x_out), max(x_in, x_out)
        dwg.hatch_polygon([(xa, y_interface), (xb, y_interface), (xb, y_top1), (xa, y_top1)], spacing=2.8, angle_deg=45.0)
        dwg.hatch_polygon([(xa, y_bot2), (xb, y_bot2), (xb, y_interface), (xa, y_interface)], spacing=2.8, angle_deg=-45.0)
        # Thick plate horizontal boundaries & clearance hole walls (do NOT cross bolt shank!)
        dwg.line((xa, y_top1), (xb, y_top1), style="thick")
        dwg.line((xa, y_interface), (xb, y_interface), style="thick")
        dwg.line((xa, y_bot2), (xb, y_bot2), style="thick")
        dwg.line((x_in, y_bot2), (x_in, y_top1), style="thick")

    # Bolt head (bottom), washer & hex nut (top)
    y_head_bot = _draw_hex_front(dwg, cx, y_bot2, d, 0.7 * d, up=False)
    y_w_top = y_top1 + 0.15 * d
    dwg.rect(cx - 1.1 * d, y_top1, 2.2 * d, 0.15 * d, style="thick", fill="#fff")
    y_nut_top = _draw_hex_front(dwg, cx, y_w_top, d, 0.8 * d, up=True)

    # Bolt unthreaded shank visible inside clearance gap & threaded end above y_thr
    y_thr = y_interface + 0.35 * t1
    y_bolt_top = y_nut_top + 0.25 * d
    y_chamf = y_bolt_top - chamf
    dwg.line((cx - r_maj, y_bot2), (cx - r_maj, y_top1), style="thick")
    dwg.line((cx + r_maj, y_bot2), (cx + r_maj, y_top1), style="thick")
    dwg.line((cx - r_maj, y_thr), (cx + r_maj, y_thr), style="thick")
    dwg.line((cx - r_min, y_thr), (cx - r_min, y_top1), style="thin")
    dwg.line((cx + r_min, y_thr), (cx + r_min, y_top1), style="thin")
    # Protruding bolt tip above nut with 45° chamfer
    dwg.line((cx - r_maj, y_nut_top), (cx - r_maj, y_chamf), style="thick")
    dwg.line((cx + r_maj, y_nut_top), (cx + r_maj, y_chamf), style="thick")
    dwg.line((cx - r_min, y_nut_top), (cx - r_min, y_bolt_top), style="thin")
    dwg.line((cx + r_min, y_nut_top), (cx + r_min, y_bolt_top), style="thin")
    dwg.line((cx - r_maj, y_chamf), (cx - r_min, y_bolt_top), style="thick")
    dwg.line((cx + r_maj, y_chamf), (cx + r_min, y_bolt_top), style="thick")
    dwg.line((cx - r_min, y_bolt_top), (cx + r_min, y_bolt_top), style="thick")
    dwg.line((cx, y_head_bot - 3.5), (cx, y_bolt_top + 3.5), style="center")

    if top_view_cy is not None:
        _draw_fastener_top_view(dwg, cx, top_view_cy, d, plate_half_w, plate_half_w * 0.85)
    return {"y_bolt_top": y_bolt_top, "y_head_bot": y_head_bot, "y_nut_top": y_nut_top}


def draw_stud_connection(
    dwg: GBDrawing,
    cx: float,
    y_interface: float,
    d: float = 16.0,
    t1: float = 18.0,
    bm: float = 20.0,
    body_depth: float = 46.0,
    plate_half_w: float = 26.0,
    top_view_cy: Optional[float] = None,
) -> dict:
    """
    Draw MOOC8/GB simplified proportional Double-End Stud Connection (双头螺柱连接):
      - Upper plate (-45° hatch) with 1.1d clearance hole, washer 2.2d×0.15d, nut 2d×0.8d.
      - Lower thick body (+45° hatch): engagement termination line FLUSH with y_interface.
      - Engaged bm drawn as external thread + 45° chamfer; 0.5d unengaged internal thread
        (hatch crosses thin major-dia to thick minor-dia) + 0.5d drill reserve + 120° cone.
      - Optional aligned Top View at (cx, top_view_cy).
    """
    r_maj = 0.5 * d
    r_min = 0.425 * d
    r_hole = 0.55 * d
    chamf = r_maj - r_min
    cone_h = r_min / math.tan(math.radians(60.0))
    if body_depth <= bm + d + cone_h + 1.5:
        raise ValueError(f"body_depth ({body_depth}) too shallow for bm={bm}, d={d}, cone={cone_h:.2f}")

    y_top1 = y_interface + t1
    y_bm = y_interface - bm
    y_tap_end = y_bm - 0.5 * d
    y_drill = y_tap_end - 0.5 * d
    y_tip = y_drill - cone_h
    y_body_bot = y_interface - body_depth

    # Upper plate (-45° hatch, leaving 1.1d clearance hole)
    for sx in (-1.0, 1.0):
        x_in = cx + sx * r_hole
        x_out = cx + sx * plate_half_w
        xa, xb = min(x_in, x_out), max(x_in, x_out)
        dwg.hatch_polygon([(xa, y_interface), (xb, y_interface), (xb, y_top1), (xa, y_top1)], spacing=2.8, angle_deg=-45.0)
        dwg.line((xa, y_top1), (xb, y_top1), style="thick")
        dwg.line((xa, y_interface), (xb, y_interface), style="thick")
        dwg.line((x_in, y_interface), (x_in, y_top1), style="thick")

    # Lower thick body (+45° hatch) with stepped hole polygon:
    # stops at major-dia (±0.5d) in engaged zone [y_bm, y_interface],
    # crosses thin major-dia and stops at thick minor-dia (±0.425d) below y_bm!
    body_outer = [
        (cx - plate_half_w, y_body_bot),
        (cx + plate_half_w, y_body_bot),
        (cx + plate_half_w, y_interface),
        (cx - plate_half_w, y_interface),
    ]
    stepped_hole = [
        (cx - r_maj, y_interface + 0.5),
        (cx + r_maj, y_interface + 0.5),
        (cx + r_maj, y_bm),
        (cx + r_min, y_bm),
        (cx + r_min, y_drill),
        (cx, y_tip),
        (cx - r_min, y_drill),
        (cx - r_min, y_bm),
        (cx - r_maj, y_bm),
    ]
    dwg.hatch_polygon(body_outer, holes=[stepped_hole], spacing=2.8, angle_deg=45.0)
    dwg.line((cx - plate_half_w, y_body_bot), (cx + plate_half_w, y_body_bot), style="thick")
    # Flush engagement-end termination line strictly along mating face y_interface!
    dwg.line((cx - r_maj, y_interface), (cx + r_maj, y_interface), style="thick")

    # Engaged stud portion (external thread convention) + 45° bottom chamfer
    y_bm_ch = y_bm + chamf
    dwg.line((cx - r_maj, y_interface), (cx - r_maj, y_bm_ch), style="thick")
    dwg.line((cx + r_maj, y_interface), (cx + r_maj, y_bm_ch), style="thick")
    dwg.line((cx - r_min, y_interface), (cx - r_min, y_bm), style="thin")
    dwg.line((cx + r_min, y_interface), (cx + r_min, y_bm), style="thin")
    dwg.line((cx - r_maj, y_bm_ch), (cx - r_min, y_bm), style="thick")
    dwg.line((cx + r_maj, y_bm_ch), (cx + r_min, y_bm), style="thick")
    dwg.line((cx - r_min, y_bm), (cx + r_min, y_bm), style="thick")

    # Unengaged internal tapped hole (0.5d thread + 0.5d drill reserve + 120° cone)
    dwg.line((cx - r_maj, y_bm), (cx - r_maj, y_tap_end), style="thin")
    dwg.line((cx + r_maj, y_bm), (cx + r_maj, y_tap_end), style="thin")
    dwg.line((cx - r_maj, y_tap_end), (cx + r_maj, y_tap_end), style="thick")
    dwg.line((cx - r_min, y_bm), (cx - r_min, y_drill), style="thick")
    dwg.line((cx + r_min, y_bm), (cx + r_min, y_drill), style="thick")
    dwg.line((cx - r_min, y_drill), (cx, y_tip), style="thick")
    dwg.line((cx + r_min, y_drill), (cx, y_tip), style="thick")

    # Washer, hex nut, upper stud shank + nut-end thread termination inside upper plate
    y_w_top = y_top1 + 0.15 * d
    dwg.rect(cx - 1.1 * d, y_top1, 2.2 * d, 0.15 * d, style="thick", fill="#fff")
    y_nut_top = _draw_hex_front(dwg, cx, y_w_top, d, 0.8 * d, up=True)
    y_thr_top = y_interface + 0.35 * t1
    y_stud_top = y_nut_top + 0.25 * d
    y_ch_top = y_stud_top - chamf
    dwg.line((cx - r_maj, y_interface), (cx - r_maj, y_top1), style="thick")
    dwg.line((cx + r_maj, y_interface), (cx + r_maj, y_top1), style="thick")
    dwg.line((cx - r_maj, y_thr_top), (cx + r_maj, y_thr_top), style="thick")
    dwg.line((cx - r_min, y_thr_top), (cx - r_min, y_top1), style="thin")
    dwg.line((cx + r_min, y_thr_top), (cx + r_min, y_top1), style="thin")
    dwg.line((cx - r_maj, y_nut_top), (cx - r_maj, y_ch_top), style="thick")
    dwg.line((cx + r_maj, y_nut_top), (cx + r_maj, y_ch_top), style="thick")
    dwg.line((cx - r_min, y_nut_top), (cx - r_min, y_stud_top), style="thin")
    dwg.line((cx + r_min, y_nut_top), (cx + r_min, y_stud_top), style="thin")
    dwg.line((cx - r_maj, y_ch_top), (cx - r_min, y_stud_top), style="thick")
    dwg.line((cx + r_maj, y_ch_top), (cx + r_min, y_stud_top), style="thick")
    dwg.line((cx - r_min, y_stud_top), (cx + r_min, y_stud_top), style="thick")
    dwg.line((cx, y_body_bot - 3.5), (cx, y_stud_top + 3.5), style="center")

    if top_view_cy is not None:
        _draw_fastener_top_view(dwg, cx, top_view_cy, d, plate_half_w, plate_half_w * 0.85)
    return {"y_stud_top": y_stud_top, "y_body_bot": y_body_bot, "y_tip": y_tip}


def draw_shaft_keyway_section(
    dwg: GBDrawing,
    cx: float,
    cy: float,
    d: float = 25.0,
    b: float = 8.0,
    t1: float = 4.0,
    side: str = "right",
    dim: bool = True,
) -> List[Point]:
    """
    Draw MOOC9/GB removed cross-section (移出断面) of a shaft with a parallel keyway:
      - Notched circle hatched 45°, thick outer contour & keyway slot floor/walls.
      - Optional GB dimensions: keyway width `b` and remaining thickness `d - t1`.
    side: 'right' | 'top' | 'left'.
    """
    r = d / 2.0
    hb = b / 2.0
    if hb >= r or t1 <= 0 or t1 >= d:
        raise ValueError(f"Invalid keyway geometry: d={d}, b={b}, t1={t1}")
    ang_half = math.asin(hb / r)
    x_floor = r - t1

    # Build notched circle in canonical 'right' orientation (slot centered at +X)
    n_arc = 48
    pts_local: List[Point] = []
    for i in range(n_arc + 1):
        a = ang_half + (2.0 * math.pi - 2.0 * ang_half) * i / n_arc
        pts_local.append((r * math.cos(a), r * math.sin(a)))
    pts_local.append((x_floor, -hb))
    pts_local.append((x_floor, hb))

    rot_map = {"right": 0.0, "top": 90.0, "left": 180.0}
    if side not in rot_map:
        raise ValueError("side must be 'right', 'top', or 'left'")
    rot_rad = math.radians(rot_map[side])
    poly = [(cx + _rot(p, rot_rad)[0], cy + _rot(p, rot_rad)[1]) for p in pts_local]

    dwg.hatch_polygon(poly, spacing=2.4, angle_deg=45.0)
    dwg.polyline(poly, style="thick", closed=True)
    dwg.centerlines_circle(cx, cy, r, overhang=3.5)

    if dim:
        rem_txt = _fmt(d - t1)
        b_txt = _fmt(b)
        if side == "right":
            dwg.dim_linear((cx + x_floor, cy - hb), (cx + x_floor, cy + hb), offset=-11.5, text=b_txt, arrows_outside=True, text_bg_pad=0.35)
            dwg.dim_linear((cx - r, cy), (cx + x_floor, cy), offset=-(r + 7.5), text=rem_txt, draw_ext1=False, draw_ext2=False, text_bg_pad=0.35)
            dwg.line((cx - r, cy), (cx - r, cy - r - 10.0), style="dim")
            dwg.line((cx + x_floor, cy - hb), (cx + x_floor, cy - r - 10.0), style="dim")
        elif side == "top":
            dwg.dim_linear((cx - hb, cy + x_floor), (cx + hb, cy + x_floor), offset=11.5, text=b_txt, arrows_outside=True, text_bg_pad=0.35)
            dwg.dim_linear((cx, cy - r), (cx, cy + x_floor), offset=-(r + 7.5), text=rem_txt, draw_ext1=False, draw_ext2=False, text_bg_pad=0.35)
            dwg.line((cx, cy - r), (cx + r + 10.0, cy - r), style="dim")
            dwg.line((cx + hb, cy + x_floor), (cx + r + 10.0, cy + x_floor), style="dim")
        else:
            dwg.dim_linear((cx - x_floor, cy + hb), (cx - x_floor, cy - hb), offset=-11.5, text=b_txt, arrows_outside=True, text_bg_pad=0.35)
            dwg.dim_linear((cx - x_floor, cy), (cx + r, cy), offset=-(r + 7.5), text=rem_txt, draw_ext1=False, draw_ext2=False, text_bg_pad=0.35)
            dwg.line((cx + r, cy), (cx + r, cy - r - 10.0), style="dim")
            dwg.line((cx - x_floor, cy - hb), (cx - x_floor, cy - r - 10.0), style="dim")
    return poly


def divide_segment_proportional(p1: Point, p2: Point, ratio: float) -> Point:
    """
    Exact 定比性 (constant ratio) point transfer for 侧平线 (profile lines):
    returns p1 + ratio * (p2 - p1), requiring 0.0 <= ratio <= 1.0.
    """
    if not (0.0 <= ratio <= 1.0):
        raise ValueError(f"ratio must be in [0, 1], got {ratio}")
    return (p1[0] + ratio * (p2[0] - p1[0]), p1[1] + ratio * (p2[1] - p1[1]))


def draw_equal_dia_tee_front(
    dwg: GBDrawing,
    cx: float,
    cy: float,
    R_out: float = 24.0,
    R_in: float = 16.0,
    half_len: float = 40.0,
    down_len: float = 34.0,
) -> None:
    """
    Draw the front view of a hollow equal-diameter orthogonal cylinder tee (五、2):
      - Horizontal main cylinder (R_out / R_in) spanning [cx - half_len, cx + half_len].
      - Vertical branch cylinder (R_out / R_in) going downward to cy - down_len.
      - Outer intersection = thick 45° V-lines meeting at (cx, cy).
      - Inner bore intersection = dashed 45° V-lines meeting at (cx, cy).
    """
    if not (0.0 < R_in < R_out):
        raise ValueError("Require 0 < R_in < R_out")
    # Horizontal outer walls & end caps
    dwg.line((cx - half_len, cy + R_out), (cx + half_len, cy + R_out), style="thick")
    dwg.line((cx - half_len, cy - R_out), (cx - R_out, cy - R_out), style="thick")
    dwg.line((cx + R_out, cy - R_out), (cx + half_len, cy - R_out), style="thick")
    dwg.line((cx - half_len, cy - R_out), (cx - half_len, cy + R_out), style="thick")
    dwg.line((cx + half_len, cy - R_out), (cx + half_len, cy + R_out), style="thick")
    # Vertical branch outer walls & bottom cap
    dwg.line((cx - R_out, cy - R_out), (cx - R_out, cy - down_len), style="thick")
    dwg.line((cx + R_out, cy - R_out), (cx + R_out, cy - down_len), style="thick")
    dwg.line((cx - R_out, cy - down_len), (cx + R_out, cy - down_len), style="thick")
    # Outer equal-dia intersection: thick 45° V-lines meeting at center (cx, cy)
    dwg.line((cx - R_out, cy - R_out), (cx, cy), style="thick")
    dwg.line((cx + R_out, cy - R_out), (cx, cy), style="thick")
    # Horizontal inner bore (dashed)
    dwg.line((cx - half_len, cy + R_in), (cx + half_len, cy + R_in), style="dashed")
    dwg.line((cx - half_len, cy - R_in), (cx - R_in, cy - R_in), style="dashed")
    dwg.line((cx + R_in, cy - R_in), (cx + half_len, cy - R_in), style="dashed")
    # Vertical branch inner bore (dashed)
    dwg.line((cx - R_in, cy - R_in), (cx - R_in, cy - down_len), style="dashed")
    dwg.line((cx + R_in, cy - R_in), (cx + R_in, cy - down_len), style="dashed")
    # Inner equal-dia intersection: dashed 45° V-lines meeting at center (cx, cy)
    dwg.line((cx - R_in, cy - R_in), (cx, cy), style="dashed")
    dwg.line((cx + R_in, cy - R_in), (cx, cy), style="dashed")
    # Axes
    dwg.line((cx - half_len - 4.0, cy), (cx + half_len + 4.0, cy), style="center")
    dwg.line((cx, cy - down_len - 4.0), (cx, cy + R_out + 4.0), style="center")


def change_of_plane_project(
    pt_keep: Point,
    old_dist: float,
    axis_p1: Point,
    axis_p2: Point,
    side: int = 1,
) -> Tuple[Point, Point]:
    """
    Analytical Change-of-Plane (换面法, Flash Ch.6) 2D point projection:
      1. Projects retained point `pt_keep` orthogonally onto new axis (axis_p1 -> axis_p2).
      2. Offsets perpendicularly by `old_dist` (distance of replaced view to old axis)
         along `side` (+1 = left normal of axis_p1->axis_p2, -1 = right normal).
    Returns (new_pt, foot_on_axis).
    """
    dx, dy = axis_p2[0] - axis_p1[0], axis_p2[1] - axis_p1[1]
    L = math.hypot(dx, dy)
    if L < 1e-9:
        raise ValueError("New projection axis endpoints must be distinct.")
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux  # left normal
    t = (pt_keep[0] - axis_p1[0]) * ux + (pt_keep[1] - axis_p1[1]) * uy
    foot = (axis_p1[0] + t * ux, axis_p1[1] + t * uy)
    sgn = 1.0 if side >= 0 else -1.0
    new_pt = (foot[0] + sgn * old_dist * nx, foot[1] + sgn * old_dist * ny)
    return new_pt, foot


def iso_project(x: float, y: float, z: float, origin: Point = (0.0, 0.0), scale: float = 1.0) -> Point:
    """Isometric projection (正等轴测图): 120 deg axes, simplified scale p=q=r=1."""
    c30, s30 = math.cos(math.radians(30.0)), math.sin(math.radians(30.0))
    px = origin[0] + scale * ((x - y) * c30)
    py = origin[1] + scale * (z - (x + y) * s30)
    return (px, py)


def oblique_project(x: float, y: float, z: float, origin: Point = (0.0, 0.0), scale: float = 1.0) -> Point:
    """Oblique dimetric projection (斜二等轴测图): X-Z true shape (p=r=1), Y at 45 deg (q=0.5)."""
    c45 = math.cos(math.radians(45.0))
    px = origin[0] + scale * (x - 0.5 * y * c45)
    py = origin[1] + scale * (z - 0.5 * y * c45)
    return (px, py)


if __name__ == "__main__":
    print("gb_draw.py self-check: pure stdlib GB/T vector/DXF/PNG engine ready.")
    print("Available sheets:", ", ".join(SHEET_SIZES.keys()))
