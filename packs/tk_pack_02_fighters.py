"""
Tekken ASCII CRT Art — Pack 2: Iconic Fighters
----------------------------------------------
Exports 4 museum-grade animated ASCII GIFs into d:\\New\\tekken_ascii:
  05_king_jaguar_pose     — King — Jaguar Mask & Ring
  06_yoshimitsu_manji     — Yoshimitsu — Manji Blade Spin
  07_paul_deathfist       — Paul Phoenix — Burning Deathfist
  08_hwoarang_sky_rocket  — Hwoarang — Flaming Sky Rocket
"""
from __future__ import annotations

import math
import os
import random
import sys
from typing import Callable, Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"d:\New\tekken_ascii"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import engine as E  # noqa: E402

COLS, ROWS = 104, 38
FONT_SIZE = 15
ASP = E.cell_aspect(FONT_SIZE, True)
W_PX = COLS * 4                       # 416
H_PX = int(round(ROWS * 4 * ASP))     # 285
CATEGORY = "Iconic Fighters"
COLORS = 160

RGB = tuple[int, int, int]
RGBA = tuple[int, int, int, int]
Pt = tuple[float, float]


# ---------------------------------------------------------------------------
# Coordinate & Geometry Helpers (exact square-pixel <-> cell mapping)
# ---------------------------------------------------------------------------
def cx_to_px(cx: float) -> float:
    return cx * (W_PX / COLS)


def cy_to_py(cy: float) -> float:
    return cy * (H_PX / ROWS)


def px_to_cx(px: float) -> float:
    return px * (COLS / W_PX)


def py_to_cy(py: float) -> float:
    return py * (ROWS / H_PX)


def rgba(c: RGB, a: int = 255) -> RGBA:
    return (int(c[0]), int(c[1]), int(c[2]), int(a))


def ease_out(t: float) -> float:
    t = E.clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out(t: float) -> float:
    t = E.clamp01(t)
    return t * t * (3.0 - 2.0 * t)


def ease_out_back(t: float) -> float:
    t = E.clamp01(t)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def rot_pt(pt: Pt, pivot: Pt, deg: float) -> Pt:
    rad = math.radians(deg)
    ca, sa = math.cos(rad), math.sin(rad)
    dx, dy = pt[0] - pivot[0], pt[1] - pivot[1]
    return (pivot[0] + dx * ca - dy * sa, pivot[1] + dx * sa + dy * ca)


def rot_poly(pts: Sequence[Pt], pivot: Pt, deg: float) -> list[Pt]:
    return [rot_pt(p, pivot, deg) for p in pts]


def lerp_pt(p0: Pt, p1: Pt, t: float) -> Pt:
    return (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)


def new_layer() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img, "RGBA")


def draw_tapered_limb(
    dr: ImageDraw.ImageDraw,
    p0: Pt,
    p1: Pt,
    r0: float,
    r1: float,
    fill: RGB,
    shade: RGB | None = None,
    hi: RGB | None = None,
    alpha: int = 255,
    bulge: float = 0.0,
) -> None:
    """Sculptural tapered muscular limb segment with optional mid-bulge, shade & highlight."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    dist = math.hypot(dx, dy)
    if dist < 1e-4:
        dr.ellipse((p0[0] - r0, p0[1] - r0, p0[0] + r0, p0[1] + r0), fill=rgba(fill, alpha))
        return
    nx, ny = -dy / dist, dx / dist
    mid = lerp_pt(p0, p1, 0.45)
    rm = (r0 * 0.55 + r1 * 0.45) * (1.0 + bulge)

    poly = [
        (p0[0] + nx * r0, p0[1] + ny * r0),
        (mid[0] + nx * rm, mid[1] + ny * rm),
        (p1[0] + nx * r1, p1[1] + ny * r1),
        (p1[0] - nx * r1, p1[1] - ny * r1),
        (mid[0] - nx * rm, mid[1] - ny * rm),
        (p0[0] - nx * r0, p0[1] - ny * r0),
    ]
    dr.polygon(poly, fill=rgba(fill, alpha))
    dr.ellipse((p0[0] - r0, p0[1] - r0, p0[0] + r0, p0[1] + r0), fill=rgba(fill, alpha))
    dr.ellipse((p1[0] - r1, p1[1] - r1, p1[0] + r1, p1[1] + r1), fill=rgba(fill, alpha))

    if shade is not None:
        spoly = [
            (p0[0] - nx * r0 * 0.15, p0[1] - ny * r0 * 0.15),
            (mid[0] - nx * rm * 0.25, mid[1] - ny * rm * 0.25),
            (p1[0] - nx * r1 * 0.20, p1[1] - ny * r1 * 0.20),
            (p1[0] - nx * r1 * 0.92, p1[1] - ny * r1 * 0.92),
            (mid[0] - nx * rm * 0.95, mid[1] - ny * rm * 0.95),
            (p0[0] - nx * r0 * 0.92, p0[1] - ny * r0 * 0.92),
        ]
        dr.polygon(spoly, fill=rgba(shade, int(alpha * 0.85)))
    if hi is not None:
        hpoly = [
            (p0[0] + nx * r0 * 0.88, p0[1] + ny * r0 * 0.88),
            (mid[0] + nx * rm * 0.92, mid[1] + ny * rm * 0.92),
            (p1[0] + nx * r1 * 0.85, p1[1] + ny * r1 * 0.85),
            (p1[0] + nx * r1 * 0.30, p1[1] + ny * r1 * 0.30),
            (mid[0] + nx * rm * 0.28, mid[1] + ny * rm * 0.28),
            (p0[0] + nx * r0 * 0.30, p0[1] + ny * r0 * 0.30),
        ]
        dr.polygon(hpoly, fill=rgba(hi, int(alpha * 0.78)))


def draw_ribbon(
    dr: ImageDraw.ImageDraw,
    pts: Sequence[Pt],
    w0: float,
    w1: float,
    fill: RGB,
    hi: RGB | None = None,
    alpha: int = 255,
) -> None:
    """Draw a smooth tapered cloth/flame ribbon along polyline pts."""
    n = len(pts)
    if n < 2:
        return
    left: list[Pt] = []
    right: list[Pt] = []
    for i, p in enumerate(pts):
        t = i / (n - 1)
        w = E.lerp(w0, w1, t)
        if i == 0:
            tx, ty = pts[1][0] - p[0], pts[1][1] - p[1]
        elif i == n - 1:
            tx, ty = p[0] - pts[-2][0], p[1] - pts[-2][1]
        else:
            tx, ty = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        d = max(1e-4, math.hypot(tx, ty))
        nx, ny = -ty / d, tx / d
        left.append((p[0] + nx * w, p[1] + ny * w))
        right.append((p[0] - nx * w, p[1] - ny * w))
    dr.polygon(left + list(reversed(right)), fill=rgba(fill, alpha))
    if hi is not None:
        hleft = [lerp_pt(pts[i], left[i], 0.55) for i in range(n)]
        hright = [lerp_pt(pts[i], left[i], 0.12) for i in range(n)]
        dr.polygon(hleft + list(reversed(hright)), fill=rgba(hi, int(alpha * 0.85)))


def apply_rim_light(
    img: Image.Image,
    left_color: RGB | None = None,
    right_color: RGB | None = None,
    top_color: RGB | None = None,
    px: int = 3,
) -> Image.Image:
    """Add crisp outer directional rim-lights strictly around the opaque silhouette."""
    arr = np.asarray(img, dtype=np.uint8).copy()
    alpha = arr[:, :, 3] > 30
    out_rgb = arr[:, :, :3].astype(np.float32)
    out_a = arr[:, :, 3].copy()

    def paint(mask: np.ndarray, col: RGB, strength: float = 0.92):
        if not np.any(mask):
            return
        out_rgb[mask, 0] = np.clip(out_rgb[mask, 0] * (1.0 - strength) + col[0] * strength, 0, 255)
        out_rgb[mask, 1] = np.clip(out_rgb[mask, 1] * (1.0 - strength) + col[1] * strength, 0, 255)
        out_rgb[mask, 2] = np.clip(out_rgb[mask, 2] * (1.0 - strength) + col[2] * strength, 0, 255)
        out_a[mask] = np.maximum(out_a[mask], 235)

    # Outer 1-px silhouette halo plus inner rim edge
    if left_color is not None:
        shifted = np.zeros_like(alpha)
        shifted[:, :-px] = alpha[:, px:]
        outer = shifted & (~alpha)
        shifted2 = np.zeros_like(alpha)
        shifted2[:, px:] = alpha[:, :-px]
        inner = alpha & (~shifted2)
        paint(outer, left_color, 0.85)
        paint(inner, left_color, 0.55)

    if right_color is not None:
        shifted = np.zeros_like(alpha)
        shifted[:, px:] = alpha[:, :-px]
        outer = shifted & (~alpha)
        shifted2 = np.zeros_like(alpha)
        shifted2[:, :-px] = alpha[:, px:]
        inner = alpha & (~shifted2)
        paint(outer, right_color, 0.85)
        paint(inner, right_color, 0.55)

    if top_color is not None:
        shifted = np.zeros_like(alpha)
        shifted[:-px, :] = alpha[px:, :]
        outer = shifted & (~alpha)
        shifted2 = np.zeros_like(alpha)
        shifted2[px:, :] = alpha[:-px, :]
        inner = alpha & (~shifted2)
        paint(outer, top_color, 0.78)
        paint(inner, top_color, 0.45)

    res = np.dstack([out_rgb.astype(np.uint8), out_a])
    return Image.fromarray(res, mode="RGBA")


def put_badge(
    c: E.AsciiCanvas,
    x: int,
    y: int,
    text: str,
    fg: RGB,
    border: RGB,
    bg: RGB = (10, 8, 22),
    glow: float = 0.5,
) -> None:
    """Compact razor-sharp arcade fighter badge with pure ASCII frame."""
    label = f" {text} "
    x1 = x + len(label) + 1
    c.draw_box(x, y, x1, y + 2, border, bg=bg, glow=glow * 0.65, h_ch="=", v_ch="|", c_ch="+")
    c.put_text(x + 1, y + 1, label, fg, bg=bg, glow=glow)


def draw_starburst(
    c: E.AsciiCanvas,
    cx: float,
    cy: float,
    radius: float,
    col_core: RGB,
    col_outer: RGB,
    rays: int = 8,
    phase: float = 0.0,
    glow: float = 0.85,
) -> None:
    """Crisp radiating ASCII spark burst."""
    c.add_glow_radial(cx, cy, radius * 1.4, col_outer, strength=glow * 0.85, tint_bg=0.22, falloff=1.8)
    for i in range(rays):
        ang = phase + (2.0 * math.pi * i) / rays
        r_ray = radius * (1.0 if i % 2 == 0 else 0.62)
        x1 = cx + math.cos(ang) * r_ray
        y1 = cy + math.sin(ang) * r_ray / c.aspect
        c.draw_line(cx, cy, x1, y1, col_core, c_end=col_outer, glow=glow * 0.75)
    c.set_cell(int(round(cx)), int(round(cy)), "@", col_core, glow=1.0)


# ===========================================================================
# PIECE 5 — KING — JAGUAR MASK & RING
# ===========================================================================
def _draw_king_arena_bg(
    c: E.AsciiCanvas,
    f: int,
    roar_t: float,
    strobe: float,
    rope_vib: float,
) -> None:
    """Dark wrestling stadium, overhead floodlights, crowd camera flashes, 3 glowing ropes."""
    top_col = E.lerp_rgb((6, 5, 16), (22, 18, 38), strobe * 0.55)
    mid_col = E.lerp_rgb((12, 10, 26), (36, 26, 48), strobe * 0.5)
    c.fill_gradient_v(top_col, mid_col, 0, 25)
    # Lit ring mat floor
    c.fill_gradient_v((20, 28, 52), (10, 12, 24), 25, 34)
    # Ring apron dark skirt
    c.fill_gradient_v((16, 12, 34), (6, 4, 14), 34, 38)

    # Overhead steel truss + 4 stadium floodlights (shifted inward to clear top-left badge)
    for x in range(10, 94):
        c.set_cell(x, 0, "=" if x % 2 == 0 else "-", (54, 64, 92), glow=0.06)
        if x % 6 == 0:
            c.set_cell(x, 1, "X", (40, 48, 70), glow=0.04)

    lights = [(28, 0.9, (255, 240, 200)), (44, 0.8, (186, 224, 255)), (60, 0.8, (186, 224, 255)), (76, 0.9, (255, 240, 200))]
    for lx, base_s, lcol in lights:
        pw = base_s + strobe * 0.42
        target_x = 52 + (lx - 52) * 0.42
        c.add_glow_segment(lx, 1, target_x, 28, 6.2 + strobe * 1.5, lcol, strength=0.10 * pw, tint_bg=0.10 * pw)
        c.put_text(lx - 2, 1, "[###]", E.lerp_rgb(lcol, (255, 255, 255), 0.45), glow=0.62 * pw)

    # Dark cheering crowd silhouettes in background tiers (stable cadence keeps GIF lean!)
    rng = random.Random(505)
    for row_idx, y_base in enumerate((21, 23, 25)):
        shade = (18 + row_idx * 4, 16 + row_idx * 4, 34 + row_idx * 6)
        cheer = 1 if roar_t > 0.45 else 0
        for x in range(0, COLS, 2):
            bob = cheer * ((x // 2 + row_idx) % 2)
            head_y = y_base - (1 if (x * 7 + row_idx * 3) % 5 == 0 else 0) - bob
            c.set_cell(x, head_y, "o", shade)
            c.set_cell(x, head_y + 1, "H" if rng.random() < 0.25 else "n", shade)
            if rng.random() < (0.12 + 0.20 * cheer):
                c.set_cell(x - 1, head_y - 1, "\\", (38, 36, 62))
                c.set_cell(x + 1, head_y - 1, "/", (38, 36, 62))

    # Crisp localized crowd camera flash pops (bucketed by f//2 to cut inter-frame churn!)
    flash_rng = random.Random(900 + (f // 2) * 31)
    n_flashes = 2 + (3 if roar_t > 0.5 else 0)
    for _ in range(n_flashes):
        fx = flash_rng.randint(10, 94)
        fy = flash_rng.randint(18, 25)
        if 32 < fx < 72:
            continue
        fcol = flash_rng.choice([(255, 255, 255), (200, 240, 255), (255, 232, 168)])
        c.add_glow_radial(fx, fy, 2.8, fcol, strength=0.55, tint_bg=0.08)
        c.set_cell(fx, fy, "*", fcol, glow=0.95)
        c.set_cell(fx - 1, fy, "-", E.scale_rgb(fcol, 0.65), glow=0.4)
        c.set_cell(fx + 1, fy, "-", E.scale_rgb(fcol, 0.65), glow=0.4)
        c.set_cell(fx, fy - 1, "|", E.scale_rgb(fcol, 0.65), glow=0.4)
        c.set_cell(fx, fy + 1, "|", E.scale_rgb(fcol, 0.65), glow=0.4)

    # Ring mat perspective lines + spotlight pool
    c.add_glow_radial(52, 31, 22.0, (96, 152, 238), strength=0.18 + 0.14 * strobe, tint_bg=0.16)
    if roar_t > 0.2:
        c.add_glow_radial(52, 32, 18.0, E.PAL["gold"], strength=0.22 * roar_t, tint_bg=0.16 * roar_t)
    for x in range(6, 98):
        c.set_cell(x, 26, "_", (82, 104, 152), glow=0.14)
        c.set_cell(x, 34, "=", (235, 194, 72) if (x % 8 < 4) else (62, 118, 218), glow=0.22)
    # Perspective canvas grid seams
    for gx_top in (20, 36, 52, 68, 84):
        gx_bot = 52 + (gx_top - 52) * 1.38
        c.draw_line(gx_top, 27, gx_bot, 33, (34, 48, 82), ch=":", glow=0.05)

    # Corner posts (left x=7, right x=96)
    for px_post in (7, 96):
        c.fill_rect(px_post - 1, 13, px_post + 1, 33, "#", (92, 108, 138), bg=(28, 34, 52), glow=0.18)
        c.set_cell(px_post, 12, "O", (255, 224, 108), glow=0.5)
        for ty, tcol in ((16, (255, 58, 78)), (20, (238, 242, 255)), (24, (58, 152, 255))):
            c.fill_rect(px_post - 1, ty, px_post + 1, ty, "=", tcol, glow=0.45)

    # Three taut glowing wrestling ropes behind King (RED / WHITE / BLUE)
    ropes = [
        (16, (255, 52, 74)),
        (20, (236, 242, 255)),
        (24, (52, 150, 255)),
    ]
    for idx, (ry, rcol) in enumerate(ropes):
        amp = rope_vib * (0.65 if idx == 1 else 0.85)
        for x in range(9, 95):
            dy = amp * math.sin((x - 9) / 86.0 * math.pi) * math.sin(f * 1.9 + idx * 1.4)
            yy = int(round(ry + dy))
            c.set_cell(x, yy, "=", rcol, glow=0.42 + strobe * 0.25)
            c.add_glow(x, yy, rcol, 0.16)

    # Subtle side diagonals connecting corner ropes in perspective
    for ry, rcol in ropes:
        c.draw_line(1, ry + 5, 6, ry, E.scale_rgb(rcol, 0.85), ch="/", glow=0.25)
        c.draw_line(97, ry, 102, ry + 5, E.scale_rgb(rcol, 0.85), ch="\\", glow=0.25)


def _draw_king_figure(
    f: int,
    raise_r: float,
    raise_l: float,
    roar: float,
    cape_billow: float,
    breathe: float,
) -> tuple[Image.Image, Pt, Pt]:
    """
    Paint HUGE lore-accurate King in 416x285 square-pixel space.
    Returns (RGBA image, left_eye_cell, right_eye_cell).
    """
    img, dr = new_layer()
    cx = W_PX * 0.50
    hip_y = 176.0 + breathe * 2.0 - roar * 4.0
    sh_y = 104.0 + breathe * 3.0 - roar * 5.0
    neck_y = 84.0 + breathe * 2.5 - roar * 5.0
    head_y = 63.0 + breathe * 2.0 - roar * 5.0

    # --- Palette ---
    skin = (214, 146, 108)
    skin_hi = (242, 184, 142)
    skin_sh = (152, 92, 64)
    gold = (248, 194, 58)
    gold_hi = (255, 238, 142)
    gold_sh = (176, 118, 24)
    spot_col = (54, 30, 14)
    cape_red = (218, 30, 58)
    cape_hi = (255, 86, 102)
    cape_blue = (34, 72, 182)
    trunk_blue = (32, 98, 238)
    trunk_hi = (88, 162, 255)
    tape_white = (240, 242, 248)
    tape_sh = (176, 184, 206)

    # 1. Flowing royal RED/BLUE wrestler cape draping naturally behind King (scalloped bottom!)
    sway = math.sin(f * 0.25) * 9.0 + cape_billow * 26.0
    cape_pts_l = [
        (cx - 42, sh_y - 2),
        (cx - 72 - sway * 0.3, sh_y + 38),
        (cx - 90 - sway * 0.65, hip_y + 26 - cape_billow * 8),
        (cx - 102 - sway * 0.8, hip_y + 68 - cape_billow * 6),
        (cx - 76 - sway * 0.4, hip_y + 60),
        (cx - 56, hip_y + 68),
        (cx - 32, hip_y + 40),
    ]
    cape_pts_r = [
        (cx + 42, sh_y - 2),
        (cx + 72 + sway * 0.3, sh_y + 38),
        (cx + 90 + sway * 0.65, hip_y + 26 - cape_billow * 8),
        (cx + 102 + sway * 0.8, hip_y + 68 - cape_billow * 6),
        (cx + 76 + sway * 0.4, hip_y + 60),
        (cx + 56, hip_y + 68),
        (cx + 32, hip_y + 40),
    ]
    # Royal blue inner lining peeking beneath crimson exterior
    dr.polygon(cape_pts_l, fill=rgba(cape_red))
    dr.polygon(cape_pts_r, fill=rgba(cape_red))
    dr.polygon([cape_pts_l[0], (cx - 58 - sway * 0.25, sh_y + 52), (cx - 66 - sway * 0.4, hip_y + 62), cape_pts_l[5], cape_pts_l[6]], fill=rgba(cape_blue))
    dr.polygon([cape_pts_r[0], (cx + 58 + sway * 0.25, sh_y + 52), (cx + 66 + sway * 0.4, hip_y + 62), cape_pts_r[5], cape_pts_r[6]], fill=rgba(cape_blue))
    # Bright gold cape trim ribbons & draped fold ridges
    dr.line(cape_pts_l[0:5], fill=rgba(gold_hi), width=4)
    dr.line(cape_pts_r[0:5], fill=rgba(gold_hi), width=4)
    dr.line([cape_pts_l[1], (cx - 52, hip_y + 46)], fill=rgba(cape_hi), width=3)
    dr.line([cape_pts_r[1], (cx + 52, hip_y + 46)], fill=rgba(cape_hi), width=3)

    # 2. Towering Muscular Legs (wide power stance)
    hip_l, hip_r = (cx - 24, hip_y + 6), (cx + 24, hip_y + 6)
    knee_l, knee_r = (cx - 38, hip_y + 44), (cx + 38, hip_y + 44)
    ank_l, ank_r = (cx - 46, 250.0), (cx + 46, 250.0)

    draw_tapered_limb(dr, hip_l, knee_l, 18, 15, skin, shade=skin_sh, hi=skin_hi, bulge=0.14)
    draw_tapered_limb(dr, hip_r, knee_r, 18, 15, skin, shade=skin_sh, hi=skin_hi, bulge=0.14)
    draw_tapered_limb(dr, knee_l, ank_l, 14, 10, skin, shade=skin_sh, hi=skin_hi, bulge=0.15)
    draw_tapered_limb(dr, knee_r, ank_r, 14, 10, skin, shade=skin_sh, hi=skin_hi, bulge=0.15)

    # Yellow/blue wrestling knee pads
    for kp in (knee_l, knee_r):
        dr.ellipse((kp[0] - 15, kp[1] - 11, kp[0] + 15, kp[1] + 11), fill=rgba(gold))
        dr.ellipse((kp[0] - 11, kp[1] - 7, kp[0] + 11, kp[1] + 7), fill=rgba(gold_hi))
        dr.rectangle((kp[0] - 13, kp[1] + 5, kp[0] + 13, kp[1] + 10), fill=rgba(trunk_blue))

    # Laced Blue & Gold Pro-Wrestling Boots
    for ap, dir_s in ((ank_l, -1), (ank_r, 1)):
        draw_tapered_limb(dr, (ap[0], ap[1] - 20), ap, 12, 11, trunk_blue, shade=(18, 46, 130), hi=trunk_hi)
        dr.polygon([
            (ap[0] - 12, ap[1] - 3),
            (ap[0] + 12, ap[1] - 3),
            (ap[0] + 16 * dir_s, ap[1] + 12),
            (ap[0] - 12 * dir_s, ap[1] + 12),
        ], fill=rgba(trunk_blue))
        dr.rectangle((ap[0] - 11, ap[1] - 22, ap[0] + 11, ap[1] - 16), fill=rgba(gold_hi))
        dr.line([(ap[0], ap[1] - 16), (ap[0], ap[1] + 4)], fill=rgba(tape_white), width=3)
        dr.line([(ap[0] - 14, ap[1] + 11), (ap[0] + 16, ap[1] + 11)], fill=rgba(gold), width=3)

    # 3. Iconic Blue & Yellow Wrestling Trunks + Gold Championship Belt Hint
    trunk_poly = [
        (cx - 34, hip_y - 14),
        (cx + 34, hip_y - 14),
        (cx + 42, hip_y + 18),
        (cx + 12, hip_y + 22),
        (cx, hip_y + 10),
        (cx - 12, hip_y + 22),
        (cx - 42, hip_y + 18),
    ]
    dr.polygon(trunk_poly, fill=rgba(trunk_blue))
    # Bold yellow side panels & V-emblem
    dr.polygon([(cx - 34, hip_y - 12), (cx - 20, hip_y - 12), (cx - 24, hip_y + 18), (cx - 40, hip_y + 16)], fill=rgba(gold))
    dr.polygon([(cx + 34, hip_y - 12), (cx + 20, hip_y - 12), (cx + 24, hip_y + 18), (cx + 40, hip_y + 16)], fill=rgba(gold))
    dr.polygon([(cx - 12, hip_y - 6), (cx + 12, hip_y - 6), (cx, hip_y + 8)], fill=rgba(gold_hi))
    # Championship waistband
    dr.rectangle((cx - 35, hip_y - 17, cx + 35, hip_y - 8), fill=rgba(gold))
    dr.ellipse((cx - 16, hip_y - 21, cx + 16, hip_y - 4), fill=rgba(gold_hi), outline=rgba(gold_sh), width=2)

    # 4. Sculpted Muscular V-Taper Torso
    torso_poly = [
        (cx - 48, sh_y - 4),
        (cx + 48, sh_y - 4),
        (cx + 39, sh_y + 34),
        (cx + 31, hip_y - 14),
        (cx - 31, hip_y - 14),
        (cx - 39, sh_y + 34),
    ]
    dr.polygon(torso_poly, fill=rgba(skin))
    # Side core shading
    dr.polygon([(cx - 48, sh_y - 4), (cx - 30, sh_y + 2), (cx - 22, hip_y - 14), (cx - 31, hip_y - 14), (cx - 39, sh_y + 34)], fill=rgba(skin_sh))
    dr.polygon([(cx + 48, sh_y - 4), (cx + 30, sh_y + 2), (cx + 22, hip_y - 14), (cx + 31, hip_y - 14), (cx + 39, sh_y + 34)], fill=rgba(skin_sh))
    # Broad sculpted chest pectorals
    dr.ellipse((cx - 38, sh_y + 2, cx - 2, sh_y + 30), fill=rgba(skin_hi))
    dr.ellipse((cx + 2, sh_y + 2, cx + 38, sh_y + 30), fill=rgba(skin_hi))
    dr.line([(cx - 34, sh_y + 28), (cx - 3, sh_y + 29)], fill=rgba(skin_sh), width=3)
    dr.line([(cx + 3, sh_y + 29), (cx + 34, sh_y + 28)], fill=rgba(skin_sh), width=3)
    dr.line([(cx, sh_y + 8), (cx, hip_y - 16)], fill=rgba(skin_sh), width=3)
    # Abs blocks
    for ay in (sh_y + 36, sh_y + 49):
        dr.line([(cx - 16, ay), (cx + 16, ay)], fill=rgba(skin_sh), width=2)

    # Thick golden trapezius collar + red/gold cape clasp shoulder mantle
    dr.polygon([(cx - 26, neck_y - 2), (cx + 26, neck_y - 2), (cx + 48, sh_y + 4), (cx - 48, sh_y + 4)], fill=rgba(skin))
    dr.polygon([(cx - 54, sh_y - 6), (cx - 18, sh_y + 4), (cx - 24, sh_y + 18), (cx - 58, sh_y + 8)], fill=rgba(cape_red))
    dr.polygon([(cx + 54, sh_y - 6), (cx + 18, sh_y + 4), (cx + 24, sh_y + 18), (cx + 58, sh_y + 8)], fill=rgba(cape_red))
    dr.ellipse((cx - 22, sh_y - 1, cx - 10, sh_y + 11), fill=rgba(gold_hi))
    dr.ellipse((cx + 10, sh_y - 1, cx + 22, sh_y + 11), fill=rgba(gold_hi))
    dr.line([(cx - 12, sh_y + 6), (cx + 12, sh_y + 6)], fill=rgba(gold_hi), width=4)

    # 5. Huge Muscular Arms + White Athletic Taped Wrists & Fists
    # Left arm (viewer left) — low flex -> high double-flex/roar
    sh_l = (cx - 46, sh_y + 6)
    el_l = (E.lerp(cx - 72, cx - 80, raise_l), E.lerp(sh_y + 34, sh_y + 4, raise_l))
    wr_l = (E.lerp(cx - 64, cx - 78, raise_l), E.lerp(sh_y + 66, sh_y - 46, raise_l))
    # Right arm (viewer right) — fist raised sky-high!
    sh_r = (cx + 46, sh_y + 6)
    el_r = (E.lerp(cx + 74, cx + 78, raise_r), E.lerp(sh_y + 30, sh_y - 2, raise_r))
    wr_r = (E.lerp(cx + 70, cx + 82, raise_r), E.lerp(sh_y + 60, sh_y - 58, raise_r))

    for sh, el, wr in ((sh_l, el_l, wr_l), (sh_r, el_r, wr_r)):
        dr.ellipse((sh[0] - 16, sh[1] - 15, sh[0] + 16, sh[1] + 15), fill=rgba(skin_hi))
        draw_tapered_limb(dr, sh, el, 14, 12, skin, shade=skin_sh, hi=skin_hi, bulge=0.18)
        draw_tapered_limb(dr, el, wr, 12, 9, skin, shade=skin_sh, hi=skin_hi, bulge=0.15)
        # White athletic wrist tape!
        tw0 = lerp_pt(el, wr, 0.56)
        draw_tapered_limb(dr, tw0, wr, 10, 9.5, tape_white, shade=tape_sh, hi=(255, 255, 255))
        dr.line([lerp_pt(tw0, wr, 0.4), lerp_pt(tw0, wr, 0.5)], fill=rgba(trunk_blue), width=4)
        # Clenched giant taped fist
        dr.ellipse((wr[0] - 12, wr[1] - 11, wr[0] + 12, wr[1] + 11), fill=rgba(tape_white))
        dr.ellipse((wr[0] - 9, wr[1] - 8, wr[0] + 9, wr[1] + 8), fill=rgba((255, 255, 255)))
        dr.line([(wr[0] - 8, wr[1] + 2), (wr[0] + 8, wr[1] + 2)], fill=rgba(skin_sh), width=3)

    # 6. UNMISTAKABLE Golden-Spotted JAGUAR MASK (large, fierce, iconic!)
    # Thick neck under mask
    dr.polygon([(cx - 17, neck_y - 10), (cx + 17, neck_y - 10), (cx + 21, sh_y + 2), (cx - 21, sh_y + 2)], fill=rgba(gold_sh))

    # Pointed Jaguar Ears angled outward like fierce feline ears
    ear_l = [(cx - 26, head_y - 12), (cx - 38, head_y - 44), (cx - 8, head_y - 24)]
    ear_r = [(cx + 26, head_y - 12), (cx + 38, head_y - 44), (cx + 8, head_y - 24)]
    dr.polygon(ear_l, fill=rgba(gold))
    dr.polygon(ear_r, fill=rgba(gold))
    dr.polygon([(cx - 24, head_y - 17), (cx - 32, head_y - 36), (cx - 13, head_y - 24)], fill=rgba(spot_col))
    dr.polygon([(cx + 24, head_y - 17), (cx + 32, head_y - 36), (cx + 13, head_y - 24)], fill=rgba(spot_col))

    # Main feline head cranium + broad cheekbones
    dr.ellipse((cx - 30, head_y - 28, cx + 30, head_y + 24), fill=rgba(gold))
    dr.ellipse((cx - 25, head_y - 26, cx + 25, head_y + 10), fill=rgba(gold_hi))
    # Cheek fur tufts
    dr.polygon([(cx - 28, head_y - 2), (cx - 38, head_y + 8), (cx - 24, head_y + 19)], fill=rgba(gold_hi))
    dr.polygon([(cx + 28, head_y - 2), (cx + 38, head_y + 8), (cx + 24, head_y + 19)], fill=rgba(gold_hi))

    # High-contrast dark Jaguar rosette spots across forehead & cheeks
    spots = [
        (cx - 16, head_y - 16, 5.2), (cx + 16, head_y - 16, 5.2),
        (cx, head_y - 21, 4.5),
        (cx - 24, head_y - 4, 4.2), (cx + 24, head_y - 4, 4.2),
        (cx - 25, head_y + 10, 4.2), (cx + 25, head_y + 10, 4.2),
    ]
    for sx, sy, sr in spots:
        dr.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=rgba((28, 14, 8)))

    # Cream/white fierce feline snout & jaw
    jaw_open = int(roar * 11.0)
    dr.ellipse((cx - 18, head_y + 2, cx + 18, head_y + 21 + jaw_open * 0.4), fill=rgba((255, 240, 200)))
    # Dark feline nose
    dr.polygon([(cx - 7, head_y + 2), (cx + 7, head_y + 2), (cx, head_y + 10)], fill=rgba((38, 22, 18)))

    # Fierce Roaring Mouth + Sharp White Fangs!
    if roar > 0.2:
        dr.ellipse((cx - 13, head_y + 10, cx + 13, head_y + 17 + jaw_open), fill=rgba((136, 16, 36)))
        # Upper & lower sharp fangs
        dr.polygon([(cx - 10, head_y + 11), (cx - 6, head_y + 11), (cx - 8, head_y + 19)], fill=rgba((255, 255, 255)))
        dr.polygon([(cx + 10, head_y + 11), (cx + 6, head_y + 11), (cx + 8, head_y + 19)], fill=rgba((255, 255, 255)))
        dr.polygon([(cx - 9, head_y + 16 + jaw_open), (cx - 5, head_y + 16 + jaw_open), (cx - 7, head_y + 11 + jaw_open)], fill=rgba((255, 255, 255)))
        dr.polygon([(cx + 9, head_y + 16 + jaw_open), (cx + 5, head_y + 16 + jaw_open), (cx + 7, head_y + 11 + jaw_open)], fill=rgba((255, 255, 255)))
    else:
        dr.line([(cx - 11, head_y + 13), (cx, head_y + 11), (cx + 11, head_y + 13)], fill=rgba((38, 22, 18)), width=3)
        dr.polygon([(cx - 8, head_y + 13), (cx - 4, head_y + 13), (cx - 6, head_y + 18)], fill=rgba((255, 255, 255)))
        dr.polygon([(cx + 8, head_y + 13), (cx + 4, head_y + 13), (cx + 6, head_y + 18)], fill=rgba((255, 255, 255)))

    # Glowing fierce white/amber Jaguar eyes angled sharply inward
    el_pts = [(cx - 19, head_y - 6), (cx - 6, head_y - 2), (cx - 14, head_y + 2)]
    er_pts = [(cx + 19, head_y - 6), (cx + 6, head_y - 2), (cx + 14, head_y + 2)]
    dr.polygon(el_pts, fill=rgba((255, 252, 225)))
    dr.polygon(er_pts, fill=rgba((255, 252, 225)))

    img = apply_rim_light(img, left_color=(255, 212, 88), right_color=(122, 218, 255), top_color=(255, 240, 168), px=3)
    eye_l_cell = (px_to_cx(cx - 12), py_to_cy(head_y - 2))
    eye_r_cell = (px_to_cx(cx + 12), py_to_cy(head_y - 2))
    return img, eye_l_cell, eye_r_cell


def build_king_jaguar_pose() -> dict:
    piece_id = "05_king_jaguar_pose"
    title = "King — Jaguar Mask & Ring"
    desc = (
        "Towering pro-wrestler King flexes inside a floodlit Tekken wrestling ring "
        "in his iconic golden-spotted jaguar mask, crimson/blue billowing cape, and "
        "blue-and-gold trunks, bursting into a golden championship roar under crowd flashes."
    )
    n_frames = 32
    frames: list[Image.Image] = []
    durs: list[int] = []
    key_canvas: E.AsciiCanvas | None = None

    for f in range(n_frames):
        # Motion beats: 0..7 proud stance -> 8..15 raise/flex -> 16..22 roar + aura burst -> 23..31 settle
        breathe = math.sin(f * 2.0 * math.pi / 16.0)
        if f < 8:
            t = f / 7.0
            raise_r = 0.25 + 0.12 * math.sin(t * math.pi)
            raise_l = 0.18 + 0.08 * math.sin(t * math.pi)
            roar = 0.0
            cape = 0.18 + 0.12 * math.sin(t * math.pi)
            strobe = 0.0
            aura = 0.0
            rope_vib = 0.08
            dur = 85
        elif f < 16:
            t = ease_out_back((f - 8) / 7.0)
            raise_r = E.lerp(0.25, 1.0, min(1.0, t))
            raise_l = E.lerp(0.18, 0.88, min(1.0, t))
            roar = ease_in_out((f - 10) / 5.0) * 0.65
            cape = E.lerp(0.2, 0.92, ease_out((f - 8) / 7.0))
            strobe = ease_out((f - 11) / 4.0) * 0.45
            aura = ease_out((f - 12) / 3.0) * 0.55
            rope_vib = 0.35 + aura * 0.5
            dur = 75
        elif f < 23:
            # Championship ROAR & strobe explosion!
            p = (f - 16) / 6.0
            raise_r = 1.0
            raise_l = 0.95
            roar = 1.0
            cape = 1.0 - 0.12 * math.sin(p * math.pi * 2.0)
            strobe = 1.0 if f in (16, 17, 19, 21) else 0.55
            aura = 1.0
            rope_vib = 1.25 * (1.0 - 0.35 * p)
            dur = 165 if f == 17 else (110 if f in (16, 18, 19) else 85)
        else:
            t = ease_in_out((f - 23) / 8.0)
            raise_r = E.lerp(1.0, 0.25, t)
            raise_l = E.lerp(0.95, 0.18, t)
            roar = E.lerp(1.0, 0.0, t)
            cape = E.lerp(0.9, 0.18, t)
            strobe = E.lerp(0.45, 0.0, t)
            aura = E.lerp(0.75, 0.0, t)
            rope_vib = E.lerp(0.65, 0.08, t)
            dur = 80

        c = E.AsciiCanvas(COLS, ROWS, bg=E.PAL["void"], aspect=ASP)
        # Keep background steady for razor-sharp readability & lean GIF compression
        top_dim = 0.35 if f in (17, 19) else (0.18 if f in (16, 18, 21) else 0.0)
        _draw_king_arena_bg(c, f, roar, top_dim, rope_vib)

        # Gold championship aura ring OUTSIDE King (hollow framing — never washes out his face!)
        if aura > 0.12:
            rad_outer = 24.5 + ((f - 12) % 4) * 1.4
            c.draw_circle(52, 18, rad_outer, E.PAL["gold"], ch="*", glow=0.55 * aura, ring_width=0.95)
            # Crisp radiating gold speed lines outside his shoulders/cape
            for i in range(12):
                ang = (2.0 * math.pi * i) / 12.0 + (f // 2) * 0.16
                x0 = 52 + math.cos(ang) * 20.5
                y0 = 18 + math.sin(ang) * 20.5 / ASP
                x1 = 52 + math.cos(ang) * (29.0 + 9.0 * aura)
                y1 = 18 + math.sin(ang) * (29.0 + 9.0 * aura) / ASP
                c.draw_line(x0, y0, x1, y1, E.PAL["gold"], c_end=E.PAL["amber"], glow=0.42 * aura)

        # Composite huge King silhouette with crisp darks & high glow threshold!
        img, eye_l, eye_r = _draw_king_figure(f, raise_r, raise_l, roar, cape, breathe)
        shake_x = 1 if f == 17 else (-1 if f == 18 else 0)
        c.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.22,
            glow_thresh=0.72,
            glow_scale=0.42,
            bg_mix=0.38,
            x_off=shake_x,
        )

        # Crisp jaguar eye glint (tight radius so snout & spots stay sharp!)
        for ex, ey in (eye_l, eye_r):
            c.add_glow_radial(ex + shake_x, ey, 2.0, (255, 224, 96), strength=0.62 + 0.25 * roar, tint_bg=0.1)
            c.set_cell(int(round(ex)) + shake_x, int(round(ey)), "@", (255, 255, 220), glow=0.9)

        # Rising golden championship sparkles (outside body silhouette)
        spark_rng = random.Random(777)
        for _ in range(int(8 + 14 * aura)):
            sx = 52 + spark_rng.uniform(-38, 38)
            if 34 < sx < 70:
                sx += 22 if sx >= 52 else -22
            sy = (spark_rng.uniform(4, 33) - (f // 2) * spark_rng.uniform(0.9, 1.8)) % 30 + 3
            col = E.PAL["gold"] if spark_rng.random() < 0.7 else (255, 255, 230)
            c.set_cell(int(sx), int(sy), "+" if spark_rng.random() < 0.5 else "*", col, glow=0.75)

        # Championship badge & minimal HUD
        badge_bright = E.lerp_rgb((228, 184, 68), (255, 248, 176), aura)
        put_badge(c, 2, 2, "KING // CHAMPION", badge_bright, E.PAL["gold"], bg=(18, 12, 24), glow=0.42 + 0.4 * aura)
        c.put_text(COLS - 20, 2, "RING CAM // TEKKEN", (148, 182, 232), bg=(10, 12, 26), glow=0.22)

        if f == 17:
            key_canvas = c.copy()

        rendered = E.render_canvas(
            c,
            font_size=FONT_SIZE,
            scanlines=0.12,
            bloom_strength=0.48,
            bloom_radius=6.2,
            chromatic=2 if f in (17, 18) else 0,
            vignette=0.22,
            grain=0.0,
            frame_seed=f,
            tint_rgb=(255, 224, 120) if f == 17 else None,
            tint_alpha=0.03 if f == 17 else 0.0,
        )
        frames.append(rendered)
        durs.append(dur)

    # Calibrate total ~2.8s nicely
    scale = 2800.0 / sum(durs)
    durs = [max(45, int(round(d * scale))) for d in durs]
    assert key_canvas is not None
    return E.export_piece(
        ROOT, piece_id, title, CATEGORY, desc, frames, key_canvas,
        durations_ms=durs, colors=COLORS,
        tags=("king", "jaguar", "wrestler", "ring", "champion", "tekken"),
    )


# ===========================================================================
# PIECE 6 — YOSHIMITSU — MANJI BLADE SPIN
# ===========================================================================
def _draw_shrine_bamboo_bg(c: E.AsciiCanvas, f: int, flash_e: float) -> None:
    """Twilight bamboo forest & glowing Japanese stone shrine lanterns."""
    # Steady twilight bamboo backdrop (flash only on peak)
    peak_bg = 0.25 if flash_e > 0.6 else 0.0
    c.fill_gradient_v(E.lerp_rgb((4, 8, 18), (10, 34, 28), peak_bg), (8, 18, 26), 0, 27)
    c.fill_gradient_v((16, 22, 28), (6, 12, 16), 27, 38)
    c.add_stars(f, count=28, color=(150, 220, 210), max_y=16, seed=606)

    # Pale twilight moon shifted up-left so Yoshimitsu's golden horns pop against pure sky
    c.add_glow_radial(28, 7, 10.0, (186, 245, 232), strength=0.28 + 0.12 * flash_e, tint_bg=0.16)
    c.draw_circle(28, 7, 3.6, (226, 255, 248), ch=":", fill=True, glow=0.38)

    # Layered swaying bamboo stalks flanking left & right
    stalks = [
        (3, 0, (18, 66, 56), 1), (8, 2, (26, 86, 68), 0), (14, 1, (14, 52, 46), 1),
        (20, 3, (12, 42, 42), 0),
        (83, 2, (12, 42, 42), 0), (89, 1, (16, 56, 48), 1), (95, 3, (26, 86, 68), 0), (100, 0, (18, 66, 56), 1),
    ]
    for sx, phase, col, thick in stalks:
        sway = math.sin(f * 0.19 + phase) * 0.8
        for y in range(0, 30):
            x = int(round(sx + sway * (1.0 - y / 30.0)))
            is_node = (y % 5 == 0)
            ch = "=" if is_node else "|"
            c.set_cell(x, y, ch, E.lerp_rgb(col, (62, 212, 162), flash_e * 0.35) if is_node else col, glow=0.08)
            if thick and not is_node:
                c.set_cell(x + 1, y, "|", E.scale_rgb(col, 0.72))
            if y < 14 and y % 4 == 1:
                dir_s = 1 if sx < 50 else -1
                c.set_cell(x + dir_s, y, "\\" if dir_s > 0 else "/", E.lerp_rgb(col, (72, 184, 136), 0.35))
                c.set_cell(x + dir_s * 2, y + 1, "," if dir_s > 0 else "`", E.scale_rgb(col, 0.9))

    # Distant shrine torii silhouette high back
    c.put_text(34, 19, "================================", (32, 28, 48), glow=0.06)
    c.put_text(38, 20, "||                        ||", (32, 28, 48), glow=0.04)
    c.put_text(38, 21, "============================", (30, 26, 44), glow=0.05)

    # Wet stone shrine courtyard flagstones
    for x in range(0, COLS):
        c.set_cell(x, 27, "_", (48, 72, 74), glow=0.1)
        if x % 10 == 0:
            c.draw_line(x, 28, 52 + (x - 52) * 1.45, 37, (22, 36, 42), ch=":", glow=0.04)

    # Twin traditional glowing stone lanterns (toro) left & right
    for lx in (13, 90):
        pulse = 0.85 + 0.15 * math.sin(f * 0.55 + lx)
        c.add_glow_radial(lx, 24, 9.5, (255, 178, 68), strength=0.38 * pulse, tint_bg=0.18)
        c.put_text_center(22, "/^\\", (116, 128, 134), cx=lx, glow=0.15)
        c.put_text_center(23, "[#]", (255, 214, 108), cx=lx, glow=0.9 * pulse)
        c.put_text_center(24, "|#|", (104, 114, 120), cx=lx, glow=0.12)
        c.put_text_center(25, " | ", (88, 98, 106), cx=lx)
        c.put_text_center(26, " | ", (88, 98, 106), cx=lx)
        c.put_text_center(27, "/=\\", (96, 106, 112), cx=lx)

    # Hanging crimson shrine lanterns overhead corners
    for hx in (26, 77):
        c.add_glow_radial(hx, 6, 4.8, (255, 68, 86), strength=0.32, tint_bg=0.12)
        c.set_cell(hx, 4, "|", (148, 112, 92))
        c.put_text_center(5, "(@)", (255, 78, 96), cx=hx, glow=0.65)


def _draw_yoshimitsu_figure(
    cx_px: float,
    foot_y: float,
    facing: int,
    crouch: float,
    blade_ang_deg: float,
    spin_alpha: float = 1.0,
) -> tuple[Image.Image, Pt, Pt, Pt]:
    """
    Paint lore-accurate cyber-samurai Yoshimitsu:
    kabuto demon mask with TWIN TALL GOLDEN HORNS, dark-teal/purple/gold armor,
    glowing emerald cursed katana. Returns (img, blade_base_cell, blade_tip_cell, eye_cell).
    """
    img, dr = new_layer()
    fdir = facing  # +1 facing right, -1 facing left

    teal = (32, 128, 140)
    teal_hi = (78, 206, 204)
    teal_sh = (18, 66, 82)
    purple = (118, 48, 178)
    purple_hi = (176, 86, 238)
    gold = (246, 198, 62)
    gold_hi = (255, 240, 148)
    bone = (232, 234, 224)
    emerald = (48, 255, 148)
    emerald_core = (236, 255, 246)
    alpha = int(255 * spin_alpha)

    hip_y = foot_y - 98.0 + crouch * 26.0
    sh_y = hip_y - 60.0 + crouch * 8.0
    head_y = sh_y - 32.0 + crouch * 4.0

    # Wide armored crouching samurai legs / hakama greaves
    hip_b = (cx_px - 14 * fdir, hip_y)
    hip_f = (cx_px + 14 * fdir, hip_y)
    kn_b = (cx_px - 34 * fdir, foot_y - 46.0 + crouch * 10)
    kn_f = (cx_px + 34 * fdir, foot_y - 50.0 + crouch * 12)
    ft_b = (cx_px - 46 * fdir, foot_y)
    ft_f = (cx_px + 42 * fdir, foot_y)

    # Flowing purple hakama skirt/tabard between legs
    dr.polygon([
        (cx_px - 22, hip_y - 2),
        (cx_px + 22, hip_y - 2),
        (cx_px + 34 * fdir, hip_y + 42),
        (cx_px - 36 * fdir, hip_y + 46),
    ], fill=rgba(purple, alpha))
    dr.line([(cx_px - 28 * fdir, hip_y + 44), (cx_px + 28 * fdir, hip_y + 40)], fill=rgba(gold, alpha), width=4)

    draw_tapered_limb(dr, hip_b, kn_b, 14, 12, teal, shade=teal_sh, hi=teal_hi, alpha=alpha)
    draw_tapered_limb(dr, hip_f, kn_f, 14, 12, teal, shade=teal_sh, hi=teal_hi, alpha=alpha)
    draw_tapered_limb(dr, kn_b, ft_b, 12, 9, teal_sh, shade=(12, 34, 48), hi=gold, alpha=alpha)
    draw_tapered_limb(dr, kn_f, ft_f, 12, 9, teal_sh, shade=(12, 34, 48), hi=gold, alpha=alpha)
    # Glowing emerald knee plates
    for kp in (kn_b, kn_f):
        dr.ellipse((kp[0] - 8, kp[1] - 7, kp[0] + 8, kp[1] + 7), fill=rgba(gold, alpha))
        dr.ellipse((kp[0] - 4, kp[1] - 3, kp[0] + 4, kp[1] + 3), fill=rgba(emerald, alpha))

    # Armored Cyber-Samurai Torso (teal/purple layered plates + glowing chest core)
    dr.polygon([
        (cx_px - 28, sh_y),
        (cx_px + 28, sh_y),
        (cx_px + 22, hip_y + 2),
        (cx_px - 22, hip_y + 2),
    ], fill=rgba(teal, alpha))
    # Ribbed golden chest armor chevron + emerald energy conduit
    dr.polygon([(cx_px - 22, sh_y + 10), (cx_px + 22, sh_y + 10), (cx_px, sh_y + 38)], fill=rgba(purple_hi, alpha))
    dr.line([(cx_px - 22, sh_y + 16), (cx_px, sh_y + 32), (cx_px + 22, sh_y + 16)], fill=rgba(gold_hi, alpha), width=4)
    dr.ellipse((cx_px - 6, sh_y + 14, cx_px + 6, sh_y + 26), fill=rgba(emerald, alpha))
    # Gold waist obi sash
    dr.rectangle((cx_px - 24, hip_y - 8, cx_px + 24, hip_y + 4), fill=rgba(gold, alpha))

    # Wide curved Samurai Sode Shoulder Guards with gold trim
    for side in (-1, 1):
        sode = [
            (cx_px + side * 18, sh_y - 6),
            (cx_px + side * 46, sh_y - 10),
            (cx_px + side * 52, sh_y + 22),
            (cx_px + side * 24, sh_y + 18),
        ]
        dr.polygon(sode, fill=rgba(teal if side == fdir else teal_sh, alpha))
        dr.line([sode[0], sode[1], sode[2]], fill=rgba(gold_hi, alpha), width=4)
        dr.line([sode[1], sode[2]], fill=rgba(purple_hi, alpha), width=3)

    # Trailing scarf / cloth ribbon behind neck
    tail = [
        (cx_px - 10 * fdir, sh_y + 4),
        (cx_px - 42 * fdir, sh_y + 20),
        (cx_px - 74 * fdir, sh_y + 12),
        (cx_px - 96 * fdir, sh_y + 32),
    ]
    draw_ribbon(dr, tail, 9.0, 2.0, purple, hi=purple_hi, alpha=int(alpha * 0.9))

    # Rear purple katana scabbard (saya) + dynamic samurai guard arms
    saya_p0 = (cx_px - 10 * fdir, hip_y - 2)
    saya_p1 = (cx_px - 58 * fdir, hip_y - 28)
    dr.line([saya_p0, saya_p1], fill=rgba(purple_hi, alpha), width=7)
    dr.line([saya_p0, saya_p1], fill=rgba(gold, alpha), width=2)

    hand_p = (cx_px + 24 * fdir, sh_y + 18 + crouch * 6)
    sh_f = (cx_px + 22 * fdir, sh_y + 6)
    el_f = (cx_px + 30 * fdir, sh_y + 28)
    sh_b = (cx_px - 20 * fdir, sh_y + 6)
    el_b = (cx_px - 28 * fdir, sh_y + 30)
    wr_b = (cx_px - 18 * fdir, hip_y - 6)
    draw_tapered_limb(dr, sh_b, el_b, 9, 8, teal_sh, hi=purple_hi, alpha=alpha)
    draw_tapered_limb(dr, el_b, wr_b, 8, 7, teal, hi=gold, alpha=alpha)
    draw_tapered_limb(dr, sh_f, el_f, 10, 9, teal, hi=teal_hi, alpha=alpha)
    draw_tapered_limb(dr, el_f, hand_p, 9, 7, teal_hi, hi=gold_hi, alpha=alpha)

    # Iconic GLOWING EMERALD CURSED KATANA
    ang_rad = math.radians(blade_ang_deg)
    bx0, by0 = hand_p[0] - math.cos(ang_rad) * 26.0 * fdir, hand_p[1] - math.sin(ang_rad) * 26.0
    bx1, by1 = hand_p[0] + math.cos(ang_rad) * 126.0 * fdir, hand_p[1] + math.sin(ang_rad) * 126.0
    # Handle (tsuka)
    dr.line([hand_p, (bx0, by0)], fill=rgba(purple_hi, alpha), width=6)
    # Gold tsuba guard
    nx_p, ny_p = -math.sin(ang_rad) * 10.0, math.cos(ang_rad) * 10.0 * fdir
    dr.line([(hand_p[0] - nx_p, hand_p[1] - ny_p), (hand_p[0] + nx_p, hand_p[1] + ny_p)], fill=rgba(gold_hi, alpha), width=5)
    # Glowing emerald blade outer + razor white-mint core
    dr.line([hand_p, (bx1, by1)], fill=rgba(emerald, alpha), width=8)
    dr.line([hand_p, (bx1, by1)], fill=rgba(emerald_core, alpha), width=4)

    # --- ICONIC KABUTO / TRIBAL DEMON MASK + TWIN TALL GOLDEN HORNS ---
    # Rear dark armored neck guard (shikoro)
    dr.polygon([
        (cx_px - 26, head_y - 2),
        (cx_px + 26, head_y - 2),
        (cx_px + 34, head_y + 24),
        (cx_px - 34, head_y + 24),
    ], fill=rgba(purple, alpha))
    # Rounded dark-teal kabuto dome
    dr.ellipse((cx_px - 24, head_y - 26, cx_px + 24, head_y + 18), fill=rgba(teal, alpha))
    dr.ellipse((cx_px - 19, head_y - 23, cx_px + 19, head_y - 2), fill=rgba(teal_hi, alpha))

    # TWIN TALL CURVED GOLDEN HORNS (massive iconic silhouette!)
    horn_l = [
        (cx_px - 10, head_y - 20),
        (cx_px - 34, head_y - 46),
        (cx_px - 44, head_y - 76),
        (cx_px - 26, head_y - 48),
        (cx_px - 4, head_y - 24),
    ]
    horn_r = [
        (cx_px + 10, head_y - 20),
        (cx_px + 34, head_y - 46),
        (cx_px + 44, head_y - 76),
        (cx_px + 26, head_y - 48),
        (cx_px + 4, head_y - 24),
    ]
    dr.polygon(horn_l, fill=rgba(gold, alpha))
    dr.polygon(horn_r, fill=rgba(gold, alpha))
    dr.line([(cx_px - 8, head_y - 24), (cx_px - 42, head_y - 72)], fill=rgba(gold_hi, alpha), width=4)
    dr.line([(cx_px + 8, head_y - 24), (cx_px + 42, head_y - 72)], fill=rgba(gold_hi, alpha), width=4)
    # Center golden diamond crest
    dr.polygon([(cx_px, head_y - 34), (cx_px + 9, head_y - 20), (cx_px, head_y - 12), (cx_px - 9, head_y - 20)], fill=rgba(gold_hi, alpha))

    # Carved Tribal Demon/Skull Mask Plate + Glowing Emerald Eyes
    dr.polygon([
        (cx_px - 16, head_y - 4),
        (cx_px + 16, head_y - 4),
        (cx_px + 12, head_y + 18),
        (cx_px, head_y + 23),
        (cx_px - 12, head_y + 18),
    ], fill=rgba(bone, alpha))
    # Dark visor eye slit
    dr.rectangle((cx_px - 15, head_y - 5, cx_px + 15, head_y + 4), fill=rgba((22, 16, 36), alpha))
    # Piercing glowing eye toward facing direction
    ex1 = cx_px + 6 * fdir
    dr.ellipse((ex1 - 5, head_y - 3, ex1 + 5, head_y + 3), fill=rgba(emerald, alpha))
    ex2 = cx_px - 6 * fdir
    dr.ellipse((ex2 - 4, head_y - 2, ex2 + 4, head_y + 3), fill=rgba(gold_hi, alpha))

    img = apply_rim_light(img, left_color=(168, 92, 255), right_color=(48, 255, 168), top_color=(255, 226, 118), px=3)
    return img, (px_to_cx(hand_p[0]), py_to_cy(hand_p[1])), (px_to_cx(bx1), py_to_cy(by1)), (px_to_cx(ex1), py_to_cy(head_y))


def _draw_manji_vortex(c: E.AsciiCanvas, cx: float, cy: float, radius: float, phase: float, intensity: float) -> None:
    """Hollow-core sweeping 4-blade emerald/cyan/gold slash vortex framing Yoshimitsu cleanly."""
    # Outer concentric glowing slash rings (hollow center so Yoshimitsu's golden horns pop!)
    for r_mul, col in ((1.10, E.PAL["gold"]), (0.90, E.PAL["emerald"])):
        r = radius * r_mul
        c.draw_circle(cx, cy, r, col, ch="*", glow=0.52 * intensity, ring_width=0.75)

    # 4 graceful curved katana crescent arcs starting outside torso (0.62*r -> 1.18*r)
    for i in range(4):
        base_ang = phase + i * (math.pi * 0.5)
        a0 = base_ang
        a1 = base_ang + 0.85
        a2 = base_ang + 1.65
        p0 = (cx + math.cos(a0) * radius * 0.62, cy + math.sin(a0) * radius * 0.62 / c.aspect)
        p1 = (cx + math.cos(a1) * radius * 1.16, cy + math.sin(a1) * radius * 1.16 / c.aspect)
        p2 = (cx + math.cos(a2) * radius * 0.92, cy + math.sin(a2) * radius * 0.92 / c.aspect)
        outer = E.PAL["gold"] if i % 2 == 1 else E.PAL["emerald"]
        c.draw_bezier_slash(p0, p1, p2, outer, (240, 255, 248), max_width=1.45 * intensity, glow=0.78 * intensity, samples=80)


def build_yoshimitsu_manji() -> dict:
    piece_id = "06_yoshimitsu_manji"
    title = "Yoshimitsu — Manji Blade Spin"
    desc = (
        "Cyber-samurai Yoshimitsu crouches in a moonlit bamboo shrine before erupting "
        "into a spinning Manji emerald-and-gold blade vortex and teleporting across the courtyard."
    )
    n_frames = 32
    frames: list[Image.Image] = []
    durs: list[int] = []
    key_canvas: E.AsciiCanvas | None = None

    for f in range(n_frames):
        # Motion beats:
        # 0..7 crouched left stance | 8..10 coil | 11..19 spinning vortex dash | 20..21 warp | 22..29 right landing | 30..31 blink loop
        flash_e = 0.0
        vortex_on = 0.0
        warp_slit_x: float | None = None
        if f < 8:
            cx_px = cx_to_px(35)
            foot_y = 256.0
            facing = 1
            crouch = 0.52 + 0.08 * math.sin(f * 0.78)
            b_ang = -32.0 + 4.0 * math.sin(f * 0.8)
            spin_alpha = 1.0
            dur = 80
        elif f < 11:
            t = (f - 8) / 2.0
            cx_px = cx_to_px(35 - 2 * t)
            foot_y = 258.0
            facing = 1
            crouch = 0.85
            b_ang = -62.0 - 15.0 * t
            flash_e = 0.35 + 0.3 * t
            spin_alpha = 1.0
            dur = 70
        elif f < 20:
            t = (f - 11) / 8.0
            cx_px = cx_to_px(E.lerp(36, 65, ease_in_out(t)))
            foot_y = 240.0 - 38.0 * math.sin(t * math.pi)
            facing = 1 if (f % 2 == 0) else -1
            crouch = 0.65
            b_ang = (f - 11) * 58.0
            vortex_on = 0.55 + 0.45 * math.sin(t * math.pi)
            flash_e = 0.85 if f in (15, 16) else 0.55
            spin_alpha = 0.92
            dur = 155 if f == 15 else (90 if f in (14, 16) else 58)
        elif f < 22:
            # Blink teleport fissure
            cx_px = cx_to_px(68)
            foot_y = 254.0
            facing = -1
            crouch = 0.55
            b_ang = -28.0
            warp_slit_x = 68.0
            flash_e = 0.72
            spin_alpha = 0.42 if f == 20 else 0.82
            dur = 65
        elif f < 30:
            t = (f - 22) / 7.0
            cx_px = cx_to_px(68)
            foot_y = 256.0
            facing = -1
            crouch = E.lerp(0.82, 0.45, ease_out(t))
            b_ang = E.lerp(28.0, -24.0, ease_out(t))
            flash_e = 0.25 * (1.0 - t)
            spin_alpha = 1.0
            dur = 80
        else:
            # Clean emerald phantom warp back to left guard for seamless loop!
            t = (f - 30) / 1.0
            cx_px = cx_to_px(E.lerp(60, 38, t))
            foot_y = 254.0
            facing = 1
            crouch = 0.55
            b_ang = -30.0
            warp_slit_x = E.lerp(62, 36, t)
            flash_e = 0.45
            spin_alpha = 0.45
            dur = 65

        c = E.AsciiCanvas(COLS, ROWS, bg=E.PAL["void"], aspect=ASP)
        _draw_shrine_bamboo_bg(c, f, flash_e)

        # Subtle hollow-safe back glow
        cx_cell = px_to_cx(cx_px)
        cy_cell = py_to_cy(foot_y - 105.0)
        c.add_glow_radial(cx_cell, cy_cell, 12.0 + vortex_on * 8.0, E.PAL["emerald"], strength=0.22 + 0.16 * vortex_on, tint_bg=0.12)

        # Spinning Manji blade vortex BEHIND Yoshimitsu so horns/armor always stay razor sharp!
        if vortex_on > 0.0:
            vrad = 15.0 + vortex_on * 8.5
            _draw_manji_vortex(c, cx_cell, cy_cell + 1.0, vrad, phase=f * 0.85, intensity=vortex_on)

        # Draw afterimage ghost during vortex dash
        if 12 <= f <= 18:
            ghost_x = cx_px - 42.0
            g_img, _, _, _ = _draw_yoshimitsu_figure(ghost_x, foot_y + 4, -facing, crouch, b_ang - 35.0, spin_alpha=0.40)
            c.composite_raster_ascii(g_img, ramp=E.RAMP_SIMPLE, edge_chars=True, glow_thresh=0.55, glow_scale=0.45, bg_mix=0.12)

        img, b0, b1, eye_pt = _draw_yoshimitsu_figure(cx_px, foot_y, facing, crouch, b_ang, spin_alpha=spin_alpha)
        c.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.22,
            glow_thresh=0.68,
            glow_scale=0.48,
            bg_mix=0.35,
        )

        # Crisp emerald cursed katana glow segment along the blade!
        c.add_glow_segment(b0[0], b0[1], b1[0], b1[1], 3.0, E.PAL["emerald"], strength=0.62 + 0.25 * flash_e, tint_bg=0.16)
        c.add_glow_radial(eye_pt[0], eye_pt[1], 2.2, E.PAL["emerald"], strength=0.72)

        if vortex_on > 0.0 and f in (14, 15, 16, 17):
            c.fill_rect(67, 2, 100, 8, " ", bg=(8, 16, 22))
            c.draw_big_text("MANJI!", cx=84, y0=3, fill_ch="#", fg=(235, 255, 245), fg_bottom=E.PAL["emerald"], shadow_fg=E.PAL["purple_dark"], glow=0.72, scale_x=1, scale_y=1)

        # Vertical warp fissure streak on teleport frames
        if warp_slit_x is not None:
            wx = int(round(warp_slit_x))
            c.add_glow_segment(wx, 4, wx, 34, 4.5, E.PAL["cyan"], strength=0.85, tint_bg=0.25)
            for yy in range(5, 34):
                c.set_cell(wx, yy, "|", (232, 255, 250), glow=0.95)

        # Floating emerald spirit sparks & twilight sakura petals
        sp_rng = random.Random(620)
        for i in range(28):
            bx = sp_rng.uniform(4, 100)
            by = sp_rng.uniform(3, 35)
            sx = (bx + f * sp_rng.uniform(-1.3, 1.3)) % 98 + 3
            sy = (by - f * sp_rng.uniform(0.35, 0.95)) % 33 + 2
            is_petal = (i % 3 == 0)
            if is_petal:
                c.set_cell(int(sx), int(sy), "*" if f % 2 == 0 else ".", E.PAL["petal"], glow=0.45)
            else:
                c.set_cell(int(sx), int(sy), "+" if i % 2 == 0 else ".", E.PAL["emerald"], glow=0.72)

        put_badge(c, 3, 2, "YOSHIMITSU // MANJI CLAN", E.PAL["emerald"], E.PAL["gold"], bg=(8, 16, 22), glow=0.5)

        if f == 15:
            key_canvas = c.copy()

        rendered = E.render_canvas(
            c,
            font_size=FONT_SIZE,
            scanlines=0.12,
            bloom_strength=0.52,
            bloom_radius=6.6,
            chromatic=2 if f == 15 else 0,
            vignette=0.24,
            grain=0.0,
            frame_seed=f,
            tint_rgb=E.PAL["emerald"] if f == 15 else None,
            tint_alpha=0.04 if f == 15 else 0.0,
        )
        frames.append(rendered)
        durs.append(dur)

    scale = 2500.0 / sum(durs)
    durs = [max(45, int(round(d * scale))) for d in durs]
    assert key_canvas is not None
    return E.export_piece(
        ROOT, piece_id, title, CATEGORY, desc, frames, key_canvas,
        durations_ms=durs, colors=COLORS,
        tags=("yoshimitsu", "manji", "katana", "samurai", "shrine", "tekken"),
    )


# ===========================================================================
# PIECE 7 — PAUL PHOENIX — BURNING DEATHFIST
# ===========================================================================
def _draw_paul_arena_bg(c: E.AsciiCanvas, f: int, blast: float, shake_x: int) -> None:
    """Dark night dojo/street concrete arena catching roaring orange blast light."""
    sky_top = E.lerp_rgb((8, 5, 12), (46, 16, 10), blast * 0.55)
    sky_bot = E.lerp_rgb((22, 10, 14), (86, 30, 12), blast * 0.65)
    c.fill_gradient_v(sky_top, sky_bot, 0, 27)
    floor_top = E.lerp_rgb((26, 18, 22), (92, 42, 16), blast * 0.58)
    c.fill_gradient_v(floor_top, (12, 8, 12), 27, 38)

    # Subtle distant dojo wooden pillars & roof eaves
    beam_col = E.lerp_rgb((36, 22, 26), (92, 42, 26), blast * 0.45)
    for x in range(0, COLS):
        c.set_cell(x, 6, "=", beam_col)
    for px in (12, 36, 62, 88):
        for y in range(7, 27):
            c.set_cell(px + shake_x // 2, y, "|", beam_col)
            c.set_cell(px + 1 + shake_x // 2, y, "|", E.scale_rgb(beam_col, 0.72))
    # Cracked concrete ground horizon & perspective streaks
    for x in range(0, COLS):
        c.set_cell(x, 27, "_", E.lerp_rgb((82, 52, 46), (255, 164, 72), blast * 0.55), glow=0.14 + 0.25 * blast)
    for x0 in (10, 28, 48, 70, 92):
        c.draw_line(x0, 28, 52 + (x0 - 52) * 1.45, 37, E.lerp_rgb((38, 24, 24), (118, 56, 24), blast * 0.5), ch=":")

    # Subtle horizontal motion speed lines during lunge & blast
    if blast > 0.25:
        rng = random.Random(710 + f)
        for _ in range(int(12 * blast)):
            sy = rng.randint(4, 33)
            sx0 = rng.randint(2, 38)
            sx1 = min(102, sx0 + rng.randint(18, 46))
            col = rng.choice([E.PAL["amber"], E.PAL["orange"], (255, 220, 140)])
            c.draw_line(sx0, sy, sx1, sy, E.scale_rgb(col, 0.45 * blast), ch="-", glow=0.28 * blast)


def _draw_paul_figure(
    cx_px: float,
    lunge: float,
    windup: float,
    blast: float,
    f: int,
) -> tuple[Image.Image, Pt]:
    """
    Paint HUGE lore-accurate Paul Phoenix:
    ICONIC TALL GOLDEN-BLONDE FLAT-TOP CYLINDER HAIR, fiery red sleeveless karate gi,
    black karate belt whipping back, black fingerless gloves driving straight right.
    Returns (RGBA image, right_fist_cell).
    """
    img, dr = new_layer()
    foot_y = 256.0
    hip_x = cx_px + lunge * 22.0 - windup * 16.0
    hip_y = 178.0 + lunge * 8.0 + windup * 10.0
    lean = lunge * 22.0 - windup * 18.0
    sh_x = hip_x + lean
    sh_y = hip_y - 68.0 + lunge * 6.0
    head_x = sh_x + lunge * 10.0 - windup * 5.0
    head_y = sh_y - 26.0

    # Palette
    blonde = (250, 212, 82)
    blonde_hi = (255, 246, 178)
    blonde_sh = (188, 134, 32)
    gi_red = (228, 34, 46)
    gi_hi = (255, 112, 82)
    gi_sh = (132, 16, 26)
    skin = (228, 166, 128)
    skin_hi = (252, 202, 164)
    skin_sh = (158, 98, 72)
    black = (42, 42, 54)
    black_hi = (92, 92, 112)
    white = (242, 242, 248)

    # 1. Wide grounded karate horse-stance / Deathfist lunge legs
    ft_b = (cx_px - 52.0 - windup * 6.0, foot_y)
    ft_f = (cx_px + 42.0 + lunge * 36.0, foot_y)
    kn_b = (cx_px - 26.0 - lunge * 4.0, hip_y + 42.0)
    kn_f = (cx_px + 34.0 + lunge * 28.0, hip_y + 38.0)

    draw_tapered_limb(dr, (hip_x - 16, hip_y + 6), kn_b, 19, 17, gi_red, shade=gi_sh, hi=gi_hi, bulge=0.12)
    draw_tapered_limb(dr, kn_b, (ft_b[0], ft_b[1] - 6), 17, 15, gi_red, shade=gi_sh, hi=gi_hi)
    draw_tapered_limb(dr, (hip_x + 16, hip_y + 6), kn_f, 19, 17, gi_red, shade=gi_sh, hi=gi_hi, bulge=0.12)
    draw_tapered_limb(dr, kn_f, (ft_f[0], ft_f[1] - 6), 17, 15, gi_red, shade=gi_sh, hi=gi_hi)
    # Sturdy black combat boots
    for fp in (ft_b, ft_f):
        dr.polygon([(fp[0] - 14, fp[1] - 10), (fp[0] + 10, fp[1] - 10), (fp[0] + 22, fp[1] + 6), (fp[0] - 14, fp[1] + 6)], fill=rgba(black))
        dr.line([(fp[0] - 12, fp[1] + 5), (fp[0] + 20, fp[1] + 5)], fill=rgba(black_hi), width=3)

    # 2. Flowing Black Karate Belt Tails whipping backward left (compact to clear left border)
    whip = math.sin(f * 0.45) * 6.0 + lunge * 20.0 + blast * 12.0
    belt1 = [(hip_x - 20, hip_y), (hip_x - 42 - whip * 0.4, hip_y + 8), (hip_x - 62 - whip * 0.65, hip_y - 4 - blast * 12)]
    belt2 = [(hip_x - 16, hip_y + 4), (hip_x - 38 - whip * 0.35, hip_y + 22), (hip_x - 56 - whip * 0.6, hip_y + 20)]
    draw_ribbon(dr, belt1, 6.5, 3.0, black, hi=black_hi)
    draw_ribbon(dr, belt2, 6.0, 2.8, black, hi=black_hi)

    # 3. Red Sleeveless Karate Gi Torso + Open Chest V-neck
    torso = [
        (sh_x - 36, sh_y),
        (sh_x + 36, sh_y),
        (hip_x + 28, hip_y + 6),
        (hip_x - 28, hip_y + 6),
    ]
    dr.polygon(torso, fill=rgba(gi_red))
    dr.polygon([(sh_x - 36, sh_y), (sh_x - 8, sh_y), (hip_x - 10, hip_y + 6), (hip_x - 28, hip_y + 6)], fill=rgba(gi_sh))
    dr.polygon([(sh_x + 12, sh_y), (sh_x + 36, sh_y), (hip_x + 28, hip_y + 6), (hip_x + 8, hip_y + 6)], fill=rgba(gi_hi))
    # Muscular exposed V-chest
    dr.polygon([(sh_x - 16, sh_y), (sh_x + 20, sh_y), (sh_x + 8, sh_y + 34)], fill=rgba(skin))
    dr.line([(sh_x - 18, sh_y), (sh_x + 7, sh_y + 36), (sh_x + 22, sh_y)], fill=rgba(gi_sh), width=4)
    # Thick black belt wrapped tight at waist
    dr.rectangle((hip_x - 30, hip_y - 6, hip_x + 30, hip_y + 6), fill=rgba(black))
    dr.ellipse((hip_x + 2, hip_y - 7, hip_x + 18, hip_y + 7), fill=rgba(black_hi))

    # 4. Left Rear Guard Arm (tucked near shoulder/side for balance)
    sh_l = (sh_x - 30, sh_y + 8)
    el_l = (sh_x - 52 - lunge * 16, sh_y + 34)
    wr_l = (sh_x - 32 - lunge * 22, sh_y + 18 - lunge * 8)
    draw_tapered_limb(dr, sh_l, el_l, 12, 11, skin, shade=skin_sh, hi=skin_hi, bulge=0.14)
    draw_tapered_limb(dr, el_l, wr_l, 10, 9, skin, shade=skin_sh, hi=skin_hi)
    dr.ellipse((wr_l[0] - 10, wr_l[1] - 10, wr_l[0] + 10, wr_l[1] + 10), fill=rgba(black))
    dr.line([(wr_l[0] - 7, wr_l[1] + 6), (wr_l[0] + 7, wr_l[1] + 6)], fill=rgba(white), width=3)

    # 5. Head + Rugged Jaw + Fierce Shouting Mouth
    dr.ellipse((head_x - 18, head_y - 16, head_x + 20, head_y + 20), fill=rgba(skin))
    dr.ellipse((head_x - 8, head_y - 14, head_x + 20, head_y + 14), fill=rgba(skin_hi))
    # Fierce brow & eye facing right
    dr.line([(head_x + 4, head_y - 5), (head_x + 17, head_y - 2)], fill=rgba((48, 28, 20)), width=4)
    dr.ellipse((head_x + 8, head_y - 1, head_x + 16, head_y + 4), fill=rgba(white))
    # Shouting mouth during Deathfist!
    if lunge > 0.25 or blast > 0.1:
        dr.ellipse((head_x + 4, head_y + 7, head_x + 17, head_y + 16), fill=rgba((142, 20, 32)))
        dr.line([(head_x + 5, head_y + 9), (head_x + 16, head_y + 9)], fill=rgba(white), width=2)
    else:
        dr.line([(head_x + 5, head_y + 11), (head_x + 16, head_y + 10)], fill=rgba((62, 32, 26)), width=3)

    # 6. UNMISTAKABLE TALL GOLDEN-BLONDE FLAT-TOP CYLINDER HAIR (Paul's iconic brick!)
    hair_w = 21.0
    hair_h = 46.0
    hair_poly = [
        (head_x - hair_w, head_y - 12),
        (head_x - hair_w - 3, head_y - 12 - hair_h),
        (head_x + hair_w + 3, head_y - 12 - hair_h),
        (head_x + hair_w, head_y - 10),
    ]
    dr.polygon(hair_poly, fill=rgba(blonde))
    # Side shaded brick plane + blazing flat-top sunlit edge
    dr.polygon([
        (head_x - hair_w, head_y - 12),
        (head_x - hair_w - 3, head_y - 12 - hair_h),
        (head_x - 3, head_y - 12 - hair_h),
        (head_x - 3, head_y - 10),
    ], fill=rgba(blonde_sh))
    # Crisp bright flat-top cap highlight
    dr.polygon([
        (head_x - hair_w - 3, head_y - 12 - hair_h),
        (head_x + hair_w + 3, head_y - 12 - hair_h),
        (head_x + hair_w + 1, head_y - 4 - hair_h),
        (head_x - hair_w - 1, head_y - 4 - hair_h),
    ], fill=rgba(blonde_hi))
    # Subtle sideburns
    dr.rectangle((head_x - 18, head_y - 12, head_x - 10, head_y + 6), fill=rgba(blonde_sh))

    # Driving Right DEATHFIST Arm (pulls back cleanly inside frame -> slams dead right!)
    sh_r = (sh_x + 28, sh_y + 10)
    fist_x = E.lerp(sh_x + 34, sh_x + 98, lunge) - windup * 52.0
    fist_y = E.lerp(sh_y + 24, sh_y + 14, lunge) + windup * 20.0
    el_r = (E.lerp(sh_x + 18, sh_x + 62, lunge) - windup * 32.0, E.lerp(sh_y + 34, sh_y + 18, lunge) + windup * 16.0)
    wr_r = (fist_x, fist_y)

    dr.ellipse((sh_r[0] - 15, sh_r[1] - 14, sh_r[0] + 15, sh_r[1] + 14), fill=rgba(skin_hi))
    draw_tapered_limb(dr, sh_r, el_r, 14, 12, skin, shade=skin_sh, hi=skin_hi, bulge=0.16)
    draw_tapered_limb(dr, el_r, wr_r, 12, 10, skin, shade=skin_sh, hi=skin_hi, bulge=0.16)
    # Black fingerless karate glove + bright white wrist strap
    dr.ellipse((wr_r[0] - 14, wr_r[1] - 13, wr_r[0] + 16, wr_r[1] + 13), fill=rgba(black))
    dr.ellipse((wr_r[0] - 2, wr_r[1] - 9, wr_r[0] + 14, wr_r[1] + 9), fill=rgba(black_hi))
    dr.line([(wr_r[0] - 11, wr_r[1] - 10), (wr_r[0] - 11, wr_r[1] + 10)], fill=rgba(white), width=4)

    img = apply_rim_light(
        img,
        left_color=(220, 48, 62),
        right_color=E.lerp_rgb((255, 198, 72), (255, 250, 210), blast),
        top_color=(255, 232, 138),
        px=3,
    )
    return img, (px_to_cx(fist_x + 12), py_to_cy(fist_y))


def _draw_deathfist_fireball(c: E.AsciiCanvas, apex_x: float, apex_y: float, progress: float, f: int) -> None:
    """
    GIGANTIC roaring orange/gold/white Phoenix Smasher shockwave fireball cone
    blasting all the way across the right screen edge!
    """
    img, dr = new_layer()
    ax, ay = cx_to_px(apex_x), cy_to_py(apex_y)
    # Full horizontal sweep reaching right edge of canvas!
    max_reach = max(120.0, W_PX - ax + 18.0)
    reach = E.lerp(max_reach * 0.55, max_reach, ease_out(min(1.0, progress * 1.15)))
    spread = E.lerp(56.0, 122.0, ease_out(progress))

    def cone_poly(r_mul: float, s_mul: float, jit: float) -> list[Pt]:
        pts: list[Pt] = [(ax, ay - 6)]
        for i in range(1, 8):
            t = i / 7.0
            xx = ax + reach * r_mul * t
            wob = math.sin(f * 1.8 + i * 1.45) * jit * (0.4 + 0.6 * t)
            pts.append((xx, ay - spread * s_mul * (t ** 0.78) + wob))
        pts.append((ax + reach * r_mul * 1.05, ay))
        for i in range(7, 0, -1):
            t = i / 7.0
            xx = ax + reach * r_mul * t
            wob = math.cos(f * 1.6 + i * 1.35) * jit * (0.4 + 0.6 * t)
            pts.append((xx, ay + spread * s_mul * (t ** 0.78) + wob))
        pts.append((ax, ay + 6))
        return pts

    # Rich crimson outer -> roaring orange -> bright gold -> tight white-hot core near fist
    dr.polygon(cone_poly(1.04, 1.06, 20.0), fill=rgba((214, 34, 24), 232))
    dr.polygon(cone_poly(0.98, 0.80, 16.0), fill=rgba((255, 118, 22), 245))
    dr.polygon(cone_poly(0.72, 0.54, 10.0), fill=rgba((255, 208, 56), 255))
    dr.polygon(cone_poly(0.32, 0.28, 4.0), fill=rgba((255, 252, 232), 255))

    # 3 bold curved crescent shockwave arcs blasting forward
    for off, rw, col_a in ((0.28, 9, (255, 244, 198)), (0.58, 8, (255, 196, 86)), (0.88, 7, (255, 134, 52))):
        rx = ax + reach * off
        ry_span = spread * (0.40 + 0.64 * off)
        dr.arc((rx - 28, ay - ry_span, rx + 28, ay + ry_span), start=-74, end=74, fill=rgba(col_a, 240), width=rw)

    c.add_glow_radial(apex_x + 4, apex_y, 13.0, (255, 240, 180), strength=0.68, tint_bg=0.22)
    c.add_glow_segment(apex_x + 2, apex_y, min(102, apex_x + px_to_cx(reach)), apex_y, 14.0, E.PAL["orange"], strength=0.48, tint_bg=0.22)
    c.composite_raster_ascii(
        img,
        ramp=E.RAMP_SIMPLE,
        edge_chars=True,
        edge_thresh=0.18,
        glow_thresh=0.52,
        glow_scale=0.62,
        bg_mix=0.40,
    )

    # Streaking white-hot embers & plasma tongues shooting right
    rng = random.Random(740 + f)
    for _ in range(30):
        t = rng.uniform(0.10, 1.0)
        ex = apex_x + px_to_cx(reach * t)
        ey = apex_y + rng.uniform(-1, 1) * py_to_cy(spread * (t ** 0.78) * 1.12)
        if 2 <= ex < COLS - 1 and 2 <= ey < ROWS - 2:
            col = rng.choice([(255, 255, 230), E.PAL["gold"], E.PAL["orange"]])
            c.set_cell(int(round(ex)), int(round(ey)), rng.choice([">", "*", "#", "-"]), col, glow=0.85)


def build_paul_deathfist() -> dict:
    piece_id = "07_paul_deathfist"
    title = "Paul Phoenix — Burning Deathfist"
    desc = (
        "Paul Phoenix winds up under his towering blonde flat-top, igniting his "
        "black-gloved fist before slamming a catastrophic Phoenix Smasher fireball "
        "cone across the screen with hit-stop freeze and SMASH!/K.O.! sparks."
    )
    n_frames = 32
    frames: list[Image.Image] = []
    durs: list[int] = []
    key_canvas: E.AsciiCanvas | None = None

    for f in range(n_frames):
        # 0..5 stance | 6..11 windup sparks | 12..14 explosive lunge | 15 SMASH! | 16..19 K.O.! hit-stop | 20..26 smoke settle | 27..31 recovery
        blast = 0.0
        fire_prog = 0.0
        smoke = 0.0
        shake_x = 0
        shake_y = 0
        if f < 6:
            cx_px = cx_to_px(31)
            lunge = 0.0
            windup = 0.08 * math.sin(f * 0.9)
            dur = 80
        elif f < 12:
            t = ease_out((f - 6) / 5.0)
            cx_px = cx_to_px(31 - 2 * t)
            lunge = 0.0
            windup = t
            dur = 72
        elif f < 15:
            t = ease_out((f - 12) / 2.0)
            cx_px = cx_to_px(E.lerp(29, 34, t))
            lunge = t
            windup = 1.0 - t
            blast = 0.25 * t
            dur = 48
        elif f < 20:
            # HIT-STOP FREEZE peak at frame 16 (180ms, chromatic=3!)
            cx_px = cx_to_px(34)
            lunge = 1.0
            windup = 0.0
            blast = 1.0
            fire_prog = E.lerp(0.66, 1.0, (f - 15) / 4.0)
            shake_x = 2 if f in (15, 17) else (-1 if f == 16 else 0)
            shake_y = -1 if f == 16 else 0
            dur = 180 if f == 16 else (95 if f in (15, 17, 18) else 75)
        elif f < 27:
            t = (f - 20) / 6.0
            cx_px = cx_to_px(34 - 2 * t)
            lunge = E.lerp(1.0, 0.55, t)
            windup = 0.0
            blast = (1.0 - t) * 0.62
            smoke = 1.0 - 0.35 * t
            dur = 68
        else:
            t = ease_in_out((f - 27) / 4.0)
            cx_px = cx_to_px(E.lerp(32, 31, t))
            lunge = E.lerp(0.55, 0.0, t)
            windup = 0.0
            smoke = (1.0 - t) * 0.45
            dur = 78

        c = E.AsciiCanvas(COLS, ROWS, bg=E.PAL["void"], aspect=ASP)
        _draw_paul_arena_bg(c, f, blast, shake_x)

        img, fist = _draw_paul_figure(cx_px, lunge, windup, blast, f)

        # Wind-up swirling amber spark vortex on knuckles BEFORE punch!
        if windup > 0.25 and blast == 0.0:
            c.add_glow_radial(fist[0], fist[1], 7.0 + windup * 6.0, E.PAL["amber"], strength=0.85 * windup, tint_bg=0.26)
            for i in range(6):
                ang = f * 1.15 + i * (math.pi / 3.0)
                rx = fist[0] + math.cos(ang) * (4.0 + windup * 5.0)
                ry = fist[1] + math.sin(ang) * (4.0 + windup * 5.0) / ASP
                c.set_cell(int(round(rx)), int(round(ry)), "*" if i % 2 == 0 else "+", (255, 240, 150), glow=0.95)

        # Composite Paul
        c.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.20,
            glow_thresh=0.58,
            glow_scale=0.72,
            bg_mix=0.32,
            x_off=shake_x,
            y_off=shake_y,
        )

        # Gigantic roaring Deathfist fireball cone!
        if fire_prog > 0.0:
            _draw_deathfist_fireball(c, fist[0] + shake_x - 1, fist[1] + shake_y, fire_prog, f)
            draw_starburst(c, fist[0] + shake_x, fist[1] + shake_y, 7.5, (255, 255, 240), E.PAL["gold"], rays=10, phase=f * 0.4, glow=0.95)

        # Impact flash banners: SMASH! (f15) -> K.O.! (f16..18)
        if f == 15:
            c.fill_rect(58, 1, 98, 7, " ", bg=(22, 8, 10))
            c.draw_big_text("SMASH!", cx=78, y0=2, fill_ch="#", fg=(255, 255, 232), fg_bottom=E.PAL["amber"], shadow_fg=E.PAL["blood_dark"], glow=0.85, scale_x=1, scale_y=1)
        elif f in (16, 17, 18):
            c.fill_rect(61, 1, 95, 7, " ", bg=(22, 8, 10))
            c.draw_big_text("K.O.!", cx=78, y0=2, fill_ch="#", fg=(255, 255, 240), fg_bottom=E.PAL["orange"], shadow_fg=E.PAL["blood"], glow=0.92, scale_x=1, scale_y=1)

        # Settling smoke billows & glowing embers
        if smoke > 0.05:
            s_rng = random.Random(790)
            for i in range(int(26 * smoke)):
                sx = s_rng.uniform(48, 99) + (f - 20) * 1.1
                sy = s_rng.uniform(8, 30) - (f - 20) * 0.45
                if 2 <= sx < COLS - 1 and 2 <= sy < ROWS - 2:
                    ch = ":" if i % 3 == 0 else ("." if i % 3 == 1 else "*")
                    col = E.PAL["amber"] if ch == "*" else (96, 68, 58)
                    c.set_cell(int(sx), int(sy), ch, col, glow=0.7 * smoke if ch == "*" else 0.08)

        put_badge(c, 3, 2, "PAUL PHOENIX // DEATHFIST", E.PAL["gold"], E.PAL["orange"], bg=(20, 8, 12), glow=0.52)

        if f == 16:
            key_canvas = c.copy()

        rendered = E.render_canvas(
            c,
            font_size=FONT_SIZE,
            scanlines=0.12,
            bloom_strength=0.56,
            bloom_radius=6.8,
            chromatic=3 if f == 16 else (2 if f in (15, 17) else 0),
            vignette=0.24,
            grain=0.0,
            frame_seed=f,
            tint_rgb=(255, 200, 120) if f == 16 else None,
            tint_alpha=0.06 if f == 16 else 0.0,
        )
        frames.append(rendered)
        durs.append(dur)

    # Keep peak f16 freeze >= 180ms while calibrating total ~2.5s
    scale = 2500.0 / sum(durs)
    durs = [max(40, int(round(d * scale))) for d in durs]
    durs[16] = 180
    assert key_canvas is not None
    return E.export_piece(
        ROOT, piece_id, title, CATEGORY, desc, frames, key_canvas,
        durations_ms=durs, colors=COLORS,
        tags=("paul", "deathfist", "phoenix", "fireball", "ko", "tekken"),
    )


# ===========================================================================
# PIECE 8 — HWOARANG — FLAMING SKY ROCKET
# ===========================================================================
def _draw_seoul_rooftop_bg(c: E.AsciiCanvas, f: int, apex: float) -> None:
    """Twilight neon Seoul rooftop skyline with glowing pink/cyan signs & wet reflections."""
    c.fill_gradient_v((8, 6, 22), (38, 16, 52), 0, 22)
    c.fill_gradient_v((48, 18, 58), (18, 14, 34), 22, 29)
    c.fill_gradient_v((16, 14, 32), (8, 6, 18), 29, 38)
    c.add_stars(f, count=30, color=(190, 210, 255), max_y=13, seed=808)

    # Silhouetted Seoul towers with twinkling windows
    towers = [
        (0, 12, 14), (11, 22, 18), (22, 34, 15), (35, 48, 12),
        (50, 62, 16), (63, 76, 11), (77, 90, 15), (90, 103, 17),
    ]
    wrng = random.Random(818)
    for tx0, tx1, ty in towers:
        c.fill_rect(tx0, ty, tx1, 28, " ", (20, 18, 38), bg=(16, 12, 30))
        c.draw_line(tx0, ty, tx1, ty, (52, 46, 86), ch="_")
        for wy in range(ty + 2, 27, 2):
            for wx in range(tx0 + 2, tx1 - 1, 3):
                if wrng.random() < 0.42:
                    wcol = wrng.choice([(255, 198, 102), E.PAL["cyan_soft"], E.PAL["pink_soft"]])
                    c.set_cell(wx, wy, ".", wcol, glow=0.22)
    # Iconic Namsan-inspired spire tower silhouette right-of-center
    c.draw_line(69, 4, 69, 11, (148, 120, 182), ch="|")
    c.put_text_center(7, "<==>", (255, 72, 180), cx=69, glow=0.55)
    blink_col = (255, 48, 68) if (f // 3) % 2 == 0 else (92, 16, 28)
    c.set_cell(69, 3, "*", blink_col, glow=0.85 if (f // 3) % 2 == 0 else 0.1)

    # Glowing pink & cyan Seoul neon rooftop signage!
    # Left vertical magenta sign
    c.draw_box(5, 10, 9, 24, E.PAL["magenta"], bg=(28, 8, 28), glow=0.65)
    for i, ch in enumerate("SEOUL"):
        c.set_cell(7, 12 + i * 2, ch, (255, 200, 232), glow=0.85)
    c.add_glow_segment(7, 11, 7, 24, 5.5, E.PAL["magenta"], strength=0.45, tint_bg=0.22)

    # Right neon cyan billboard
    c.draw_box(81, 13, 96, 17, E.PAL["cyan"], bg=(6, 22, 34), glow=0.65)
    c.put_text_center(15, "TKD // KR", (200, 255, 255), cx=88, glow=0.85)
    c.add_glow_radial(88, 15, 9.0, E.PAL["cyan"], strength=0.48, tint_bg=0.22)

    # Secondary pink horizontal sign moved cleanly away from Hwoarang's aerial leap
    c.draw_box(12, 18, 21, 20, E.PAL["hot_pink"], bg=(26, 8, 28), glow=0.50)
    c.put_text(14, 19, "DOJO", (255, 224, 240), glow=0.68)

    # Rooftop concrete parapet railing & wet neon puddle reflections
    for x in range(0, COLS):
        c.set_cell(x, 28, "=" if x % 2 == 0 else "-", (92, 86, 128), glow=0.18)
        if x % 6 == 0:
            c.set_cell(x, 29, "|", (68, 62, 102))
    # Wet floor pink/cyan reflections (stable cadence trims GIF size!)
    c.add_glow_radial(10, 34, 11.0, E.PAL["magenta"], strength=0.24, tint_bg=0.20)
    c.add_glow_radial(86, 34, 12.0, E.PAL["cyan"], strength=0.24, tint_bg=0.20)
    for x in range(4, 100):
        if (x + (f // 2)) % 10 == 0:
            col = E.PAL["cyan"] if x > 50 else E.PAL["magenta"]
            c.set_cell(x, 33 + (x % 3), "-", E.scale_rgb(col, 0.55), glow=0.20)


def _draw_hwoarang_figure(
    cx_px: float,
    hip_y: float,
    kick_t: float,
    tilt_deg: float,
    bounce: float,
    f: int,
) -> tuple[Image.Image, Pt]:
    """
    Paint lore-accurate Hwoarang:
    vibrant orange-red spiky hair, crisp white Taekwondo dobok with black V-neck trim,
    flowing black belt AND vivid red & blue sash tails!
    Returns (RGBA image, kicking_foot_cell).
    """
    img, dr = new_layer()
    pivot = (cx_px, hip_y)

    # Palette
    hair = (255, 86, 32)
    hair_hi = (255, 178, 64)
    hair_sh = (176, 32, 22)
    dobok = (236, 244, 255)
    dobok_sh = (158, 178, 214)
    dobok_hi = (255, 255, 255)
    skin = (232, 178, 146)
    skin_hi = (252, 208, 176)
    black = (34, 38, 52)
    sash_red = (255, 44, 68)
    sash_blue = (44, 142, 255)

    def rp(p: Pt) -> Pt:
        return rot_pt(p, pivot, tilt_deg)

    # Local body joints relative to hip pivot
    sh_c = rp((cx_px, hip_y - 54.0 + bounce * 2.0))
    head_c = rp((cx_px + 2.0, hip_y - 78.0 + bounce * 2.0))

    # Support leg: athletic bent TKD stance -> tucked cleanly mid-air!
    if kick_t < 0.25:
        sup_kn = rp((cx_px - 22.0, hip_y + 34.0))
        sup_ft = rp((cx_px - 26.0, hip_y + 70.0))
        k_kn = rp((cx_px + 24.0, hip_y + 32.0))
        k_ft = rp((cx_px + 30.0, hip_y + 70.0))
    else:
        sup_kn = rp((cx_px - 20.0, hip_y + 26.0))
        sup_ft = rp((cx_px - 6.0, hip_y + 52.0))
        # Diagonal Sky Rocket high kick soaring cleanly up-right away from head/torso!
        k_ang = E.lerp(52.0, -44.0, kick_t)
        k_rad = math.radians(k_ang)
        k_kn = (cx_px + math.cos(k_rad) * 48.0, hip_y + math.sin(k_rad) * 48.0)
        k_ft = (cx_px + math.cos(k_rad) * 102.0, hip_y + math.sin(k_rad) * 102.0)

    # 1. Flowing BLACK BELT + VIVID RED & BLUE SASH TAILS whipping boldly left!
    wave = math.sin(f * 0.65) * 9.0 + kick_t * 20.0
    r_tail = [pivot, rp((cx_px - 46, hip_y + 0 - wave * 0.25)), rp((cx_px - 98, hip_y + 12 + kick_t * 14))]
    bl_tail = [pivot, rp((cx_px - 44, hip_y + 22 + wave * 0.30)), rp((cx_px - 94, hip_y + 42 + kick_t * 18))]
    b_tail = [pivot, rp((cx_px - 38, hip_y + 11 + wave * 0.2)), rp((cx_px - 80, hip_y + 26 + wave * 0.5))]
    draw_ribbon(dr, r_tail, 7.5, 3.2, sash_red, hi=(255, 148, 158))
    draw_ribbon(dr, bl_tail, 7.5, 3.2, sash_blue, hi=(136, 212, 255))
    draw_ribbon(dr, b_tail, 5.5, 2.5, black, hi=(106, 118, 142))

    # 2. Loose crisp white Taekwondo dobok pants!
    draw_tapered_limb(dr, pivot, sup_kn, 17, 15, dobok, shade=dobok_sh, hi=dobok_hi)
    draw_tapered_limb(dr, sup_kn, sup_ft, 15, 12, dobok, shade=dobok_sh, hi=dobok_hi)
    dr.ellipse((sup_ft[0] - 8, sup_ft[1] - 6, sup_ft[0] + 10, sup_ft[1] + 6), fill=rgba(skin))

    draw_tapered_limb(dr, pivot, k_kn, 18, 15, dobok, shade=dobok_sh, hi=dobok_hi)
    draw_tapered_limb(dr, k_kn, k_ft, 15, 11, dobok, shade=dobok_sh, hi=dobok_hi)
    # Kicking foot + black ankle wrap
    dr.ellipse((k_ft[0] - 11, k_ft[1] - 8, k_ft[0] + 11, k_ft[1] + 8), fill=rgba(skin_hi))
    dr.ellipse((k_ft[0] - 6, k_ft[1] - 6, k_ft[0] + 6, k_ft[1] + 6), fill=rgba(black))

    # 3. White Taekwondo Dobok Jacket + Iconic BLACK V-NECK Trim!
    jacket = [
        rp((cx_px - 26, hip_y - 54)),
        rp((cx_px + 26, hip_y - 54)),
        rp((cx_px + 20, hip_y + 4)),
        rp((cx_px - 20, hip_y + 4)),
    ]
    dr.polygon(jacket, fill=rgba(dobok))
    dr.polygon([rp((cx_px - 26, hip_y - 54)), rp((cx_px - 6, hip_y - 54)), rp((cx_px - 8, hip_y + 4)), rp((cx_px - 20, hip_y + 4))], fill=rgba(dobok_sh))
    # Black V-neck collar trim
    dr.polygon([rp((cx_px - 10, hip_y - 54)), rp((cx_px + 12, hip_y - 54)), rp((cx_px + 2, hip_y - 26))], fill=rgba(skin))
    dr.line([rp((cx_px - 12, hip_y - 54)), rp((cx_px + 2, hip_y - 24)), rp((cx_px + 14, hip_y - 54))], fill=rgba(black), width=5)
    # Black belt waist band + red/blue knot accents
    dr.line([rp((cx_px - 22, hip_y)), rp((cx_px + 22, hip_y))], fill=rgba(black), width=10)
    dr.ellipse((pivot[0] - 7, pivot[1] - 7, pivot[0] + 7, pivot[1] + 7), fill=rgba(black))

    # 4. Crisp TKD Guard Arms
    sh_l = rp((cx_px - 22, hip_y - 46))
    el_l = rp((cx_px - 42, hip_y - 20 - kick_t * 14))
    wr_l = rp((cx_px - 26, hip_y - 6 - kick_t * 28))
    sh_r = rp((cx_px + 22, hip_y - 46))
    el_r = rp((cx_px + 42, hip_y - 22 + kick_t * 16))
    wr_r = rp((cx_px + 34, hip_y - 42 + kick_t * 36))
    for sh, el, wr in ((sh_l, el_l, wr_l), (sh_r, el_r, wr_r)):
        draw_tapered_limb(dr, sh, el, 11, 9, dobok, shade=dobok_sh, hi=dobok_hi)
        draw_tapered_limb(dr, el, wr, 9, 7, dobok_sh, hi=dobok_hi)
        dr.ellipse((wr[0] - 7, wr[1] - 7, wr[0] + 7, wr[1] + 7), fill=rgba(skin))

    # 5. Head + Vibrant ORANGE-RED SPIKY HAIR!
    dr.ellipse((head_c[0] - 15, head_c[1] - 15, head_c[0] + 15, head_c[1] + 15), fill=rgba(skin))
    dr.ellipse((head_c[0] + 4, head_c[1] - 4, head_c[0] + 11, head_c[1] + 2), fill=rgba((255, 255, 255)))
    # Wild iconic orange-red spikes sweeping back & upward!
    spikes = [
        [rp((cx_px - 14, hip_y - 84)), rp((cx_px - 36, hip_y - 98)), rp((cx_px - 8, hip_y - 94))],
        [rp((cx_px - 8, hip_y - 90)), rp((cx_px - 26, hip_y - 116)), rp((cx_px + 2, hip_y - 96))],
        [rp((cx_px - 2, hip_y - 92)), rp((cx_px - 4, hip_y - 122)), rp((cx_px + 12, hip_y - 94))],
        [rp((cx_px + 4, hip_y - 92)), rp((cx_px + 22, hip_y - 114)), rp((cx_px + 18, hip_y - 88))],
        [rp((cx_px + 10, hip_y - 88)), rp((cx_px + 30, hip_y - 96)), rp((cx_px + 14, hip_y - 78))],
    ]
    for idx, sp in enumerate(spikes):
        dr.polygon(sp, fill=rgba(hair if idx % 2 == 0 else hair_sh))
        dr.line([sp[0], sp[1]], fill=rgba(hair_hi), width=3)
    dr.ellipse((head_c[0] - 14, head_c[1] - 18, head_c[0] + 14, head_c[1] - 2), fill=rgba(hair))

    img = apply_rim_light(img, left_color=E.PAL["magenta"], right_color=E.PAL["cyan"], top_color=E.PAL["gold"], px=3)
    return img, (px_to_cx(k_ft[0]), py_to_cy(k_ft[1]))


def build_hwoarang_sky_rocket() -> dict:
    piece_id = "08_hwoarang_sky_rocket"
    title = "Hwoarang — Flaming Sky Rocket"
    desc = (
        "Against a neon twilight Seoul rooftop, Hwoarang springs from his bouncing "
        "Taekwondo stance into a blazing aerial flaming crescent Sky Rocket kick "
        "with orange-gold-cyan trails, apex HIT! sparks, and acrobatic landing."
    )
    n_frames = 32
    frames: list[Image.Image] = []
    durs: list[int] = []
    key_canvas: E.AsciiCanvas | None = None

    for f in range(n_frames):
        # 0..7 bouncing TKD stance | 8..10 coil | 11..15 launch | 16..19 apex HIT! | 20..25 descent flip | 26..31 landing bounce
        trail_prog = 0.0
        trail_tail = 0.0
        apex_hit = 0.0
        if f < 8:
            bounce = math.sin(f * 2.0 * math.pi / 4.0)
            cx_px = cx_to_px(36)
            hip_y = 178.0 + bounce * 6.0
            kick_t = 0.06
            tilt_deg = -4.0
            dur = 78
        elif f < 11:
            t = (f - 8) / 2.0
            bounce = 1.0
            cx_px = cx_to_px(36 - 3 * t)
            hip_y = 178.0 + 18.0 * t
            kick_t = 0.0
            tilt_deg = -14.0 * t
            dur = 70
        elif f < 16:
            t = ease_out((f - 11) / 4.0)
            bounce = 0.0
            cx_px = cx_to_px(E.lerp(34, 46, t))
            hip_y = E.lerp(186.0, 146.0, t)
            kick_t = t
            tilt_deg = E.lerp(-10.0, -26.0, t)
            trail_prog = min(1.0, t * 1.05)
            trail_tail = 0.0
            dur = 52
        elif f < 20:
            # APEX SPARK FLASH + HIT! hit-stop
            p = (f - 16) / 3.0
            bounce = 0.0
            cx_px = cx_to_px(46 + p * 2.0)
            hip_y = 142.0 + p * 6.0
            kick_t = 1.0
            tilt_deg = -28.0 - p * 4.0
            trail_prog = 1.0
            trail_tail = p * 0.25
            apex_hit = 1.0
            dur = 160 if f == 16 else (95 if f == 17 else 68)
        elif f < 26:
            t = ease_in_out((f - 20) / 5.0)
            bounce = 0.0
            cx_px = cx_to_px(E.lerp(48, 40, t))
            hip_y = E.lerp(148.0, 178.0, t)
            kick_t = E.lerp(1.0, 0.06, t)
            tilt_deg = E.lerp(-32.0, -4.0, t)
            trail_prog = 1.0
            trail_tail = E.lerp(0.25, 0.92, t)
            dur = 66
        else:
            t = (f - 26) / 5.0
            bounce = math.sin(t * math.pi * 2.0) * (1.0 - t * 0.5)
            cx_px = cx_to_px(E.lerp(40, 36, ease_out(t)))
            hip_y = 178.0 + bounce * 6.0
            kick_t = 0.06
            tilt_deg = -4.0
            dur = 78

        c = E.AsciiCanvas(COLS, ROWS, bg=E.PAL["void"], aspect=ASP)
        _draw_seoul_rooftop_bg(c, f, apex_hit)

        # Blazing orange-gold-cyan crescent kick-trail sweeping OUTSIDE his kicking arc!
        if trail_prog > trail_tail + 0.04:
            p0, p1, p2 = (38, 31), (78, 25), (65, 8)
            c.add_glow_segment(52, 24, 66, 9, 9.5, E.PAL["orange"], strength=0.35 * (trail_prog - trail_tail), tint_bg=0.14)
            c.draw_bezier_slash(
                p0, p1, p2,
                color_outer=E.PAL["orange"],
                color_core=(255, 246, 178),
                max_width=2.6,
                progress=trail_prog,
                tail=trail_tail,
                glow=0.72,
                samples=140,
            )
            # Inner electric cyan streak hugging the arc!
            c.draw_bezier_slash(
                (41, 30), (73, 23), (64, 9),
                color_outer=E.PAL["cyan"],
                color_core=(240, 255, 255),
                max_width=1.2,
                progress=trail_prog,
                tail=max(0.0, trail_tail - 0.08),
                glow=0.78,
                samples=120,
            )

        img, k_foot = _draw_hwoarang_figure(cx_px, hip_y, kick_t, tilt_deg, bounce, f)
        shake_x = 1 if f == 16 else (-1 if f == 17 else 0)
        c.composite_raster_ascii(
            img,
            ramp=E.RAMP_SIMPLE,
            edge_chars=True,
            edge_thresh=0.22,
            glow_thresh=0.70,
            glow_scale=0.45,
            bg_mix=0.34,
            x_off=shake_x,
        )

        # Fiery flame embers around kicking foot + apex HIT! burst
        if kick_t > 0.35:
            c.add_glow_radial(k_foot[0] + shake_x, k_foot[1], 5.5, E.PAL["orange"], strength=0.58, tint_bg=0.16)
        if apex_hit > 0.0:
            draw_starburst(c, k_foot[0] + shake_x, k_foot[1], 6.5, (255, 255, 240), E.PAL["cyan"], rays=10, phase=f * 0.45, glow=0.82)
            c.fill_rect(68, 2, 95, 8, " ", bg=(14, 8, 26))
            c.draw_big_text("HIT!", cx=82, y0=3, fill_ch="#", fg=(255, 255, 232), fg_bottom=E.PAL["gold"], shadow_fg=E.PAL["magenta"], glow=0.85, scale_x=1, scale_y=1)

        # Landing dust ripple
        if f in (25, 26, 27):
            rad = (f - 24) * 3.5
            c.put_text_center(32, "(" + " " * int(rad) + ")", E.PAL["cyan_soft"], cx=39, glow=0.45)

        put_badge(c, 3, 2, "HWOARANG // SKY ROCKET", E.PAL["orange"], E.PAL["cyan"], bg=(14, 8, 26), glow=0.52)

        if f == 16:
            key_canvas = c.copy()

        rendered = E.render_canvas(
            c,
            font_size=FONT_SIZE,
            scanlines=0.12,
            bloom_strength=0.52,
            bloom_radius=6.6,
            chromatic=2 if f == 16 else 0,
            vignette=0.24,
            grain=0.0,
            frame_seed=f,
            tint_rgb=E.PAL["cyan"] if f == 16 else None,
            tint_alpha=0.04 if f == 16 else 0.0,
        )
        frames.append(rendered)
        durs.append(dur)

    scale = 2500.0 / sum(durs)
    durs = [max(40, int(round(d * scale))) for d in durs]
    durs[16] = 160
    assert key_canvas is not None
    return E.export_piece(
        ROOT, piece_id, title, CATEGORY, desc, frames, key_canvas,
        durations_ms=durs, colors=COLORS,
        tags=("hwoarang", "taekwondo", "sky-rocket", "kick", "seoul", "tekken"),
    )


# ===========================================================================
# QA Strip Generator (4 rows x 3 keyframes per piece)
# ===========================================================================
def build_qa_strip(specs: Sequence[tuple[str, Sequence[int]]], out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tw, th = 416, 285  # half-res crisp view per tile (1248 x 1140 total + headers)
    pad = 10
    hdr = 24
    grid_w = 3 * tw + 4 * pad
    grid_h = len(specs) * (th + hdr + pad) + pad
    sheet = Image.new("RGB", (grid_w, grid_h), (12, 12, 20))
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 15)
    except OSError:
        font = ImageFont.load_default()

    for row_i, (piece_id, picks) in enumerate(specs):
        gif_path = os.path.join(ROOT, "gifs", f"{piece_id}.gif")
        im = Image.open(gif_path)
        y0 = pad + row_i * (th + hdr + pad)
        dr.text((pad, y0 + 4), f"{piece_id}  (frames: {picks})", fill=(255, 224, 128), font=font)
        for col_i, fidx in enumerate(picks):
            im.seek(fidx)
            tile = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            x0 = pad + col_i * (tw + pad)
            sheet.paste(tile, (x0, y0 + hdr))
            dr.rectangle((x0, y0 + hdr, x0 + tw - 1, y0 + hdr + th - 1), outline=(72, 84, 118), width=1)
            dr.text((x0 + 6, y0 + hdr + 4), f"f{fidx:02d}", fill=(255, 255, 255), font=font)

    sheet.save(out_path)
    print(f"QA strip saved -> {out_path} ({sheet.width}x{sheet.height})")


def main() -> None:
    builders: list[Callable[[], dict]] = [
        build_king_jaguar_pose,
        build_yoshimitsu_manji,
        build_paul_deathfist,
        build_hwoarang_sky_rocket,
    ]
    print("=== Building Tekken Pack 2 (Iconic Fighters) ===")
    results = []
    for fn in builders:
        meta = fn()
        results.append(meta)
        print(
            f"  [OK] {meta['id']} | {meta['frames']}f | {meta['duration_total_ms']}ms "
            f"| {meta['width']}x{meta['height']} | {meta['size_kb']} KB"
        )

    qa_path = os.path.join(ROOT, "_qa", "tk_pack_02.png")
    build_qa_strip(
        [
            ("05_king_jaguar_pose", (3, 17, 25)),
            ("06_yoshimitsu_manji", (4, 15, 25)),
            ("07_paul_deathfist", (9, 16, 22)),
            ("08_hwoarang_sky_rocket", (4, 16, 22)),
        ],
        qa_path,
    )


if __name__ == "__main__":
    main()
