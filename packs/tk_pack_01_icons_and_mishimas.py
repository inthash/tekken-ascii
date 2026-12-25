"""
Tekken ASCII Pack 1: Icons & Mishimas (v2 refined)
--------------------------------------------------
Exports 4 arcade-grade electric Tekken ASCII GIFs into d:\\New\\tekken_ascii:
  01_tekken_title      - TEKKEN — Electric Arcade Title (32f, ~2.8s)
  02_kazuya_ewgf       - Kazuya Mishima — EWGF (32f, ~2.5s)
  03_jin_kazama_laser  - Jin Kazama — Devil Form (32f, ~2.7s)
  04_heihachi_headbutt - Heihachi Mishima — Iron Fist Lightning (32f, ~2.6s)
"""
from __future__ import annotations

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = r"d:\New\tekken_ascii"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import engine as E  # noqa: E402

COLS, ROWS = 104, 38
FONT_SIZE = 15
ASP = E.cell_aspect(FONT_SIZE, True)
W_PX = COLS * 4
H_PX = int(round(ROWS * 4 * ASP))  # 416 x 285 square-pixel canvas
CELL_PX_X = W_PX / COLS            # 4.0
CELL_PX_Y = H_PX / ROWS            # 7.5
CATEGORY = "Mishimas & Icons"
COLORS = 160

# Tekken Electric Stadium Palette
TK = {
    "bg_top": (3, 5, 16),
    "bg_mid": (8, 16, 40),
    "bg_bot": (4, 6, 18),
    "navy_deep": (6, 10, 26),
    "navy_mid": (16, 30, 68),
    "navy_light": (34, 58, 114),
    "elec_white": (244, 252, 255),
    "elec_cyan": (30, 224, 255),
    "elec_blue": (32, 138, 255),
    "elec_deep": (14, 62, 168),
    "arc_mag": (255, 58, 198),
    "arc_violet": (168, 62, 255),
    "gold_hi": (255, 240, 148),
    "gold": (255, 204, 48),
    "amber": (255, 132, 24),
    "crimson": (245, 32, 62),
    "red_hot": (255, 72, 86),
    "red_dark": (118, 12, 32),
    "devil_bg": (14, 4, 18),
    "devil_violet": (112, 36, 168),
    "skin_hi": (250, 202, 166),
    "skin": (222, 164, 128),
    "skin_mid": (176, 118, 88),
    "skin_dark": (116, 68, 50),
    "scar": (235, 34, 58),
    "scar_hi": (255, 116, 128),
    "gi_white": (240, 244, 255),
    "gi_mid": (176, 190, 218),
    "gi_shade": (108, 124, 162),
    "gi_dark": (38, 48, 82),
    "gi_black": (24, 32, 58),
    "gi_black_mid": (48, 62, 102),
    "gi_black_hi": (84, 108, 164),
    "hair_dark": (22, 26, 44),
    "hair_mid": (48, 60, 96),
    "hair_rim": (118, 178, 248),
    "silver_hi": (246, 250, 255),
    "silver": (200, 212, 234),
    "silver_mid": (128, 142, 174),
    "glove_hi": (255, 96, 86),
    "glove": (222, 32, 42),
    "glove_dark": (132, 16, 26),
    "wing_dark": (24, 18, 36),
    "wing_mid": (50, 34, 72),
    "wing_edge": (122, 68, 184),
    "wing_rim": (178, 96, 232),
    "steel": (84, 102, 140),
    "steel_light": (166, 186, 220),
    "dojo_stone": (44, 50, 70),
    "dojo_hi": (84, 96, 128),
}


def px_to_cell(px: float, py: float) -> tuple[float, float]:
    return px / CELL_PX_X, py / CELL_PX_Y


def new_canvas(bg: E.RGB = TK["bg_top"]) -> E.AsciiCanvas:
    return E.AsciiCanvas(COLS, ROWS, bg=bg, aspect=ASP)


def new_raster() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def smoothstep(t: float) -> float:
    t = E.clamp01(t)
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t: float) -> float:
    t = E.clamp01(t)
    return 1.0 - (1.0 - t) ** 3


# ---------------------------------------------------------------------------
# Shared Procedural Drawing Helpers
# ---------------------------------------------------------------------------
def build_lightning_path(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    segments: int = 12,
    jitter: float = 3.0,
    seed: int = 1,
    taper_ends: bool = True,
) -> list[tuple[float, float]]:
    rng = random.Random(seed)
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy) + 1e-6
    nx, ny = -dy / length, (dx / length) / max(0.5, ASP * 0.65)
    pts: list[tuple[float, float]] = [(x0, y0)]
    for i in range(1, segments):
        t = i / segments
        env = math.sin(t * math.pi) ** 0.7 if taper_ends else 1.0
        off = rng.uniform(-jitter, jitter) * env
        pts.append((x0 + dx * t + nx * off, y0 + dy * t + ny * off))
    pts.append((x1, y1))
    return pts


def draw_lightning_bolt(
    cv: E.AsciiCanvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    outer_color: E.RGB = TK["elec_cyan"],
    core_color: E.RGB = TK["elec_white"],
    segments: int = 12,
    jitter: float = 2.6,
    glow_radius: float = 3.4,
    glow_strength: float = 0.52,
    branches: int = 2,
    seed: int = 1,
    branch_scale: float = 0.40,
    bold_outer: bool = False,
) -> list[tuple[float, float]]:
    pts = build_lightning_path(x0, y0, x1, y1, segments, jitter, seed)
    rng = random.Random(seed * 73 + 11)

    if glow_radius > 0 and glow_strength > 0:
        for i in range(len(pts) - 1):
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            cv.add_glow_segment(
                ax, ay, bx, by,
                radius=glow_radius,
                color=outer_color,
                strength=glow_strength * 0.48,
                tint_bg=0.10,
            )

    if branches > 0 and len(pts) > 3:
        for b in range(branches):
            idx = rng.randint(1, len(pts) - 2)
            bx0, by0 = pts[idx]
            ang = math.atan2((y1 - y0) * ASP, x1 - x0) + rng.choice([-1, 1]) * rng.uniform(0.45, 1.15)
            blen = math.hypot(x1 - x0, (y1 - y0) * ASP) * branch_scale * rng.uniform(0.50, 0.95)
            bx1 = bx0 + math.cos(ang) * blen
            by1 = by0 + math.sin(ang) * blen / ASP
            bpts = build_lightning_path(bx0, by0, bx1, by1, max(4, segments // 2), jitter * 0.62, seed * 31 + b)
            for i in range(len(bpts) - 1):
                ax, ay = bpts[i]
                cx, cy = bpts[i + 1]
                cv.add_glow_segment(ax, ay, cx, cy, glow_radius * 0.48, outer_color, glow_strength * 0.25, tint_bg=0.04)
                cv.draw_line(ax, ay, cx, cy, E.lerp_rgb(outer_color, core_color, 0.35), glow=0.45, thickness=1)

    if bold_outer:
        for i in range(len(pts) - 1):
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            cv.draw_line(ax, ay, bx, by, outer_color, ch="*", glow=0.52, thickness=1)
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        cv.draw_line(ax, ay, bx, by, core_color, glow=0.80, thickness=1)
        if i % 2 == 1:
            cv.set_cell(int(round(bx)), int(round(by)), "+", outer_color, glow=0.65)
    return pts


def draw_arcade_brackets(cv: E.AsciiCanvas, color: E.RGB, dim_color: E.RGB) -> None:
    for dx in range(6):
        c = color if dx < 3 else dim_color
        ch = "+" if dx == 0 else "="
        cv.set_cell(1 + dx, 0, ch, c, glow=0.22)
        cv.set_cell(COLS - 2 - dx, 0, ch, c, glow=0.22)
        cv.set_cell(1 + dx, ROWS - 1, ch, c, glow=0.22)
        cv.set_cell(COLS - 2 - dx, ROWS - 1, ch, c, glow=0.22)
    for dy in range(1, 3):
        cv.set_cell(1, dy, "|", dim_color, glow=0.18)
        cv.set_cell(COLS - 2, dy, "|", dim_color, glow=0.18)
        cv.set_cell(1, ROWS - 1 - dy, "|", dim_color, glow=0.18)
        cv.set_cell(COLS - 2, ROWS - 1 - dy, "|", dim_color, glow=0.18)


def draw_floodlight_cone(
    cv: E.AsciiCanvas,
    origin_x: float,
    origin_y: float,
    target_x: float,
    target_y: float,
    half_angle_deg: float,
    color: E.RGB,
    strength: float = 0.34,
) -> None:
    yy, xx = np.mgrid[0:ROWS, 0:COLS].astype(np.float32)
    dx = xx - origin_x
    dy = (yy - origin_y) * ASP
    tx = target_x - origin_x
    ty = (target_y - origin_y) * ASP
    tlen = math.hypot(tx, ty) + 1e-6
    ux, uy = tx / tlen, ty / tlen
    proj = dx * ux + dy * uy
    perp = np.abs(dx * (-uy) + dy * ux)
    max_half = np.maximum(0.8, proj * math.tan(math.radians(half_angle_deg)))
    inside = (proj > 0.4) & (perp < max_half)
    if not np.any(inside):
        return
    edge_falloff = np.clip(1.0 - (perp / max_half) ** 1.5, 0.0, 1.0)
    dist_falloff = np.clip(1.0 - proj / (tlen * 1.15), 0.0, 1.0) ** 0.8
    w = np.zeros_like(proj, dtype=np.float32)
    w[inside] = edge_falloff[inside] * dist_falloff[inside] * strength
    col_arr = np.array(color, dtype=np.float32)[None, None, :]
    cv.bg = np.clip(cv.bg.astype(np.float32) + col_arr * w[:, :, None] * 0.55, 0, 255).astype(np.uint8)
    cv.glow = np.minimum(255.0, cv.glow + col_arr * w[:, :, None] * 0.25)
    slope = tx / max(1.0, target_y - origin_y)
    ch = "\\" if slope > 0.2 else ("/" if slope < -0.2 else "|")
    for y in range(2, ROWS - 11):
        for x in range(2, COLS - 2):
            if w[y, x] > 0.14 and (x + y) % 5 == 0 and cv.chars[y, x] == 32:
                cv.set_cell(x, y, ch if w[y, x] > 0.23 else ".", E.scale_rgb(color, float(w[y, x]) * 1.35), glow=0.08)


def draw_perspective_arena_grid(
    cv: E.AsciiCanvas,
    horizon_y: int,
    line_color: E.RGB,
    pulse: float = 1.0,
) -> None:
    cx = COLS / 2.0
    col_d = E.scale_rgb(line_color, 0.72 * pulse)
    for x in range(COLS):
        cv.set_cell(x, horizon_y, "-", E.scale_rgb(line_color, 0.82 * pulse), glow=0.18 * pulse)
    for off in (1, 2, 4, 6, 9):
        ry = horizon_y + off
        if ry < ROWS:
            fade = (0.35 + 0.65 * (off / 9.0)) * pulse
            cc = E.scale_rgb(line_color, min(1.0, fade * 0.65))
            for x in range(COLS):
                if x % 2 == 0 or off >= 4:
                    cv.set_cell(x, ry, "-" if off < 6 else "=", cc, glow=0.10 * fade)
    for k in range(-6, 7):
        bx = cx + k * 14.5
        tx = cx + k * 4.2
        steps = ROWS - horizon_y
        for s in range(1, steps):
            t = s / max(1, steps - 1)
            x = int(round(E.lerp(tx, bx, t)))
            y = horizon_y + s
            if 0 <= x < COLS and 0 <= y < ROWS:
                ch = "|" if k == 0 else ("/" if k < 0 else "\\")
                cv.set_cell(x, y, ch, E.scale_rgb(col_d, 0.45 + 0.55 * t), glow=0.10 * pulse * t)


def draw_big_text_styled(
    cv: E.AsciiCanvas,
    text: str,
    cx: int,
    y0: int,
    fg_top: E.RGB,
    fg_bot: E.RGB,
    bevel_fg: E.RGB,
    shadow_fg: E.RGB,
    scale_x: int = 2,
    scale_y: int = 2,
    spacing: int = 2,
    fill_ch: str = "#",
    glint_x: float | None = None,
    glow: float = 0.55,
) -> tuple[int, int, int, int]:
    """Use engine draw_big_text with crisp 3D drop shadow, cyan bevel, and metallic glint."""
    text_u = text.upper()
    gw = 5 * scale_x
    total_w = len(text_u) * (gw + spacing) - spacing
    start_x = cx - total_w // 2

    cv.draw_big_text(
        text_u, cx + 2, y0 + 2, fill_ch="%",
        fg=shadow_fg, fg_bottom=E.scale_rgb(shadow_fg, 0.65),
        shadow_fg=None, glow=0.12,
        scale_x=scale_x, scale_y=scale_y, spacing=spacing,
    )
    cv.draw_big_text(
        text_u, cx + 1, y0 + 1, fill_ch="=",
        fg=bevel_fg, fg_bottom=E.scale_rgb(bevel_fg, 0.72),
        shadow_fg=None, glow=0.35,
        scale_x=scale_x, scale_y=scale_y, spacing=spacing,
    )
    bbox = cv.draw_big_text(
        text_u, cx, y0, fill_ch=fill_ch,
        fg=fg_top, fg_bottom=fg_bot,
        shadow_fg=None, glow=glow,
        scale_x=scale_x, scale_y=scale_y, spacing=spacing,
    )
    cur_x = start_x
    for ch in text_u:
        glyph = E.BIG_FONT_5X5.get(ch, E.BIG_FONT_5X5[" "])
        for r, row in enumerate(glyph):
            for c, px in enumerate(row):
                if px != "#":
                    continue
                for sy in range(scale_y):
                    yy = y0 + r * scale_y + sy
                    for sx in range(scale_x):
                        xx = cur_x + c * scale_x + sx
                        if not cv.in_bounds(xx, yy):
                            continue
                        if r == 0 and sy == 0:
                            cv.set_cell(xx, yy, fill_ch, TK["elec_white"], glow=glow + 0.12)
                        elif r == 2 and sy == scale_y - 1:
                            cv.set_cell(xx, yy, "=", E.lerp_rgb(fg_bot, TK["amber"], 0.45), glow=glow * 0.75)
                        if glint_x is not None:
                            diag = xx + (yy - y0) * 1.15
                            dist = abs(diag - glint_x)
                            if dist < 3.4:
                                shine = 1.0 - dist / 3.4
                                cv.set_cell(
                                    xx, yy,
                                    "@" if shine > 0.6 else "#",
                                    E.lerp_rgb(TK["gold_hi"], TK["elec_white"], shine),
                                    glow=0.72,
                                )
        cur_x += gw + spacing
    return bbox


def draw_sparks(
    cv: E.AsciiCanvas,
    cx: float,
    cy: float,
    t_local: float,
    count: int = 16,
    speed: float = 18.0,
    color_a: E.RGB = TK["elec_white"],
    color_b: E.RGB = TK["elec_cyan"],
    seed: int = 1,
    up_bias: float = 0.0,
    gravity: float = 6.0,
) -> None:
    if t_local <= 0.0:
        return
    rng = random.Random(seed)
    for _ in range(count):
        ang = rng.uniform(0, math.tau)
        sp = speed * rng.uniform(0.45, 1.25)
        vx = math.cos(ang) * sp
        vy = (math.sin(ang) * sp - up_bias) / ASP
        life = rng.uniform(0.45, 1.0)
        if t_local > life:
            continue
        u = t_local / life
        x = cx + vx * t_local
        y = cy + vy * t_local + 0.5 * (gravity / ASP) * t_local * t_local
        fade = (1.0 - u) ** 0.8
        col = E.lerp_rgb(color_a, color_b, u)
        ch = "*" if fade > 0.65 else ("+" if fade > 0.4 else ".")
        cv.set_cell(int(round(x)), int(round(y)), ch, E.scale_rgb(col, fade * 1.1), glow=0.55 * fade)


def draw_floor_ellipse(
    cv: E.AsciiCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color: E.RGB,
    ch: str = "-",
    glow: float = 0.35,
    thickness: float = 0.16,
) -> None:
    if rx < 1.0 or ry < 0.3:
        return
    x0 = max(0, int(cx - rx - 1))
    x1 = min(COLS - 1, int(cx + rx + 1))
    y0 = max(0, int(cy - ry - 1))
    y1 = min(ROWS - 1, int(cy + ry + 1))
    for y in range(y0, y1 + 1):
        ny = (y - cy) / max(ry, 1e-4)
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(rx, 1e-4)
            d = math.hypot(nx, ny)
            if abs(d - 1.0) <= thickness:
                pick = "=" if abs(nx) < 0.45 else ("/" if nx * ny < 0 else "\\")
                cv.set_cell(x, y, pick if ch == "auto" else ch, color, glow=glow)


# Clean shaded limb helper (NO heavy double-bright internal outlines!)
def _draw_limb(
    dr: ImageDraw.ImageDraw,
    p0: tuple[float, float],
    p1: tuple[float, float],
    r0: float,
    r1: float,
    fill: E.RGB,
    lit: E.RGB | None = None,
    rim: E.RGB | None = None,
) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy) + 1e-6
    nx, ny = -dy / ln, dx / ln
    poly = [
        (p0[0] + nx * r0, p0[1] + ny * r0),
        (p1[0] + nx * r1, p1[1] + ny * r1),
        (p1[0] - nx * r1, p1[1] - ny * r1),
        (p0[0] - nx * r0, p0[1] - ny * r0),
    ]
    dr.polygon(poly, fill=fill)
    dr.ellipse((p0[0] - r0, p0[1] - r0, p0[0] + r0, p0[1] + r0), fill=fill)
    dr.ellipse((p1[0] - r1, p1[1] - r1, p1[0] + r1, p1[1] + r1), fill=fill)
    if lit is not None:
        dr.polygon([
            (p0[0] + nx * r0 * 0.15, p0[1] + ny * r0 * 0.15),
            (p1[0] + nx * r1 * 0.15, p1[1] + ny * r1 * 0.15),
            (p1[0] + nx * r1 * 0.90, p1[1] + ny * r1 * 0.90),
            (p0[0] + nx * r0 * 0.90, p0[1] + ny * r0 * 0.90),
        ], fill=lit)
    if rim is not None:
        dr.line([
            (p0[0] + nx * r0, p0[1] + ny * r0),
            (p1[0] + nx * r1, p1[1] + ny * r1),
        ], fill=rim, width=2)


# ===========================================================================
# PIECE 1: 01_tekken_title
# ===========================================================================
def build_01_tekken_title() -> dict:
    n_frames = 32
    frames = []
    durs = []
    key_cv = None

    for f in range(n_frames):
        phase = f / n_frames
        angle = phase * math.tau
        in_a = 4 <= f <= 7
        in_b = 14 <= f <= 18
        in_c = 24 <= f <= 27
        flash = 0.0
        if f in (5, 25):
            flash = 0.45
        elif f == 15:
            flash = 0.65
        elif f in (4, 6, 14, 16, 24, 26):
            flash = 0.22

        cv = new_canvas(TK["bg_top"])
        top_c = E.lerp_rgb((2, 4, 15), (14, 28, 66), flash * 0.55)
        mid_c = E.lerp_rgb((7, 14, 38), (22, 44, 96), flash * 0.45)
        bot_c = E.lerp_rgb((3, 5, 16), (12, 20, 48), flash * 0.35)
        cv.fill_gradient_v(top_c, mid_c, 0, 26)
        cv.fill_gradient_v(mid_c, bot_c, 26, ROWS)

        # Twin crossing white-cyan stadium floodlights (shifted inward away from corner HUD text!)
        sweep_l = 66.0 + 16.0 * math.sin(angle)
        sweep_r = 38.0 - 16.0 * math.sin(angle)
        draw_floodlight_cone(cv, 26, 0, sweep_l, 33, 9.5, (128, 214, 255), strength=0.34 + flash * 0.16)
        draw_floodlight_cone(cv, 77, 0, sweep_r, 33, 9.5, (116, 204, 255), strength=0.34 + flash * 0.16)
        cv.add_glow_radial(26, 0.5, 7, TK["elec_white"], strength=0.58, tint_bg=0.25)
        cv.add_glow_radial(77, 0.5, 7, TK["elec_white"], strength=0.58, tint_bg=0.25)
        cv.put_text(24, 0, "[===]", TK["elec_white"], glow=0.75)
        cv.put_text(75, 0, "[===]", TK["elec_white"], glow=0.75)

        draw_perspective_arena_grid(cv, 27, TK["elec_blue"] if not in_b else TK["arc_mag"], pulse=0.82 + flash * 0.5)

        rng_m = random.Random(303)
        for _ in range(22):
            mx = rng_m.randint(4, COLS - 5)
            my = rng_m.randint(3, 25)
            tw = 0.5 + 0.5 * math.sin(angle * 2.0 + rng_m.uniform(0, math.tau))
            if tw > 0.82 and cv.chars[my, mx] == 32:
                cv.set_cell(mx, my, "+" if tw > 0.94 else ".", E.scale_rgb(TK["elec_cyan"], tw), glow=0.22 * tw)

        sx = 1 if f in (5, 15) else (-1 if f == 16 else 0)

        # Massive TEKKEN centerpiece via draw_big_text
        glint_pos = 12.0 + ((f + 2) % n_frames) / n_frames * 96.0
        bevel_col = E.lerp_rgb(TK["elec_blue"], TK["elec_cyan"], 0.55 + 0.45 * flash)
        if in_b and f in (15, 16):
            bevel_col = E.lerp_rgb(TK["elec_cyan"], TK["arc_mag"], 0.48)
        draw_big_text_styled(
            cv, "TEKKEN", cx=52 + sx, y0=10,
            fg_top=TK["elec_white"], fg_bot=TK["gold"],
            bevel_fg=bevel_col, shadow_fg=(12, 30, 84),
            scale_x=2, scale_y=2, spacing=2,
            fill_ch="#", glint_x=glint_pos, glow=0.56 + flash * 0.16,
        )

        # Crisp minor crackling arcs along logo corners on calm frames
        if f % 3 == 0:
            draw_lightning_bolt(cv, 20 + (f * 5) % 24, 9, 28 + (f * 5) % 24, 11,
                                outer_color=TK["elec_cyan"], segments=5, jitter=1.2,
                                glow_radius=2.2, glow_strength=0.32, branches=0, seed=f + 100)
        if f % 4 == 1:
            draw_lightning_bolt(cv, 64 + (f * 3) % 18, 19, 72 + (f * 3) % 18, 21,
                                outer_color=TK["arc_mag"] if f % 8 == 1 else TK["elec_cyan"],
                                segments=4, jitter=1.1, glow_radius=2.2, glow_strength=0.30,
                                branches=0, seed=f + 200)

        # Pulse A: sharp diagonal cyan/white bolt tearing left -> right across TEKKEN
        if in_a:
            gs = 0.62 if f == 5 else 0.42
            draw_lightning_bolt(
                cv, 6, 4, 98, 22,
                outer_color=TK["elec_cyan"], core_color=TK["elec_white"],
                segments=16, jitter=2.8, glow_radius=3.4, glow_strength=gs,
                branches=2, seed=500 + f, bold_outer=(f == 5),
            )
            if f in (5, 6):
                draw_sparks(cv, 52, 15, (f - 4.5) * 0.14, count=12, speed=24.0,
                            color_a=TK["elec_white"], color_b=TK["elec_cyan"], seed=500 + f)

        # Pulse B: razor-sharp magenta + cyan X-strike framing/slicing K-K cleanly (NO white-out wash!)
        if in_b:
            gs = 0.58 if f == 15 else 0.40
            draw_lightning_bolt(
                cv, 16, 1, 90, 27,
                outer_color=TK["arc_mag"], core_color=TK["elec_white"],
                segments=16, jitter=2.7, glow_radius=3.6, glow_strength=gs,
                branches=2, seed=600 + f, bold_outer=(f == 15),
            )
            draw_lightning_bolt(
                cv, 88, 1, 16, 27,
                outer_color=TK["elec_cyan"], core_color=TK["elec_white"],
                segments=16, jitter=2.5, glow_radius=3.4, glow_strength=gs,
                branches=2, seed=617 + f, bold_outer=(f == 15),
            )
            draw_sparks(cv, 52, 15, (f - 13.8) * 0.12, count=16, speed=28.0,
                        color_a=TK["elec_white"], color_b=TK["arc_mag"], seed=605 + f)

        # Pulse C: twin vertical cyan/white & magenta bolts framing left & right of logo
        if in_c:
            gs = 0.60 if f == 25 else 0.42
            draw_lightning_bolt(
                cv, 12, 1, 15, 28,
                outer_color=TK["elec_cyan"], core_color=TK["elec_white"],
                segments=12, jitter=2.2, glow_radius=3.5, glow_strength=gs,
                branches=2, seed=700 + f, bold_outer=(f == 25),
            )
            draw_lightning_bolt(
                cv, 92, 1, 89, 28,
                outer_color=TK["arc_mag"] if f == 25 else TK["elec_cyan"],
                core_color=TK["elec_white"],
                segments=12, jitter=2.2, glow_radius=3.5, glow_strength=gs,
                branches=2, seed=709 + f, bold_outer=(f == 25),
            )
            draw_sparks(cv, 15, 27, (f - 23.7) * 0.14, count=10, speed=16.0, up_bias=14.0, seed=702 + f)
            draw_sparks(cv, 89, 27, (f - 23.7) * 0.14, count=10, speed=16.0, up_bias=14.0, seed=703 + f)

        # Re-stamp crisp subtitle cleanly on dark navy pill so lightning never obscures it
        sub_col = TK["gold_hi"] if f in (5, 15, 25) else (232, 246, 255)
        rule_col = TK["elec_cyan"] if not (f in (15, 16)) else TK["arc_mag"]
        cv.put_text_center(23, "=" * 44, rule_col, bg=(5, 9, 24), glow=0.38)
        cv.put_text_center(24, " THE KING OF IRON FIST TOURNAMENT ", sub_col, bg=(5, 9, 26), glow=0.45)
        cv.put_text_center(25, "-" * 44, E.scale_rgb(rule_col, 0.72), bg=(5, 9, 24), glow=0.25)

        blink_on = (f // 6) % 2 == 0 or f in (5, 15, 25)
        ps_col = TK["gold_hi"] if blink_on else (78, 106, 152)
        cv.put_text_center(30, " [ PRESS START ] ", ps_col, bg=(10, 16, 38) if blink_on else (4, 7, 18), glow=0.52 if blink_on else 0.10)

        # Crisp corner HUD pills (100% clear of floodlights!)
        draw_arcade_brackets(cv, TK["elec_cyan"], TK["elec_blue"])
        cv.put_text(3, 1, " ARCADE // SYSTEM 12 ", TK["steel_light"], bg=(6, 10, 26), glow=0.22)
        coin_dot = "*" if (f // 4) % 2 == 0 else "o"
        cv.put_text(COLS - 16, 1, f" {coin_dot} CREDIT 02 ", TK["gold_hi"], bg=(10, 14, 34), glow=0.45)
        cv.put_text(3, ROWS - 2, " 1P [PUSH START] ", TK["elec_cyan"], bg=(4, 7, 18), glow=0.28)
        cv.put_text_center(ROWS - 2, " IRON FIST ARENA ", TK["steel"], bg=(4, 7, 18), glow=0.15)
        cv.put_text(COLS - 19, ROWS - 2, " 2P [INSERT COIN] ", TK["steel_light"], bg=(4, 7, 18), glow=0.20)

        if f == 15:
            dur = 135
        elif f in (5, 25):
            dur = 105
        elif in_a or in_b or in_c:
            dur = 72
        else:
            dur = 92
        durs.append(dur)

        chrom = 2 if f == 15 else (1 if f in (5, 25) else 0)
        tint_c = TK["arc_mag"] if f == 15 else (TK["elec_cyan"] if f in (5, 25) else None)
        tint_a = 0.04 if f == 15 else (0.03 if f in (5, 25) else 0.0)
        im = E.render_canvas(
            cv, font_size=FONT_SIZE, scanlines=0.13,
            bloom_strength=0.46 + flash * 0.16, bloom_radius=7.0,
            chromatic=chrom, vignette=0.24, grain=0.0,
            tint_rgb=tint_c, tint_alpha=tint_a, frame_seed=f,
        )
        frames.append(im)
        if f == 15:
            key_cv = cv

    return E.export_piece(
        ROOT, "01_tekken_title",
        title="TEKKEN — Electric Arcade Title",
        category=CATEGORY,
        description="Electric arcade cabinet title screen with crossing stadium floodlights, bold white-to-gold TEKKEN typography, razor-sharp cyan and magenta lightning tears, and blinking PRESS START prompt.",
        frames=frames,
        ascii_keyframe=key_cv,
        durations_ms=durs,
        colors=COLORS,
        tags=["tekken", "title", "arcade", "lightning", "logo", "cyan", "magenta"],
    )


# ===========================================================================
# PIECE 2: 02_kazuya_ewgf
# ===========================================================================
def _draw_flame_pant(
    dr: ImageDraw.ImageDraw,
    knee: tuple[float, float],
    ankle: tuple[float, float],
    r_top: float,
    r_bot: float,
    rim_col: E.RGB,
) -> None:
    """White karate gi lower leg with crisp red/orange/gold Kazuya flame pattern."""
    _draw_limb(dr, knee, ankle, r_top, r_bot, TK["gi_white"], lit=TK["gi_white"], rim=rim_col)
    dx, dy = ankle[0] - knee[0], ankle[1] - knee[1]
    ln = math.hypot(dx, dy) + 1e-6
    nx, ny = -dy / ln, dx / ln
    # Cool shaded inner fold
    dr.polygon([
        (knee[0] - nx * r_top * 0.90, knee[1] - ny * r_top * 0.90),
        (ankle[0] - nx * r_bot * 0.92, ankle[1] - ny * r_bot * 0.92),
        (ankle[0] - nx * r_bot * 0.15, ankle[1] - ny * r_bot * 0.15),
        (knee[0] - nx * r_top * 0.12, knee[1] - ny * r_top * 0.12),
    ], fill=TK["gi_shade"])
    # Bold iconic red/orange/gold flames rising high from cuff!
    ux, uy = -dx / ln, -dy / ln
    for a, h_frac, b in [(-0.78, 0.72, -0.30), (-0.24, 0.88, 0.14), (0.20, 0.76, 0.62), (0.55, 0.50, 0.86)]:
        pa = (ankle[0] + nx * r_bot * a, ankle[1] + ny * r_bot * a)
        pb = (ankle[0] + nx * r_bot * b, ankle[1] + ny * r_bot * b)
        mid = (a + b) * 0.5
        tip = (ankle[0] + nx * r_top * mid + ux * ln * h_frac, ankle[1] + ny * r_top * mid + uy * ln * h_frac)
        dr.polygon([pa, tip, pb], fill=TK["crimson"])
        tip2 = (ankle[0] + nx * r_top * mid + ux * ln * h_frac * 0.55, ankle[1] + ny * r_top * mid + uy * ln * h_frac * 0.55)
        dr.polygon([
            (ankle[0] + nx * r_bot * (a + 0.08), ankle[1] + ny * r_bot * (a + 0.08)),
            tip2,
            (ankle[0] + nx * r_bot * (b - 0.08), ankle[1] + ny * r_bot * (b - 0.08)),
        ], fill=TK["amber"])


def _draw_kazuya_pose(
    dr: ImageDraw.ImageDraw,
    pose: dict,
    rim_col: E.RGB = TK["elec_cyan"],
    electric_hot: float = 0.0,
) -> tuple[float, float]:
    """Volumetric shaded Kazuya Mishima (clean single rim edges — zero boxy double-borders!)."""
    hip = pose["hip"]
    head = pose["head"]
    lean = pose["lean"]
    l_knee, l_ankle = pose["l_knee"], pose["l_ankle"]
    r_knee, r_ankle = pose["r_knee"], pose["r_ankle"]
    l_elb, l_fist = pose["l_elb"], pose["l_fist"]
    r_elb, r_fist = pose["r_elb"], pose["r_fist"]
    belt_ang = pose["belt_ang"]

    ca, sa = math.cos(lean), math.sin(lean)

    def tpt(ox: float, oy: float) -> tuple[float, float]:
        return (hip[0] + ox * ca - oy * sa, hip[1] + ox * sa + oy * ca)

    # 1. Back leg (slightly shaded white gi + red flame cuff)
    _draw_limb(dr, (hip[0] - 12, hip[1] + 2), l_knee, 19, 15, TK["gi_mid"], lit=TK["gi_white"])
    _draw_flame_pant(dr, l_knee, l_ankle, 16, 12, rim_col)
    dr.polygon([
        (l_ankle[0] - 9, l_ankle[1]), (l_ankle[0] + 19, l_ankle[1] + 4),
        (l_ankle[0] + 15, l_ankle[1] + 13), (l_ankle[0] - 10, l_ankle[1] + 12),
    ], fill=TK["gi_dark"])

    # 2. Back arm + red fingerless glove
    l_sh = tpt(-26, -64)
    _draw_limb(dr, l_sh, l_elb, 12, 10, TK["skin_mid"], lit=TK["skin"])
    _draw_limb(dr, l_elb, l_fist, 10, 8, TK["skin_mid"], lit=TK["skin_hi"])
    dr.ellipse((l_fist[0] - 10, l_fist[1] - 10, l_fist[0] + 10, l_fist[1] + 10), fill=TK["glove"])
    dr.ellipse((l_fist[0] - 5, l_fist[1] - 7, l_fist[0] + 6, l_fist[1] + 2), fill=TK["glove_hi"])

    # 3. Front leg (crisp white gi + flame accent)
    _draw_limb(dr, (hip[0] + 12, hip[1] + 3), r_knee, 21, 16, TK["gi_mid"], lit=TK["gi_white"], rim=rim_col)
    _draw_flame_pant(dr, r_knee, r_ankle, 17, 13, rim_col)
    dr.polygon([
        (r_ankle[0] - 10, r_ankle[1]), (r_ankle[0] + 20, r_ankle[1] + 3),
        (r_ankle[0] + 15, r_ankle[1] + 12), (r_ankle[0] - 11, r_ankle[1] + 11),
    ], fill=TK["gi_dark"])

    # 4. Pelvis & black martial-arts belt
    dr.polygon([
        (hip[0] - 28, hip[1] - 10), (hip[0] + 28, hip[1] - 10),
        (hip[0] + 32, hip[1] + 16), (hip[0] - 32, hip[1] + 16),
    ], fill=TK["gi_white"])
    dr.polygon([
        (hip[0] - 28, hip[1] - 10), (hip[0] - 2, hip[1] - 10),
        (hip[0] - 2, hip[1] + 16), (hip[0] - 32, hip[1] + 16),
    ], fill=TK["gi_mid"])
    dr.polygon([tpt(-27, -14), tpt(28, -14), tpt(29, -3), tpt(-27, -3)], fill=TK["gi_black"])
    knot = tpt(2, -8)
    dr.ellipse((knot[0] - 6, knot[1] - 5, knot[0] + 6, knot[1] + 5), fill=TK["gi_black_hi"])
    t1 = (knot[0] - 38 - math.cos(belt_ang) * 14, knot[1] + 15 + math.sin(belt_ang) * 10)
    t2 = (knot[0] - 28 - math.cos(belt_ang + 0.5) * 18, knot[1] + 28 + math.sin(belt_ang + 0.5) * 8)
    dr.polygon([(knot[0] - 2, knot[1]), t1, (t1[0] + 5, t1[1] + 7), (knot[0] + 2, knot[1] + 4)], fill=TK["gi_black_mid"])
    dr.polygon([(knot[0] - 1, knot[1] + 2), t2, (t2[0] + 6, t2[1] + 5), (knot[0] + 4, knot[1] + 5)], fill=TK["gi_black"])

    # 5. Sculpted muscular bare torso (warm shaded planes + crisp RIGHT rim + BOLD DIAGONAL CHEST SCAR!)
    torso = [
        tpt(-37, -70), tpt(37, -70),
        tpt(31, -38), tpt(24, -12),
        tpt(-24, -12), tpt(-31, -38),
    ]
    dr.polygon(torso, fill=TK["skin_mid"])
    dr.polygon([tpt(-10, -68), tpt(36, -68), tpt(30, -39), tpt(22, -13), tpt(-6, -13)], fill=TK["skin"])
    dr.polygon([tpt(4, -66), tpt(34, -65), tpt(28, -42), tpt(4, -42)], fill=TK["skin_hi"])
    # Subtle anatomical contour shading (not loud double outlines)
    dr.line([tpt(-26, -42), tpt(26, -41)], fill=TK["skin_dark"], width=3)
    dr.line([tpt(0, -65), tpt(0, -16)], fill=TK["skin_dark"], width=2)
    dr.line([tpt(-12, -30), tpt(12, -30)], fill=TK["skin_dark"], width=2)
    dr.line([tpt(-11, -21), tpt(11, -21)], fill=TK["skin_dark"], width=2)
    # Single crisp rim stroke on electric-facing edge
    dr.line([tpt(37, -69), tpt(31, -38), tpt(24, -12)], fill=rim_col, width=2)

    # UNMISTAKABLE DIAGONAL CHEST SCAR across sternum!
    dr.line([tpt(27, -66), tpt(14, -52), tpt(2, -41), tpt(-10, -29), tpt(-19, -18)], fill=TK["scar"], width=7)
    dr.line([tpt(25, -64), tpt(13, -51), tpt(1, -40), tpt(-12, -27)], fill=TK["scar_hi"], width=3)

    # 6. Head + DRAMATIC swept-back SPIKY BLACK HAIR silhouette
    hx, hy = head
    _draw_limb(dr, tpt(0, -70), (hx, hy + 10), 12, 10, TK["skin_mid"], lit=TK["skin"])
    dr.polygon([
        (hx - 14, hy - 12), (hx + 15, hy - 12),
        (hx + 17, hy + 2), (hx + 8, hy + 15),
        (hx - 9, hy + 14), (hx - 15, hy + 2),
    ], fill=TK["skin"])
    dr.polygon([(hx + 2, hy - 11), (hx + 15, hy - 10), (hx + 15, hy + 4), (hx + 2, hy + 12)], fill=TK["skin_hi"])
    # Fierce furrowed brow + crimson eye glint!
    dr.line([(hx - 3, hy - 2), (hx + 14, hy - 5)], fill=TK["hair_dark"], width=3)
    dr.rectangle((hx + 5, hy - 2, hx + 12, hy + 2), fill=TK["crimson"] if electric_hot > 0.2 else TK["elec_white"])
    dr.line([(hx + 1, hy + 8), (hx + 10, hy + 7)], fill=TK["skin_dark"], width=2)

    # Swept-back iconic spiky Kazuya hair (larger sweeping sharp rear spikes!)
    hair = [
        (hx - 13, hy + 6),
        (hx - 29, hy + 0),
        (hx - 18, hy - 7),
        (hx - 40, hy - 12),   # huge lower back spike
        (hx - 21, hy - 17),
        (hx - 44, hy - 28),   # massive mid back spike
        (hx - 20, hy - 24),
        (hx - 35, hy - 40),   # soaring rear crown spike
        (hx - 11, hy - 29),
        (hx - 15, hy - 45),   # tallest sleek apex
        (hx + 3, hy - 27),
        (hx + 16, hy - 31),   # sharp front widow-peak
        (hx + 19, hy - 15),
        (hx + 14, hy - 8),
        (hx + 3, hy - 11),
        (hx - 7, hy - 13),
    ]
    dr.polygon(hair, fill=TK["hair_dark"])
    dr.polygon([(hx - 14, hy - 18), (hx - 37, hy - 25), (hx - 14, hy - 26)], fill=TK["hair_mid"])
    dr.polygon([(hx - 10, hy - 26), (hx - 14, hy - 43), (hx + 2, hy - 26)], fill=TK["hair_mid"])
    dr.line([(hx - 38, hy - 26), (hx - 14, hy - 43), (hx + 15, hy - 30)], fill=TK["hair_rim"], width=2)

    # 7. Front attacking right arm + BOLD RED FINGERLESS LEATHER GLOVE!
    r_sh = tpt(28, -62)
    _draw_limb(dr, r_sh, r_elb, 14, 11, TK["skin"], lit=TK["skin_hi"], rim=rim_col)
    _draw_limb(dr, r_elb, r_fist, 11, 9, TK["skin"], lit=TK["skin_hi"], rim=rim_col)
    fx, fy = r_fist
    dr.ellipse((fx - 14, fy - 14, fx + 14, fy + 14), fill=TK["glove"])
    dr.ellipse((fx - 8, fy - 10, fx + 10, fy + 4), fill=TK["glove_hi"])
    dr.line([(fx - 9, fy - 3), (fx + 9, fy - 3)], fill=TK["skin_hi"], width=3)
    return r_fist


def _kazuya_key_poses() -> dict[str, dict]:
    crouch = {
        "hip": (150, 188), "head": (188, 108), "lean": 0.42,
        "l_knee": (116, 214), "l_ankle": (86, 246),
        "r_knee": (190, 210), "r_ankle": (206, 248),
        "l_elb": (204, 142), "l_fist": (230, 126),
        "r_elb": (132, 162), "r_fist": (114, 194),
        "belt_ang": 0.2,
    }
    rise = {
        "hip": (162, 174), "head": (176, 86), "lean": 0.14,
        "l_knee": (124, 206), "l_ankle": (102, 246),
        "r_knee": (194, 204), "r_ankle": (210, 248),
        "l_elb": (128, 136), "l_fist": (112, 164),
        "r_elb": (202, 112), "r_fist": (222, 74),
        "belt_ang": 1.1,
    }
    peak = {
        "hip": (162, 168), "head": (158, 78), "lean": -0.10,
        "l_knee": (122, 202), "l_ankle": (100, 245),
        "r_knee": (190, 200), "r_ankle": (202, 245),
        "l_elb": (110, 134), "l_fist": (94, 166),
        "r_elb": (198, 88), "r_fist": (214, 38),
        "belt_ang": 2.0,
    }
    stance = {
        "hip": (156, 178), "head": (162, 90), "lean": 0.08,
        "l_knee": (116, 210), "l_ankle": (90, 246),
        "r_knee": (190, 208), "r_ankle": (204, 248),
        "l_elb": (198, 132), "l_fist": (220, 108),
        "r_elb": (140, 146), "r_fist": (180, 152),
        "belt_ang": 0.55,
    }
    return {"crouch": crouch, "rise": rise, "peak": peak, "stance": stance}


def _lerp_pose(a: dict, b: dict, t: float) -> dict:
    out = {}
    for k in a:
        va, vb = a[k], b[k]
        out[k] = (E.lerp(va[0], vb[0], t), E.lerp(va[1], vb[1], t)) if isinstance(va, tuple) else E.lerp(va, vb, t)
    return out


def build_02_kazuya_ewgf() -> dict:
    n_frames = 32
    poses = _kazuya_key_poses()
    frames = []
    durs = []
    key_cv = None

    for f in range(n_frames):
        electric_hot = 0.0
        show_bolt = False
        show_dorya = False
        dorya_alpha = 0.0
        flash = 0.0
        sx, sy = 0, 0
        chrom = 0
        tint_c, tint_a = None, 0.0

        if f <= 8:
            u = smoothstep(f / 8.0)
            pose = _lerp_pose(poses["stance"], poses["crouch"], min(1.0, u * 1.15))
            pose["hip"] = (pose["hip"][0] + u * 6, pose["hip"][1] + math.sin(f * 1.6) * 2.0)
            electric_hot = 0.25 + 0.65 * u
            dur = 74
        elif f <= 12:
            u = ease_out_cubic((f - 8) / 4.0)
            pose = _lerp_pose(poses["crouch"], poses["rise"], u * 2.0) if u < 0.5 else _lerp_pose(poses["rise"], poses["peak"], (u - 0.5) * 2.0)
            electric_hot = 0.85 + 0.15 * u
            show_bolt = f >= 11
            dur = 52
        elif f <= 18:
            pose = dict(poses["peak"])
            if f == 13:
                sx, sy = 2, -1
                flash = 0.85
                chrom = 3
                tint_c, tint_a = TK["elec_cyan"], 0.07
                dur = 180  # Crisp EWGF hit-stop!
            elif f == 14:
                sx, sy = -1, 1
                flash = 0.45
                chrom = 2
                dur = 100
            else:
                sx = 1 if f % 2 == 1 else 0
                flash = max(0.0, 0.35 - (f - 14) * 0.07)
                dur = 78
            electric_hot = 1.0
            show_bolt = True
            show_dorya = True
            dorya_alpha = 1.0
        elif f <= 25:
            u = smoothstep((f - 18) / 7.0)
            pose = _lerp_pose(poses["peak"], poses["stance"], u)
            electric_hot = max(0.0, 0.85 * (1.0 - u))
            show_bolt = f <= 21
            show_dorya = f <= 23
            dorya_alpha = max(0.0, 1.0 - (f - 19) / 5.0)
            dur = 72
        else:
            u = smoothstep((f - 25) / 6.0)
            pose = dict(poses["stance"])
            pose["hip"] = (pose["hip"][0], pose["hip"][1] + math.sin(u * math.pi) * 3.0)
            pose["belt_ang"] = 0.55 + math.sin(u * math.tau) * 0.25
            electric_hot = 0.15 + 0.10 * math.sin(u * math.pi)
            dur = 78
        durs.append(dur)

        cv = new_canvas(TK["bg_top"])
        top_b = E.lerp_rgb((3, 5, 18), (12, 28, 66), flash * 0.55)
        mid_b = E.lerp_rgb((7, 13, 36), (18, 42, 88), flash * 0.45)
        cv.fill_gradient_v(top_b, mid_b, 0, 31)
        cv.fill_gradient_v((10, 14, 30), (5, 7, 18), 31, ROWS)

        cv.add_glow_radial(44, 15, 32, TK["elec_blue"], strength=0.22 + electric_hot * 0.20 + flash * 0.18, tint_bg=0.14)
        cv.add_rain(f, count=36, color=(82, 148, 224), wind=0.32, speed=2.6, ch="/", seed=22, glow=0.10)

        for x in range(COLS):
            cv.set_cell(x, 32, "=", TK["steel"] if flash < 0.4 else TK["elec_cyan"], glow=0.16 + flash * 0.25)
        for crack in [(22, 32, 16, 36), (34, 32, 42, 37), (48, 32, 60, 36), (52, 32, 74, 35)]:
            cv.draw_line(*crack, E.lerp_rgb(TK["steel"], TK["elec_cyan"], min(1.0, electric_hot * 0.8)), glow=0.18 + electric_hot * 0.32)

        # Render Kazuya raster figure
        img, dr = new_raster()
        rim_col = E.lerp_rgb(TK["hair_rim"], TK["elec_white"], min(1.0, flash * 0.55 + electric_hot * 0.25))
        fist_px = _draw_kazuya_pose(dr, pose, rim_col=rim_col, electric_hot=electric_hot)
        fx_c, fy_c = px_to_cell(*fist_px)
        cv.composite_raster_ascii(
            img, ramp=E.RAMP_SIMPLE, edge_chars=True, edge_thresh=0.26,
            glow_thresh=0.64, glow_scale=0.45, bg_mix=0.20,
            x_off=sx, y_off=sy,
        )

        # Focused electric sparks around his right red glove during crouch-dash wind-up!
        fx_s, fy_s = fx_c + sx, fy_c + sy
        if electric_hot > 0.15 and not show_bolt:
            cv.add_glow_radial(fx_s, fy_s, 5.5 + electric_hot * 3.0, TK["elec_cyan"],
                               strength=0.35 + electric_hot * 0.35, tint_bg=0.10)
            for arc_i in range(3 if electric_hot > 0.5 else 2):
                ang = f * 0.9 + arc_i * 2.1
                r = 2.8 + 2.2 * (1.0 - min(1.0, electric_hot * 0.4))
                ax, ay = fx_s + math.cos(ang) * r, fy_s + math.sin(ang) * r / ASP
                bx, by = fx_s + math.cos(ang + 1.8) * (r + 1.2), fy_s + math.sin(ang + 1.8) * (r + 1.2) / ASP
                draw_lightning_bolt(cv, ax, ay, bx, by, outer_color=TK["elec_cyan"],
                                    core_color=TK["elec_white"], segments=4, jitter=1.2,
                                    glow_radius=2.2, glow_strength=0.45 * electric_hot,
                                    branches=0, seed=f * 13 + arc_i)

        # RAZOR-SHARP spiraling EWGF lightning erupting UP from his fist (keeps face & chest scar 100% CLEAR!)
        if show_bolt:
            if f <= 12:
                top_y = max(0.0, fy_s - (f - 10) * 8.0)
                draw_lightning_bolt(cv, fx_s, fy_s, fx_s + 2, top_y,
                                    outer_color=TK["elec_cyan"], core_color=TK["elec_white"],
                                    segments=8, jitter=2.1, glow_radius=3.2, glow_strength=0.62,
                                    branches=2, seed=400 + f)
            else:
                fade_b = 1.0 if f <= 18 else max(0.25, 1.0 - (f - 18) / 4.5)
                # Main skyward bolt rising cleanly from fist RIGHT SIDE toward top edge!
                draw_lightning_bolt(cv, fx_s + 1.5, fy_s, fx_s + 3.0, 0.0,
                                    outer_color=TK["elec_cyan"], core_color=TK["elec_white"],
                                    segments=8, jitter=2.2, glow_radius=3.6 * fade_b,
                                    glow_strength=0.65 * fade_b, branches=2, seed=800 + f,
                                    bold_outer=(f in (13, 14)))
                # Tight cyan helical ribbon coiling gracefully along his right forearm ONLY (y: 12 -> 0)
                for h_arm in (0, 1):
                    prev_p = None
                    for st in range(12):
                        u = st / 11.0
                        hy = E.lerp(fy_s + 7.5, 0.5, u)
                        hx = fx_s + 1.5 + math.sin(u * math.pi * 2.8 + h_arm * math.pi + f * 0.55) * (4.2 - u * 1.4)
                        cur_p = (hx, hy)
                        if prev_p is not None:
                            col = TK["elec_white"] if st % 2 == 0 else TK["elec_cyan"]
                            cv.add_glow_segment(prev_p[0], prev_p[1], cur_p[0], cur_p[1], 2.2, TK["elec_cyan"], 0.28 * fade_b, tint_bg=0.05)
                            cv.draw_line(prev_p[0], prev_p[1], cur_p[0], cur_p[1], col, glow=0.55 * fade_b)
                        prev_p = cur_p
                # Separate crackling bolt arcing cleanly behind him on far right away from chest & text
                if f in (13, 14, 15, 17):
                    draw_lightning_bolt(cv, fx_s + 3.0, 7.0, fx_s + 11.0, 0.5,
                                        outer_color=TK["elec_blue"], core_color=TK["elec_cyan"],
                                        segments=5, jitter=1.6, glow_radius=2.6, glow_strength=0.45 * fade_b,
                                        branches=0, seed=840 + f)
                # Subtle shockwave ellipse on ground under his feet
                draw_floor_ellipse(cv, 41 + sx, 32.5, 14 + (f - 13) * 3.2, 1.9,
                                   E.scale_rgb(TK["elec_cyan"], fade_b * 0.85), ch="auto", glow=0.38 * fade_b)
                draw_sparks(cv, fx_s, fy_s, (f - 12.6) * 0.12, count=18, speed=26.0,
                            color_a=TK["elec_white"], color_b=TK["gold_hi"], up_bias=22.0, seed=900 + f)
                draw_sparks(cv, 41, 32, (f - 12.6) * 0.14, count=12, speed=20.0,
                            color_a=TK["elec_cyan"], color_b=TK["elec_white"], up_bias=16.0, seed=950 + f)

        # Crisp DORYA! callout cleanly spaced on right side (x=63..97, zero overlap!)
        if show_dorya:
            dc_top = E.scale_rgb(TK["elec_white"], dorya_alpha)
            dc_bot = E.scale_rgb(TK["gold"], dorya_alpha)
            dc_bev = E.scale_rgb(TK["elec_cyan"], dorya_alpha)
            dc_shd = E.scale_rgb(TK["elec_deep"], dorya_alpha * 0.75)
            dy_j = -1 if f == 13 else 0
            dx_j = 1 if f in (13, 15) else 0
            draw_big_text_styled(
                cv, "DORYA!", cx=81 + dx_j, y0=12 + dy_j,
                fg_top=dc_top, fg_bot=dc_bot, bevel_fg=dc_bev, shadow_fg=dc_shd,
                scale_x=1, scale_y=1, spacing=1, fill_ch="#",
                glint_x=64.0 + (f - 13) * 7.0 if 13 <= f <= 20 else None,
                glow=0.58 * dorya_alpha,
            )
            cv.put_text(67 + dx_j, 19 + dy_j, ">> ELECTRIC WIND GOD FIST >>",
                        E.scale_rgb(TK["elec_cyan"], dorya_alpha), bg=(5, 10, 26), glow=0.38 * dorya_alpha)

        draw_arcade_brackets(cv, TK["elec_cyan"], TK["navy_light"])
        cv.put_text(3, 1, " P1 // KAZUYA MISHIMA ", TK["elec_white"], bg=(5, 9, 24), glow=0.30)
        cv.put_text(COLS - 16, 1, " f,n,d,d/f+2 ", TK["gold_hi"], bg=(8, 12, 30), glow=0.35)
        cv.put_text(3, ROWS - 2, " MISHIMA STYLE KARATE ", TK["steel_light"], bg=(4, 7, 18), glow=0.18)

        im = E.render_canvas(
            cv, font_size=FONT_SIZE, scanlines=0.13,
            bloom_strength=0.46 + flash * 0.16, bloom_radius=7.0,
            chromatic=chrom, vignette=0.25, grain=0.0,
            tint_rgb=tint_c, tint_alpha=tint_a, frame_seed=f,
        )
        frames.append(im)
        if f == 14:
            key_cv = cv

    return E.export_piece(
        ROOT, "02_kazuya_ewgf",
        title="Kazuya Mishima — EWGF",
        category=CATEGORY,
        description="Kazuya Mishima with spiky black hair, diagonal chest scar, flame gi pants, and red fingerless gloves executes an explosive rising Electric Wind God Fist with crisp spiraling cyan lightning and DORYA! hit-stop.",
        frames=frames,
        ascii_keyframe=key_cv,
        durations_ms=durs,
        colors=COLORS,
        tags=["tekken", "kazuya", "mishima", "ewgf", "dorya", "lightning"],
    )


# ===========================================================================
# PIECE 3: 03_jin_kazama_laser
# ===========================================================================
def _draw_devil_wing(
    dr: ImageDraw.ImageDraw,
    root: tuple[float, float],
    side: int,
    spread: float,
    flap: float,
    rim_col: E.RGB,
    inner_glow: E.RGB,
) -> None:
    """Massive layered feathered jet-black Devil Jin wing framed cleanly inside canvas."""
    rx, ry = root
    elb = (
        rx + side * (22 + 34 * spread),
        ry - (20 + 44 * spread) + flap * 4.5,
    )
    tip = (
        rx + side * (44 + 78 * spread),
        ry - (12 + 32 * spread) + flap * 8.5,
    )
    # Layered primary flight feathers fanning cleanly downward & outward
    num_prim = 7
    for i in range(num_prim):
        t = i / (num_prim - 1)
        ax = E.lerp(elb[0], tip[0], t)
        ay = E.lerp(elb[1], tip[1], t)
        flen = (50 + 42 * math.sin(t * 1.15 + 0.35)) * (0.68 + 0.32 * spread)
        fan_ang = math.radians(24 + t * 50 - spread * 20)
        fx = ax + side * math.cos(fan_ang) * flen * 0.90
        fy = ay + math.sin(fan_ang) * flen * 0.95 + flap * (3.5 + t * 5.0)
        wx = side * -11.0 * (1.0 - t * 0.25)
        wy = 10.0 + 3.0 * t
        mid_x = (ax + fx) * 0.5 + side * 4.0
        mid_y = (ay + fy) * 0.5 - 2.0
        blade = [
            (ax, ay), (mid_x, mid_y), (fx, fy),
            (mid_x + wx * 0.9, mid_y + wy * 0.9),
            (ax + wx * 0.65, ay + wy * 0.7),
        ]
        fill_c = TK["wing_dark"] if i % 2 == 0 else TK["wing_mid"]
        dr.polygon(blade, fill=fill_c)
        # Subtle violet/crimson highlight ONLY on upper outer feather vane (zero double-border clutter!)
        dr.line([(ax, ay), (mid_x, mid_y), (fx, fy)],
                fill=E.lerp_rgb(TK["wing_edge"], inner_glow, t * 0.38), width=2)

    # Secondary inner overlapping feathers
    for j in range(5):
        t = j / 4.0
        ax = E.lerp(rx + side * 6, elb[0], t)
        ay = E.lerp(ry - 2, elb[1], t)
        slen = 34 + 18 * spread + j * 3
        fx = ax + side * (12 + t * 20 * spread)
        fy = ay + slen * 0.85 + flap * 2.5
        dr.polygon([
            (ax, ay), (fx, fy), (fx - side * 12, fy - 4), (ax - side * 7, ay + 10),
        ], fill=TK["wing_mid"])
        dr.line([(ax, ay), (fx, fy)], fill=TK["wing_edge"], width=1)

    # Swept wing bone ridge + sleek curved spur
    dr.line([root, elb, tip], fill=rim_col, width=3)
    spur = (elb[0] + side * 12, elb[1] - 14)
    dr.polygon([(elb[0] - side * 4, elb[1]), spur, (elb[0] + side * 6, elb[1] + 2)], fill=TK["wing_rim"])


def _draw_devil_jin(
    dr: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    spread: float,
    flap: float,
    eye_flare: float,
    rim_col: E.RGB,
    crimson_glow: E.RGB,
) -> tuple[float, float]:
    """Draw Devil Jin with sleek swept-back horns, sharp spiky bangs, glowing third eye & feathered wings."""
    _draw_devil_wing(dr, (cx - 16, cy - 30), side=-1, spread=spread, flap=flap, rim_col=rim_col, inner_glow=crimson_glow)
    _draw_devil_wing(dr, (cx + 16, cy - 30), side=+1, spread=spread, flap=flap, rim_col=rim_col, inner_glow=crimson_glow)

    # Black karate pants with bright crimson/amber flame accent along lower legs
    l_knee, l_ank = (cx - 26, cy + 56), (cx - 38, cy + 102)
    r_knee, r_ank = (cx + 25, cy + 54), (cx + 34, cy + 100)
    _draw_limb(dr, (cx - 12, cy + 14), l_knee, 18, 14, TK["gi_black"], lit=TK["gi_black_mid"], rim=TK["wing_edge"])
    _draw_limb(dr, l_knee, l_ank, 15, 11, TK["gi_black"], lit=TK["gi_black_mid"], rim=TK["wing_edge"])
    _draw_limb(dr, (cx + 12, cy + 14), r_knee, 18, 14, TK["gi_black"], lit=TK["gi_black_mid"], rim=TK["wing_edge"])
    _draw_limb(dr, r_knee, r_ank, 15, 11, TK["gi_black"], lit=TK["gi_black_mid"], rim=TK["wing_edge"])
    for (kn, an, sd) in [(l_knee, l_ank, -1), (r_knee, r_ank, 1)]:
        dr.polygon([(an[0] - 9, an[1]), (an[0] + sd * 3, E.lerp(an[1], kn[1], 0.68)), (an[0] + 8, an[1])], fill=TK["crimson"])
        dr.polygon([(an[0] - 5, an[1]), (an[0] + sd * 5, E.lerp(an[1], kn[1], 0.42)), (an[0] + 4, an[1])], fill=TK["amber"])
        dr.ellipse((an[0] - 10, an[1] - 4, an[0] + 12, an[1] + 10), fill=TK["wing_dark"])

    # Belt with crimson sash tail
    dr.polygon([(cx - 23, cy + 8), (cx + 23, cy + 8), (cx + 25, cy + 20), (cx - 25, cy + 20)], fill=TK["gi_black_mid"])
    dr.polygon([(cx - 4, cy + 14), (cx - 32, cy + 36 + flap * 4), (cx - 26, cy + 44 + flap * 4), (cx + 2, cy + 18)], fill=TK["crimson"])

    # Sculpted bare torso (smooth lit planes, subtle crimson devil marks)
    dr.polygon([
        (cx - 33, cy - 42), (cx + 33, cy - 42),
        (cx + 27, cy - 14), (cx + 20, cy + 10),
        (cx - 20, cy + 10), (cx - 27, cy - 14),
    ], fill=TK["skin_mid"])
    dr.polygon([(cx - 16, cy - 40), (cx + 30, cy - 40), (cx + 24, cy - 16), (cx - 12, cy - 16)], fill=TK["skin"])
    dr.line([(cx - 22, cy - 20), (cx + 22, cy - 20)], fill=TK["skin_dark"], width=2)
    dr.line([(cx, cy - 39), (cx, cy + 6)], fill=TK["skin_dark"], width=2)
    dr.line([(cx - 24, cy - 36), (cx - 12, cy - 27), (cx - 18, cy - 16)], fill=TK["crimson"], width=2)
    dr.line([(cx + 24, cy - 36), (cx + 12, cy - 27), (cx + 18, cy - 16)], fill=TK["crimson"], width=2)
    dr.line([(cx + 33, cy - 41), (cx + 27, cy - 14), (cx + 20, cy + 10)], fill=rim_col, width=2)

    # Tensed clawed arms & crimson gauntlets
    l_elb, l_hand = (cx - 46, cy - 8), (cx - 56, cy + 20 + flap * 3)
    r_elb, r_hand = (cx + 46, cy - 12), (cx + 58, cy + 14 + flap * 3)
    _draw_limb(dr, (cx - 30, cy - 36), l_elb, 11, 9, TK["skin_mid"], lit=TK["skin"])
    _draw_limb(dr, l_elb, l_hand, 9, 7, TK["gi_black_mid"], rim=TK["crimson"])
    _draw_limb(dr, (cx + 30, cy - 36), r_elb, 11, 9, TK["skin"], lit=TK["skin_hi"], rim=rim_col)
    _draw_limb(dr, r_elb, r_hand, 9, 7, TK["gi_black_mid"], rim=TK["crimson"])
    dr.ellipse((l_hand[0] - 8, l_hand[1] - 8, l_hand[0] + 8, l_hand[1] + 8), fill=TK["crimson"])
    dr.ellipse((r_hand[0] - 8, r_hand[1] - 8, r_hand[0] + 8, r_hand[1] + 8), fill=TK["crimson"])

    # Head, SLEEK WIDE-SWEPT CURVED HORNS, spiky dark bangs & CRIMSON THIRD EYE!
    hx, hy = cx + 2, cy - 60
    _draw_limb(dr, (cx, cy - 42), (hx, hy + 8), 10, 9, TK["skin_mid"], lit=TK["skin"])

    # Sleek wide-arching Devil Jin horns (sweeping outward then hooking back-up!)
    for sd in (-1, 1):
        horn = [
            (hx + sd * 10, hy - 12),
            (hx + sd * 28, hy - 18),
            (hx + sd * 44, hy - 32),
            (hx + sd * 40, hy - 42),
            (hx + sd * 31, hy - 29),
            (hx + sd * 18, hy - 20),
            (hx + sd * 6, hy - 17),
        ]
        dr.polygon(horn, fill=TK["wing_mid"])
        dr.line([(hx + sd * 12, hy - 13), (hx + sd * 29, hy - 19), (hx + sd * 42, hy - 35)], fill=TK["crimson"], width=2)

    # Sharp angular face with clean skin tone
    dr.polygon([
        (hx - 14, hy - 12), (hx + 15, hy - 12),
        (hx + 15, hy + 3), (hx + 7, hy + 14),
        (hx - 7, hy + 14), (hx - 14, hy + 3),
    ], fill=TK["skin"])
    dr.polygon([(hx + 1, hy - 10), (hx + 14, hy - 10), (hx + 14, hy + 4), (hx + 1, hy + 12)], fill=TK["skin_hi"])

    # Swept-up spiky dark bangs leaving forehead mark crisp & open!
    hair = [
        (hx - 16, hy + 4), (hx - 27, hy - 3), (hx - 18, hy - 10),
        (hx - 32, hy - 21), (hx - 14, hy - 18), (hx - 22, hy - 36),
        (hx - 6, hy - 21), (hx + 2, hy - 38), (hx + 9, hy - 20),
        (hx + 24, hy - 33), (hx + 16, hy - 16), (hx + 30, hy - 19),
        (hx + 18, hy - 8), (hx + 24, hy - 1), (hx + 14, hy + 3),
        (hx + 11, hy - 11), (hx + 4, hy - 16), (hx - 4, hy - 16), (hx - 12, hy - 11),
    ]
    dr.polygon(hair, fill=TK["hair_dark"])
    dr.line([(hx - 22, hy - 34), (hx - 6, hy - 21), (hx + 2, hy - 38), (hx + 23, hy - 32)], fill=TK["wing_rim"], width=2)
    # Sharp outer framing bangs dipping past brow
    dr.polygon([(hx - 14, hy - 11), (hx - 15, hy + 4), (hx - 7, hy - 5)], fill=TK["hair_dark"])
    dr.polygon([(hx + 14, hy - 11), (hx + 15, hy + 4), (hx + 7, hy - 5)], fill=TK["hair_dark"])

    # Menacing glowing crimson eyes
    dr.line([(hx - 10, hy + 2), (hx - 3, hy + 3)], fill=TK["crimson"], width=3)
    dr.line([(hx + 4, hy + 3), (hx + 11, hy + 2)], fill=TK["crimson"], width=3)

    # Distinct diamond-shaped glowing crimson forehead THIRD EYE mark!
    eye_pt = (hx + 1, hy - 8)
    mark_col = E.lerp_rgb(TK["crimson"], TK["elec_white"], min(1.0, eye_flare))
    dr.polygon([
        (eye_pt[0], eye_pt[1] - 6),
        (eye_pt[0] + 6, eye_pt[1]),
        (eye_pt[0], eye_pt[1] + 5),
        (eye_pt[0] - 6, eye_pt[1]),
    ], fill=mark_col)
    return eye_pt


def build_03_jin_kazama_laser() -> dict:
    n_frames = 32
    frames = []
    durs = []
    key_cv = None

    for f in range(n_frames):
        spread = 0.42
        eye_flare = 0.15
        beam_on = False
        beam_t = 0.0
        flash = 0.0
        chrom = 0
        tint_c, tint_a = None, 0.0
        sx = 0
        hover_y = math.sin(f / n_frames * math.tau) * 4.5

        if f <= 8:
            u = ease_out_cubic(f / 8.0)
            spread = E.lerp(0.40, 1.0, u)
            eye_flare = 0.20 + 0.25 * u
            dur = 78
        elif f <= 14:
            u = smoothstep((f - 8) / 6.0)
            spread = 1.0
            eye_flare = 0.45 + 0.55 * u
            hover_y -= 3.5 * u
            dur = 68 if f < 14 else 90
        elif f <= 24:
            spread = 1.0
            eye_flare = 1.0
            beam_on = True
            beam_t = (f - 15) / 9.0
            hover_y -= 4.5
            if f == 15:
                flash = 0.80
                chrom = 3
                tint_c, tint_a = TK["crimson"], 0.08
                sx = 1
                dur = 140
            elif f == 16:
                flash = 0.48
                chrom = 2
                sx = -1
                dur = 86
            else:
                flash = 0.22
                chrom = 1 if f % 3 == 0 else 0
                dur = 78
        else:
            u = smoothstep((f - 24) / 7.0)
            spread = E.lerp(1.0, 0.40, u)
            eye_flare = E.lerp(0.75, 0.20, u)
            dur = 78
        durs.append(dur)

        cv = new_canvas(TK["devil_bg"])
        top_c = E.lerp_rgb((8, 3, 14), (34, 6, 22), flash * 0.55)
        mid_c = E.lerp_rgb((20, 5, 26), (62, 10, 28), flash * 0.45)
        cv.fill_gradient_v(top_c, mid_c, 0, 30)
        cv.fill_gradient_v((18, 7, 20), (8, 4, 12), 30, ROWS)

        # Shift Jin slightly right so LEFT AND RIGHT feathered wings stay 100% framed cleanly inside canvas!
        jin_cx_px, jin_cy_px = 166.0, 146.0 + hover_y
        j_cx, j_cy = px_to_cell(jin_cx_px, jin_cy_px)
        aura_str = 0.26 + spread * 0.22 + (0.18 if beam_on else 0.0)
        cv.add_glow_radial(j_cx, j_cy - 2, 28, TK["devil_violet"], strength=aura_str * 0.55, tint_bg=0.16)
        cv.add_glow_radial(j_cx, j_cy - 4, 18, TK["crimson"], strength=aura_str * 0.42, tint_bg=0.12)

        rng_f = random.Random(300)
        for fi in range(34):
            fx = j_cx + rng_f.uniform(-34 * spread, 34 * spread)
            base_fy = rng_f.uniform(22, 32)
            fy = base_fy - ((f * 1.35 + rng_f.uniform(0, 16)) % 18)
            col_f = TK["crimson"] if fi % 2 == 0 else TK["devil_violet"]
            bright = max(0.2, 1.0 - (base_fy - fy) / 18.0)
            cv.set_cell(int(round(fx)), int(round(fy)), "^" if bright > 0.6 else (":" if bright > 0.35 else "."),
                        E.scale_rgb(col_f, bright), glow=0.28 * bright)

        for x in range(COLS):
            cv.set_cell(x, 32, "=", TK["steel"] if not beam_on else E.lerp_rgb(TK["steel"], TK["crimson"], 0.42), glow=0.14)
        draw_perspective_arena_grid(cv, 32, TK["crimson"] if beam_on else TK["devil_violet"], pulse=0.52 + flash * 0.45)

        img, dr = new_raster()
        rim_c = E.lerp_rgb(TK["wing_rim"], TK["red_hot"], 0.35 + eye_flare * 0.35)
        eye_px = _draw_devil_jin(
            dr, jin_cx_px, jin_cy_px, spread=spread, flap=math.sin(f * 0.45),
            eye_flare=eye_flare, rim_col=rim_c, crimson_glow=TK["crimson"],
        )
        ex_c, ey_c = px_to_cell(*eye_px)
        cv.composite_raster_ascii(
            img, ramp=E.RAMP_SIMPLE, edge_chars=True, edge_thresh=0.26,
            glow_thresh=0.62, glow_scale=0.48, bg_mix=0.20,
            x_off=sx,
        )

        # Focused forehead third-eye glow & crisp compact lens flare star
        ex_s, ey_s = ex_c + sx, ey_c
        cv.add_glow_radial(ex_s, ey_s, 4.0 + eye_flare * 3.8, TK["crimson"], strength=0.38 + eye_flare * 0.45, tint_bg=0.14)
        if 9 <= f <= 14:
            r_in = max(1.5, 9.5 - (f - 9) * 1.4)
            cv.draw_circle(ex_s, ey_s, r_in, TK["red_hot"], ch="+", glow=0.48, ring_width=0.7)
        if eye_flare > 0.55:
            arm = int(2 + eye_flare * 2.5)
            cv.draw_line(ex_s - arm, ey_s, ex_s + arm, ey_s, TK["elec_white"], ch="-", glow=0.78)
            cv.draw_line(ex_s, ey_s - 1, ex_s, ey_s + 1, TK["elec_white"], ch="|", glow=0.78)
            cv.set_cell(int(round(ex_s)), int(round(ey_s)), "@", TK["elec_white"], glow=0.88)

        # Blazing crisp crimson Devil Laser beam slicing diagonally across arena floor!
        if beam_on:
            hit_x = E.lerp(70.0, 99.0, beam_t)
            hit_y = E.lerp(33.5, 31.8, beam_t)
            cv.add_glow_segment(ex_s, ey_s, hit_x, hit_y, radius=4.8, color=TK["crimson"], strength=0.72, tint_bg=0.22)
            cv.add_glow_segment(ex_s, ey_s, hit_x, hit_y, radius=2.2, color=TK["red_hot"], strength=0.78, tint_bg=0.18)
            cv.draw_line(ex_s, ey_s, hit_x, hit_y, TK["crimson"], ch="#", glow=0.68, thickness=2)
            cv.draw_line(ex_s, ey_s, hit_x, hit_y, TK["red_hot"], ch="*", glow=0.80, thickness=1)
            cv.draw_line(ex_s, ey_s, hit_x, hit_y, TK["elec_white"], ch="\\", glow=0.88, thickness=1)
            for scx in range(70, int(hit_x) + 1):
                cv.set_cell(scx, 33, "=", TK["red_hot"] if (scx + f) % 2 == 0 else TK["amber"], glow=0.65)
            cv.add_glow_radial(hit_x, hit_y, 8.5, TK["red_hot"], strength=0.78, tint_bg=0.25)
            cv.add_glow_radial(hit_x, hit_y, 3.8, TK["elec_white"], strength=0.75, tint_bg=0.18)
            cv.set_cell(int(round(hit_x)), int(round(hit_y - 1)), "@", TK["elec_white"], glow=0.88)
            draw_sparks(cv, hit_x, hit_y - 0.5, ((f - 15) * 0.14) % 0.65 + 0.08, count=20, speed=24.0,
                        color_a=TK["gold_hi"], color_b=TK["crimson"], up_bias=24.0, seed=1100 + f)
            for sm in range(9):
                smx = hit_x + math.sin(f * 0.7 + sm) * 4.0 - sm * 0.5
                smy = hit_y - 2.0 - sm * 1.1
                cv.set_cell(int(round(smx)), int(round(smy)), "o" if sm < 4 else ":",
                            E.lerp_rgb(TK["crimson"], TK["devil_violet"], sm / 9.0), glow=0.22)
        elif 25 <= f <= 28:
            fade_s = max(0.0, 1.0 - (f - 24) / 5.0)
            for scx in range(70, 99):
                cv.set_cell(scx, 33, "-" if scx % 2 == 0 else ".", E.scale_rgb(TK["crimson"], fade_s), glow=0.35 * fade_s)
            draw_sparks(cv, 84, 33, (f - 24) * 0.15, count=10, speed=16.0,
                        color_a=TK["red_hot"], color_b=TK["devil_violet"], up_bias=16.0, seed=1200 + f)

        draw_arcade_brackets(cv, TK["crimson"], TK["devil_violet"])
        cv.put_text(3, 1, " DEVIL JIN // AWAKENED ", TK["red_hot"], bg=(16, 4, 18), glow=0.35)
        cv.put_text(COLS - 19, 1, " DEVIL GENE: 100% ", TK["gold_hi"] if beam_on else TK["crimson"], bg=(16, 4, 18), glow=0.32)
        cv.put_text(3, ROWS - 2, " INFERNO LASER // f+1+2 ", TK["steel_light"], bg=(10, 4, 14), glow=0.20)

        im = E.render_canvas(
            cv, font_size=FONT_SIZE, scanlines=0.13,
            bloom_strength=0.46 + flash * 0.16, bloom_radius=7.0,
            chromatic=chrom, vignette=0.26, grain=0.0,
            tint_rgb=tint_c, tint_alpha=tint_a, frame_seed=f,
        )
        frames.append(im)
        if f == 18:
            key_cv = cv

    return E.export_piece(
        ROOT, "03_jin_kazama_laser",
        title="Jin Kazama — Devil Form",
        category=CATEGORY,
        description="Devil Jin unfurls massive jet-black feathered wings framed cleanly by rising crimson-violet aura flames before firing a blazing diagonal Devil Laser beam across the arena floor.",
        frames=frames,
        ascii_keyframe=key_cv,
        durations_ms=durs,
        colors=COLORS,
        tags=["tekken", "jin", "devil_jin", "laser", "wings", "crimson"],
    )


# ===========================================================================
# PIECE 4: 04_heihachi_headbutt
# ===========================================================================
def _draw_heihachi(
    dr: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    roar: float,
    flex: float,
    rim_col: E.RGB,
    accent_col: E.RGB,
) -> None:
    """Towering Heihachi Mishima with razor-sharp wide-swept white hair horns & bold white mustache."""
    drop = flex * 7.0
    hip_y = cy + 28 + drop * 0.5
    l_knee, l_ank = (cx - 46, cy + 68), (cx - 58, cy + 104)
    r_knee, r_ank = (cx + 46, cy + 68), (cx + 58, cy + 104)

    # Dark navy-black karate gi pants (clean shaded volumes!)
    _draw_limb(dr, (cx - 22, hip_y), l_knee, 24, 19, TK["gi_black"], lit=TK["gi_black_mid"], rim=TK["gi_black_hi"])
    _draw_limb(dr, l_knee, l_ank, 20, 15, TK["gi_black"], lit=TK["gi_black_mid"], rim=TK["gi_black_hi"])
    _draw_limb(dr, (cx + 22, hip_y), r_knee, 24, 19, TK["gi_black"], lit=TK["gi_black_mid"], rim=TK["gi_black_hi"])
    _draw_limb(dr, r_knee, r_ank, 20, 15, TK["gi_black"], lit=TK["gi_black_mid"], rim=TK["gi_black_hi"])

    for (ax, ay, sd) in [(l_ank[0], l_ank[1], -1), (r_ank[0], r_ank[1], 1)]:
        dr.polygon([(ax - 12, ay), (ax + 12, ay), (ax + sd * 20, ay + 11), (ax - sd * 10, ay + 11)], fill=TK["skin_mid"])

    # Lower navy-black gi skirt with subtle crisp gold tiger emblem hint
    dr.polygon([(cx - 40, hip_y - 4), (cx + 40, hip_y - 4), (cx + 52, hip_y + 38), (cx - 52, hip_y + 38)],
               fill=TK["gi_black"])
    dr.line([(cx - 40, hip_y - 4), (cx - 52, hip_y + 38)], fill=TK["gi_black_hi"], width=2)
    dr.line([(cx + 40, hip_y - 4), (cx + 52, hip_y + 38)], fill=TK["gi_black_hi"], width=2)
    # Bold stylized gold/amber tiger stripe claw marks on right skirt
    dr.line([(cx + 12, hip_y + 10), (cx + 36, hip_y + 14)], fill=TK["gold"], width=3)
    dr.line([(cx + 10, hip_y + 19), (cx + 40, hip_y + 23)], fill=TK["amber"], width=3)
    dr.line([(cx + 16, hip_y + 28), (cx + 34, hip_y + 31)], fill=TK["gold"], width=2)

    # Massive muscular sleeveless navy-black gi torso (deep contrast vs bare chest!)
    sh_y = cy - 44 + drop
    torso_w = 50 + flex * 5
    # Muscular bare chest center
    dr.polygon([
        (cx - 28, sh_y), (cx + 28, sh_y),
        (cx + 18, hip_y - 8), (cx - 18, hip_y - 8),
    ], fill=TK["skin_mid"])
    dr.polygon([
        (cx - 21, sh_y + 4), (cx + 21, sh_y + 4),
        (cx + 13, sh_y + 34), (cx - 13, sh_y + 34),
    ], fill=TK["skin"])
    dr.line([(cx - 18, sh_y + 28), (cx + 18, sh_y + 28)], fill=TK["skin_dark"], width=3)
    dr.line([(cx, sh_y + 5), (cx, hip_y - 12)], fill=TK["skin_dark"], width=2)

    # Left & right deep navy-black karate gi jacket lapels (NO heavy white borders flooding the navy!)
    dr.polygon([(cx - torso_w, sh_y), (cx - 18, sh_y - 4), (cx - 6, hip_y - 8), (cx - 38, hip_y - 6)], fill=TK["gi_black"])
    dr.polygon([(cx + torso_w, sh_y), (cx + 18, sh_y - 4), (cx + 6, hip_y - 8), (cx + 38, hip_y - 6)], fill=TK["gi_black"])
    dr.polygon([(cx - torso_w + 4, sh_y + 2), (cx - 32, sh_y), (cx - 22, hip_y - 8), (cx - 38, hip_y - 6)], fill=TK["gi_black_mid"])
    dr.polygon([(cx + torso_w - 4, sh_y + 2), (cx + 32, sh_y), (cx + 22, hip_y - 8), (cx + 38, hip_y - 6)], fill=TK["gi_black_mid"])
    # Subtle blue-slate inner lapel trim
    dr.line([(cx - 18, sh_y - 2), (cx - 6, hip_y - 8)], fill=TK["gi_black_hi"], width=3)
    dr.line([(cx + 18, sh_y - 2), (cx + 6, hip_y - 8)], fill=TK["gi_black_hi"], width=3)
    # Crisp small golden tiger crest emblem on left chest
    dr.polygon([(cx - 38, sh_y + 18), (cx - 24, sh_y + 14), (cx - 21, sh_y + 27), (cx - 32, sh_y + 32)], fill=TK["gold"])
    dr.line([(cx - 34, sh_y + 22), (cx - 24, sh_y + 22)], fill=TK["gi_black"], width=2)

    # Gold & crimson championship belt / obi
    dr.polygon([(cx - 39, hip_y - 10), (cx + 39, hip_y - 10), (cx + 41, hip_y + 4), (cx - 41, hip_y + 4)], fill=TK["gold"])
    dr.line([(cx - 38, hip_y - 3), (cx + 38, hip_y - 3)], fill=TK["crimson"], width=4)
    dr.ellipse((cx - 8, hip_y - 9, cx + 8, hip_y + 5), fill=TK["crimson"])
    dr.polygon([(cx - 6, hip_y + 4), (cx - 18, hip_y + 30), (cx - 10, hip_y + 33), (cx, hip_y + 6)], fill=TK["crimson"])
    dr.polygon([(cx + 6, hip_y + 4), (cx + 20, hip_y + 28), (cx + 12, hip_y + 32), (cx + 1, hip_y + 6)], fill=TK["gold"])

    # Flexing muscular arms & dark crimson-gold gauntlets
    arm_out = 16.0 * flex
    for sd in (-1, 1):
        sh = (cx + sd * (torso_w - 4), sh_y + 8)
        elb = (cx + sd * (torso_w + 18 + arm_out * 0.5), sh_y + 44 - flex * 7)
        fist = (cx + sd * (torso_w + 8 + arm_out), hip_y + 6 - flex * 11)
        _draw_limb(dr, sh, elb, 16, 13, TK["skin_mid"], lit=TK["skin"], rim=rim_col if sd == 1 else None)
        _draw_limb(dr, elb, fist, 13, 11, TK["skin"], lit=TK["skin_hi"])
        dr.ellipse((fist[0] - 13, fist[1] - 13, fist[0] + 13, fist[1] + 13), fill=TK["gi_black_mid"])
        dr.line([(fist[0] - 9, fist[1] - 2), (fist[0] + 9, fist[1] - 2)], fill=TK["crimson"], width=4)
        dr.ellipse((fist[0] - 13, fist[1] - 13, fist[0] + 13, fist[1] + 13), outline=accent_col, width=2)

    # Thick bull neck & iconic bald-center Heihachi head
    hx, hy = cx, sh_y - 24 + drop * 0.3
    _draw_limb(dr, (cx, sh_y + 2), (hx, hy + 12), 18, 15, TK["skin_mid"], lit=TK["skin"])

    # Clean bald scalp & rugged angular face (NO white outline halo merging into horns!)
    dr.polygon([
        (hx - 17, hy - 14), (hx - 10, hy - 22), (hx + 10, hy - 22), (hx + 17, hy - 14),
        (hx + 18, hy + 6), (hx + 12, hy + 21), (hx - 12, hy + 21), (hx - 18, hy + 6),
    ], fill=TK["skin"])
    dr.polygon([
        (hx + 1, hy - 21), (hx + 16, hy - 14), (hx + 17, hy + 6), (hx + 11, hy + 20), (hx + 1, hy + 20),
    ], fill=TK["skin_hi"])
    # Subtle bald crown shade curve separating scalp from outer horns
    dr.line([(hx - 16, hy - 13), (hx - 9, hy - 22), (hx + 9, hy - 22), (hx + 16, hy - 13)], fill=TK["skin_dark"], width=2)

    # ICONIC RAZOR-SHARP WIDE-SWEPT TWIN WHITE HAIR HORNS (unmistakable crescent wings, NOT stubby bunny ears!)
    for sd in (-1, 1):
        horn_poly = [
            (hx + sd * 15, hy + 2),     # temple base
            (hx + sd * 34, hy - 3),     # sweep WIDE outward horizontally!
            (hx + sd * 56, hy - 15),    # wide flared lower crescent curve
            (hx + sd * 68, hy - 36),    # razor-sharp soaring outer wing tip!
            (hx + sd * 48, hy - 25),    # sharp inner underside scoop
            (hx + sd * 36, hy - 28),    # sharp secondary spike
            (hx + sd * 24, hy - 16),    # inner swept ridge
            (hx + sd * 15, hy - 10),    # temple root
        ]
        dr.polygon(horn_poly, fill=TK["silver"])
        dr.polygon([
            (hx + sd * 19, hy - 4), (hx + sd * 50, hy - 16), (hx + sd * 64, hy - 33), (hx + sd * 34, hy - 18),
        ], fill=TK["silver_hi"])
        dr.line([
            (hx + sd * 17, hy + 1), (hx + sd * 35, hy - 4),
            (hx + sd * 56, hy - 15), (hx + sd * 67, hy - 35),
        ], fill=TK["elec_white"], width=2)

    # Fierce dark-outlined bushy angled white eyebrows
    dr.polygon([(hx - 17, hy - 5), (hx - 3, hy - 1), (hx - 3, hy - 6), (hx - 18, hy - 11)], fill=TK["silver_hi"])
    dr.polygon([(hx + 17, hy - 5), (hx + 3, hy - 1), (hx + 3, hy - 6), (hx + 18, hy - 11)], fill=TK["silver_hi"])
    # Dark eye sockets so glowing eyes pierce cleanly!
    dr.rectangle((hx - 13, hy - 1, hx - 4, hy + 3), fill=TK["hair_dark"])
    dr.rectangle((hx + 4, hy - 1, hx + 13, hy + 3), fill=TK["hair_dark"])
    dr.rectangle((hx - 11, hy, hx - 6, hy + 2), fill=TK["elec_white"] if roar > 0.3 else TK["gold_hi"])
    dr.rectangle((hx + 6, hy, hx + 11, hy + 2), fill=TK["elec_white"] if roar > 0.3 else TK["gold_hi"])

    # Dark roaring mouth framed sharply under WIDE BUSHY WHITE MUSTACHE!
    if roar > 0.25:
        mh = int(6 + roar * 6)
        dr.rectangle((hx - 11, hy + 10, hx + 11, hy + 10 + mh), fill=TK["red_dark"])
        dr.line([(hx - 8, hy + 11), (hx + 8, hy + 11)], fill=TK["elec_white"], width=2)
    else:
        dr.line([(hx - 9, hy + 14), (hx + 9, hy + 14)], fill=TK["skin_dark"], width=3)

    # Massive sweeping white Heihachi mustache (bold, unmistakable silhouette!)
    dr.polygon([(hx, hy + 4), (hx - 16, hy + 4), (hx - 31, hy + 15), (hx - 14, hy + 12), (hx - 1, hy + 9)], fill=TK["elec_white"])
    dr.polygon([(hx, hy + 4), (hx + 16, hy + 4), (hx + 31, hy + 15), (hx + 14, hy + 12), (hx + 1, hy + 9)], fill=TK["elec_white"])


def build_04_heihachi_headbutt() -> dict:
    n_frames = 32
    frames = []
    durs = []
    key_cv = None

    for f in range(n_frames):
        roar = 0.15
        flex = 0.0
        pillars_on = False
        pillar_pow = 0.0
        flash = 0.0
        chrom = 0
        sx, sy = 0, 0
        tint_c, tint_a = None, 0.0

        if f <= 8:
            u = smoothstep(f / 8.0)
            flex = 0.15 + 0.25 * math.sin(u * math.pi * 0.5)
            roar = 0.15 + 0.25 * u
            dur = 78
        elif f <= 12:
            u = ease_out_cubic((f - 8) / 4.0)
            flex = 0.35 + 0.65 * u
            roar = 0.4 + 0.6 * u
            dur = 66
        elif f <= 21:
            pillars_on = True
            roar = 1.0
            flex = 1.0
            if f == 13:
                pillar_pow = 1.0
                flash = 0.80
                chrom = 2
                sx, sy = 0, 1
                tint_c, tint_a = TK["gold"], 0.04
                dur = 160
            elif f == 14:
                pillar_pow = 0.94
                flash = 0.48
                chrom = 2
                sx, sy = 1, -1
                dur = 96
            else:
                pillar_pow = max(0.55, 0.92 - (f - 14) * 0.045)
                flash = max(0.14, 0.36 - (f - 14) * 0.04)
                chrom = 1 if f in (15, 17) else 0
                sx = -1 if f == 15 else 0
                dur = 76
        else:
            u = smoothstep((f - 21) / 10.0)
            pillars_on = f <= 24
            pillar_pow = max(0.0, 0.42 * (1.0 - (f - 21) / 4.0))
            flex = E.lerp(1.0, 0.15, u)
            roar = E.lerp(0.85, 0.15, u)
            dur = 78
        durs.append(dur)

        cv = new_canvas(TK["bg_top"])
        sky_top = E.lerp_rgb((4, 6, 18), (18, 24, 52), flash * 0.55)
        sky_mid = E.lerp_rgb((9, 14, 34), (32, 32, 64), flash * 0.45)
        cv.fill_gradient_v(sky_top, sky_mid, 0, 27)
        cv.fill_gradient_v((18, 20, 32), (8, 9, 18), 27, ROWS)

        # Distant dojo pillars & eaves
        roof_col = E.lerp_rgb((24, 30, 52), (48, 58, 94), flash * 0.35)
        for rx in (7, 11, 92, 96):
            for ry in range(10, 27):
                cv.set_cell(rx, ry, "|", roof_col, glow=0.08)
        for x in range(2, 18):
            cv.set_cell(x, 10, "=", roof_col, glow=0.10)
        for x in range(86, 102):
            cv.set_cell(x, 10, "=", roof_col, glow=0.10)

        # Cracked stone dojo ring floor
        for x in range(COLS):
            cv.set_cell(x, 27, "=", TK["dojo_hi"] if not pillars_on else E.lerp_rgb(TK["dojo_hi"], TK["gold"], 0.4), glow=0.16)
        draw_floor_ellipse(cv, 52, 32.5, 42, 4.2, E.lerp_rgb(TK["dojo_hi"], TK["elec_cyan"], 0.25 + flash * 0.35), ch="auto", glow=0.20)
        cracks = [
            (20, 32, 8, 36), (20, 32, 32, 36), (20, 32, 28, 29),
            (84, 32, 96, 36), (84, 32, 72, 36), (84, 32, 76, 29),
            (52, 32, 40, 37), (52, 32, 64, 37),
        ]
        crack_col = E.lerp_rgb(TK["dojo_hi"], TK["gold"], min(1.0, pillar_pow * 0.85))
        for cr in cracks:
            cv.draw_line(*cr, crack_col, glow=0.16 + pillar_pow * 0.42)

        # Pre-strike storm gather directly over pillar points (y=3, below corner text!)
        if f <= 12:
            pre = f / 12.0
            for px in (19, 85):
                cv.add_glow_radial(px, 4, 6.5 + pre * 4.0, TK["gold"] if f % 2 == 0 else TK["elec_cyan"], strength=0.20 + pre * 0.38, tint_bg=0.12)
                if f >= 5 and f % 2 == 1:
                    draw_lightning_bolt(cv, px, 2, px + (2 if px == 19 else -2), 8 + pre * 6,
                                        outer_color=TK["elec_cyan"], core_color=TK["gold_hi"],
                                        segments=5, jitter=1.6, glow_radius=2.4, glow_strength=0.45,
                                        branches=0, seed=1300 + f + px)

        cv.add_glow_radial(52, 19, 19, TK["gold"] if pillars_on else TK["elec_blue"],
                           strength=0.18 + pillar_pow * 0.16 + flex * 0.14, tint_bg=0.10)

        # Render Heihachi cleanly
        img, dr = new_raster()
        rim_c = E.lerp_rgb(TK["silver_hi"], TK["gold_hi"], min(1.0, pillar_pow * 0.40))
        _draw_heihachi(dr, 208.0, 140.0, roar=roar, flex=flex, rim_col=rim_c, accent_col=TK["gold"])
        cv.composite_raster_ascii(
            img, ramp=E.RAMP_SIMPLE, edge_chars=True, edge_thresh=0.26,
            glow_thresh=0.66, glow_scale=0.42, bg_mix=0.20,
            x_off=sx, y_off=sy,
        )

        # RAZOR-SHARP TWIN GOLDEN-CYAN LIGHTNING PILLARS slamming down cleanly on both sides!
        if pillars_on and pillar_pow > 0.05:
            for side_idx, px in enumerate((19, 85)):
                px_s = px + sx
                cv.add_glow_segment(px_s, 2, px_s, 32, radius=4.8 * pillar_pow + 1.5, color=TK["elec_cyan"], strength=0.58 * pillar_pow, tint_bg=0.16)
                cv.add_glow_segment(px_s, 2, px_s, 32, radius=2.6 * pillar_pow + 0.8, color=TK["gold"], strength=0.65 * pillar_pow, tint_bg=0.14)
                draw_lightning_bolt(
                    cv, px_s - 1.5, 2, px_s, 32,
                    outer_color=TK["elec_cyan"], core_color=TK["gold_hi"],
                    segments=12, jitter=2.1, glow_radius=3.4 * pillar_pow,
                    glow_strength=0.58 * pillar_pow, branches=2,
                    seed=1400 + f * 3 + side_idx * 19, bold_outer=(pillar_pow > 0.78),
                )
                draw_lightning_bolt(
                    cv, px_s + 1.5, 2, px_s, 32,
                    outer_color=TK["gold"], core_color=TK["elec_white"],
                    segments=12, jitter=1.8, glow_radius=2.6 * pillar_pow,
                    glow_strength=0.62 * pillar_pow, branches=1,
                    seed=1500 + f * 5 + side_idx * 23,
                )
                if f in (13, 14, 15, 17, 19):
                    tx_arc = 35 if side_idx == 0 else 69
                    draw_lightning_bolt(cv, px_s, 16 + (f % 3) * 2, tx_arc, 18,
                                        outer_color=TK["elec_cyan"], core_color=TK["elec_white"],
                                        segments=5, jitter=1.5, glow_radius=2.2, glow_strength=0.45,
                                        branches=0, seed=1600 + f + side_idx)
                cv.add_glow_radial(px_s, 32, 6.8 * pillar_pow + 1.5, TK["gold_hi"], strength=0.65 * pillar_pow, tint_bg=0.18)
                draw_sparks(cv, px_s, 32, ((f - 12.6) * 0.13) % 0.65 + 0.05, count=16, speed=24.0,
                            color_a=TK["gold_hi"], color_b=TK["elec_cyan"], up_bias=24.0, seed=1700 + f + side_idx * 7)

            rip_u = ((f - 13) % 5) / 4.0 if f >= 13 else 0.0
            draw_floor_ellipse(cv, 52 + sx, 32.5, 16 + rip_u * 28, 1.8 + rip_u * 2.5,
                               E.scale_rgb(TK["elec_cyan"], (1.0 - rip_u * 0.45) * pillar_pow), ch="auto", glow=0.42 * pillar_pow)
            draw_floor_ellipse(cv, 52 + sx, 32.5, 10 + rip_u * 17, 1.1 + rip_u * 1.7,
                               E.scale_rgb(TK["gold_hi"], pillar_pow), ch="=", glow=0.45 * pillar_pow)

        # Crisp dark-backed corner HUD (100% immune to pillar bloom!)
        draw_arcade_brackets(cv, TK["gold"], TK["elec_cyan"])
        cv.put_text(3, 1, " HEIHACHI MISHIMA // BOSS ", TK["gold_hi"], bg=(5, 8, 22), glow=0.35)
        cv.put_text(COLS - 19, 1, " IRON FIST LORD ", TK["elec_cyan"], bg=(5, 8, 22), glow=0.32)
        cv.put_text_center(ROWS - 2, " MISHIMA ZAIBATSU DOJO ", E.scale_rgb(TK["gold"], 0.90), bg=(6, 8, 18), glow=0.22)

        im = E.render_canvas(
            cv, font_size=FONT_SIZE, scanlines=0.13,
            bloom_strength=0.46 + flash * 0.16, bloom_radius=7.0,
            chromatic=chrom, vignette=0.25, grain=0.0,
            tint_rgb=tint_c, tint_alpha=tint_a, frame_seed=f,
        )
        frames.append(im)
        if f == 15:
            key_cv = cv

    return E.export_piece(
        ROOT, "04_heihachi_headbutt",
        title="Heihachi Mishima — Iron Fist Lightning",
        category=CATEGORY,
        description="Heihachi Mishima with razor-sharp twin upward-swept white hair horns, fierce bushy mustache, and navy-black karate gi roars in a cracked stone dojo ring summoning twin golden-cyan lightning pillars.",
        frames=frames,
        ascii_keyframe=key_cv,
        durations_ms=durs,
        colors=COLORS,
        tags=["tekken", "heihachi", "mishima", "lightning", "dojo", "gold", "cyan"],
    )


def build_qa_strip(results: list[dict], out_path: str) -> None:
    sample_indices = {
        "01_tekken_title": [0, 15, 25],
        "02_kazuya_ewgf": [6, 13, 18],
        "03_jin_kazama_laser": [4, 14, 18],
        "04_heihachi_headbutt": [6, 13, 18],
    }
    tw, th = 416, 285
    pad = 8
    label_h = 22
    sheet = Image.new("RGB", (3 * tw + 4 * pad, 4 * (th + label_h) + 5 * pad), (10, 12, 22))
    dr = ImageDraw.Draw(sheet)

    for row, meta in enumerate(results):
        pid = meta["id"]
        gif_path = os.path.join(ROOT, meta["gif"])
        im = Image.open(gif_path)
        idxs = sample_indices.get(pid, [0, im.n_frames // 2, im.n_frames - 1])
        for col, fi in enumerate(idxs):
            im.seek(min(fi, im.n_frames - 1))
            frame = im.convert("RGB").resize((tw, th), Image.Resampling.BILINEAR)
            x = pad + col * (tw + pad)
            y = pad + row * (th + label_h + pad)
            dr.rectangle((x - 1, y - 1, x + tw, y + th + label_h), outline=(48, 88, 148))
            sheet.paste(frame, (x, y + label_h))
            dr.text((x + 6, y + 4), f"{pid}  [frame {fi}]", fill=(230, 240, 255))

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    sheet.save(out_path)


def main() -> None:
    print(f"Canvas: {COLS}x{ROWS}, font={FONT_SIZE}, aspect={ASP:.4f}, raster={W_PX}x{H_PX}")
    builders = [
        build_01_tekken_title,
        build_02_kazuya_ewgf,
        build_03_jin_kazama_laser,
        build_04_heihachi_headbutt,
    ]
    results = []
    for fn in builders:
        meta = fn()
        results.append(meta)
        print(
            f"Exported {meta['id']}: {meta['frames']}f, "
            f"{meta['duration_total_ms']}ms, {meta['width']}x{meta['height']}, "
            f"{meta['size_kb']} KB"
        )
    qa_path = os.path.join(ROOT, "_qa", "tk_pack_01.png")
    build_qa_strip(results, qa_path)
    print(f"QA strip saved: {qa_path}")


if __name__ == "__main__":
    main()
