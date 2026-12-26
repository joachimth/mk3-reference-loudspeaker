#!/usr/bin/env python3
"""
Generate dimensioned SVG drawings for the Mk3 cabinet.

Parses cabinet.scad + driver SCAD files for all dimensions, then produces:
  - 12 SVG drawings (overview + per-panel cut drawings)
  - 12 individual PDF files (one per drawing, via rsvg-convert)
  - mk3-cabinet-drawings.pdf (all drawings in one PDF, logical order)
  - index.html (interactive browser viewer with navigation + download)

Usage:
    python3 generate_drawings.py                    # write to assets/drawings/
    python3 generate_drawings.py --outdir /tmp/     # custom output
    python3 generate_drawings.py --no-pdf           # skip PDF generation
"""
import os
import re
import math
import json
import textwrap
import subprocess

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.dirname(_SCRIPT_DIR)
_CAB_SCAD = os.path.join(_REPO_ROOT, "cad", "cabinet.scad")
_WG_SCAD = os.path.join(_REPO_ROOT, "cad", "waveguide.scad")
_MID_SCAD = os.path.join(_REPO_ROOT, "cad", "midrange.scad")

# Drawing metadata — defines order in combined PDF and HTML viewer
DRAWING_INFO = [
    # (stem, display name, category, description)
    ("assembly_dims",      "Assembly Drawing",    "Overview",  "Overall dimensions, driver heights, internal layout"),
    ("cut_list",           "Cut List",            "Overview",  "All panels with dimensions and quantities"),
    ("front_baffle",       "Front Baffle",        "Overview",  "Full baffle with mid + waveguide cutouts and pilot holes"),
    ("side_panel",         "Side Panel",          "Overview",  "Side panel with woofer cutout and shelf brace positions"),
    ("panel_front_baffle", "Front Baffle",        "Per Panel", "Cut drawing: rounded vertical edges, mid + waveguide cutouts"),
    ("panel_back",         "Back Panel",          "Per Panel", "Cut drawing: fits inside, between the sides"),
    ("panel_side_left",    "Side Panel L",        "Per Panel", "Cut drawing: woofer cutout, left side"),
    ("panel_side_right",   "Side Panel R",        "Per Panel", "Cut drawing: woofer cutout, right side (mirrored)"),
    ("panel_top",          "Top Panel",           "Per Panel", "Cut drawing: fits between the sides"),
    ("panel_bottom",       "Bottom Panel",        "Per Panel", "Cut drawing: fits between the sides"),
    ("panel_divider",      "Divider Plate",       "Per Panel", "Cut drawing: tilted in the cabinet, both ends bevelled"),
    ("panel_shelf_brace",  "Shelf Brace ×3",      "Per Panel", "Cut drawing: ring shelf, 3 pieces"),
    ("panel_woofer_brace", "Woofer Brace Bars ×2","Per Panel", "Cut drawing: two bars at the woofer line"),
    ("pine_cutplan",       "Pine Board Cut Plan", "Alt. Material", "5× 25×620×2420 mm massiv fyr (Jem & Fix) — ET PAR (venstre + højre)"),
]


# ============================================================
#  SCAD parsing
# ============================================================
def _parse_var(text, name):
    """Extract a simple numeric variable from SCAD source."""
    pat = rf"^\s*{re.escape(name)}\s*=\s*([0-9.]+)\s*;"
    for line in text.splitlines():
        m = re.match(pat, line)
        if m:
            return float(m.group(1))
    return None


def _parse_list(text, name):
    """Extract a list like [160, 330, 730] from SCAD source."""
    pat = rf"^\s*{re.escape(name)}\s*=\s*\[([0-9,\s]+)\]\s*;"
    for line in text.splitlines():
        m = re.match(pat, line)
        if m:
            return [float(x.strip()) for x in m.group(1).split(",")]
    return None


def _mid_magnet_start(mid):
    """Depth behind the flange front where the midrange magnet begins [mm]."""
    m = re.search(r"^\s*magnet_start_z\s*=\s*-\s*([0-9.]+)\s*;", mid, re.M)
    return float(m.group(1))


def _wg_front_z(wg):
    """z of the flange front in the waveguide's own frame (throat at 0)."""
    return (_parse_var(wg, "D_os") + _parse_var(wg, "Lr")
            + _parse_var(wg, "protrusion") - _parse_var(wg, "flange_thick"))


def _wg_bore_r(wg, z, theta_name):
    """Bore radius at depth z: the same profile as prof_r() in waveguide.scad."""
    rt = _parse_var(wg, "throat_d") / 2
    d_os, l_r = _parse_var(wg, "D_os"), _parse_var(wg, "Lr")
    tan = math.tan(math.radians(_parse_var(wg, theta_name)))
    if z <= d_os:
        return math.hypot(rt, z * tan)
    r_e = math.hypot(rt, d_os * tan)
    a0 = math.atan(d_os * tan ** 2 / r_e)
    roll = l_r / (1 - math.sin(a0))
    return r_e + roll * (math.cos(a0)
                         - math.cos(math.asin(min(1, math.sin(a0) + (z - d_os) / roll))))


def panel_sizes(p, wall=None):
    """Finished panel sizes (width, height) for one way of joining the box.

    The front covers the whole front. The sides stand behind it and run the
    full height. Top, bottom and back fit between the sides, and the back
    between top and bottom. The box inside is then W, D and H less two walls.
    """
    t = p["wall"] if wall is None else wall
    w_in, d_in, h_in = p["W"] - 2 * t, p["D"] - 2 * t, p["H"] - 2 * t
    tilt = math.radians(p["divider_tilt"])
    slope = d_in / math.cos(tilt)
    return {
        "front": (p["W"], p["H"]),
        "side": (p["D"] - t, p["H"]),
        "top": (w_in, p["D"] - t),
        "back": (w_in, h_in),
        "shelf": (w_in, d_in),
        "divider": (w_in, slope),
        "divider_blank": (w_in, slope + t * math.tan(tilt)),
    }


def load_params():
    """Load all dimensions from cabinet.scad, waveguide.scad, midrange.scad."""
    with open(_CAB_SCAD) as f:
        cab = f.read()
    with open(_WG_SCAD) as f:
        wg = f.read()
    with open(_MID_SCAD) as f:
        mid = f.read()

    p = {}
    # Cabinet shell
    p["W"] = _parse_var(cab, "W")
    p["D"] = _parse_var(cab, "D")
    p["H"] = _parse_var(cab, "H")
    p["wall"] = _parse_var(cab, "wall")
    p["round_r"] = _parse_var(cab, "round_r")

    # Woofer
    p["woofer_frame_d"] = _parse_var(cab, "woofer_frame_d")
    p["woofer_cut_d"] = _parse_var(cab, "woofer_cut_d")
    p["woofer_bcd"] = _parse_var(cab, "woofer_bcd")
    p["woofer_hole_d"] = _parse_var(cab, "woofer_hole_d")
    p["woofer_n_holes"] = int(_parse_var(cab, "woofer_n_holes"))
    p["woofer_depth"] = _parse_var(cab, "woofer_depth")
    p["woofer_z"] = _parse_var(cab, "woofer_z")

    # Midrange placement
    p["mid_z"] = _parse_var(cab, "mid_z")
    p["cc"] = _parse_var(cab, "cc")
    p["tw_z"] = p["mid_z"] - p["cc"]

    # Midrange dims (from midrange.scad)
    p["mid_face_d"] = _parse_var(mid, "flange_od")
    p["mid_flange_t"] = _parse_var(mid, "flange_tyk")
    p["mid_cut_d"] = _parse_var(mid, "udskaering_dia") + 1.0  # +clearance
    p["mid_bcd"] = _parse_var(mid, "bolt_cirkel")
    p["mid_hole_d"] = _parse_var(mid, "bolt_hul_dia")
    p["mid_n_holes"] = int(_parse_var(mid, "antal_huller"))
    p["mid_bolt_offset"] = _parse_var(mid, "bolt_offset")
    p["mid_depth"] = _parse_var(mid, "total_dybde")

    # Waveguide dims (from waveguide.scad)
    p["wg_flange_w"] = _parse_var(wg, "flange_w")
    p["wg_flange_h"] = _parse_var(wg, "flange_h")
    p["wg_flange_t"] = _parse_var(wg, "flange_thick")
    p["wg_flange_r"] = _parse_var(wg, "corner_r")
    p["wg_bcd_x"] = _parse_var(wg, "baf_bcd_x")
    p["wg_bcd_y"] = _parse_var(wg, "baf_bcd_y")

    # Bracing
    p["shelf_zs"] = _parse_list(cab, "shelf_zs") or [160, 330, 730]
    p["shelf_rim"] = _parse_var(cab, "shelf_rim") or 45
    p["divider_tilt"] = _parse_var(cab, "divider_tilt") or 19
    p["divider_mid_clear"] = _parse_var(cab, "divider_mid_clear")
    for k in ("brace_bar_d", "brace_bar_t", "brace_bar_end", "brace_bar_run"):
        p[k] = _parse_var(cab, k)

    # Midrange basket, for the divider's front edge (mid_basket_r_at in midrange.scad)
    r_cut = _parse_var(mid, "udskaering_dia") / 2
    r_mag = _parse_var(mid, "magnet_dia") / 2
    z_mag = _mid_magnet_start(mid)
    t = (p["wall"] - p["mid_flange_t"]) / (z_mag - p["mid_flange_t"])
    basket_r = r_cut + (r_mag - r_cut) * min(max(t, 0.0), 1.0)
    p["divider_front_z"] = p["mid_z"] - basket_r - p["divider_mid_clear"]

    # Waveguide body hole: half axes at the recess bottom and at the inner face
    p["wg_fit_clear"] = _parse_var(cab, "wg_fit_clear")
    p["mid_fit_clear"] = _parse_var(cab, "mid_fit_clear")
    body_clear = _parse_var(cab, "wg_body_clear")
    front_z = _wg_front_z(wg)
    for key, depth in (("o", p["wg_flange_t"]), ("i", p["wall"])):
        for axis, theta in (("rx", "theta_h"), ("ry", "theta_v")):
            p[f"wg_{axis}_{key}"] = (_wg_bore_r(wg, front_z - depth, theta)
                                     + _parse_var(wg, "wall") + body_clear)

    # Derived
    p["w_in"] = p["W"] - 2 * p["wall"]
    p["d_in"] = p["D"] - 2 * p["wall"]
    p["h_in"] = p["H"] - 2 * p["wall"]

    # Validate
    for k, v in p.items():
        if v is None and k != "shelf_zs":
            raise ValueError(f"Could not parse '{k}' from SCAD files")

    return p


# ============================================================
#  SVG helpers
# ============================================================
def _est_text_width(text, font_size=16):
    """Estimate rendered text width in pixels (sans-serif ~0.75 × font_size × len)."""
    return len(text) * font_size * 0.75

def _min_width(title, subtitle="", margin=80, extra=40):
    """Calculate minimum SVG width to fit title + subtitle without clipping."""
    w = _est_text_width(title, 16) + extra
    if subtitle:
        w = max(w, _est_text_width(subtitle, 10) + extra)
    return int(w + 2 * margin)

class SVG:
    """Simple SVG builder with dimension-line primitives."""

    def __init__(self, width, height, title=""):
        self.w = width
        self.h = height
        self.title = title
        self.elements = []
        self.styles = textwrap.dedent("""\
            .panel { fill: #f5f0e0; stroke: #333; stroke-width: 1.5; }
            .cutout { fill: none; stroke: #c0392b; stroke-width: 1.2; stroke-dasharray: 6,3; }
            .rebate { fill: #faebe0; stroke: #e67e22; stroke-width: 1.0; stroke-dasharray: 4,2; }
            .pilot { fill: #333; }
            .dim-line { stroke: #2980b9; stroke-width: 0.8; fill: none; }
            .dim-text { fill: #2980b9; font-family: sans-serif; font-size: 11px; text-anchor: middle; }
            .dim-text-v { fill: #2980b9; font-family: sans-serif; font-size: 11px; text-anchor: middle; }
            .label { fill: #333; font-family: sans-serif; font-size: 12px; text-anchor: middle; font-weight: bold; }
            .label-sm { fill: #555; font-family: sans-serif; font-size: 10px; text-anchor: middle; }
            .label-driver { fill: #c0392b; font-family: sans-serif; font-size: 11px; text-anchor: middle; font-weight: bold; }
            .title-text { fill: #222; font-family: sans-serif; font-size: 16px; font-weight: bold; }
            .subtitle { fill: #555; font-family: sans-serif; font-size: 10px; }
            .note { fill: #555; font-family: sans-serif; font-size: 10px; }
            .arrow { stroke: #2980b9; stroke-width: 0.8; fill: #2980b9; }
            .center-line { stroke: #888; stroke-width: 0.5; stroke-dasharray: 8,3,2,3; }
        """)

    def rect(self, x, y, w, h, cls="panel", rx=0):
        rx_attr = f' rx="{rx}" ry="{rx}"' if rx else ""
        self.elements.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" class="{cls}"{rx_attr}/>'  )

    def rrect(self, x, y, w, h, r, cls="panel"):
        """Rounded rectangle (all corners same radius)."""
        self.elements.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="{r:.1f}" ry="{r:.1f}" class="{cls}"/>'
        )

    def circle(self, cx, cy, r, cls="cutout"):
        self.elements.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" class="{cls}"/>')

    def line(self, x1, y1, x2, y2, cls="dim-line"):
        self.elements.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="{cls}"/>')

    def text(self, x, y, text, cls="label"):
        escaped = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.elements.append(f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}">{escaped}</text>')

    def text_r(self, x, y, text, cls="dim-text-v", angle=-90):
        """Rotated text (for vertical dimension labels)."""
        escaped = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.elements.append(
            f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" '
            f'transform="rotate({angle} {x:.1f} {y:.1f})">{escaped}</text>'
        )

    def text_wrap(self, x, y, text, cls="title-text", max_width=None, line_height=None):
        """Left-aligned text that word-wraps to multiple lines if it exceeds max_width.
        Returns the y position of the last line."""
        if max_width is None:
            max_width = self.w - x - 15
        if line_height is None:
            line_height = 18 if cls == "title-text" else 13
        font_size = 16 if cls == "title-text" else 10

        if _est_text_width(text, font_size) <= max_width:
            self.text(x, y, text, cls)
            return y

        words = text.split()
        lines = []
        current = []
        for word in words:
            test = " ".join(current + [word])
            if _est_text_width(test, font_size) <= max_width:
                current.append(word)
            else:
                if current:
                    lines.append(" ".join(current))
                current = [word]
        if current:
            lines.append(" ".join(current))

        for i, line in enumerate(lines):
            self.text(x, y + i * line_height, line, cls)
        return y + (len(lines) - 1) * line_height

    def dim_h(self, x1, x2, y, offset=25, label=None):
        """Horizontal dimension of an edge at height y. offset > 0 puts it below, < 0 above."""
        if label is None:
            label = f"{x2 - x1:.0f}"
        at = y + offset
        beyond = 4 if offset > 0 else -4
        for x in (x1, x2):
            self.line(x, y + beyond / 2, x, at + beyond, cls="dim-line")
        self.line(x1, at, x2, at, cls="dim-line")
        self._arrow_h(x1, at, +1)
        self._arrow_h(x2, at, -1)
        self.text((x1 + x2) / 2, at - 4, label, cls="dim-text")

    def dim_v(self, y1, y2, x, offset=25, label=None):
        """Vertical dimension of an edge at x. offset > 0 puts it to the right, < 0 to the left."""
        if label is None:
            label = f"{abs(y2 - y1):.0f}"
        y1, y2 = min(y1, y2), max(y1, y2)
        at = x + offset
        beyond = 4 if offset > 0 else -4
        for y in (y1, y2):
            self.line(x + beyond / 2, y, at + beyond, y, cls="dim-line")
        self.line(at, y1, at, y2, cls="dim-line")
        self._arrow_v(y1, at, +1)
        self._arrow_v(y2, at, -1)
        self.text_r(at - 5, (y1 + y2) / 2, label)

    def _arrow_h(self, x, y, direction):
        s = 4
        self.elements.append(
            f'<polygon points="{x:.1f},{y:.1f} {x + direction*s:.1f},{y-s/2:.1f} '
            f'{x + direction*s:.1f},{y+s/2:.1f}" class="arrow"/>'
        )

    def _arrow_v(self, y, x, direction):
        s = 4
        self.elements.append(
            f'<polygon points="{x:.1f},{y:.1f} {x-s/2:.1f},{y + direction*s:.1f} '
            f'{x+s/2:.1f},{y + direction*s:.1f}" class="arrow"/>'
        )

    def ellipse(self, cx, cy, rx, ry, cls="cutout"):
        self.elements.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" class="{cls}"/>')

    def center_cross(self, cx, cy, size=6):
        """Draw a center cross (for hole centers)."""
        self.line(cx - size, cy, cx + size, cy, cls="center-line")
        self.line(cx, cy - size, cx, cy + size, cls="center-line")

    def render(self):
        svg = f'<?xml version="1.0" encoding="UTF-8"?>\n'
        svg += f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">\n'
        svg += f'<style>{self.styles}</style>\n'
        svg += f'<rect width="{self.w}" height="{self.h}" fill="white"/>\n'
        svg += "\n".join(self.elements)
        svg += "\n</svg>\n"
        return svg


# ============================================================
#  Drawing generators
# ============================================================
def _draw_front(svg, p, px, py, pw, ph, sc):
    """The front's outline, the edge of the roundover and the cutouts. Returns the driver heights."""
    svg.rect(px, py, pw, ph, "panel")
    rr = p["round_r"] * sc
    for x in (px + rr, px + pw - rr):
        svg.line(x, py, x, py + ph, "center-line")

    cx = px + pw / 2
    mid_y = py + ph - p["mid_z"] * sc
    tw_y = py + ph - p["tw_z"] * sc

    # Midrange: rebate, cutout, pilots
    svg.circle(cx, mid_y, (p["mid_face_d"] + p["mid_fit_clear"]) / 2 * sc, "rebate")
    svg.circle(cx, mid_y, p["mid_cut_d"] / 2 * sc, "cutout")
    svg.center_cross(cx, mid_y, 8)
    for i in range(p["mid_n_holes"]):
        a = math.radians(p["mid_bolt_offset"] + i * 360 / p["mid_n_holes"])
        svg.circle(cx + (p["mid_bcd"] / 2) * math.cos(a) * sc,
                   mid_y + (p["mid_bcd"] / 2) * math.sin(a) * sc, 1.5, "pilot")

    # Waveguide: flange recess, tapered body hole (both ends), pilots
    wg_w = (p["wg_flange_w"] + p["wg_fit_clear"]) * sc
    wg_h = (p["wg_flange_h"] + p["wg_fit_clear"]) * sc
    svg.rrect(cx - wg_w / 2, tw_y - wg_h / 2, wg_w, wg_h, p["wg_flange_r"] * sc, "rebate")
    svg.ellipse(cx, tw_y, p["wg_rx_o"] * sc, p["wg_ry_o"] * sc, "rebate")
    svg.ellipse(cx, tw_y, p["wg_rx_i"] * sc, p["wg_ry_i"] * sc, "cutout")
    svg.center_cross(cx, tw_y, 8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            svg.circle(cx + sx * (p["wg_bcd_x"] / 2) * sc,
                       tw_y + sy * (p["wg_bcd_y"] / 2) * sc, 1.5, "pilot")
    return cx, mid_y, tw_y


def _front_notes(p):
    """What to cut in the front, one line each."""
    return [
        f"Midrange 18W/4424G00: hole Ø{p['mid_cut_d']:.1f}, rebate Ø{p['mid_face_d'] + p['mid_fit_clear']:.1f} × {p['mid_flange_t']:.1f} deep, {p['mid_n_holes']} pilots Ø3 on Ø{p['mid_bcd']:.0f}.",
        f"Waveguide: recess {p['wg_flange_w'] + p['wg_fit_clear']:.1f} × {p['wg_flange_h'] + p['wg_fit_clear']:.1f} × {p['wg_flange_t']:.0f} deep, corners R{p['wg_flange_r']:.0f}, 4 pilots Ø3 at {p['wg_bcd_x']:.0f} × {p['wg_bcd_y']:.0f}.",
        f"Waveguide hole is tapered: {2 * p['wg_rx_o']:.0f} × {2 * p['wg_ry_o']:.0f} at the recess bottom, {2 * p['wg_rx_i']:.0f} × {2 * p['wg_ry_i']:.0f} at the inside face.",
        f"Round the two vertical front edges R{p['round_r']:.0f} (dash-dot lines) after gluing. Top and bottom stay square.",
        "Red dashed: through cut. Orange: rebate or taper. Dots: pilots. Test each cut on the real part first.",
    ]


def gen_front_baffle(p, outdir, filename="front_baffle.svg",
                     title="Mk3 Front Baffle — Cutout & Hole Layout"):
    """Front baffle with midrange + waveguide cutouts, rebates, pilot holes."""
    svg = SVG(100, 100)
    px, py, pw, ph, sc = _panel_base(
        svg, p, p["W"], p["H"], title,
        f"{p['W']:.0f} × {p['H']:.0f} mm, {p['wall']:.0f} mm ply, seen from the front",
        notes=_front_notes(p))
    cx, mid_y, tw_y = _draw_front(svg, p, px, py, pw, ph, sc)

    _dim_outer(svg, px, py, pw, ph, f"W={p['W']:.0f}", f"H={p['H']:.0f}")
    svg.dim_v(py + ph, mid_y, px, offset=-48, label=f"z={p['mid_z']:.0f}")
    svg.dim_v(py + ph, tw_y, px, offset=-72, label=f"z={p['tw_z']:.0f}")
    svg.dim_v(mid_y, tw_y, px + pw, offset=28, label=f"cc={p['cc']:.0f}")
    svg.line(cx, py - 5, cx, py + ph + 5, "center-line")

    outpath = os.path.join(outdir, filename)
    with open(outpath, "w") as f:
        f.write(svg.render())
    return outpath


def gen_side_panel(p, outdir):
    """Side panel with woofer cutout + pilot holes."""
    return gen_panel_side(p, outdir, "left", "side_panel.svg",
                          "Mk3 Side Panel — Woofer Cutout & Hole Layout")


def gen_cut_list(p, outdir):
    """Panel cut list with dimensions, quantities, and notes."""
    W, D, H, wall = p["W"], p["D"], p["H"], p["wall"]

    size = panel_sizes(p)
    cut = (f"Hole Ø{p['woofer_cut_d']:.0f}, {p['woofer_n_holes']} pilots on Ø{p['woofer_bcd']:.0f}")
    layers = round(p["brace_bar_t"] / wall)
    panels = [
        ("Front baffle", *size["front"], 1, f"Covers the box. R{p['round_r']:.0f} on the two vertical edges"),
        ("Side panel L", *size["side"], 1, f"Behind the front. {cut}"),
        ("Side panel R", *size["side"], 1, "Mirror image of L"),
        ("Back panel", *size["back"], 1, "Between sides, top and bottom"),
        ("Top panel", *size["top"], 1, "Between the sides"),
        ("Bottom panel", *size["top"], 1, "Between the sides"),
        ("Divider plate", *size["divider_blank"], 1,
         f"Tilted {p['divider_tilt']:.0f}°, both ends bevelled to {size['divider'][1]:.0f} mm"),
        ("Ring shelf", *size["shelf"], len(p["shelf_zs"]),
         f"Rim {p['shelf_rim']:.0f} mm, underside at z={'/'.join(f'{z:.0f}' for z in p['shelf_zs'])}"),
        ("Woofer brace bar", p["w_in"], p["brace_bar_d"], 2 * layers,
         f"Two bars of {layers} glued layers, ends cut at an angle"),
    ]

    row_h = 32
    header_h = 60
    col_x = [20, 170, 260, 340, 420, 600]
    col_labels = ["Panel", "Width (mm)", "Height/Depth (mm)", "Qty", "Thickness", "Notes"]
    total_h = header_h + len(panels) * row_h + 115
    total_w = 860

    svg = SVG(total_w, total_h, "Cut List")
    svg.text_wrap(15, 25, "Mk3 Cabinet — Panel Cut List", "title-text")
    svg.text_wrap(15, 44, f"Material: {wall:.0f} mm birch plywood  |  External: {W:.0f} × {D:.0f} × {H:.0f} mm", "subtitle")

    # Header
    svg.rect(15, header_h - 10, total_w - 30, row_h, "panel")
    for i, label in enumerate(col_labels):
        if label == "Panel":
            svg.text(col_x[i], header_h + 8, label, "note")
        elif label == "Notes":
            svg.text(col_x[i] - 90, header_h + 8, label, "note")
        else:
            svg.text(col_x[i] + 20, header_h + 8, label, "label-sm")

    # Rows
    total_area = 0
    for idx, (name, w, h, qty, notes) in enumerate(panels):
        y = header_h + row_h + idx * row_h
        if idx % 2 == 0:
            svg.rect(15, y, total_w - 30, row_h, cls="")  # no fill class needed
            svg.elements.append(f'<rect x="15" y="{y:.1f}" width="{total_w-30}" height="{row_h}" fill="#f8f8f4"/>')
        svg.text(col_x[0], y + 20, name, "note")
        svg.text(col_x[1] + 20, y + 20, f"{w:.0f}", "label-sm")
        svg.text(col_x[2] + 20, y + 20, f"{h:.0f}", "label-sm")
        svg.text(col_x[3] + 20, y + 20, str(qty), "label-sm")
        svg.text(col_x[4] + 20, y + 20, f"{wall:.0f}", "label-sm")
        svg.text(col_x[5] - 90, y + 20, notes, "note")
        total_area += w * h * qty

    # Summary
    sy = header_h + row_h + len(panels) * row_h + 20
    for i, note in enumerate((
            f"Pieces: {sum(q for _, _, _, q, _ in panels)}. Panel area: {total_area/1e6:.2f} m² for one cabinet, saw cuts and waste not counted.",
            f"Inside: {p['w_in']:.0f} × {p['d_in']:.0f} × {p['h_in']:.0f} mm. Measure the glued box before cutting divider, shelves and bars.",
            "Measure the drivers before cutting their holes. Not in the list: the coupling between the magnets (docs/08) and the terminal hole.",
            "All dimensions are read from cabinet.scad.")):
        svg.text(20, sy + 14 * i, note, "note")

    outpath = os.path.join(outdir, "cut_list.svg")
    with open(outpath, "w") as f:
        f.write(svg.render())
    return outpath


def gen_assembly_dims(p, outdir):
    """Assembly measurement drawing — overall dims, driver heights, spacing."""
    W, D, H = p["W"], p["D"], p["H"]
    wall = p["wall"]
    rr = p["round_r"]
    scale = 0.35
    margin = 100
    title = "Mk3 Cabinet — Assembly Measurement Drawing"

    # Two views: front elevation + side elevation
    view_w = max(W, D) * scale + margin + 40
    view_h = H * scale + margin
    dw = view_w * 2 + 60
    dh = view_h + 100
    svg = SVG(dw, dh, title)

    svg.text_wrap(15, 25, "Mk3 Cabinet — Assembly Measurement Drawing", "title-text")

    # --- Front elevation (left) ---
    fx = 95
    fy = 60
    fw = W * scale
    fh = H * scale

    svg.rect(fx, fy, fw, fh, "panel")
    for x in (fx + rr * scale, fx + fw - rr * scale):
        svg.line(x, fy, x, fy + fh, "center-line")
    svg.text(fx + fw / 2, fy - 8, "FRONT", "label")

    def fz(z):
        return fy + fh - z * scale

    fcx = fx + fw / 2

    # Mid (top)
    mid_r = p["mid_face_d"] / 2 * scale
    svg.circle(fcx, fz(p["mid_z"]), mid_r, "cutout")
    svg.text(fcx, fz(p["mid_z"]) + 3, "MID", "label-sm")

    # Tweeter (below)
    tw_w = p["wg_flange_w"] * scale
    tw_h = p["wg_flange_h"] * scale
    svg.rrect(fcx - tw_w / 2, fz(p["tw_z"]) - tw_h / 2, tw_w, tw_h, p["wg_flange_r"] * scale, "cutout")
    svg.text(fcx, fz(p["tw_z"]) + 3, "WG", "label-sm")

    # Dimensions on front view
    svg.dim_h(fx, fx + fw, fy + fh, offset=26, label=f"W={W:.0f}")
    svg.dim_v(fy, fy + fh, fx, offset=-20, label=f"H={H:.0f}")
    svg.dim_v(fy + fh, fz(p["mid_z"]), fx, offset=-44, label=f"{p['mid_z']:.0f}")
    svg.dim_v(fy + fh, fz(p["tw_z"]), fx, offset=-68, label=f"{p['tw_z']:.0f}")
    svg.dim_v(fz(p["mid_z"]), fz(p["tw_z"]), fx + fw, offset=26,
              label=f"cc={p['cc']:.0f}")

    # --- Side elevation (right) ---
    sx = view_w + 75
    sy = 60
    sw = D * scale
    sh = H * scale

    svg.rect(sx, sy, sw, sh, "panel")
    svg.text(sx + sw / 2, sy - 8, "SIDE (front to the right)", "label")

    def sz(z):
        return sy + sh - z * scale

    scx = sx + sw / 2

    # Woofer
    woofer_r = p["woofer_cut_d"] / 2 * scale
    svg.circle(scx, sz(p["woofer_z"]), woofer_r, "cutout")
    svg.text(scx, sz(p["woofer_z"]) - woofer_r - 8, "12SW", "label-sm")

    # Divider (tilted line)
    div_z_front = p["divider_front_z"]  # top face at the front, low end
    div_z_rear = div_z_front + p["d_in"] * math.tan(math.radians(p["divider_tilt"]))
    # Draw tilted line across the side view
    front_y = sz(div_z_front)
    rear_y = sz(div_z_rear)
    svg.line(sx + sw - wall * scale, front_y, sx + wall * scale, rear_y, "center-line")
    svg.text(sx + sw / 2, (front_y + rear_y) / 2 + 22, f"divider {p['divider_tilt']:.0f}°", "label-sm")

    # Shelf braces
    for shz in p["shelf_zs"]:
        shz_y = sz(shz)
        svg.line(sx + 5, shz_y, sx + sw - 5, shz_y, "center-line")

    # Dimensions on side view
    svg.dim_h(sx, sx + sw, sy + sh, offset=26, label=f"D={D:.0f}")
    svg.dim_v(sy, sy + sh, sx, offset=-20, label=f"H={H:.0f}")
    svg.dim_v(sy + sh, sz(p["woofer_z"]), sx, offset=-44, label=f"{p['woofer_z']:.0f}")

    # Notes at bottom
    ny = sy + sh + 58
    for i, note in enumerate((
            f"Inside: {p['w_in']:.0f} × {p['d_in']:.0f} × {p['h_in']:.0f} mm. Walls {wall:.0f} mm. Vertical front edges R{rr:.0f}.",
            f"Centres: midrange z={p['mid_z']:.0f}, waveguide z={p['tw_z']:.0f}, woofers z={p['woofer_z']:.0f} at half the depth.",
            f"Ring shelves, underside at z={'/'.join(f'{z:.0f}' for z in p['shelf_zs'])}.",
            f"Divider {p['divider_tilt']:.0f}°: top face z={div_z_front:.0f} at the front, z={div_z_rear:.0f} at the back.")):
        svg.text(15, ny + 14 * i, note, "note")

    outpath = os.path.join(outdir, "assembly_dims.svg")
    with open(outpath, "w") as f:
        f.write(svg.render())
    return outpath


# ============================================================
#  Per-panel cut drawings
# ============================================================
def _panel_base(svg, p, w_mm, h_mm, title, subtitle, scale=0.5, margin=100, notes=()):
    """Set up a standard panel drawing with title and return (px, py, pw, ph, scale)."""
    dw = w_mm * scale + 2 * margin
    svg.w = int(max(dw, 520))
    # Notes under the drawing, wrapped to the sheet
    per_line = int((svg.w - 30) / 5.2)
    lines = [ln for n in notes for ln in textwrap.wrap(n, per_line, subsequent_indent="   ")]
    svg.h = int(h_mm * scale + 2 * margin + 10 + 13 * len(lines))
    svg.elements = []

    px = (svg.w - w_mm * scale) / 2
    py = margin - 10
    pw = w_mm * scale
    ph = h_mm * scale

    svg.text(15, 24, title, "title-text")
    svg.text(15, 42, subtitle, "subtitle")
    for i, ln in enumerate(lines):
        svg.text(15, py + ph + 72 + 13 * i, ln, "note")
    return px, py, pw, ph, scale


def _dim_outer(svg, px, py, pw, ph, w_label, h_label):
    """Add standard outer dimension lines to a panel."""
    svg.dim_h(px, px + pw, py + ph, offset=28, label=w_label)
    svg.dim_v(py, py + ph, px, offset=-24, label=h_label)


def gen_panel_front_baffle(p, outdir):
    """Front baffle as a standalone per-panel cut drawing."""
    return gen_front_baffle(p, outdir, "panel_front_baffle.svg", "Front Baffle — Cut Drawing")


def _plain_panel(p, outdir, filename, title, size, notes):
    """A rectangle without cutouts."""
    svg = SVG(100, 100)
    w, h = size
    px, py, pw, ph, _ = _panel_base(
        svg, p, w, h, title, f"{w:.0f} × {h:.0f} mm, {p['wall']:.0f} mm ply, square edges",
        notes=notes)
    svg.rect(px, py, pw, ph, "panel")
    _dim_outer(svg, px, py, pw, ph, f"{w:.0f}", f"{h:.0f}")

    outpath = os.path.join(outdir, filename)
    with open(outpath, "w") as f:
        f.write(svg.render())
    return outpath


def gen_panel_back(p, outdir):
    """Back panel — fits inside the box."""
    return _plain_panel(p, outdir, "panel_back.svg", "Back Panel — Cut Drawing",
                        panel_sizes(p)["back"],
                        ["Fits between the sides and between top and bottom.",
                         "The hole for the terminals or the amplifier is not drawn: cut it for the part you buy."])


def gen_panel_side(p, outdir, side="left", filename=None, title=None):
    """Side panel with woofer cutout, seen from outside. Right is left mirrored."""
    w, h = panel_sizes(p)["side"]
    filename = filename or f"panel_side_{side}.svg"
    title = title or f"Side Panel {side.upper()} — Cut Drawing"
    # Distance from the panel's front edge (which stands behind the front) to the woofer
    from_front = p["D"] / 2 - p["wall"]
    # Seen from outside, the front edge is to the right on the left side panel
    front_right = side == "left"
    svg = SVG(100, 100)
    px, py, pw, ph, sc = _panel_base(
        svg, p, w, h, title,
        f"{w:.0f} × {h:.0f} mm, {p['wall']:.0f} mm ply, seen from outside",
        notes=[
            f"Woofer GRS 12SW-4HE: hole Ø{p['woofer_cut_d']:.0f}, centre {from_front:.0f} mm from the FRONT edge and {p['woofer_z']:.0f} mm from the bottom.",
            f"{p['woofer_n_holes']} pilots Ø3 on Ø{p['woofer_bcd']:.0f}. The driver's slots are {p['woofer_hole_d']:.1f} × 8.5 mm. Its frame (Ø{p['woofer_frame_d']:.0f}) lies on the panel.",
            f"Only {(p['woofer_bcd'] - p['woofer_hole_d'] - p['woofer_cut_d']) / 2:.1f} mm of wood is left between slot and hole: measure the driver and make a test cut first.",
            "Thin dash-dot lines: underside of the ring shelves (inside). The two sides are mirror images.",
        ])
    svg.rect(px, py, pw, ph, "panel")

    cx = px + (pw - from_front * sc if front_right else from_front * sc)
    wz = py + ph - p["woofer_z"] * sc
    svg.circle(cx, wz, p["woofer_frame_d"] / 2 * sc, "rebate")
    svg.circle(cx, wz, p["woofer_cut_d"] / 2 * sc, "cutout")
    svg.center_cross(cx, wz, 10)
    for i in range(p["woofer_n_holes"]):
        a = math.radians(i * 360 / p["woofer_n_holes"])
        svg.circle(cx + (p["woofer_bcd"] / 2) * math.cos(a) * sc,
                   wz + (p["woofer_bcd"] / 2) * math.sin(a) * sc, 1.5, "pilot")

    for sz in p["shelf_zs"]:
        y = py + ph - sz * sc
        svg.line(px + 5, y, px + pw - 5, y, "center-line")
        svg.text(px + pw + 40, y + 3, f"shelf z={sz:.0f}", "label-sm")

    svg.text(px + (pw - 24 if front_right else 24), py + 16, "FRONT", "label-sm")
    svg.text(px + (24 if front_right else pw - 24), py + 16, "BACK", "label-sm")
    _dim_outer(svg, px, py, pw, ph, f"{w:.0f}", f"H={h:.0f}")
    svg.dim_v(py + ph, wz, px, offset=-48, label=f"z={p['woofer_z']:.0f}")
    front_x = px + pw if front_right else px
    svg.dim_h(min(cx, front_x), max(cx, front_x), py, offset=-14, label=f"{from_front:.0f}")

    outpath = os.path.join(outdir, filename)
    with open(outpath, "w") as f:
        f.write(svg.render())
    return outpath


def gen_panel_top_bottom(p, outdir, which="top"):
    """Top or bottom panel — fits between the sides, behind the front."""
    return _plain_panel(p, outdir, f"panel_{which}.svg", f"{which.title()} Panel — Cut Drawing",
                        panel_sizes(p)["top"],
                        ["Fits between the sides, from the front to the back edge of the sides."])


def gen_panel_divider(p, outdir):
    """Divider plate — tilted, so it is longer than the box is deep and bevelled at both ends."""
    size = panel_sizes(p)
    w, blank = size["divider_blank"]
    tilt = p["divider_tilt"]
    rear_z = p["divider_front_z"] + p["d_in"] * math.tan(math.radians(tilt))
    svg = SVG(100, 100)
    px, py, pw, ph, sc = _panel_base(
        svg, p, w, blank, "Divider Plate — Cut Drawing",
        f"Blank {w:.0f} × {blank:.0f} mm, {p['wall']:.0f} mm ply",
        notes=[
            f"Bevel the front and the rear end {tilt:.0f}°, parallel to each other. Each face is then {size['divider'][1]:.0f} mm long.",
            f"Top face at z={p['divider_front_z']:.0f} mm at the front and z={rear_z:.0f} mm at the back.",
            "It closes the midrange chamber: glue and seal all four edges.",
        ])
    svg.rect(px, py, pw, ph, "panel")
    bevel = (blank - size["divider"][1]) * sc
    svg.line(px, py + bevel, px + pw, py + bevel, "center-line")
    svg.line(px, py + ph - bevel, px + pw, py + ph - bevel, "center-line")
    svg.text(px + pw / 2, py + 20, "BACK (high)", "label-sm")
    svg.text(px + pw / 2, py + ph - 14, "FRONT (low)", "label-sm")
    _dim_outer(svg, px, py, pw, ph, f"{w:.0f}", f"{blank:.0f}")

    outpath = os.path.join(outdir, "panel_divider.svg")
    with open(outpath, "w") as f:
        f.write(svg.render())
    return outpath


def gen_panel_woofer_brace(p, outdir):
    """The two brace bars at the woofer line."""
    w, d = p["w_in"], p["brace_bar_d"]
    end, run = p["brace_bar_end"], p["brace_bar_run"]
    layers = round(p["brace_bar_t"] / p["wall"])
    svg = SVG(100, 100)
    px, py, pw, ph, sc = _panel_base(
        svg, p, w, d, f"Woofer Brace Bars ×2 — Cut Drawing",
        f"{w:.0f} × {d:.0f} mm, {layers} layers of {p['wall']:.0f} mm ply glued to {p['brace_bar_t']:.0f} mm",
        scale=1.0,
        notes=[
            f"One bar against the front and one against the back, middle at z={p['woofer_z']:.0f} mm, long edge against the panel.",
            f"The angled ends ({run:.0f} mm long, {end:.0f} mm left at the side) go clear of the woofer baskets.",
        ])
    pts = [(0, 0), (w, 0), (w, end), (w - run, d), (run, d), (0, end)]
    svg.elements.append('<polygon points="{}" class="panel"/>'.format(
        " ".join(f"{px + x * sc:.1f},{py + y * sc:.1f}" for x, y in pts)))
    _dim_outer(svg, px, py, pw, ph, f"{w:.0f}", f"{d:.0f}")
    svg.dim_h(px, px + run * sc, py, offset=-14, label=f"{run:.0f}")
    svg.dim_v(py, py + end * sc, px + pw, offset=24, label=f"{end:.0f}")

    outpath = os.path.join(outdir, "panel_woofer_brace.svg")
    with open(outpath, "w") as f:
        f.write(svg.render())
    return outpath


def gen_panel_shelf_brace(p, outdir):
    """Ring shelf — fits inside the box, with an open centre."""
    w, d = panel_sizes(p)["shelf"]
    rim = p["shelf_rim"]
    svg = SVG(100, 100)
    px, py, pw, ph, sc = _panel_base(
        svg, p, w, d, f"Ring Shelf ×{len(p['shelf_zs'])} — Cut Drawing",
        f"{w:.0f} × {d:.0f} mm, {p['wall']:.0f} mm ply, rim {rim:.0f} mm",
        notes=[f"Underside at z={'/'.join(f'{z:.0f}' for z in p['shelf_zs'])} mm from the underside of the cabinet.",
               "The open centre lets the air through. Its corners may be rounded by the router bit."])
    svg.rect(px, py, pw, ph, "panel")
    svg.rect(px + rim * sc, py + rim * sc, pw - 2 * rim * sc, ph - 2 * rim * sc, "cutout")
    svg.text(px + pw / 2, py + ph / 2 - 6, "Open centre", "label-sm")
    svg.text(px + pw / 2, py + ph / 2 + 8, f"{w - 2 * rim:.0f} × {d - 2 * rim:.0f} mm", "label-sm")
    _dim_outer(svg, px, py, pw, ph, f"{w:.0f}", f"{d:.0f}")

    outpath = os.path.join(outdir, "panel_shelf_brace.svg")
    with open(outpath, "w") as f:
        f.write(svg.render())
    return outpath


# ============================================================
#  Pine board cut plan (alternative material)
# ============================================================
def gen_pine_cutplan(p, outdir):
    """
    Visual cut plan for solid pine boards (25x620x2420 mm, Jem & Fix).
    Shows 5 boards for a PAIR of cabinets (left + right speaker).
    Wall thickness is hardcoded at 25 mm (pine board thickness).
    """
    WALL  = 25          # pine board thickness
    BW, BH = 620, 2420  # board width x length (mm)
    W, D, H = p["W"], p["D"], p["H"]
    size = panel_sizes(p, WALL)

    scale  = 0.2
    margin = 60
    gap    = 45   # horizontal gap between boards
    hdr    = 60   # vertical header (title + subtitle)
    foot   = 55   # space below boards for labels + legend

    bw = BW * scale
    bh = BH * scale

    title    = "Skæreplan — massiv fyr 25 mm (Jem & Fix) — ET PAR"
    subtitle = (f"5× 620×2420×25 mm  |  {W:.0f}×{D:.0f}×{H:.0f} mm  |  2 kabinetter, årer langs pladen")

    n_boards = 5
    content_w = n_boards * bw + (n_boards - 1) * gap + 2 * margin
    title_w   = _est_text_width(title, 16) + 30
    dw = int(max(content_w, title_w))
    dh = int(bh + hdr + margin + foot)

    svg = SVG(dw, dh)

    # Extra CSS for cut plan
    svg.styles += textwrap.dedent("""\
            .cp-board { fill: #ddd8c8; stroke: #555; stroke-width: 1.2; }
            .cp-piece { fill: #f5f0e0; stroke: #333; stroke-width: 1.1; }
            .cp-spare { fill: #dce8d8; stroke: #7a9a78; stroke-width: 0.8; stroke-dasharray: 5,3; }
            .cp-rip   { stroke: #e67e22; stroke-width: 1.5; stroke-dasharray: 8,3; fill: none; }
            .cp-lbl   { fill: #222; font-family: sans-serif; font-size: 9px; text-anchor: start; font-weight: bold; }
            .cp-sub   { fill: #555; font-family: sans-serif; font-size: 8px; text-anchor: start; }
            .cp-bdlbl { fill: #444; font-family: sans-serif; font-size: 10px; text-anchor: middle; font-weight: bold; }
            .cp-bdsub { fill: #666; font-family: sans-serif; font-size: 9px; text-anchor: middle; }
    """)

    svg.text_wrap(15, 20, title,    "title-text")
    svg.text_wrap(15, 38, subtitle, "subtitle")

    board_top = margin + hdr  # y-coordinate of board top edge

    def bx(board_idx):
        return margin + board_idx * (bw + gap)

    def px(board_idx, mm_x):
        return bx(board_idx) + mm_x * scale

    def py(mm_y):
        return board_top + mm_y * scale

    def piece(bidx, x_mm, y_mm, w_mm, h_mm, label, sub="", cls="cp-piece"):
        x = px(bidx, x_mm);  y = py(y_mm)
        w = w_mm * scale;    h = h_mm * scale
        svg.elements.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" class="{cls}"/>')
        cy = y + h / 2
        off = 5 if sub else 0
        lbl_x = x + 3
        svg.elements.append(
            f'<text x="{lbl_x:.1f}" y="{cy - off:.1f}" class="cp-lbl">{label}</text>')
        if sub:
            svg.elements.append(
                f'<text x="{lbl_x:.1f}" y="{cy + 7:.1f}" class="cp-sub">{sub}</text>')

    def rip(bidx, x_mm):
        x = px(bidx, x_mm)
        svg.elements.append(
            f'<line x1="{x:.1f}" y1="{py(0):.1f}" x2="{x:.1f}" y2="{py(BH):.1f}" class="cp-rip"/>')

    def board_labels(bidx, nr, rip_mm, desc=""):
        cx = bx(bidx) + bw / 2
        y  = py(BH)
        svg.elements.append(
            f'<text x="{cx:.1f}" y="{y+15:.1f}" class="cp-bdlbl">Plade {nr}</text>')
        svg.elements.append(
            f'<text x="{cx:.1f}" y="{y+27:.1f}" class="cp-bdsub">{desc}</text>' if desc else
            f'<text x="{cx:.1f}" y="{y+27:.1f}" class="cp-bdsub">rip @ {rip_mm} mm</text>')

    def draw_board(bidx):
        svg.elements.append(
            f'<rect x="{bx(bidx):.1f}" y="{py(0):.1f}" width="{bw:.1f}" height="{bh:.1f}" class="cp-board"/>')

    # ----------------------------------------------------------------
    # The boards' grain runs along their length. Front, back and sides stand
    # with the grain upright; everything between the sides has it from side
    # to side, so that solid wood can move the same way in every joint.
    # ----------------------------------------------------------------
    (side_w, side_h), (w_in, top_d) = size["side"], size["top"]
    back_w, back_h = size["back"]
    shelf_d, div_l = size["shelf"][1], math.ceil(size["divider_blank"][1])

    def dims(a, b):
        return f"{a:.0f}×{b:.0f} mm"

    # Boards 1 and 2 — the four sides
    for B, name in ((0, "venstre"), (1, "højre")):
        draw_board(B)
        rip(B, side_w)
        piece(B, 0, 0, side_w, side_h, f"Side {name[0].upper()} 1", dims(side_w, side_h))
        piece(B, 0, side_h, side_w, side_h, f"Side {name[0].upper()} 2", dims(side_w, side_h))
        piece(B, side_w, 0, BW - side_w, BH, "reserve", f"{BW - side_w:.0f} mm", cls="cp-spare")
        board_labels(B, B + 1, int(side_w), f"rip @ {side_w:.0f} mm")

    # Board 3 — both fronts and both backs
    B = 2
    draw_board(B)
    rip(B, W)
    for i in range(2):
        piece(B, 0, i * H, W, H, f"Front {i + 1}", dims(W, H))
        piece(B, W, i * back_h, back_w, back_h, f"Bagplade {i + 1}", dims(back_w, back_h))
    board_labels(B, 3, int(W), f"rip @ {W:.0f} og {back_w:.0f} mm")

    # Board 4 — both dividers and the six ring shelves
    B = 3
    draw_board(B)
    rip(B, div_l)
    for i in range(2):
        piece(B, 0, i * w_in, div_l, w_in, f"Skilleplade {i + 1}", dims(div_l, w_in))
    for i in range(6):
        piece(B, 0, (2 + i) * w_in, shelf_d, w_in, f"Ringhylde {i + 1}", dims(shelf_d, w_in))
    piece(B, 0, 8 * w_in, div_l, BH - 8 * w_in, "reserve", cls="cp-spare")
    piece(B, div_l, 0, BW - div_l, BH, "reserve", f"{BW - div_l:.0f} mm", cls="cp-spare")
    board_labels(B, 4, div_l, f"rip @ {div_l:.0f} mm")

    # Board 5 — tops, bottoms and the layers of the woofer brace bars
    B = 4
    draw_board(B)
    rip(B, top_d)
    for i, name in enumerate(("Top 1", "Bund 1", "Top 2", "Bund 2")):
        piece(B, 0, i * w_in, top_d, w_in, name, dims(top_d, w_in))
    bar = p["brace_bar_d"]
    for row in range(2):
        for col in range(4):
            piece(B, col * (bar + 5), (4 + row) * w_in, bar, w_in, "", cls="cp-piece")
    piece(B, 0, 6 * w_in, top_d, BH - 6 * w_in, "reserve", cls="cp-spare")
    piece(B, top_d, 0, BW - top_d, BH, "reserve", f"{BW - top_d:.0f} mm", cls="cp-spare")
    board_labels(B, 5, int(top_d), f"8 stk. {bar:.0f}×{w_in:.0f}: basafstivere")

    # ----------------------------------------------------------------
    # Legend
    # ----------------------------------------------------------------
    lx = margin
    ly = py(BH) + 40
    legend = [
        ("cp-piece", "Bruges"),
        ("cp-spare", "Reserve/spild"),
    ]
    for i, (cls, lbl) in enumerate(legend):
        rx = lx + i * 130
        svg.elements.append(
            f'<rect x="{rx:.1f}" y="{ly:.1f}" width="14" height="10" class="{cls}"/>')
        svg.elements.append(
            f'<text x="{rx+18:.1f}" y="{ly+9:.1f}" class="note">{lbl}</text>')
    # rip line in legend
    rx = lx + 2 * 130
    svg.elements.append(
        f'<line x1="{rx:.1f}" y1="{ly+5:.1f}" x2="{rx+14:.1f}" y2="{ly+5:.1f}" class="cp-rip"/>')
    svg.elements.append(
        f'<text x="{rx+18:.1f}" y="{ly+9:.1f}" class="note">Rip-snit (orange)</text>')

    outpath = os.path.join(outdir, "pine_cutplan.svg")
    with open(outpath, "w") as f:
        f.write(svg.render())
    return outpath


# ============================================================
#  PDF generation
# ============================================================
def gen_pdfs(outdir):
    """Generate individual PDFs and one combined PDF using rsvg-convert."""
    try:
        subprocess.run(["rsvg-convert", "--version"], capture_output=True, check=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("  ! rsvg-convert not found — skipping PDF generation")
        return []

    pdf_files = []

    # Individual PDFs
    for stem, name, _cat, _desc in DRAWING_INFO:
        svg = os.path.join(outdir, f"{stem}.svg")
        pdf = os.path.join(outdir, f"{stem}.pdf")
        if not os.path.exists(svg):
            continue
        subprocess.run(
            ["rsvg-convert", "-f", "pdf", "-o", pdf, svg],
            check=True, capture_output=True
        )
        pdf_files.append(pdf)
        print(f"  ✓ {stem}.pdf")

    # Combined multi-page PDF (in DRAWING_INFO order)
    svgs_ordered = [
        os.path.join(outdir, f"{stem}.svg")
        for stem, *_ in DRAWING_INFO
        if os.path.exists(os.path.join(outdir, f"{stem}.svg"))
    ]
    combined = os.path.join(outdir, "mk3-cabinet-drawings.pdf")
    subprocess.run(
        ["rsvg-convert", "-f", "pdf", "-o", combined] + svgs_ordered,
        check=True, capture_output=True
    )
    print(f"  ✓ mk3-cabinet-drawings.pdf  ({len(svgs_ordered)} pages)")
    return pdf_files + [combined]


# ============================================================
#  HTML viewer
# ============================================================
def gen_html_viewer(outdir):
    """Generate index.html — a self-contained interactive drawing viewer."""

    drawings_js = json.dumps([
        {"stem": stem, "name": name, "category": cat, "desc": desc,
         "svg": f"{stem}.svg", "pdf": f"{stem}.pdf"}
        for stem, name, cat, desc in DRAWING_INFO
    ], indent=2)

    html = f"""\
<!DOCTYPE html>
<html lang="da">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1">
  <title>Mk3 Cabinet Drawings</title>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    :root {{
      --sidebar-w: 230px;
      --accent:    #2980b9;
      --sidebar-bg:#1c2028;
      --sidebar-fg:#c8c8c0;
      --hover-bg:  #2a3040;
      --bg:        #f4f4f0;
      --header-bg: #ffffff;
      --border:    #e0e0d8;
    }}
    body {{
      font-family: system-ui, -apple-system, sans-serif;
      display: flex; height: 100dvh; overflow: hidden;
      background: var(--bg); color: #222;
    }}

    /* ---- Sidebar ---- */
    #sidebar {{
      width: var(--sidebar-w); background: var(--sidebar-bg);
      color: var(--sidebar-fg); display: flex; flex-direction: column;
      flex-shrink: 0; overflow: hidden;
    }}
    .sb-head {{
      padding: 16px 16px 12px;
      border-bottom: 1px solid rgba(255,255,255,.07);
    }}
    .sb-head h1 {{
      font-size: 13px; font-weight: 700; text-transform: uppercase;
      letter-spacing: .08em; color: #fff;
    }}
    .sb-head p {{
      font-size: 11px; color: rgba(200,200,190,.55); margin-top: 3px;
    }}
    #nav {{ flex: 1; overflow-y: auto; padding: 8px 0; }}
    .group-label {{
      font-size: 10px; font-weight: 700; text-transform: uppercase;
      letter-spacing: .1em; color: rgba(200,200,190,.4);
      padding: 12px 16px 4px;
    }}
    .nav-item {{
      display: flex; align-items: flex-start; gap: 9px;
      padding: 7px 14px; cursor: pointer; text-decoration: none;
      color: var(--sidebar-fg); border-left: 2px solid transparent;
      transition: background .1s;
    }}
    .nav-item:hover {{ background: var(--hover-bg); }}
    .nav-item.active {{
      background: rgba(41,128,185,.18);
      border-left-color: var(--accent); color: #fff;
    }}
    .nav-icon {{ width: 16px; height: 16px; flex-shrink: 0; margin-top: 1px; opacity: .5; }}
    .nav-item.active .nav-icon {{ opacity: 1; }}
    .nav-name {{ font-size: 13px; line-height: 1.3; }}
    .nav-desc {{ font-size: 10px; color: rgba(200,200,190,.45); margin-top: 1px; }}
    .sb-foot {{
      padding: 12px 16px;
      border-top: 1px solid rgba(255,255,255,.07);
    }}
    .btn-all {{
      display: block; background: var(--accent); color: #fff;
      text-decoration: none; font-size: 12px; font-weight: 600;
      padding: 8px 12px; border-radius: 5px; text-align: center;
      transition: background .1s;
    }}
    .btn-all:hover {{ background: #3498db; }}

    /* ---- Main ---- */
    #main {{ flex: 1; display: flex; flex-direction: column; overflow: hidden; }}
    #toolbar {{
      display: flex; align-items: center; gap: 12px;
      padding: 10px 20px; background: var(--header-bg);
      border-bottom: 1px solid var(--border); flex-shrink: 0;
    }}
    .t-title {{ flex: 1; }}
    .t-title h2 {{ font-size: 15px; font-weight: 600; }}
    .t-title p  {{ font-size: 11px; color: #888; margin-top: 1px; }}
    .t-btns {{ display: flex; gap: 7px; align-items: center; }}
    .btn {{
      display: inline-flex; align-items: center; gap: 4px;
      padding: 6px 11px; border-radius: 5px; font-size: 12px;
      font-weight: 600; text-decoration: none; cursor: pointer;
      border: 1px solid; transition: all .1s; background: white;
    }}
    .btn-nav  {{ color: #555; border-color: #ddd; padding: 6px 9px; }}
    .btn-nav:hover  {{ background: #f0f0f0; }}
    .btn-nav:disabled {{ opacity: .3; cursor: default; pointer-events: none; }}
    .btn-svg  {{ color: #555; border-color: #ddd; }}
    .btn-svg:hover  {{ background: #f0f0f0; }}
    .btn-pdf  {{ background: #e74c3c; color: #fff; border-color: #c0392b; }}
    .btn-pdf:hover  {{ background: #c0392b; }}
    .sep {{ width: 1px; height: 22px; background: #e0e0e0; margin: 0 2px; }}

    /* ---- Viewer ---- */
    #viewer {{
      flex: 1; overflow: auto; display: flex;
      align-items: flex-start; justify-content: center;
      padding: 24px;
    }}
    #viewer img {{
      max-width: 100%; height: auto;
      background: white; border-radius: 4px;
      box-shadow: 0 2px 16px rgba(0,0,0,.1);
    }}

    /* ---- Mobile ---- */
    #burger {{
      display: none; position: fixed; top: 10px; left: 10px; z-index: 200;
      background: var(--sidebar-bg); color: #fff; border: none;
      padding: 7px 10px; border-radius: 5px; font-size: 17px; cursor: pointer;
    }}
    #overlay {{
      display: none; position: fixed; inset: 0; z-index: 99;
      background: rgba(0,0,0,.4);
    }}
    @media (max-width: 640px) {{
      #sidebar {{
        position: fixed; top: 0; left: 0; bottom: 0; z-index: 100;
        transform: translateX(-100%); transition: transform .2s;
      }}
      #sidebar.open {{ transform: translateX(0); }}
      #burger {{ display: block; }}
      #toolbar {{ padding-left: 52px; }}
      #overlay.show {{ display: block; }}
    }}
  </style>
</head>
<body>

<button id="burger" onclick="openSidebar()">☰</button>
<div id="overlay" onclick="closeSidebar()"></div>

<nav id="sidebar">
  <div class="sb-head">
    <h1>Mk3 Drawings</h1>
    <p>Cabinet dimensioned drawings</p>
  </div>
  <div id="nav"></div>
  <div class="sb-foot">
    <a class="btn-all" href="mk3-cabinet-drawings.pdf" download>⬇ Download all (PDF)</a>
  </div>
</nav>

<div id="main">
  <div id="toolbar">
    <div class="t-title">
      <h2 id="t-name">—</h2>
      <p  id="t-desc">—</p>
    </div>
    <div class="t-btns">
      <button class="btn btn-nav" id="btn-prev" onclick="go(-1)" title="Forrige (←)">&#8592;</button>
      <button class="btn btn-nav" id="btn-next" onclick="go(1)"  title="Næste (→)">&#8594;</button>
      <div class="sep"></div>
      <a class="btn btn-svg" id="dl-svg" href="" download>⬇ SVG</a>
      <a class="btn btn-pdf" id="dl-pdf" href="" download>⬇ PDF</a>
    </div>
  </div>
  <div id="viewer">
    <img id="img" src="" alt="">
  </div>
</div>

<script>
const D = {drawings_js};
let cur = 0;

function buildNav() {{
  const nav = document.getElementById('nav');
  let lastCat = null;
  D.forEach((d, i) => {{
    if (d.category !== lastCat) {{
      const g = document.createElement('div');
      g.className = 'group-label';
      g.textContent = d.category;
      nav.appendChild(g);
      lastCat = d.category;
    }}
    const a = document.createElement('a');
    a.className = 'nav-item';
    a.id = 'ni' + i;
    a.href = '#';
    a.onclick = e => {{ e.preventDefault(); select(i); }};
    a.innerHTML = `
      <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
        <rect x="4" y="3" width="14" height="18" rx="1"/>
        <line x1="7" y1="8"  x2="15" y2="8"/>
        <line x1="7" y1="12" x2="13" y2="12"/>
        <line x1="7" y1="16" x2="11" y2="16"/>
      </svg>
      <div>
        <div class="nav-name">${{d.name}}</div>
        <div class="nav-desc">${{d.desc}}</div>
      </div>`;
    nav.appendChild(a);
  }});
}}

function select(i) {{
  cur = i;
  const d = D[i];
  document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
  const ni = document.getElementById('ni' + i);
  if (ni) {{ ni.classList.add('active'); ni.scrollIntoView({{block:'nearest'}}); }}
  document.getElementById('t-name').textContent = d.name;
  document.getElementById('t-desc').textContent = d.desc;
  document.getElementById('dl-svg').href     = d.svg;
  document.getElementById('dl-svg').download = d.svg;
  document.getElementById('dl-pdf').href     = d.pdf;
  document.getElementById('dl-pdf').download = d.pdf;
  document.getElementById('btn-prev').disabled = i === 0;
  document.getElementById('btn-next').disabled = i === D.length - 1;
  const img = document.getElementById('img');
  img.src = d.svg;
  img.alt = d.name;
  document.getElementById('viewer').scrollTop = 0;
  closeSidebar();
}}

function go(dir) {{
  const n = cur + dir;
  if (n >= 0 && n < D.length) select(n);
}}

function openSidebar()  {{ document.getElementById('sidebar').classList.add('open');
                           document.getElementById('overlay').classList.add('show'); }}
function closeSidebar() {{ document.getElementById('sidebar').classList.remove('open');
                           document.getElementById('overlay').classList.remove('show'); }}

document.addEventListener('keydown', e => {{
  if (e.key === 'ArrowLeft')  go(-1);
  if (e.key === 'ArrowRight') go(1);
}});

buildNav();
select(0);
</script>
</body>
</html>
"""

    outpath = os.path.join(outdir, "index.html")
    with open(outpath, "w") as f:
        f.write(html)
    return outpath


# ============================================================
#  Main
# ============================================================
def main():
    import argparse
    parser = argparse.ArgumentParser(description="Generate cabinet drawings (SVG + PDF + HTML viewer)")
    parser.add_argument("--outdir", default=os.path.join(_REPO_ROOT, "assets", "drawings"),
                        help="Output directory")
    parser.add_argument("--no-pdf", action="store_true", help="Skip PDF generation")
    args = parser.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    p = load_params()

    print(f"Cabinet: {p['W']:.0f} × {p['D']:.0f} × {p['H']:.0f} mm, {p['wall']:.0f} mm walls")
    print(f"Mid z={p['mid_z']:.0f}, TW z={p['tw_z']:.0f}, Woofer z={p['woofer_z']:.0f}, cc={p['cc']:.0f}")
    print()

    svg_files = []
    print("SVG drawings:")
    # Overview drawings (in DRAWING_INFO order — assembly_dims, cut_list, front_baffle, side_panel)
    svg_files.append(gen_assembly_dims(p, args.outdir));   print(f"  ✓ assembly_dims.svg")
    svg_files.append(gen_cut_list(p, args.outdir));        print(f"  ✓ cut_list.svg")
    svg_files.append(gen_front_baffle(p, args.outdir));    print(f"  ✓ front_baffle.svg")
    svg_files.append(gen_side_panel(p, args.outdir));      print(f"  ✓ side_panel.svg")
    # Per-panel cut drawings
    svg_files.append(gen_panel_front_baffle(p, args.outdir));     print(f"  ✓ panel_front_baffle.svg")
    svg_files.append(gen_panel_back(p, args.outdir));              print(f"  ✓ panel_back.svg")
    svg_files.append(gen_panel_side(p, args.outdir, "left"));      print(f"  ✓ panel_side_left.svg")
    svg_files.append(gen_panel_side(p, args.outdir, "right"));     print(f"  ✓ panel_side_right.svg")
    svg_files.append(gen_panel_top_bottom(p, args.outdir, "top")); print(f"  ✓ panel_top.svg")
    svg_files.append(gen_panel_top_bottom(p, args.outdir, "bottom")); print(f"  ✓ panel_bottom.svg")
    svg_files.append(gen_panel_divider(p, args.outdir));           print(f"  ✓ panel_divider.svg")
    svg_files.append(gen_panel_shelf_brace(p, args.outdir));       print(f"  ✓ panel_shelf_brace.svg")
    svg_files.append(gen_panel_woofer_brace(p, args.outdir));      print(f"  ✓ panel_woofer_brace.svg")
    # Alternative material
    svg_files.append(gen_pine_cutplan(p, args.outdir));            print(f"  ✓ pine_cutplan.svg")

    print(f"\n{len(svg_files)} SVG files written.")

    if not args.no_pdf:
        print("\nPDF export:")
        gen_pdfs(args.outdir)

    print("\nHTML viewer:")
    viewer = gen_html_viewer(args.outdir)
    print(f"  ✓ {os.path.basename(viewer)}")

    print(f"\nAll output in: {args.outdir}/")


if __name__ == "__main__":
    main()
