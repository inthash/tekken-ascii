"""
Tekken Pack 3: Arcade HUD & Stages
----------------------------------
Exports 4 iconic Tekken CRT ASCII GIFs into d:\\New\\tekken_ascii:
  09_ko_slowmo_impact      — K.O. — Final Hit Slow-Mo
  10_mishima_dojo_fire     — Mishima Dojo — Burning Courtyard
  11_volcano_rim_throw     — Volcano Rim — Mishima Cliff
  12_select_fighter_arcade — Arcade Character Select

Also builds a 4x3 keyframe QA contact sheet at:
  d:\\New\\tekken_ascii\\_qa\\tk_pack_03.png
"""
from __future__ import annotations

import math
import os
import random
import sys
from typing import Sequence

from PIL import Image, ImageDraw, ImageFont

ROOT = r"d:\New\tekken_ascii"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import engine as E

COLS, ROWS = 104, 38
FONT_SIZE = 15
ASP = E.cell_aspect(FONT_SIZE, True)
W_PX = COLS * 4
H_PX = int(round(ROWS * 4 * ASP))  # 416 x 285 square pixels
CATEGORY = "Arcade HUD & Stages"

# ---------------------------------------------------------------------------
# Crisp 4x5 bitmap digits for authentic oversized arcade round timer
# ---------------------------------------------------------------------------
DIGITS_4X5: dict[str, list[str]] = {
    "0": ["####", "#  #", "#  #", "#  #", "####"],
    "1": ["  # ", " ## ", "  # ", "  # ", " ###"],
    "2": ["####", "   #", "####", "#   ", "####"],
    "3": ["####", "   #", " ###", "   #", "####"],
    "4": ["#  #", "#  #", "####", "   #", "   #"],
    "5": ["####", "#   ", "####", "   #", "####"],
    "6": ["####", "#   ", "####", "#  #", "####"],
    "7": ["####", "   #", "  # ", " #  ", " #  "],
    "8": ["####", "#  #", "####", "#  #", "####"],
    "9": ["####", "#  #", "####", "   #", "####"],
}

# ---------------------------------------------------------------------------
# True-proportion raster anatomy helpers (square pixels)
# ---------------------------------------------------------------------------
RGBA = tuple[int, int, int, int]
RGB = tuple[int, int, int]
Pt = tuple[float, float]


def _rgba(c: RGB, a: int = 255) -> RGBA:
    return (int(c[0]), int(c[1]), int(c[2]), int(a))


def _lerp_pt(a: Pt, b: Pt, t: float) -> Pt:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _lerp_pose(p0: dict, p1: dict, t: float) -> dict:
    out = {}
    for k in p0:
        v0, v1 = p0[k], p1[k]
        if isinstance(v0, tuple) and len(v0) == 2:
            out[k] = _lerp_pt(v0, v1, t)
        else:
            out[k] = v0 + (v1 - v0) * t
    return out


def _rot_pt(pt: Pt, pivot: Pt, ang_rad: float) -> Pt:
    ca, sa = math.cos(ang_rad), math.sin(ang_rad)
    dx, dy = pt[0] - pivot[0], pt[1] - pivot[1]
    return (pivot[0] + dx * ca - dy * sa, pivot[1] + dx * sa + dy * ca)


def _rot_pose(pose: dict, pivot: Pt, ang_rad: float) -> dict:
    out = {}
    for k, v in pose.items():
        if isinstance(v, tuple) and len(v) == 2:
            out[k] = _rot_pt(v, pivot, ang_rad)
        else:
            out[k] = v
    return out


def _taper_poly(a: Pt, b: Pt, wa: float, wb: float) -> list[Pt]:
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy)
    if ln < 1e-4:
        return [a, a, a, a]
    nx, ny = -dy / ln, dx / ln
    return [
        (a[0] + nx * wa, a[1] + ny * wa),
        (b[0] + nx * wb, b[1] + ny * wb),
        (b[0] - nx * wb, b[1] - ny * wb),
        (a[0] - nx * wa, a[1] - ny * wa),
    ]


def _draw_taper(dr: ImageDraw.ImageDraw, a: Pt, b: Pt, wa: float, wb: float, col: RGBA) -> None:
    dr.polygon(_taper_poly(a, b, wa, wb), fill=col)
    dr.ellipse((a[0] - wa, a[1] - wa, a[0] + wa, a[1] + wa), fill=col)
    dr.ellipse((b[0] - wb, b[1] - wb, b[0] + wb, b[1] + wb), fill=col)


def _draw_spiky_hair(
    dr: ImageDraw.ImageDraw,
    head: Pt,
    r: float,
    facing: float,
    col: RGBA,
    rim_col: RGBA | None = None,
    style: str = "kazuya",
) -> None:
    hx, hy = head
    if style == "kazuya":
        # Swept back iconic Kazuya jagged hair tufts
        spikes = [
            [(hx - facing * r * 0.2, hy - r * 0.8), (hx - facing * r * 1.9, hy - r * 1.5), (hx - facing * r * 0.9, hy - r * 0.2)],
            [(hx - facing * r * 0.5, hy - r * 0.9), (hx - facing * r * 2.2, hy - r * 0.7), (hx - facing * r * 0.9, hy + r * 0.1)],
            [(hx + facing * r * 0.3, hy - r * 0.85), (hx - facing * r * 1.1, hy - r * 1.95), (hx - facing * r * 0.4, hy - r * 0.65)],
            [(hx + facing * r * 0.75, hy - r * 0.45), (hx + facing * r * 0.1, hy - r * 1.45), (hx - facing * r * 0.2, hy - r * 0.5)],
        ]
    elif style == "jin":
        # Flared sharp spiky Jin hair silhouette
        spikes = [
            [(hx - facing * r * 0.1, hy - r * 0.8), (hx - facing * r * 1.6, hy - r * 1.75), (hx - facing * r * 0.8, hy - r * 0.3)],
            [(hx - facing * r * 0.3, hy - r * 0.5), (hx - facing * r * 2.05, hy - r * 0.6), (hx - facing * r * 0.85, hy + r * 0.2)],
            [(hx + facing * r * 0.4, hy - r * 0.7), (hx + facing * r * 1.15, hy - r * 1.75), (hx - facing * r * 0.15, hy - r * 0.65)],
            [(hx + facing * r * 0.75, hy - r * 0.3), (hx + facing * r * 1.45, hy - r * 0.85), (hx + facing * r * 0.35, hy - r * 0.45)],
        ]
    else:
        # Heihachi twin lightning wings
        spikes = [
            [(hx - r * 0.4, hy - r * 0.5), (hx - r * 2.1, hy - r * 1.9), (hx - r * 0.9, hy - r * 0.1)],
            [(hx + r * 0.4, hy - r * 0.5), (hx + r * 2.1, hy - r * 1.9), (hx + r * 0.9, hy - r * 0.1)],
        ]
    if rim_col is not None:
        for sp in spikes:
            exp = [(p[0] + (p[0] - hx) * 0.14 - facing * 1.5, p[1] + (p[1] - hy) * 0.14 - 1.5) for p in sp]
            dr.polygon(exp, fill=rim_col)
    for sp in spikes:
        dr.polygon(sp, fill=col)


def draw_fighter_silhouette(
    dr: ImageDraw.ImageDraw,
    pose: dict,
    facing: float,
    body_col: RGB,
    shade_col: RGB,
    rim_col: RGB,
    accent_col: RGB,
    glove_col: RGB,
    hair_style: str = "kazuya",
    scale: float = 1.0,
    rim_shift: Pt = (0.0, 0.0),
    flame_pants: bool = False,
    belt_tail: float = 0.0,
    eye_col: RGB | None = None,
    head_tilt: float = 0.0,
) -> None:
    """
    Paint a bold muscular true-proportion martial artist silhouette in two passes:
    1. Expanded crisp rim-light silhouette offset along rim_shift
    2. Dark sculpted interior body + baggy martial trousers + hair + gloves + accents
    """
    hr = 13.5 * scale
    head = pose["head"]
    neck = pose["neck"]
    sh_b = pose["sh_b"]
    el_b = pose["el_b"]
    wr_b = pose["wr_b"]
    sh_f = pose["sh_f"]
    el_f = pose["el_f"]
    wr_f = pose["wr_f"]
    hip = pose["hip"]
    kn_b = pose["kn_b"]
    an_b = pose["an_b"]
    kn_f = pose["kn_f"]
    an_f = pose["an_f"]

    def _paint_body(off_x: float, off_y: float, pad: float, col: RGBA, is_rim: bool) -> None:
        def P(pt: Pt) -> Pt:
            return (pt[0] + off_x, pt[1] + off_y)

        # Wide karate torso V-shape
        sh_mid = _lerp_pt(sh_b, sh_f, 0.5)
        tl = (sh_b[0] - facing * 13 * scale + off_x - pad * 0.7, sh_b[1] - 4 * scale + off_y - pad * 0.4)
        tr = (sh_f[0] + facing * 13 * scale + off_x + pad * 0.7, sh_f[1] - 4 * scale + off_y - pad * 0.4)
        hl = (hip[0] - 11.5 * scale + off_x - pad * 0.6, hip[1] + off_y + pad * 0.4)
        hr_p = (hip[0] + 11.5 * scale + off_x + pad * 0.6, hip[1] + off_y + pad * 0.4)

        # Back arm & leg
        _draw_taper(dr, P(sh_b), P(el_b), 7.8 * scale + pad, 6.2 * scale + pad, col)
        _draw_taper(dr, P(el_b), P(wr_b), 6.2 * scale + pad, 5.4 * scale + pad, col)
        dr.ellipse((wr_b[0] + off_x - (6.8 * scale + pad), wr_b[1] + off_y - (6.4 * scale + pad),
                    wr_b[0] + off_x + (6.8 * scale + pad), wr_b[1] + off_y + (6.4 * scale + pad)), fill=col)

        # Baggy martial arts trousers (wide at thighs & flaring cuffs!)
        _draw_taper(dr, P(hip), P(kn_b), 12.2 * scale + pad, 10.6 * scale + pad, col)
        _draw_taper(dr, P(kn_b), P(an_b), 10.8 * scale + pad, 8.6 * scale + pad, col)
        # Back foot
        bf = (an_b[0] + facing * 11 * scale + off_x, an_b[1] + 2.5 * scale + off_y)
        _draw_taper(dr, P(an_b), bf, 5.5 * scale + pad, 4.0 * scale + pad, col)

        # Torso + neck
        dr.polygon([tl, tr, hr_p, hl], fill=col)
        _draw_taper(dr, P(sh_mid), P(neck), 9.5 * scale + pad, 6.8 * scale + pad, col)
        _draw_taper(dr, P(neck), P(head), 6.4 * scale + pad, 6.0 * scale + pad, col)

        # Front leg
        _draw_taper(dr, P(hip), P(kn_f), 12.8 * scale + pad, 11.2 * scale + pad, col)
        _draw_taper(dr, P(kn_f), P(an_f), 11.4 * scale + pad, 8.8 * scale + pad, col)
        ff = (an_f[0] + facing * 13 * scale + off_x, an_f[1] + 2.5 * scale + off_y)
        _draw_taper(dr, P(an_f), ff, 5.6 * scale + pad, 4.2 * scale + pad, col)

        # Flowing black-belt tails
        bx0 = hip[0] - facing * 10 * scale + off_x
        by0 = hip[1] - 2 * scale + off_y
        sw = math.sin(belt_tail) * 9 * scale
        tail1 = [
            (bx0, by0 - 2.5 * scale - pad * 0.4),
            (bx0 - facing * 22 * scale, by0 + 10 * scale + sw),
            (bx0 - facing * 27 * scale, by0 + 18 * scale + sw * 1.1),
            (bx0 - facing * 16 * scale, by0 + 14 * scale + sw * 0.8),
            (bx0, by0 + 3.0 * scale + pad * 0.4),
        ]
        dr.polygon(tail1, fill=col)

        # Head + hair
        hx, hy = P(head)
        dr.ellipse((hx - (hr + pad), hy - (hr * 1.05 + pad), hx + (hr + pad), hy + (hr * 1.02 + pad)), fill=col)
        # Jaw/chin forward definition
        jaw = [
            (hx + facing * hr * 0.25, hy + hr * 0.1),
            (hx + facing * (hr * 1.15 + pad), hy + hr * 0.25),
            (hx + facing * (hr * 0.72 + pad), hy + hr * 0.98 + pad * 0.5),
            (hx, hy + hr * 0.9 + pad * 0.4),
        ]
        dr.polygon(jaw, fill=col)
        _draw_spiky_hair(dr, (hx, hy), hr, facing, col, rim_col=None, style=hair_style)

        # Front arm + fist
        _draw_taper(dr, P(sh_f), P(el_f), 8.2 * scale + pad, 6.6 * scale + pad, col)
        _draw_taper(dr, P(el_f), P(wr_f), 6.6 * scale + pad, 5.8 * scale + pad, col)
        dr.ellipse((wr_f[0] + off_x - (7.6 * scale + pad), wr_f[1] + off_y - (7.0 * scale + pad),
                    wr_f[0] + off_x + (7.6 * scale + pad), wr_f[1] + off_y + (7.0 * scale + pad)), fill=col)

    # Pass 1: crisp glowing rim silhouette
    _paint_body(rim_shift[0], rim_shift[1], 3.3 * scale, _rgba(rim_col), True)
    # Pass 2: inner shaded silhouette
    _paint_body(0.0, 0.0, 0.0, _rgba(body_col), False)

    # Sculpted muscle/trouser fold planes (gives rich ASCII density variance)
    _draw_taper(dr, sh_f, el_f, 4.0 * scale, 2.8 * scale, _rgba(shade_col))
    _draw_taper(dr, hip, kn_f, 5.2 * scale, 3.8 * scale, _rgba(shade_col))
    _draw_taper(dr, kn_f, an_f, 4.2 * scale, 3.0 * scale, _rgba(shade_col))
    # Bright belt sash across waist
    dr.polygon([
        (hip[0] - 12 * scale, hip[1] - 4 * scale),
        (hip[0] + 12 * scale, hip[1] - 4 * scale),
        (hip[0] + 11 * scale, hip[1] + 2 * scale),
        (hip[0] - 11 * scale, hip[1] + 2 * scale),
    ], fill=_rgba(accent_col))

    # Flame stripes on Jin's shin / pant cuff or Kazuya highlight
    if flame_pants:
        f_pts = [
            _lerp_pt(kn_f, an_f, 0.25),
            (_lerp_pt(kn_f, an_f, 0.55)[0] + facing * 6 * scale, _lerp_pt(kn_f, an_f, 0.55)[1]),
            _lerp_pt(kn_f, an_f, 0.92),
            (_lerp_pt(kn_f, an_f, 0.85)[0] - facing * 5 * scale, _lerp_pt(kn_f, an_f, 0.85)[1]),
        ]
        dr.polygon(f_pts, fill=_rgba(accent_col))

    # Iconic spiked Tekken gloves
    for wr in (wr_b, wr_f):
        dr.ellipse((wr[0] - 6.6 * scale, wr[1] - 6.1 * scale, wr[0] + 6.6 * scale, wr[1] + 6.1 * scale), fill=_rgba(glove_col))
        # Highlight knuckle edge
        dr.arc((wr[0] - 6.5 * scale, wr[1] - 6.0 * scale, wr[0] + 6.5 * scale, wr[1] + 6.0 * scale), 200, 350, fill=_rgba(rim_col), width=2)

    # Sharp shoulder / pec highlight toward rim direction
    dr.line([(sh_f[0] + facing * 8 * scale, sh_f[1] - 2 * scale), (hip[0] + facing * 7 * scale, hip[1] - 5 * scale)],
            fill=_rgba(rim_col), width=max(1, int(2 * scale)))

    # Fierce glowing eye dot on profile
    if eye_col is not None:
        ex = head[0] + facing * hr * 0.52
        ey = head[1] - hr * 0.05 + head_tilt * 3.0
        dr.ellipse((ex - 2.2 * scale, ey - 1.5 * scale, ex + 2.2 * scale, ey + 1.5 * scale), fill=_rgba(eye_col))


def _draw_lightning_chain(
    dr: ImageDraw.ImageDraw,
    pts: Sequence[Pt],
    col_outer: RGB,
    col_core: RGB,
    w_outer: int = 5,
    w_core: int = 2,
    seed: int = 1,
    jitter: float = 9.0,
) -> None:
    rng = random.Random(seed)
    poly: list[Pt] = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        steps = 4
        for s in range(steps):
            t = s / steps
            px, py = _lerp_pt(a, b, t)
            if 0 < s < steps:
                px += rng.uniform(-jitter, jitter)
                py += rng.uniform(-jitter * 0.8, jitter * 0.8)
            poly.append((px, py))
    poly.append(pts[-1])
    dr.line(poly, fill=_rgba(col_outer), width=w_outer, joint="curve")
    dr.line(poly, fill=_rgba(col_core), width=w_core, joint="curve")


def _draw_digits_4x5(
    c: AsciiCanvas,
    text: str,
    x0: int,
    y0: int,
    fg: RGB,
    fg_bot: RGB | None = None,
    glow: float = 0.25,
    ch: str = "#",
) -> None:
    cx = x0
    for d in text:
        pat = DIGITS_4X5.get(d, DIGITS_4X5["0"])
        for ry, row in enumerate(pat):
            col = E.lerp_rgb(fg, fg_bot, ry / 4.0) if fg_bot is not None else fg
            for rx, px in enumerate(row):
                if px == "#":
                    c.set_cell(cx + rx, y0 + ry, ch, col, glow=glow)
        cx += 6


# ===========================================================================
# PIECE 09: K.O. — Final Hit Slow-Mo
# ===========================================================================
def build_09_ko_slowmo_impact() -> dict:
    piece_id = "09_ko_slowmo_impact"
    title = "K.O. -- Final Hit Slow-Mo"
    desc = "Tekken round-ending climax: electric uppercut lands in slow-mo shockwaves as P2 health drains and K.O. slams."
    n_frames = 32
    durs = (
        [85, 85, 80, 75, 70, 65]            # 0..5 anticipation / charge
        + [60, 45, 45]                       # 6..8 explosive lunge
        + [120]                              # 9 peak impact hit-stop
        + [105, 105, 105, 100, 100, 95, 90, 90]  # 10..17 slow-mo shockwaves
        + [55, 65, 95]                       # 18..20 K.O. slam
        + [95, 95, 95, 95, 90, 85, 80]       # 21..27 K.O. hold
        + [85, 85, 80, 80]                   # 28..31 crisp loop reset
    )  # sum = 2700 ms

    # Key poses (square pixel space 416x285, ground at y=254)
    p1_idle = {
        "head": (122, 128), "neck": (120, 144),
        "sh_b": (106, 154), "el_b": (96, 182), "wr_b": (124, 174),
        "sh_f": (132, 154), "el_f": (128, 186), "wr_f": (154, 172),
        "hip": (118, 196),
        "kn_b": (98, 224), "an_b": (88, 250),
        "kn_f": (142, 222), "an_f": (154, 250),
    }
    p1_crouch = {
        "head": (140, 142), "neck": (134, 156),
        "sh_b": (116, 164), "el_b": (96, 188), "wr_b": (104, 206),
        "sh_f": (144, 164), "el_f": (124, 194), "wr_f": (132, 212),
        "hip": (126, 202),
        "kn_b": (98, 226), "an_b": (84, 250),
        "kn_f": (156, 224), "an_f": (166, 250),
    }
    p1_upper = {
        "head": (176, 122), "neck": (172, 138),
        "sh_b": (152, 146), "el_b": (130, 168), "wr_b": (142, 192),
        "sh_f": (188, 142), "el_f": (200, 122), "wr_f": (210, 98),
        "hip": (164, 190),
        "kn_b": (128, 224), "an_b": (108, 250),
        "kn_f": (196, 218), "an_f": (206, 250),
    }
    p1_follow = {
        "head": (174, 126), "neck": (170, 142),
        "sh_b": (150, 150), "el_b": (128, 174), "wr_b": (146, 194),
        "sh_f": (186, 144), "el_f": (198, 118), "wr_f": (206, 92),
        "hip": (164, 192),
        "kn_b": (130, 224), "an_b": (110, 250),
        "kn_f": (194, 220), "an_f": (204, 250),
    }

    p2_guard = {
        "head": (256, 126), "neck": (258, 142),
        "sh_b": (274, 152), "el_b": (262, 178), "wr_b": (236, 158),
        "sh_f": (246, 154), "el_f": (234, 180), "wr_f": (218, 164),
        "hip": (262, 194),
        "kn_b": (286, 224), "an_b": (298, 250),
        "kn_f": (238, 222), "an_f": (228, 250),
    }
    p2_step = {
        "head": (234, 122), "neck": (238, 138),
        "sh_b": (256, 148), "el_b": (242, 174), "wr_b": (218, 156),
        "sh_f": (226, 150), "el_f": (212, 172), "wr_f": (198, 152),
        "hip": (246, 192),
        "kn_b": (272, 224), "an_b": (284, 250),
        "kn_f": (222, 222), "an_f": (214, 250),
    }
    p2_hit = {
        "head": (224, 92), "neck": (230, 114),
        "sh_b": (256, 130), "el_b": (278, 146), "wr_b": (296, 128),
        "sh_f": (236, 134), "el_f": (224, 164), "wr_f": (246, 186),
        "hip": (250, 180),
        "kn_b": (278, 212), "an_b": (294, 244),
        "kn_f": (236, 216), "an_f": (232, 248),
    }
    p2_launch = {
        "head": (262, 82), "neck": (264, 104),
        "sh_b": (288, 122), "el_b": (316, 126), "wr_b": (334, 106),
        "sh_f": (264, 128), "el_f": (256, 156), "wr_f": (282, 174),
        "hip": (274, 168),
        "kn_b": (298, 200), "an_b": (316, 228),
        "kn_f": (256, 204), "an_f": (248, 232),
    }
    p2_knock = {
        "head": (306, 108), "neck": (300, 128),
        "sh_b": (318, 142), "el_b": (346, 134), "wr_b": (364, 112),
        "sh_f": (292, 146), "el_f": (284, 174), "wr_f": (308, 188),
        "hip": (292, 184),
        "kn_b": (302, 216), "an_b": (316, 242),
        "kn_f": (268, 212), "an_f": (252, 230),
    }

    timer_seq = (
        ["99", "99", "99", "99", "99", "68", "42", "19", "08"]
        + ["07"] * 23
    )

    frames: list[Image.Image] = []
    keyframe_canvas: E.AsciiCanvas | None = None
    imp_pt = (212, 102)
    imp_cell = (imp_pt[0] / 4.0, imp_pt[1] / (4.0 * ASP))

    for f in range(n_frames):
        # Compute fighter poses
        if f <= 2:
            t = f / 2.0
            p1 = _lerp_pose(p1_idle, p1_crouch, t * 0.65)
            p2 = _lerp_pose(p2_guard, p2_step, t * 0.35)
        elif f <= 6:
            t = (f - 2) / 4.0
            p1 = _lerp_pose(_lerp_pose(p1_idle, p1_crouch, 0.65), p1_crouch, t)
            p2 = _lerp_pose(p2_guard, p2_step, 0.35 + 0.65 * t)
        elif f <= 8:
            t = (f - 6) / 2.0
            p1 = _lerp_pose(p1_crouch, p1_upper, t)
            p2 = _lerp_pose(p2_step, p2_hit, t * 0.35)
        elif f <= 11:
            p1 = p1_upper
            p2 = _lerp_pose(p2_hit, p2_launch, (f - 9) / 3.0 * 0.35)
        elif f <= 18:
            t = (f - 11) / 7.0
            p1 = _lerp_pose(p1_upper, p1_follow, min(1.0, t))
            p2 = _lerp_pose(p2_hit, p2_launch, 0.35 + 0.65 * t)
        elif f <= 27:
            t = (f - 18) / 9.0
            p1 = p1_follow
            p2 = _lerp_pose(p2_launch, p2_knock, t)
        else:
            t = (f - 27) / 4.0
            p1 = _lerp_pose(p1_follow, p1_idle, t)
            p2 = _lerp_pose(p2_knock, p2_guard, t)

        # Camera shake on peak impact & K.O. slam
        shake_x, shake_y = 0, 0
        if f == 9:
            shake_x, shake_y = 4, -2
        elif f == 10:
            shake_x, shake_y = -3, 2
        elif f == 19:
            shake_x, shake_y = 2, -2
        elif f == 20:
            shake_x, shake_y = -1, 1

        # Canvas background: rich obsidian-crimson Tekken stadium night
        canvas = E.AsciiCanvas(COLS, ROWS, bg=(8, 5, 16), aspect=ASP)
        if f == 9:
            canvas.fill_gradient_v((42, 18, 12), (24, 10, 14), 0, 29)
        elif 10 <= f <= 17:
            canvas.fill_gradient_v((16, 7, 16), (34, 10, 18), 0, 29)
        else:
            canvas.fill_gradient_v((8, 6, 18), (22, 10, 22), 0, 29)
        canvas.fill_gradient_v((28, 14, 24), (10, 6, 14), 29, ROWS)

        # Distant stadium trusses & perspective floor grid (subtle low-contrast ASCII)
        for col in (12, 32, 72, 92):
            for y in range(7, 29):
                canvas.set_cell(col, y, "|", (28, 20, 36), glow=0.0)
        for y in (9, 13):
            for x in range(0, COLS, 2):
                canvas.set_cell(x, y, "-", (24, 16, 30), glow=0.0)
        # Arena horizon line
        for x in range(COLS):
            canvas.set_cell(x, 29, "=", (92, 42, 48) if 9 <= f <= 26 else (58, 42, 72), glow=0.08)
        # Perspective floor lines radiating from center
        for off in range(-44, 48, 11):
            x_top = 52 + int(off * 0.48)
            x_bot = 52 + int(off * 1.28)
            canvas.draw_line(x_top, 30, x_bot, 37, (38, 22, 36), glow=0.0)

        # Subtle stage backlight behind clash
        if 9 <= f <= 26:
            rad = 26 if f == 9 else 22
            glow_c = (255, 198, 72) if f <= 12 else (235, 68, 48)
            canvas.add_glow_radial(imp_cell[0], imp_cell[1] + 2, rad, glow_c, strength=0.34 if f == 9 else 0.18, tint_bg=0.12)
        else:
            canvas.add_glow_radial(52, 22, 26, (58, 86, 158), strength=0.14, tint_bg=0.06)

        # Raster layer for true-proportion fighters, electric arcs, and shockwave rings
        img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
        dr = ImageDraw.Draw(img)

        # Ground contact shadows
        for fx_c, sc_x in ((p1["hip"][0], 34), (p2["hip"][0], 32)):
            dr.ellipse((fx_c - sc_x, 248, fx_c + sc_x, 259), fill=(18, 10, 22, 165))

        # Back shockwave rings (slow-mo expansion f=9..22)
        if 9 <= f <= 22:
            prog = (f - 9) / 13.0
            r1 = 18 + prog * 155
            r2 = max(6, r1 * 0.66)
            r3 = max(4, r1 * 0.36)
            fade = max(0.22, 1.0 - prog * 0.72)
            # Outer crimson ring
            c_out = E.scale_rgb((255, 62, 52), fade)
            dr.ellipse((imp_pt[0] - r1, imp_pt[1] - r1, imp_pt[0] + r1, imp_pt[1] + r1),
                       outline=_rgba(c_out), width=max(2, int(6 * (1 - prog * 0.5))))
            # Mid gold ring
            c_mid = E.scale_rgb((255, 208, 64), fade)
            dr.ellipse((imp_pt[0] - r2, imp_pt[1] - r2, imp_pt[0] + r2, imp_pt[1] + r2),
                       outline=_rgba(c_mid), width=max(2, int(5 * (1 - prog * 0.4))))
            # Inner blazing white-gold ring
            if f <= 16:
                c_in = E.scale_rgb((255, 248, 225), fade)
                dr.ellipse((imp_pt[0] - r3, imp_pt[1] - r3, imp_pt[0] + r3, imp_pt[1] + r3),
                           outline=_rgba(c_in), width=4)

        # Kinetic speed rays on peak impact f=8..13
        if 8 <= f <= 14:
            ray_len = 135 if f == 9 else 108 - (f - 10) * 10
            for k in range(16):
                ang = k * (math.pi * 2 / 16) + (f * 0.08)
                r0 = 16 if f == 9 else 26 + (f - 9) * 8
                r1_l = r0 + ray_len * (0.65 + 0.35 * ((k * 3) % 2))
                col = (255, 248, 210) if k % 2 == 0 else (255, 138, 48)
                dr.line(
                    [(imp_pt[0] + math.cos(ang) * r0, imp_pt[1] + math.sin(ang) * r0),
                     (imp_pt[0] + math.cos(ang) * r1_l, imp_pt[1] + math.sin(ang) * r1_l)],
                    fill=_rgba(col),
                    width=3 if (k % 2 == 0 and f <= 10) else 2,
                )

        # P2 (Jin, right) — sharp crimson/gold-white rim light + sculpted midtone fill
        p2_body = (52, 24, 38) if f != 9 else (96, 38, 36)
        p2_rim = (255, 108, 92) if f < 9 else ((255, 250, 222) if f == 9 else (255, 152, 92))
        draw_fighter_silhouette(
            dr, p2, facing=-1.0,
            body_col=p2_body,
            shade_col=(92, 38, 56),
            rim_col=p2_rim,
            accent_col=(255, 68, 68),
            glove_col=(232, 56, 68),
            hair_style="jin",
            scale=1.08,
            rim_shift=(-2.8, -1.6),
            flame_pants=True,
            belt_tail=f * 0.35 + 0.6,
            eye_col=(255, 236, 168),
            head_tilt=-1.2 if 9 <= f <= 20 else 0.0,
        )

        # P1 (Kazuya, left) — stark electric cyan-white rim light + sculpted midtone fill
        p1_body = (30, 44, 76) if f != 9 else (72, 82, 112)
        p1_rim = (86, 238, 255) if f < 9 else ((255, 250, 224) if f == 9 else (122, 232, 255))
        draw_fighter_silhouette(
            dr, p1, facing=1.0,
            body_col=p1_body,
            shade_col=(68, 92, 142),
            rim_col=p1_rim,
            accent_col=(255, 212, 72),
            glove_col=(242, 48, 62),
            hair_style="kazuya",
            scale=1.10,
            rim_shift=(2.8, -1.6),
            flame_pants=False,
            belt_tail=f * 0.42,
            eye_col=(255, 58, 76),
        )

        # Electric Wind God Fist lightning coils around P1 fist!
        wr = p1["wr_f"]
        el = p1["el_f"]
        if 2 <= f <= 16:
            _draw_lightning_chain(
                dr,
                [(el[0] - 18, el[1] + 18), (el[0] + 6, el[1] - 4), (wr[0] + 8, wr[1] - 14), (wr[0] + 28, wr[1] - 28)],
                col_outer=(48, 224, 255) if f < 9 else (255, 208, 64),
                col_core=(255, 255, 255),
                w_outer=6 if f == 9 else 4,
                w_core=2,
                seed=100 + f * 7,
                jitter=11.0 if f >= 8 else 7.0,
            )
            if f >= 5:
                _draw_lightning_chain(
                    dr,
                    [(p1["sh_f"][0] - 12, p1["sh_f"][1] - 8), (wr[0] - 16, wr[1] + 6), (wr[0] + 12, wr[1] - 8)],
                    col_outer=(255, 198, 62),
                    col_core=(255, 255, 240),
                    w_outer=4,
                    w_core=2,
                    seed=200 + f * 13,
                    jitter=8.5,
                )

        # Impact starburst core on f=9..12
        if 9 <= f <= 12:
            sr = 28 - (f - 9) * 5
            dr.ellipse((imp_pt[0] - sr, imp_pt[1] - sr, imp_pt[0] + sr, imp_pt[1] + sr),
                       fill=(255, 250, 225, 235))
            dr.polygon([
                (imp_pt[0], imp_pt[1] - sr * 1.9), (imp_pt[0] + sr * 0.45, imp_pt[1] - sr * 0.45),
                (imp_pt[0] + sr * 2.2, imp_pt[1]), (imp_pt[0] + sr * 0.45, imp_pt[1] + sr * 0.45),
                (imp_pt[0], imp_pt[1] + sr * 1.9), (imp_pt[0] - sr * 0.45, imp_pt[1] + sr * 0.45),
                (imp_pt[0] - sr * 2.2, imp_pt[1]), (imp_pt[0] - sr * 0.45, imp_pt[1] - sr * 0.45),
            ], fill=(255, 245, 190, 240))

        # Apply camera shake on raster shift
        if shake_x != 0 or shake_y != 0:
            shifted = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
            shifted.paste(img, (shake_x * 2, shake_y * 2))
            img = shifted

        canvas.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.48,
            glow_thresh=0.72,
            glow_scale=0.34,
            bg_mix=0.30,
        )

        # Crisp floating hit sparks & sweat shards in slow-mo (pure ASCII)
        if 9 <= f <= 21:
            rng_sp = random.Random(77)
            dt = f - 9
            for s in range(18):
                ang = rng_sp.uniform(-1.35, 1.15)
                spd = rng_sp.uniform(1.4, 3.6)
                sx = int(round(imp_cell[0] + math.cos(ang) * spd * (dt * 0.85 + 1.4)))
                sy = int(round(imp_cell[1] + math.sin(ang) * spd * 0.55 * (dt * 0.85 + 1.4) + 0.04 * dt * dt))
                scol = (255, 242, 168) if s % 3 == 0 else ((255, 132, 46) if s % 3 == 1 else (255, 62, 72))
                sch = "*" if s % 2 == 0 else "+"
                canvas.set_cell(sx, sy, sch, scol, glow=0.35)

        # ------------------------------------------------------------------
        # K.O. BANNER SLAM (f=18..28) — centered crisp crimson-gold bitmap!
        # ------------------------------------------------------------------
        if 18 <= f <= 28:
            # Dark horizontal backing strip + glow suppression so K.O. is RAZOR SHARP
            band_y0, band_y1 = 10, 23
            canvas.glow[band_y0 : band_y1 + 1, 16:88] *= 0.12
            for y in range(band_y0, band_y1 + 1):
                for x in range(16, 88):
                    if y in (band_y0, band_y1):
                        canvas.set_cell(x, y, " " if x in (16, 87) else "=", (255, 208, 64) if (x < 26 or x >= 78) else (255, 92, 52), bg=(32, 8, 16), glow=0.14)
                    else:
                        canvas.set_cell(x, y, " ", (16, 6, 14), bg=(10, 4, 14), glow=0.0)

            if f == 18:
                # Incoming kinetic bars
                for y in range(13, 21, 2):
                    canvas.draw_line(14, y, 90, y, (255, 236, 138), ch="=", glow=0.28)
            else:
                # Full towering K.O. banner (4 chars * scale_x=2 => 46 cols wide, 10 rows tall)
                yo = 12 if f > 19 else 11
                top_c = (255, 246, 198) if f in (19, 20) else (255, 224, 92)
                bot_c = (235, 32, 48) if f > 19 else (255, 92, 36)
                canvas.draw_big_text(
                    "K.O.",
                    cx=52,
                    y0=yo,
                    fill_ch="#",
                    fg=top_c,
                    fg_bottom=bot_c,
                    shadow_fg=(88, 10, 26),
                    glow=0.24,
                    scale_x=2,
                    scale_y=2,
                    spacing=2,
                    edge_ch="%",
                )
                # Diagonal sheen sweep across K.O. during hold
                if 21 <= f <= 26:
                    glint_x = 28 + (f - 21) * 9
                    for y in range(yo, yo + 10):
                        gx = glint_x + (yo + 5 - y)
                        for dx in (0, 1):
                            if 0 <= gx + dx < COLS and canvas.chars[y, gx + dx] == ord("#"):
                                canvas.set_cell(gx + dx, y, "@", (255, 255, 242), glow=0.22)
                # Crisp win callout below
                if f >= 20:
                    canvas.put_text_center(
                        35,
                        "  >>>  KAZUYA WINS  --  PERFECT FINISH  <<<  ",
                        (255, 224, 112),
                        bg=(18, 6, 16),
                        glow=0.10,
                    )

        # ------------------------------------------------------------------
        # RAZOR-SHARP TOP ARCADE HUD (drawn LAST for zero muddy bloom!)
        # ------------------------------------------------------------------
        # Dark clean backing band & suppress bloom inside HUD
        canvas.fill_rect(0, 0, COLS - 1, 6, ch=" ", fg=(10, 6, 16), bg=(8, 6, 16))
        canvas.glow[0:7, :] = 0.0
        for x in range(COLS):
            canvas.set_cell(x, 6, "-", (54, 38, 68), bg=(8, 6, 16), glow=0.0)

        # Player names & round win pips
        canvas.put_text(3, 1, "P1", (72, 232, 255), bg=(8, 6, 16), glow=0.06)
        canvas.put_text(6, 1, "KAZUYA", (245, 248, 255), bg=(8, 6, 16), glow=0.04)
        # Round gems (Kazuya 2 wins when K.O. hits, Jin 1 win)
        g2_col = (255, 212, 68) if f >= 20 else (68, 76, 98)
        canvas.put_text(34, 1, "[*]", (255, 212, 68), bg=(8, 6, 16), glow=0.08)
        canvas.put_text(38, 1, "[*]" if f >= 20 else "[.]", g2_col, bg=(8, 6, 16), glow=0.08 if f >= 20 else 0.0)

        canvas.put_text(62, 1, "[*]", (255, 72, 82), bg=(8, 6, 16), glow=0.08)
        canvas.put_text(66, 1, "[.]", (68, 76, 98), bg=(8, 6, 16), glow=0.0)
        canvas.put_text(91, 1, "JIN", (245, 248, 255), bg=(8, 6, 16), glow=0.04)
        canvas.put_text(96, 1, "P2", (255, 78, 86), bg=(8, 6, 16), glow=0.06)

        # P1 Health Bar (cols 3..42, rows 2..4 — 38 inner fill cols, vibrant gold-to-orange!)
        p1_hp = 0.44
        p1_fill = int(round(38 * p1_hp))
        canvas.draw_box(3, 2, 42, 4, (158, 182, 218), bg=(18, 12, 22), glow=0.0, h_ch="=", v_ch="|", c_ch="+")
        for i in range(38):
            col_x = 41 - i  # fills inward from right (center) to left
            if i < p1_fill:
                t = i / max(1, p1_fill - 1)
                bc = E.lerp_rgb((255, 232, 68), (255, 118, 36), t)
                bgc = E.scale_rgb(bc, 0.72)
                canvas.set_cell(col_x, 3, "#", (255, 248, 198) if i % 4 == 0 else bc, bg=bgc, glow=0.06)
            else:
                canvas.set_cell(col_x, 3, ".", (52, 28, 42), bg=(20, 12, 20), glow=0.0)

        # P2 Health Bar (cols 61..100, rows 2..4 — dramatic drain & trailing chip bar!)
        if f < 9:
            p2_hp = 0.30
            p2_trail = 0.30
        elif f == 9:
            p2_hp = 0.0
            p2_trail = 0.30
        elif f <= 20:
            p2_hp = 0.0
            p2_trail = max(0.0, 0.30 * (1.0 - (f - 9) / 11.0))
        else:
            p2_hp = 0.0
            p2_trail = 0.0

        p2_fill = int(round(38 * p2_hp))
        p2_tfill = int(round(38 * p2_trail))
        frame_c = (255, 236, 168) if f == 9 else (210, 122, 134)
        canvas.draw_box(61, 2, 100, 4, frame_c, bg=(22, 10, 16), glow=0.0, h_ch="=", v_ch="|", c_ch="+")
        for i in range(38):
            col_x = 62 + i  # fills from center outward to right
            if i < p2_fill:
                t = i / max(1, p2_fill - 1)
                bc = E.lerp_rgb((255, 224, 62), (238, 48, 52), t)
                bgc = E.scale_rgb(bc, 0.72)
                canvas.set_cell(col_x, 3, "#", (255, 246, 196) if i % 4 == 0 else bc, bg=bgc, glow=0.06)
            elif i < p2_tfill:
                tc = (255, 255, 255) if f in (9, 10, 12) else (255, 88, 52)
                tbg = (225, 192, 148) if f in (9, 10, 12) else (168, 32, 32)
                canvas.set_cell(col_x, 3, "=", tc, bg=tbg, glow=0.08)
            else:
                canvas.set_cell(col_x, 3, ".", (52, 24, 34), bg=(20, 10, 16), glow=0.0)

        # Subtitle labels beneath bars
        canvas.put_text(3, 5, "COMBO: 4 HIT  //  EWGF", (88, 212, 245) if f >= 8 else (68, 86, 122), bg=(8, 6, 16), glow=0.04)
        status_p2 = "K.O." if f >= 19 else ("COUNTER!" if 9 <= f <= 18 else "GUARD")
        status_col = (255, 88, 76) if f >= 9 else (132, 118, 142)
        canvas.put_text(100 - len(status_p2), 5, status_p2, status_col, bg=(8, 6, 16), glow=0.06 if f >= 9 else 0.0)

        # Center Oversized Glowing Round Timer (cols 44..59, rows 0..6, razor-sharp 4x5 digits!)
        t_border = (255, 208, 64) if f >= 9 else (88, 212, 245)
        canvas.fill_rect(44, 0, 59, 6, ch=" ", fg=(255, 228, 130), bg=(10, 8, 20))
        canvas.draw_box(44, 0, 59, 6, t_border, bg=(10, 8, 20), glow=0.04, h_ch="-", v_ch="|", c_ch="+")
        t_str = timer_seq[f]
        dig_top = (255, 250, 210) if f == 9 else ((255, 236, 98) if f >= 10 else (240, 250, 255))
        dig_bot = (255, 82, 52) if f >= 9 else (88, 224, 255)
        _draw_digits_4x5(canvas, t_str, 47, 1, dig_top, dig_bot, glow=0.08, ch="#")

        # Bottom subtle arcade corner frame line
        if f < 20:
            canvas.put_text_center(36, "ARCADE BATTLE  //  ROUND 3  --  FINAL", (132, 118, 148), bg=(10, 6, 14), glow=0.0)

        if f == 22:
            keyframe_canvas = canvas.copy()

        rendered = E.render_canvas(
            canvas,
            font_size=FONT_SIZE,
            scanlines=0.11,
            bloom_strength=0.40,
            bloom_radius=5.2,
            chromatic=2 if f == 9 else (1 if f in (10, 19) else 0),
            vignette=0.24,
            grain=0.0,
            frame_seed=f,
            tint_rgb=(255, 232, 175) if f == 9 else None,
            tint_alpha=0.16 if f == 9 else 0.0,
        )
        frames.append(rendered)

    assert keyframe_canvas is not None
    return E.export_piece(
        ROOT,
        piece_id,
        title,
        CATEGORY,
        desc,
        frames,
        keyframe_canvas,
        durations_ms=durs,
        colors=160,
        tags=["tekken", "ko", "hud", "slowmo", "kazuya", "jin", "impact"],
    )


# ===========================================================================
# PIECE 10: Mishima Dojo — Burning Courtyard
# ===========================================================================
def build_10_mishima_dojo_fire() -> dict:
    piece_id = "10_mishima_dojo_fire"
    title = "Mishima Dojo -- Burning Courtyard"
    desc = "Shoji lattice doors, upturned cedar eaves, swaying lanterns, and rising flames frame two martial artists swaying in tense footsies."
    n_frames = 32
    durs = [91 if i % 4 != 0 else 89 for i in range(n_frames)]  # sum = 2900? Wait: 24*91 + 8*89 = 2184+712=2896
    durs[-1] += 4  # exact 2900 ms

    # Pre-seeded seamless looping embers
    rng_em = random.Random(314)
    embers = [
        (rng_em.uniform(2, COLS - 3), rng_em.uniform(0, ROWS), rng_em.randint(1, 3), rng_em.uniform(0, 6.28), rng_em.random())
        for _ in range(42)
    ]
    # Pre-seeded floating gold dust motes between fighters
    rng_dm = random.Random(271)
    dust = [
        (rng_dm.uniform(34, 70), rng_dm.uniform(14, 30), rng_dm.uniform(0, 6.28), rng_dm.uniform(0.4, 1.0))
        for _ in range(20)
    ]

    frames: list[Image.Image] = []
    keyframe_canvas: E.AsciiCanvas | None = None

    for f in range(n_frames):
        theta = 2.0 * math.pi * f / n_frames
        flicker = 0.88 + 0.12 * math.sin(theta * 3.0) + 0.06 * math.cos(theta * 5.0)
        flicker2 = 0.90 + 0.10 * math.cos(theta * 2.0 + 1.1)

        canvas = E.AsciiCanvas(COLS, ROWS, bg=(10, 8, 18), aspect=ASP)
        # Cool smoky night sky above dojo eaves (strong contrast vs orange flames!)
        canvas.fill_gradient_v((10, 10, 24), (26, 14, 22), 0, 10)
        canvas.fill_gradient_v((20, 10, 14), (16, 8, 12), 10, 28)
        # Wide calm charred-walnut battle floor (stable across frames -> crisp + small GIF!)
        canvas.fill_gradient_v((38, 18, 12), (14, 8, 10), 28, ROWS)

        # Perspective dojo floor planks
        for x in range(COLS):
            canvas.set_cell(x, 28, "=", (128, 58, 26), glow=0.0)
        for off in range(-48, 52, 8):
            x_top = 52 + int(off * 0.44)
            x_bot = 52 + int(off * 1.48)
            canvas.draw_line(x_top, 29, x_bot, 37, (64, 30, 18), glow=0.0)
        for hy in (31, 34):
            for x in range(COLS):
                if canvas.chars[hy, x] == 32:
                    canvas.set_cell(x, hy, "-", (46, 22, 14), glow=0.0)

        # Traditional Japanese shoji screen panels drawn DIRECTLY as crisp ASCII (zero hatch noise!)
        panel_defs = [(14, 31), (33, 45), (59, 71), (73, 90)]
        for px0, px1 in panel_defs:
            w_p = px1 - px0
            p_bg_outer = (102, 46, 18)
            p_bg_inner = (138, 66, 24)
            for y in range(10, 28):
                for x in range(px0, px1 + 1):
                    is_inner = (px0 + 2 <= x <= px1 - 2) and (12 <= y <= 25)
                    bgc = p_bg_inner if is_inner else p_bg_outer
                    ch = ":" if is_inner and ((x + y) % 2 == 0) else " "
                    canvas.set_cell(x, y, ch, (186, 98, 42), bg=bgc, glow=0.0)
            # Crisp dark wooden shoji kumiko lattice bars!
            v_bars = [px0, px1]
            if w_p >= 15:
                v_bars += [px0 + w_p // 3, px0 + (2 * w_p) // 3]
            else:
                v_bars += [px0 + w_p // 2]
            for vx in v_bars:
                for y in range(10, 28):
                    canvas.set_cell(vx, y, "|", (32, 16, 12), bg=(28, 14, 12), glow=0.0)
            for hy in (10, 14, 18, 22, 27):
                for x in range(px0, px1 + 1):
                    ch = "+" if x in v_bars else "-"
                    canvas.set_cell(x, hy, ch, (34, 18, 12), bg=(28, 14, 12), glow=0.0)

        # Heavy dark cedar vertical pillars framing shoji doors
        for pillar_x in (12, 32, 46, 58, 72, 91):
            for y in range(8, 28):
                canvas.set_cell(pillar_x, y, "#", (36, 18, 14), bg=(18, 10, 10), glow=0.0)
                if pillar_x in (46, 58):
                    # Subtle firelight highlight on inner doorway jambs
                    hx = pillar_x + 1 if pillar_x == 46 else pillar_x - 1
                    canvas.set_cell(hx, y, "|", (212, 104, 38), bg=(42, 16, 12), glow=0.08)

        # Curved dark wooden Japanese pagoda roof & eaves (drawn directly for razor sharpness!)
        for x in range(COLS):
            dist = abs(x - 52) / 52.0
            curve_y = int(round(6.0 + 1.8 * math.sin(dist * math.pi * 0.65)))
            if x < 10 or x > 93:
                curve_y -= int(round((abs(x - 52) - 42) * 0.22))
            for y in range(max(0, curve_y), min(10, curve_y + 3)):
                is_bot = (y == curve_y + 2)
                canvas.set_cell(
                    x, y,
                    "=" if is_bot else "#",
                    (228, 112, 38) if is_bot else (34, 22, 28),
                    bg=(18, 10, 16),
                    glow=0.06 if is_bot else 0.0,
                )
        # Upper roof ridge
        for x in range(18, 86):
            dy = int(abs(x - 52) * 0.08)
            for y in range(max(1, 3 + dy), 6):
                canvas.set_cell(x, y, "#" if y > 3 + dy else "_", (46, 26, 30) if y > 3 + dy else (218, 92, 32), bg=(18, 10, 16), glow=0.0)

        # Subtle warm center courtyard firelight halo in parted doorway (x=47..57)
        canvas.fill_rect(47, 10, 57, 27, ch=" ", fg=(255, 138, 42), bg=(62, 18, 12))
        canvas.add_glow_radial(52, 22, 15, (255, 132, 38), strength=0.22 * flicker, tint_bg=0.14)

        # Raster layer ONLY for organic dancing flames, smoke, lanterns, and fighters!
        img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
        dr = ImageDraw.Draw(img)

        # 1. Curling dark smoke plumes peeking above outer eaves
        for i in range(6):
            bx = (24 + i * 24) if i < 3 else (320 + (i - 3) * 28)
            prog = ((f / n_frames) + i * 0.23) % 1.0
            by = 48 - prog * 48
            rad = 18 + prog * 14
            alpha = int(130 * math.sin(prog * math.pi))
            dr.ellipse((bx - rad, by - rad * 0.6, bx + rad, by + rad * 0.6), fill=(48, 30, 38, alpha))

        # 2. Central courtyard inferno visible through parted shoji doors!
        for fi in range(5):
            fx = 191 + fi * 8.5
            fh = 48 + 30 * (0.5 + 0.5 * math.sin(theta * 3.0 + fi * 1.15))
            sw = math.sin(theta * 2.0 + fi * 0.9) * 6
            dr.polygon([(fx - 8, 210), (fx + sw, 210 - fh), (fx + 8, 210)], fill=(255, 98, 22, 250))
            dr.polygon([(fx - 4, 210), (fx + sw * 0.7, 210 - fh * 0.65), (fx + 4, 210)], fill=(255, 228, 108, 255))

        # 3. Tongues of roaring amber/orange flames along OUTER EAVES & side edges
        def _paint_flame_bank(xs: Sequence[float], base_y: float, height_scale: float, phase_off: float) -> None:
            for idx, fx in enumerate(xs):
                h_wave = 0.68 + 0.32 * math.sin(theta * 2.0 + idx * 1.2 + phase_off)
                fh = (34 + (idx % 3) * 14) * height_scale * h_wave
                sway = math.sin(theta * 3.0 + idx * 0.85 + phase_off) * 8.0
                dr.polygon([
                    (fx - 13, base_y),
                    (fx - 6 + sway * 0.4, base_y - fh * 0.6),
                    (fx + sway, base_y - fh),
                    (fx + 8 + sway * 0.4, base_y - fh * 0.55),
                    (fx + 13, base_y),
                ], fill=(235, 68, 22, 240))
                dr.polygon([
                    (fx - 8, base_y),
                    (fx + sway * 0.75, base_y - fh * 0.72),
                    (fx + 8, base_y),
                ], fill=(255, 162, 38, 252))
                dr.polygon([
                    (fx - 4, base_y),
                    (fx + sway * 0.45, base_y - fh * 0.44),
                    (fx + 4, base_y),
                ], fill=(255, 242, 148, 255))

        _paint_flame_bank([14, 38, 66], 52, 1.05, 0.0)
        _paint_flame_bank([350, 378, 402], 52, 1.05, 2.2)
        _paint_flame_bank([18, 36], 210, 0.85, 1.1)
        _paint_flame_bank([380, 398], 210, 0.85, 3.4)

        # 4. Four swaying glowing paper lanterns (chochin)
        for lx_base, ly_top, ph in ((32, 68, 0.0), (110, 68, 1.1), (306, 68, 2.3), (384, 68, 3.2)):
            sway_x = math.sin(theta + ph) * 4.5
            cx_l = lx_base + sway_x
            cy_l = ly_top + 28
            dr.line([(lx_base, ly_top), (cx_l, cy_l - 15)], fill=(120, 76, 48, 255), width=2)
            dr.ellipse((cx_l - 12, cy_l - 16, cx_l + 12, cy_l + 16), fill=(255, 168, 42, 255))
            dr.ellipse((cx_l - 7, cy_l - 10, cx_l + 7, cy_l + 10), fill=(255, 246, 188, 255))
            dr.rectangle((cx_l - 7, cy_l - 18, cx_l + 7, cy_l - 13), fill=(24, 12, 12, 255))
            dr.rectangle((cx_l - 7, cy_l + 13, cx_l + 7, cy_l + 18), fill=(24, 12, 12, 255))

        # 5. Two mirrored martial artist silhouettes — stark obsidian cores + bright gold-white rim!
        sw_l = math.sin(theta) * 5.0
        bob_l = math.cos(theta * 2.0) * 3.0
        sw_r = math.sin(theta + 0.65) * 5.0
        bob_r = math.cos(theta * 2.0 + 0.65) * 3.0

        left_pose = {
            "head": (128 + sw_l, 122 + bob_l), "neck": (124 + sw_l * 0.8, 138 + bob_l),
            "sh_b": (108 + sw_l * 0.7, 148 + bob_l), "el_b": (102 + sw_l * 0.5, 176 + bob_l * 0.6), "wr_b": (130 + sw_l * 0.9, 164 + bob_l),
            "sh_f": (136 + sw_l * 0.7, 148 + bob_l), "el_f": (142 + sw_l * 0.6, 176 + bob_l * 0.6), "wr_f": (162 + sw_l * 1.1, 156 + bob_l),
            "hip": (122 + sw_l * 0.5, 190 + bob_l * 0.5),
            "kn_b": (98, 220), "an_b": (86, 248),
            "kn_f": (148 + sw_l * 0.3, 218), "an_f": (160 + sw_l * 0.2, 248),
        }
        right_pose = {
            "head": (288 - sw_r, 122 + bob_r), "neck": (292 - sw_r * 0.8, 138 + bob_r),
            "sh_b": (308 - sw_r * 0.7, 148 + bob_r), "el_b": (314 - sw_r * 0.5, 176 + bob_r * 0.6), "wr_b": (286 - sw_r * 0.9, 164 + bob_r),
            "sh_f": (280 - sw_r * 0.7, 148 + bob_r), "el_f": (274 - sw_r * 0.6, 176 + bob_r * 0.6), "wr_f": (254 - sw_r * 1.1, 156 + bob_r),
            "hip": (294 - sw_r * 0.5, 190 + bob_r * 0.5),
            "kn_b": (318, 220), "an_b": (330, 248),
            "kn_f": (268 - sw_r * 0.3, 218), "an_f": (256 - sw_r * 0.2, 248),
        }

        # Strong crisp dark backing silhouettes so fighters POP dramatically off the warm shoji!
        dr.ellipse((78, 244, 174, 255), fill=(12, 4, 8, 210))
        dr.ellipse((242, 244, 338, 255), fill=(12, 4, 8, 210))

        draw_fighter_silhouette(
            dr, left_pose, facing=1.0,
            body_col=(18, 24, 42),
            shade_col=(48, 66, 108),
            rim_col=(255, 232, 138),
            accent_col=(242, 62, 48),
            glove_col=(218, 42, 52),
            hair_style="kazuya",
            scale=1.10,
            rim_shift=(3.2, -1.5),
            belt_tail=theta,
            eye_col=(255, 82, 52),
        )
        draw_fighter_silhouette(
            dr, right_pose, facing=-1.0,
            body_col=(18, 24, 42),
            shade_col=(48, 66, 108),
            rim_col=(255, 232, 138),
            accent_col=(255, 118, 42),
            glove_col=(218, 42, 52),
            hair_style="jin",
            scale=1.10,
            rim_shift=(-3.2, -1.5),
            flame_pants=True,
            belt_tail=theta + 1.5,
            eye_col=(255, 236, 138),
        )

        canvas.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.52,
            glow_thresh=0.72,
            glow_scale=0.30,
            bg_mix=0.45,
        )

        # Crisp seamless rising embers drifting diagonally upward-right!
        for ex0, ey0, spd, ph, bright in embers:
            prog = ((f * spd / n_frames) + (ey0 / ROWS)) % 1.0
            ey = int(round((ROWS - 1) * (1.0 - prog)))
            ex = int(round((ex0 + prog * 18.0 + math.sin(theta + ph) * 2.2) % COLS))
            ec = (255, 232, 118) if bright > 0.65 else ((255, 148, 36) if bright > 0.3 else (235, 72, 32))
            ech = "*" if bright > 0.72 else ("+" if bright > 0.4 else "'")
            if ey < 28:
                canvas.set_cell(ex, ey, ech, ec, glow=0.28 * bright)

        # Gold dust motes floating in warm lit gap between fighters
        for dx0, dy0, ph, br in dust:
            mx = int(round(dx0 + math.sin(theta + ph) * 2.0))
            my = int(round(dy0 + math.cos(theta + ph * 1.4) * 1.2))
            if canvas.chars[my, mx] == 32:
                canvas.set_cell(mx, my, "." if br < 0.7 else "*", (255, 220, 128), glow=0.16 * br)

        # Razor-sharp minimal stage caption strip
        canvas.put_text(3, 36, " [ MISHIMA DOJO ] ", (255, 212, 108), bg=(18, 8, 12), glow=0.10)
        canvas.put_text(COLS - 24, 36, " BURNING COURTYARD ", (255, 132, 58), bg=(18, 8, 12), glow=0.10)

        if f == 8:
            keyframe_canvas = canvas.copy()

        rendered = E.render_canvas(
            canvas,
            font_size=FONT_SIZE,
            scanlines=0.11,
            bloom_strength=0.36,
            bloom_radius=4.8,
            chromatic=0,
            vignette=0.26,
            grain=0.0,
            frame_seed=f,
            tint_rgb=None,
            tint_alpha=0.0,
        )
        frames.append(rendered)

    assert keyframe_canvas is not None
    return E.export_piece(
        ROOT,
        piece_id,
        title,
        CATEGORY,
        desc,
        frames,
        keyframe_canvas,
        durations_ms=durs,
        colors=160,
        tags=["tekken", "stage", "mishima", "dojo", "fire", "shoji", "loop"],
    )


# ===========================================================================
# PIECE 11: Volcano Rim — Mishima Cliff
# ===========================================================================
def build_11_volcano_rim_throw() -> dict:
    piece_id = "11_volcano_rim_throw"
    title = "Volcano Rim -- Mishima Cliff"
    desc = "Iconic Mishima cliff-throw finale: on a basalt ledge over churning molten lava, a rival is hurled tumbling into the erupting chasm."
    n_frames = 32
    durs = (
        [95, 90, 85, 80, 75, 70]                  # 0..5 standoff at precipice
        + [60, 50, 45]                             # 6..8 wind-up & toss
        + [130]                                    # 9 peak release hit-stop!
        + [85, 85, 85, 85, 80, 80, 80, 80, 75, 75, 75]  # 10..20 tumbling arc
        + [75, 110, 100, 95, 90, 85, 80]           # 21..27 lava eruption splash
        + [125, 125, 125, 125]                     # 28..31 cold cliff stare & reset
    )  # sum = 2800 ms

    # Left basalt cliff top sits around y_px = 166 (x=0..186)
    k_stand = {
        "head": (106, 66), "neck": (104, 80),
        "sh_b": (88, 90), "el_b": (76, 114), "wr_b": (96, 116),
        "sh_f": (118, 88), "el_f": (132, 104), "wr_f": (146, 98),
        "hip": (102, 122),
        "kn_b": (84, 146), "an_b": (74, 166),
        "kn_f": (122, 146), "an_f": (132, 166),
    }
    k_wind = {
        "head": (114, 70), "neck": (110, 84),
        "sh_b": (92, 92), "el_b": (70, 106), "wr_b": (60, 92),
        "sh_f": (122, 90), "el_f": (108, 110), "wr_f": (92, 104),
        "hip": (108, 124),
        "kn_b": (86, 146), "an_b": (72, 166),
        "kn_f": (132, 146), "an_f": (144, 166),
    }
    k_throw = {
        "head": (132, 68), "neck": (128, 82),
        "sh_b": (106, 92), "el_b": (86, 114), "wr_b": (96, 124),
        "sh_f": (144, 88), "el_f": (166, 82), "wr_f": (186, 76),
        "hip": (122, 122),
        "kn_b": (92, 146), "an_b": (78, 166),
        "kn_f": (148, 146), "an_f": (158, 166),
    }
    k_cold = {
        "head": (118, 66), "neck": (116, 80),
        "sh_b": (100, 90), "el_b": (94, 116), "wr_b": (108, 114),
        "sh_f": (130, 90), "el_f": (128, 118), "wr_f": (108, 118),
        "hip": (114, 122),
        "kn_b": (96, 146), "an_b": (88, 166),
        "kn_f": (130, 146), "an_f": (138, 166),
    }

    r_edge = {
        "head": (168, 68), "neck": (170, 82),
        "sh_b": (182, 92), "el_b": (174, 116), "wr_b": (156, 104),
        "sh_f": (160, 92), "el_f": (152, 112), "wr_f": (144, 96),
        "hip": (170, 124),
        "kn_b": (180, 146), "an_b": (184, 166),
        "kn_f": (156, 146), "an_f": (150, 166),
    }
    r_air_base = {
        "head": (0, -48), "neck": (0, -34),
        "sh_b": (16, -24), "el_b": (36, -34), "wr_b": (52, -50),
        "sh_f": (-16, -24), "el_f": (-38, -14), "wr_f": (-52, -26),
        "hip": (0, 0),
        "kn_b": (22, 24), "an_b": (34, 48),
        "kn_f": (-18, 22), "an_f": (-34, 40),
    }

    rng_ash = random.Random(909)
    ash = [
        (rng_ash.uniform(170, W_PX - 10), rng_ash.uniform(0, 250), rng_ash.uniform(1.6, 4.2), rng_ash.uniform(0, 6.28))
        for _ in range(38)
    ]

    frames: list[Image.Image] = []
    keyframe_canvas: E.AsciiCanvas | None = None

    for f in range(n_frames):
        # Kazuya / Thrower pose
        if f <= 4:
            k_pose = _lerp_pose(k_stand, k_wind, f / 4.0 * 0.5)
        elif f <= 7:
            k_pose = _lerp_pose(k_wind, k_throw, (f - 5) / 2.0 * 0.5)
        elif f <= 13:
            k_pose = k_throw
        elif f <= 19:
            k_pose = _lerp_pose(k_throw, k_cold, (f - 13) / 6.0)
        elif f <= 28:
            k_pose = k_cold
        else:
            k_pose = _lerp_pose(k_cold, k_stand, (f - 28) / 3.0)

        # Shake on release hit-stop & magma splash!
        sx, sy = 0, 0
        if f == 9:
            sx, sy = 3, -2
        elif f == 22:
            sx, sy = 2, -2
        elif f == 23:
            sx, sy = -1, 1

        canvas = E.AsciiCanvas(COLS, ROWS, bg=(10, 4, 10), aspect=ASP)
        # Smoky volcanic night sky warming toward molten bottom-right
        canvas.fill_gradient_v((10, 4, 12), (48, 12, 12), 0, 18)
        canvas.fill_gradient_v((52, 14, 10), (142, 34, 12), 18, ROWS)

        # Strong molten chasm glow radiating up from bottom-right
        splash_boost = 1.45 if 22 <= f <= 26 else 1.0
        canvas.add_glow_radial(76, 33, 38, (255, 92, 24), strength=0.34 * splash_boost, tint_bg=0.22)

        img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
        dr = ImageDraw.Draw(img)

        # Distant jagged caldera mountains backlit by lava haze
        mtn_pts = [(175, 220), (218, 138), (254, 166), (296, 114), (344, 152), (384, 124), (416, 148), (416, 260), (175, 260)]
        dr.polygon(mtn_pts, fill=(32, 10, 14, 255))
        dr.line([(218, 138), (254, 166), (296, 114), (344, 152), (384, 124), (416, 148)], fill=(196, 58, 28, 200), width=2)

        # Rugged dark basalt cliff ledge on LEFT dropping abruptly into chasm!
        cliff_pts = [
            (0, 166), (62, 164), (124, 166), (170, 165), (188, 168),
            (192, 182), (182, 202), (190, 226), (176, 254), (184, 285), (0, 285),
        ]
        dr.polygon(cliff_pts, fill=(38, 32, 48, 255))
        # Faceted rocky shading planes (heavier, craggier rock relief!)
        dr.polygon([(0, 166), (98, 198), (0, 244)], fill=(58, 48, 72, 255))
        dr.polygon([(98, 198), (156, 178), (144, 228), (42, 258)], fill=(48, 36, 56, 255))
        dr.polygon([(118, 168), (188, 168), (182, 202), (144, 226)], fill=(96, 36, 28, 255))
        dr.polygon([(144, 226), (190, 226), (176, 254), (184, 285), (108, 285)], fill=(138, 46, 22, 255))
        # Fiery orange magma rim under-lighting along right cliff drop-off!
        dr.line([(0, 166), (124, 166), (170, 165), (188, 168)], fill=(255, 138, 52, 255), width=4)
        dr.line([(188, 168), (192, 182), (182, 202), (190, 226), (176, 254), (184, 285)], fill=(255, 98, 32, 255), width=4)

        # Churning molten lava cauldron across bottom-right chasm (deeper vivid pools!)
        lava_top: list[Pt] = [(174, 232)]
        for lx in range(180, W_PX + 8, 14):
            wave = math.sin(lx * 0.055 + f * 0.35) * 6.0 + math.cos(lx * 0.11 - f * 0.25) * 3.5
            lava_top.append((lx, 228 + wave))
        lava_poly = lava_top + [(W_PX, H_PX), (174, H_PX)]
        dr.polygon(lava_poly, fill=(224, 52, 18, 255))
        # Glowing orange & incandescent yellow-white lava veins across full depth!
        for lx in range(186, W_PX - 12, 28):
            wv = math.sin(lx * 0.07 + f * 0.42) * 5.0
            dr.ellipse((lx - 18, 234 + wv, lx + 18, 252 + wv), fill=(255, 152, 34, 255))
            dr.ellipse((lx - 9, 239 + wv, lx + 9, 247 + wv), fill=(255, 238, 136, 255))
        for lx in range(202, W_PX - 18, 42):
            wv2 = math.cos(lx * 0.06 - f * 0.3) * 4.0
            dr.ellipse((lx - 22, 260 + wv2, lx + 22, 274 + wv2), fill=(255, 128, 28, 255))
            dr.ellipse((lx - 10, 264 + wv2, lx + 10, 270 + wv2), fill=(255, 228, 118, 255))
        # Cooling dark basalt crust islands floating on magma
        for ix, iw in ((228, 18), (312, 22), (378, 16)):
            drift = math.sin(f * 0.18 + ix * 0.03) * 5.0
            dr.ellipse((ix + drift - iw, 254, ix + drift + iw, 262), fill=(58, 18, 18, 255))

        # Blazing eruption plume splash when rival hits the cauldron (f=21..28)!
        if 21 <= f <= 28:
            ep = (f - 21) / 7.0
            splash_x = 326
            ph_h = 148 * math.sin(ep * math.pi * 0.88 + 0.15)
            pw = 44 + ep * 46
            # Outer crimson-orange plume
            dr.polygon([
                (splash_x - pw, 234),
                (splash_x - pw * 0.65, 234 - ph_h * 0.72),
                (splash_x - 10, 234 - ph_h),
                (splash_x + 14, 234 - ph_h * 0.92),
                (splash_x + pw * 0.65, 234 - ph_h * 0.68),
                (splash_x + pw, 234),
            ], fill=(245, 72, 20, 245))
            # White-gold erupting core
            dr.polygon([
                (splash_x - pw * 0.45, 234),
                (splash_x, 234 - ph_h * 0.78),
                (splash_x + pw * 0.45, 234),
            ], fill=(255, 234, 122, 255))

        # Motion trail arc behind tumbling rival (f=10..21)
        if 10 <= f <= 21:
            trail_pts: list[Pt] = []
            for s in range(max(9, f - 5), f + 1):
                u = (s - 9) / 12.0
                tx = 174 + u * 154
                ty = 114 - 46 * math.sin(u * math.pi) + u * u * 155
                trail_pts.append((tx, ty))
            if len(trail_pts) >= 2:
                dr.line(trail_pts, fill=(255, 148, 38, 195), width=6, joint="curve")
                dr.line(trail_pts, fill=(255, 238, 152, 225), width=2, joint="curve")

        # Left Fighter (Mishima thrower — cool steel/cyan + warm lava edge)
        draw_fighter_silhouette(
            dr, k_pose, facing=1.0,
            body_col=(32, 42, 68),
            shade_col=(68, 86, 128),
            rim_col=(255, 198, 96) if f >= 10 else (98, 232, 255),
            accent_col=(242, 56, 66),
            glove_col=(228, 46, 56),
            hair_style="kazuya",
            scale=0.94,
            rim_shift=(2.6, -1.2),
            belt_tail=f * 0.48,
            eye_col=(255, 68, 82),
        )

        # Right Fighter (Rival — standing on edge, then tumbling full 360+ into lava!)
        if f <= 8:
            r_pose = r_edge if f < 6 else _lerp_pose(r_edge, _rot_pose(r_air_base, (0, 0), -0.35), (f - 6) * 0.12)
            # Keep shifted right during tiny windup lean
            if f >= 6:
                r_pose = {k: (v[0] + (172 if f == 6 else 176), v[1] + (120 if f == 6 else 118)) for k, v in r_air_base.items()}
                r_pose = _rot_pose(r_pose, (174, 120), -0.25 * (f - 5))
            draw_fighter_silhouette(
                dr, r_pose, facing=-1.0,
                body_col=(54, 24, 38),
                shade_col=(96, 38, 52),
                rim_col=(255, 132, 72),
                accent_col=(255, 222, 82),
                glove_col=(232, 68, 48),
                hair_style="jin",
                scale=0.92,
                rim_shift=(-2.6, -1.2),
                flame_pants=True,
                belt_tail=f * 0.55 + 1.0,
                eye_col=(255, 242, 188),
            )
        elif f <= 21:
            u = (f - 9) / 12.0
            rx = 176 + u * 150
            ry = 114 - 46 * math.sin(u * math.pi) + u * u * 145
            rot = u * 2.55 * math.pi
            tumbled = _rot_pose(r_air_base, (0, 0), rot)
            tumbled = {k: (v[0] + rx, v[1] + ry) for k, v in tumbled.items()}
            rim_r = (255, 248, 208) if f == 9 else (255, 162, 58)
            draw_fighter_silhouette(
                dr, tumbled, facing=-1.0,
                body_col=(58, 26, 34),
                shade_col=(104, 42, 42),
                rim_col=rim_r,
                accent_col=(255, 214, 72),
                glove_col=(242, 62, 48),
                hair_style="jin",
                scale=0.90,
                rim_shift=(2.0, 2.2),
                flame_pants=True,
                belt_tail=f * 0.65,
                eye_col=(255, 238, 178),
            )

        # Release impact starburst at f=9..10
        if f in (9, 10):
            sr = 22 if f == 9 else 14
            dr.ellipse((184 - sr, 84 - sr, 184 + sr, 84 + sr), fill=(255, 248, 205, 240))
            _draw_lightning_chain(dr, [(154, 92), (186, 80), (218, 66)], (255, 198, 52), (255, 255, 255), 5, 2, seed=44 + f)

        if sx != 0 or sy != 0:
            sh_img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
            sh_img.paste(img, (sx * 2, sy * 2))
            img = sh_img

        canvas.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.50,
            glow_thresh=0.70,
            glow_scale=0.34,
            bg_mix=0.36,
        )

        # Rising volcanic ash & incandescent sparks!
        for ax0, ay0, spd, ph in ash:
            ay = int(round(((ay0 - f * spd * 3.0) % 265) / (4.0 * ASP)))
            ax = int(round((ax0 + math.sin(f * 0.25 + ph) * 10.0) / 4.0))
            if 0 <= ax < COLS and 0 <= ay < ROWS:
                is_hot = (ay > 18) or (int(ph * 10) % 2 == 0)
                col = (255, 212, 82) if (is_hot and int(ph * 7) % 3 == 0) else ((255, 108, 36) if is_hot else (138, 72, 68))
                ch = "*" if is_hot and ay > 22 else ("+" if is_hot else ".")
                canvas.set_cell(ax, ay, ch, col, glow=0.24 if is_hot else 0.0)

        # Eruption spark spray in pure ASCII
        if 21 <= f <= 28:
            rng_es = random.Random(222)
            dt = f - 21
            for s in range(18):
                ang = rng_es.uniform(-2.45, -0.68)
                sp = rng_es.uniform(1.8, 4.6)
                ex = int(round(81 + math.cos(ang) * sp * (dt + 1.0)))
                ey = int(round(31 + math.sin(ang) * sp * 0.6 * (dt + 1.0) + 0.14 * dt * dt))
                scol = (255, 240, 148) if s % 2 == 0 else (255, 108, 28)
                canvas.set_cell(ex, ey, "*" if s % 3 == 0 else "^", scol, glow=0.35)

        # Crisp title stamp top-left (zero muddy bloom)
        canvas.put_text(3, 1, " MISHIMA CLIFF // FINALE ", (255, 212, 118), bg=(18, 6, 12), glow=0.10)
        if 10 <= f <= 27:
            canvas.put_text(3, 2, " > CLIFF TOSS! ", (255, 112, 58), bg=(18, 6, 12), glow=0.10)

        if f == 14:
            keyframe_canvas = canvas.copy()

        rendered = E.render_canvas(
            canvas,
            font_size=FONT_SIZE,
            scanlines=0.12,
            bloom_strength=0.40,
            bloom_radius=5.2,
            chromatic=1 if f in (9, 22) else 0,
            vignette=0.28,
            grain=0.0,
            frame_seed=f,
            tint_rgb=(255, 142, 48) if f in (9, 22) else None,
            tint_alpha=0.10 if f in (9, 22) else 0.0,
        )
        frames.append(rendered)

    assert keyframe_canvas is not None
    return E.export_piece(
        ROOT,
        piece_id,
        title,
        CATEGORY,
        desc,
        frames,
        keyframe_canvas,
        durations_ms=durs,
        colors=160,
        tags=["tekken", "volcano", "cliff", "lava", "mishima", "throw"],
    )


# ===========================================================================
# PIECE 12: Arcade Character Select
# ===========================================================================
def _render_portrait_card(fighter_id: str, accent: RGB, active_boost: float = 1.0) -> Image.Image:
    """
    Paint a bold unmistakable mini portrait emblem at 80 x 52 square pixels
    which composites razor-cleanly into a 20 x 7 ASCII cell portrait box.
    """
    pw, ph = 80, 52
    img = Image.new("RGBA", (pw, ph), (12, 14, 28, 255))
    dr = ImageDraw.Draw(img)

    # Diagonal subtle background glow behind bust
    bg_tint = E.scale_rgb(accent, 0.24 * active_boost)
    dr.polygon([(0, ph), (pw, ph * 0.25), (pw, ph)], fill=_rgba(bg_tint))
    dr.ellipse((14, 4, 66, 54), fill=_rgba(E.scale_rgb(accent, 0.30 * active_boost)))

    def B(c: RGB) -> RGBA:
        return _rgba(E.scale_rgb(c, active_boost))

    if fighter_id == "KAZUYA":
        # Dark coat upturned collar + broad shoulders
        dr.polygon([(8, 52), (24, 34), (56, 34), (72, 52)], fill=B((32, 36, 58)))
        dr.polygon([(20, 34), (30, 44), (40, 52), (26, 52)], fill=B((110, 130, 168)))
        # Face
        dr.ellipse((27, 13, 53, 41), fill=B((228, 178, 146)))
        # Swept back iconic black/indigo spiky Kazuya hair
        dr.polygon([(24, 22), (10, 8), (30, 10), (18, 2), (44, 6), (52, 2), (56, 18), (40, 18)], fill=B((48, 58, 92)))
        dr.line([(12, 10), (44, 6)], fill=B((120, 228, 255)), width=2)
        # Brows + glowing crimson devil eye!
        dr.line([(31, 23), (38, 25)], fill=B((28, 22, 34)), width=2)
        dr.line([(49, 23), (42, 25)], fill=B((28, 22, 34)), width=2)
        dr.ellipse((32, 26, 37, 30), fill=B((255, 52, 68)))
        dr.ellipse((43, 26, 48, 30), fill=B((235, 240, 255)))
        # Chest scar hint & stern mouth
        dr.line([(36, 34), (45, 34)], fill=B((110, 56, 48)), width=2)

    elif fighter_id == "JIN":
        # Crimson flame silhouette backdrop accents
        dr.polygon([(2, 52), (12, 28), (18, 52)], fill=B((228, 48, 58)))
        dr.polygon([(62, 52), (70, 26), (78, 52)], fill=B((228, 48, 58)))
        # Shoulders / dark jacket
        dr.polygon([(10, 52), (24, 34), (56, 34), (70, 52)], fill=B((38, 34, 48)))
        # Face
        dr.ellipse((28, 14, 52, 40), fill=B((234, 184, 152)))
        # Sharp flared Jin hair spikes left, right & forward bangs
        dr.polygon([(26, 22), (8, 16), (22, 8), (28, 2), (40, 10), (52, 2), (62, 10), (72, 18), (54, 24)], fill=B((46, 40, 58)))
        dr.polygon([(34, 12), (40, 27), (46, 12)], fill=B((64, 56, 78)))
        dr.line([(20, 8), (40, 10), (62, 10)], fill=B((255, 118, 102)), width=2)
        # Fierce amber-white eyes
        dr.rectangle((31, 26, 37, 29), fill=B((255, 232, 152)))
        dr.rectangle((43, 26, 49, 29), fill=B((255, 232, 152)))

    elif fighter_id == "HEIHACHI":
        # Dark purple gi lapels
        dr.polygon([(6, 52), (22, 34), (58, 34), (74, 52)], fill=B((74, 34, 108)))
        dr.polygon([(30, 36), (40, 52), (50, 36)], fill=B((224, 168, 134)))
        # Bald crown & stern aged head
        dr.ellipse((27, 11, 53, 40), fill=B((226, 174, 138)))
        # Massive unmistakable silver-white upturned twin wing hair tufts!
        dr.polygon([(28, 22), (4, 4), (16, 2), (30, 16)], fill=B((242, 245, 255)))
        dr.polygon([(52, 22), (76, 4), (64, 2), (50, 16)], fill=B((242, 245, 255)))
        dr.polygon([(28, 22), (10, 18), (24, 28)], fill=B((200, 212, 236)))
        dr.polygon([(52, 22), (70, 18), (56, 28)], fill=B((200, 212, 236)))
        # Fierce brows + iconic bushy white mustache!
        dr.line([(30, 22), (39, 25)], fill=B((245, 248, 255)), width=2)
        dr.line([(50, 22), (41, 25)], fill=B((245, 248, 255)), width=2)
        dr.polygon([(28, 35), (40, 30), (52, 35), (48, 38), (40, 35), (32, 38)], fill=B((245, 248, 255)))

    elif fighter_id == "KING":
        # Red lucha cape / massive wrestler traps
        dr.polygon([(4, 52), (18, 32), (62, 32), (76, 52)], fill=B((198, 36, 48)))
        dr.polygon([(26, 36), (40, 52), (54, 36)], fill=B((222, 162, 118)))
        # Golden jaguar head + rounded ears!
        dr.ellipse((19, 6, 32, 19), fill=B((248, 192, 52)))
        dr.ellipse((48, 6, 61, 19), fill=B((248, 192, 52)))
        dr.ellipse((22, 12, 58, 43), fill=B((252, 204, 62)))
        # Inner dark ear spots + jaguar cheek markings
        dr.ellipse((23, 10, 29, 15), fill=B((92, 42, 16)))
        dr.ellipse((51, 10, 57, 15), fill=B((92, 42, 16)))
        for sx, sy in ((27, 22), (53, 22), (25, 31), (55, 31)):
            dr.ellipse((sx - 2, sy - 2, sx + 2, sy + 2), fill=B((98, 46, 18)))
        # Fierce amber eyes + dark snout muzzle
        dr.polygon([(27, 24), (36, 26), (34, 29), (27, 27)], fill=B((255, 252, 225)))
        dr.polygon([(53, 24), (44, 26), (46, 29), (53, 27)], fill=B((255, 252, 225)))
        dr.polygon([(33, 30), (47, 30), (40, 39)], fill=B((46, 22, 16)))
        dr.line([(36, 34), (44, 34)], fill=B((255, 232, 182)), width=2)

    elif fighter_id == "YOSHI":
        # Glowing diagonal cyan katana behind shoulder!
        dr.line([(8, 48), (72, 4)], fill=B((48, 255, 212)), width=4)
        dr.line([(8, 48), (72, 4)], fill=B((245, 255, 255)), width=2)
        # Armored samurai shoulders
        dr.polygon([(6, 52), (22, 34), (58, 34), (74, 52)], fill=B((42, 72, 86)))
        # Ornate metallic skull kabuto + twin golden-green horns
        dr.ellipse((25, 13, 55, 42), fill=B((176, 206, 218)))
        dr.polygon([(26, 18), (12, 3), (22, 3), (32, 14)], fill=B((232, 242, 148)))
        dr.polygon([(54, 18), (68, 3), (58, 3), (48, 14)], fill=B((232, 242, 148)))
        # Glowing emerald cyber visor slit
        dr.rectangle((27, 24, 53, 29), fill=B((16, 38, 42)))
        dr.rectangle((29, 25, 51, 28), fill=B((48, 255, 152)))
        # Jaw plate teeth
        for tx in (32, 38, 44):
            dr.line([(tx, 34), (tx, 39)], fill=B((24, 42, 48)), width=2)

    elif fighter_id == "PAUL":
        # Red sleeveless karate gi shoulders
        dr.polygon([(6, 52), (20, 34), (60, 34), (74, 52)], fill=B((228, 48, 44)))
        dr.polygon([(31, 35), (40, 48), (49, 35)], fill=B((232, 178, 138)))
        # Face
        dr.rectangle((29, 21, 51, 41), fill=B((236, 182, 142)))
        # ICONIC towering vertical golden flattop hair!
        dr.rectangle((28, 2, 52, 22), fill=B((255, 220, 82)))
        dr.line([(28, 2), (52, 2)], fill=B((255, 248, 198)), width=3)
        dr.line([(28, 2), (28, 22)], fill=B((212, 148, 36)), width=2)
        dr.line([(52, 2), (52, 22)], fill=B((255, 242, 152)), width=2)
        # Brows & tough grin
        dr.line([(32, 27), (38, 28)], fill=B((48, 32, 24)), width=2)
        dr.line([(48, 27), (42, 28)], fill=B((48, 32, 24)), width=2)
        dr.line([(35, 35), (46, 35)], fill=B((248, 248, 255)), width=2)

    elif fighter_id == "HWOARANG":
        # Crisp blue/white taekwondo V-neck dobok
        dr.polygon([(8, 52), (22, 34), (58, 34), (72, 52)], fill=B((232, 238, 252)))
        dr.polygon([(28, 34), (40, 49), (52, 34)], fill=B((28, 118, 228)))
        # Face
        dr.ellipse((28, 16, 52, 41), fill=B((238, 186, 154)))
        # Fiery orange spiky swept hair
        dr.polygon([(22, 22), (10, 10), (26, 8), (22, 2), (46, 4), (66, 8), (58, 20)], fill=B((255, 118, 32)))
        dr.line([(16, 8), (56, 6)], fill=B((255, 208, 82)), width=2)
        # Signature cyan headband / goggles across brow!
        dr.rectangle((26, 17, 54, 22), fill=B((36, 212, 255)))
        dr.ellipse((30, 15, 39, 23), fill=B((240, 250, 255)))
        dr.ellipse((41, 15, 50, 23), fill=B((240, 250, 255)))
        # Eyes + smirk
        dr.rectangle((32, 28, 37, 30), fill=B((46, 38, 54)))
        dr.rectangle((43, 28, 48, 30), fill=B((46, 38, 54)))
        dr.line([(36, 35), (46, 33)], fill=B((138, 62, 52)), width=2)

    elif fighter_id == "DEVIL":
        # Twin flaring dark-violet bat wings filling the card!
        dr.polygon([(40, 32), (2, 10), (8, 36), (18, 30), (22, 44)], fill=B((128, 36, 198)))
        dr.polygon([(40, 32), (78, 10), (72, 36), (62, 30), (58, 44)], fill=B((128, 36, 198)))
        dr.line([(2, 10), (40, 32), (78, 10)], fill=B((255, 72, 180)), width=2)
        # Violet muscular chest + face
        dr.ellipse((27, 13, 53, 41), fill=B((152, 92, 218)))
        # Curved demon horns!
        dr.polygon([(29, 17), (14, 2), (24, 6), (34, 15)], fill=B((255, 72, 168)))
        dr.polygon([(51, 17), (66, 2), (56, 6), (46, 15)], fill=B((255, 72, 168)))
        # Glowing laser forehead third eye + twin crimson eyes!
        dr.ellipse((37, 16, 43, 22), fill=B((255, 250, 215)))
        dr.ellipse((31, 25, 37, 29), fill=B((255, 42, 82)))
        dr.ellipse((43, 25, 49, 29), fill=B((255, 42, 82)))
        # Menacing white fang grin
        dr.line([(33, 35), (47, 35)], fill=B((255, 232, 245)), width=2)

    return img


def build_12_select_fighter_arcade() -> dict:
    piece_id = "12_select_fighter_arcade"
    title = "Arcade Character Select"
    desc = "Retro CRT Tekken 4x2 character select screen with mini fighter portraits, hopping cyan-gold P1 cursor, live stat preview, and flashing arcade marquee."
    n_frames = 32
    durs = [94 if i % 8 != 7 else 92 for i in range(n_frames)]  # 28*94 + 4*92 = 3000 ms exactly!

    roster = [
        {"id": "KAZUYA", "full": "KAZUYA MISHIMA", "style": "MISHIMA KARATE", "stats": (9, 8, 9), "accent": (0, 228, 255)},
        {"id": "JIN", "full": "JIN KAZAMA", "style": "TRAD. KARATE", "stats": (8, 9, 9), "accent": (255, 72, 82)},
        {"id": "HEIHACHI", "full": "HEIHACHI MISHIMA", "style": "MISHIMA KARATE", "stats": (10, 7, 8), "accent": (255, 208, 64)},
        {"id": "KING", "full": "KING II", "style": "PRO WRESTLING", "stats": (10, 7, 8), "accent": (255, 168, 42)},
        {"id": "YOSHI", "full": "YOSHIMITSU", "style": "MANJI NINJUTSU", "stats": (7, 9, 10), "accent": (48, 248, 168)},
        {"id": "PAUL", "full": "PAUL PHOENIX", "style": "JUDO / STRIKING", "stats": (10, 7, 7), "accent": (255, 108, 48)},
        {"id": "HWOARANG", "full": "HWOARANG", "style": "TAEKWONDO", "stats": (8, 10, 8), "accent": (88, 212, 255)},
        {"id": "DEVIL", "full": "DEVIL KAZUYA", "style": "DEVIL GENE ART", "stats": (10, 9, 10), "accent": (255, 62, 178)},
    ]

    # Snake loop order across the 4x2 grid so hop wraps seamlessly from slot 4 -> 0!
    # Grid indices: 0 1 2 3 / 4 5 6 7
    visit_order = [0, 1, 2, 3, 7, 6, 5, 4]

    # Pre-render normal & highlighted mini portraits once for ultra crisp speed
    portraits_dim = {r["id"]: _render_portrait_card(r["id"], r["accent"], active_boost=0.88) for r in roster}
    portraits_lit = {r["id"]: _render_portrait_card(r["id"], r["accent"], active_boost=1.22) for r in roster}

    def _card_pos(idx: int) -> tuple[int, int]:
        gc = idx % 4
        gr = idx // 4
        return (5 + gc * 24, 5 + gr * 12)  # 22 wide x 11 tall, 2-col gap, 1-row gap

    frames: list[Image.Image] = []
    keyframe_canvas: E.AsciiCanvas | None = None

    for f in range(n_frames):
        step = f // 4
        sub = f % 4
        sel_idx = visit_order[step]
        sel_f = roster[sel_idx]

        canvas = E.AsciiCanvas(COLS, ROWS, bg=(8, 10, 24), aspect=ASP)
        # Clean static retro CRT arcade diagonal grid (razor sharp + cuts GIF size dramatically!)
        for y in range(ROWS):
            base = E.lerp_rgb((8, 10, 24), (16, 12, 32), y / (ROWS - 1))
            for x in range(COLS):
                if ((x + y) % 8) == 0:
                    canvas.bg[y, x] = E.add_rgb(base, (5, 7, 14))
                else:
                    canvas.bg[y, x] = base

        # Top slim arcade telemetry bar (row 0)
        canvas.put_text(3, 0, "CREDIT 02", (88, 228, 255), bg=(6, 8, 18), glow=0.06)
        canvas.put_text_center(0, "TEKKEN  //  ARCADE EDITION", (184, 198, 232), bg=(6, 8, 18), glow=0.06)
        t_pulse = (255, 218, 86) if (f // 4) % 2 == 0 else (255, 168, 62)
        canvas.put_text(COLS - 11, 0, "TIME  30", t_pulse, bg=(6, 8, 18), glow=0.08)

        # Framed neon header (rows 1..3)
        canvas.draw_box(5, 1, 98, 3, (62, 168, 228), bg=(12, 16, 36), glow=0.08, h_ch="=", v_ch="|", c_ch="+")
        chev_c = (255, 218, 72) if (f % 4 < 2) else (72, 232, 255)
        canvas.put_text_center(2, ">>>   S E L E C T   F I G H T E R   <<<", (248, 250, 255), bg=(12, 16, 36), glow=0.14)
        canvas.put_text(8, 2, "P1 >>", chev_c, bg=(12, 16, 36), glow=0.14)
        canvas.put_text(89, 2, "<< P2", (112, 128, 168), bg=(12, 16, 36), glow=0.0)

        # Draw all 8 fighter portrait cards (4x2 symmetrical grid!)
        for idx, info in enumerate(roster):
            cx0, cy0 = _card_pos(idx)
            cx1, cy1 = cx0 + 21, cy0 + 10
            is_sel = (idx == sel_idx)

            # Composite mini raster portrait inside interior rows cy0+1 .. cy0+7 (20 x 7 cells)
            # edge_chars=False gives solid crisp ASCII shaded faces instead of noisy hatching!
            p_img = portraits_lit[info["id"]] if is_sel else portraits_dim[info["id"]]
            canvas.composite_raster_ascii(
                p_img,
                ramp=E.RAMP_SIMPLE,
                edge_chars=False,
                glow_thresh=0.78,
                glow_scale=0.22 if is_sel else 0.08,
                bg_mix=0.55 if is_sel else 0.36,
                x_off=cx0 + 1,
                y_off=cy0 + 1,
                target_w=20,
                target_h=7,
            )

            # Crisp dark nameplate bar row cy0+9
            name_bg = (24, 34, 62) if is_sel else (14, 16, 28)
            canvas.fill_rect(cx0 + 1, cy0 + 9, cx1 - 1, cy0 + 9, " ", fg=(255, 255, 255), bg=name_bg)
            name_fg = (255, 232, 108) if is_sel else (192, 206, 232)
            canvas.put_text_center(cy0 + 9, info["id"], name_fg, bg=name_bg, cx=cx0 + 11, glow=0.14 if is_sel else 0.0)

            # Card separator + border
            b_col = E.scale_rgb(info["accent"], 0.45) if not is_sel else (
                (255, 252, 225) if sub == 0 else ((255, 212, 68) if sub in (1, 2) else (48, 240, 255))
            )
            canvas.draw_box(cx0, cy0, cx1, cy1, b_col, bg=None, glow=0.22 if is_sel else 0.0,
                            h_ch="=" if is_sel else "-", v_ch="|" if is_sel else "|", c_ch="#" if is_sel else "+")
            for x in range(cx0 + 1, cx1):
                canvas.set_cell(x, cy0 + 8, "-", b_col, glow=0.06 if is_sel else 0.0)

            # Active glowing P1 cursor tag & outer highlight corner brackets!
            if is_sel:
                p1_bg = (0, 128, 168) if sub % 2 == 0 else (188, 118, 18)
                canvas.put_text(cx0 + 1, cy0, " P1 ", (255, 255, 255), bg=p1_bg, glow=0.22)
                corner_c = (48, 242, 255) if sub % 2 == 0 else (255, 218, 68)
                # Subtle outer corner pips around selected card
                for ox, oy, ch in (
                    (cx0 - 1, cy0, ">"), (cx1 + 1, cy0, "<"),
                    (cx0 - 1, cy1, ">"), (cx1 + 1, cy1, "<"),
                ):
                    canvas.set_cell(ox, oy, ch, corner_c, glow=0.26)
                # Corner glow spark rotation
                sp_list = [(cx0, cy0), (cx1, cy0), (cx1, cy1), (cx0, cy1)]
                sx_c, sy_c = sp_list[sub]
                canvas.set_cell(sx_c, sy_c, "*", (255, 255, 255), glow=0.40)

        # Bottom Live P1 Preview Badge (rows 29..33, cols 5..98)
        canvas.draw_box(5, 29, 98, 33, sel_f["accent"], bg=(12, 16, 32), glow=0.10, h_ch="=", v_ch="|", c_ch="+")
        # Left fighter full readout
        canvas.put_text(8, 30, "P1 SELECTED:", (88, 228, 255), bg=(12, 16, 32), glow=0.08)
        canvas.put_text(21, 30, sel_f["full"], (255, 232, 118), bg=(12, 16, 32), glow=0.16)
        canvas.put_text(8, 32, f"STYLE: {sel_f['style']}", (192, 208, 238), bg=(12, 16, 32), glow=0.0)

        # Middle sharp ASCII stat bars (PWR / SPD / TEC)
        stat_labels = ("PWR", "SPD", "TEC")
        for si, (lbl, val) in enumerate(zip(stat_labels, sel_f["stats"])):
            ry = 30 + si
            bar = "#" * val + "." * (10 - val)
            canvas.put_text(44, ry, f"{lbl} [", (148, 168, 204), bg=(12, 16, 32), glow=0.0)
            bar_c = sel_f["accent"] if si == 0 else ((255, 212, 68) if si == 1 else (88, 228, 255))
            canvas.put_text(49, ry, bar, bar_c, bg=(12, 16, 32), glow=0.12)
            canvas.put_text(59, ry, f"] {val:2d}", (224, 232, 248), bg=(12, 16, 32), glow=0.0)

        # Pulsing right mini preview badge: [ SELECT FIGHTER ]
        badge_lit = (sub in (1, 2))
        badge_fg = (12, 16, 28) if badge_lit else (255, 218, 86)
        badge_bg = (255, 218, 72) if badge_lit else (32, 26, 48)
        canvas.draw_box(71, 30, 95, 32, (255, 218, 72) if badge_lit else (92, 128, 168), bg=badge_bg, glow=0.16 if badge_lit else 0.0)
        canvas.put_text_center(31, "SELECT FIGHTER", badge_fg, bg=badge_bg, cx=83, glow=0.12 if badge_lit else 0.0)

        # Flashing arcade marquee bottom banner (rows 35..36)
        flash_phase = (f // 3) % 2
        m_border = (255, 208, 64) if flash_phase == 0 else (48, 240, 255)
        m_text = (255, 248, 198) if flash_phase == 0 else (88, 238, 255)
        canvas.draw_box(5, 34, 98, 36, m_border, bg=(10, 12, 28), glow=0.10, h_ch="-", v_ch="|", c_ch="+")
        marquee_str = (
            ">>  GET READY FOR THE NEXT BATTLE  <<"
            if flash_phase == 0
            else ">>> GET READY FOR THE NEXT BATTLE <<<"
        )
        canvas.put_text_center(35, marquee_str, m_text, bg=(10, 12, 28), glow=0.14)

        if f == 1:
            keyframe_canvas = canvas.copy()

        rendered = E.render_canvas(
            canvas,
            font_size=FONT_SIZE,
            scanlines=0.10,
            bloom_strength=0.34,
            bloom_radius=4.8,
            chromatic=0,
            vignette=0.22,
            grain=0.0,
            frame_seed=f,
        )
        frames.append(rendered)

    assert keyframe_canvas is not None
    return E.export_piece(
        ROOT,
        piece_id,
        title,
        CATEGORY,
        desc,
        frames,
        keyframe_canvas,
        durations_ms=durs,
        colors=160,
        tags=["tekken", "select", "arcade", "ui", "portraits", "loop"],
    )


# ===========================================================================
# 4x3 Keyframe QA Contact Sheet Builder
# ===========================================================================
def build_qa_strip(metas: Sequence[dict]) -> str:
    qa_dir = os.path.join(ROOT, "_qa")
    os.makedirs(qa_dir, exist_ok=True)
    out_path = os.path.join(qa_dir, "tk_pack_03.png")

    sample_indices = {
        "09_ko_slowmo_impact": (4, 9, 22),
        "10_mishima_dojo_fire": (0, 10, 22),
        "11_volcano_rim_throw": (3, 14, 23),
        "12_select_fighter_arcade": (1, 13, 29),
    }

    tw, th = 416, 285
    pad = 10
    lbl_h = 22
    sheet_w = 3 * tw + 4 * pad
    sheet_h = 4 * (th + lbl_h) + 5 * pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (10, 10, 16))
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 14)
    except OSError:
        font = ImageFont.load_default()

    for row_i, meta in enumerate(metas):
        pid = meta["id"]
        gif_path = os.path.join(ROOT, meta["gif"].replace("/", os.sep))
        im = Image.open(gif_path)
        idxs = sample_indices[pid]
        y_top = pad + row_i * (th + lbl_h + pad)
        for col_i, fi in enumerate(idxs):
            im.seek(fi)
            tile = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            x_left = pad + col_i * (tw + pad)
            dr.text((x_left + 4, y_top + 2), f"{pid}  [frame {fi}]", fill=(235, 220, 160), font=font)
            sheet.paste(tile, (x_left, y_top + lbl_h))
            dr.rectangle((x_left, y_top + lbl_h, x_left + tw - 1, y_top + lbl_h + th - 1), outline=(72, 82, 112), width=1)

    sheet.save(out_path)
    return out_path


def main() -> None:
    print(f"Building Tekken Pack 3 ({COLS}x{ROWS}, font={FONT_SIZE}, asp={ASP:.3f}, raster={W_PX}x{H_PX})...")
    builders = [
        build_09_ko_slowmo_impact,
        build_10_mishima_dojo_fire,
        build_11_volcano_rim_throw,
        build_12_select_fighter_arcade,
    ]
    metas = []
    for fn in builders:
        meta = fn()
        metas.append(meta)
        print(
            f"  [OK] {meta['id']} | {meta['frames']}f | {meta['duration_total_ms']}ms "
            f"| {meta['width']}x{meta['height']} | {meta['size_kb']} KB"
        )
    qa_path = build_qa_strip(metas)
    print(f"QA contact sheet written: {qa_path}")


if __name__ == "__main__":
    main()
