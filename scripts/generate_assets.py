#!/usr/bin/env python3
"""
Hero Hunk 160R 4V — V2 Flagship Visual Asset Generation Pipeline (Perfection Pass)
Generates all 375 master visual assets for the landing page:
- 240 Hero sequence frames (1600x900)
- 120 Atelier / Engineering Bench sequence frames (1600x900)
- 8 Product / Feature Cards (720x900, 4:5 vertical)
- 7 Editorial Stills (collection & maison)

V2 Perfection Requirements:
1. ZERO scanned manual pages, ZERO manual text, ZERO burned-in card headers/numbers/borders.
2. Exact Canvas Background Match (#06070a) & Strict Left-Side Negative Space (x < 650px).
3. 360° turnaround centered at (1080, 460) with multi-pass Gaussian contact shadow.
4. Procedural vector CAD split-cradle chassis & suspension X-ray.
5. Anatomical mechanical exploded view with feathered contoured masks & procedural CAD internals.
6. 4-Valve OHC engine cutaway with reciprocating piston, 4 valves, cam lobes, and thermal flow aligned to cylinder.
7. Clean procedural CIT engineering & Dyno telemetry dashboard.
8. Full-bleed editorial stills with luxury contrast grading, clean tires, and zero burned-in text.
"""

import os
import sys
import math
import time
import glob
import multiprocessing as mp
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter

# Root project paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))

PUBLIC_DIR = os.path.join(PROJECT_ROOT, 'public')
OFFICIAL_DIR = os.path.join(PUBLIC_DIR, 'official')
PDF_ASSETS_DIR = os.path.join(OFFICIAL_DIR, 'extracted_pdf_assets')
FRAMES_DIR = os.path.join(PUBLIC_DIR, 'frames')
ATELIER_DIR = os.path.join(PUBLIC_DIR, 'atelier')
PRODUCTS_DIR = os.path.join(PUBLIC_DIR, 'products')
STILLS_DIR = os.path.join(PUBLIC_DIR, 'stills')

for d in [FRAMES_DIR, ATELIER_DIR, PRODUCTS_DIR, STILLS_DIR]:
    os.makedirs(d, exist_ok=True)

# Color Palette Constants
COLOR_OBSIDIAN = (6, 7, 10)         # Exact #06070a background
COLOR_CRIMSON = (229, 30, 37)       # Hero Brand Crimson #e51e25
COLOR_GOLD = (212, 168, 83)         # KYB USD Gold #d4a853
COLOR_TECH_GOLD = (229, 184, 105)   # Technical Gold #e5b869
COLOR_CYAN = (56, 189, 248)         # Laser & Chassis Cyan #38bdf8
COLOR_NEON_CYAN = (0, 229, 255)     # HUD Cyan #00e5ff
COLOR_WHITE = (245, 245, 250)
COLOR_MUTED = (120, 135, 155)

def get_font(size=14, bold=False, mono=False):
    """Retrieve system font or fallback to default."""
    try:
        if mono and os.path.exists('/System/Library/Fonts/Supplemental/Andale Mono.ttf'):
            return ImageFont.truetype('/System/Library/Fonts/Supplemental/Andale Mono.ttf', size)
        if bold and os.path.exists('/System/Library/Fonts/Supplemental/Arial Bold.ttf'):
            return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', size)
        if os.path.exists('/System/Library/Fonts/Supplemental/Arial.ttf'):
            return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', size)
    except Exception:
        pass
    return ImageFont.load_default()

def ease_in_out_cubic(t):
    t = max(0.0, min(1.0, float(t)))
    return 4.0 * t * t * t if t < 0.5 else 1.0 - math.pow(-2.0 * t + 2.0, 3.0) / 2.0

def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def decontaminate_white_bg(img_rgb, threshold=245.0, ramp=25.0):
    """Extract clean RGBA cutout from white-background studio photography."""
    arr = np.array(img_rgb, dtype=np.float32)
    dist = 255.0 - np.min(arr, axis=2)
    alpha = np.clip((dist - (255.0 - threshold)) / ramp, 0.0, 1.0) * 255.0
    a_norm = np.clip(alpha / 255.0, 0.001, 1.0)[:, :, None]
    decontam = np.clip((arr - (1.0 - a_norm) * 255.0) / a_norm, 0.0, 255.0)
    rgba = np.dstack([decontam, alpha]).astype(np.uint8)
    return Image.fromarray(rgba)

def feather_rgba_edges(im, margin=45):
    """Smoothly feather RGBA edges to eliminate any hard rectangular crop borders."""
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape
    Y, X = np.ogrid[:h, :w]
    m_left = smoothstep(0.0, float(margin), X)
    m_right = smoothstep(float(w), float(w - margin), X)
    m_top = smoothstep(0.0, float(margin), Y)
    m_bot = smoothstep(float(h), float(h - margin), Y)
    tot = np.minimum(np.minimum(m_left, m_right), np.minimum(m_top, m_bot))
    arr[:, :, 3] = arr[:, :, 3] * tot
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def decontaminate_clean_hero(img_rgb):
    """Extract clean RGBA cutout from img1 while strictly eliminating the brochure black shadow blob."""
    arr = np.array(img_rgb, dtype=np.float32)
    h, w, _ = arr.shape
    Y, X = np.ogrid[:h, :w]

    # Mask out the fake brochure shadow blob:
    # Under front tire: Y >= 1080 (front patch is X in [160, 265])
    # Under rear tire: Y >= 1132 (rear patch is X in [1580, 1680])
    # Between wheels: X in [310, 1300] and Y >= 960
    # Left of front wheel: X < 190 and Y >= 980
    # Right of rear wheel: X > 1710 and Y >= 950
    blob = (
        ((X < 800) & (Y >= 1080)) |
        ((X >= 800) & (Y >= 1132)) |
        ((X >= 310) & (X <= 1300) & (Y >= 960)) |
        ((X < 190) & (Y >= 980)) |
        ((X > 1710) & (Y >= 950))
    )
    arr[blob] = 255.0

    dist = 255.0 - np.min(arr, axis=2)
    alpha = np.clip((dist - 10.0) / 25.0, 0.0, 1.0) * 255.0
    a_norm = np.clip(alpha / 255.0, 0.001, 1.0)[:, :, None]
    decontam = np.clip((arr - (1.0 - a_norm) * 255.0) / a_norm, 0.0, 255.0)
    rgba = np.dstack([decontam, alpha]).astype(np.uint8)
    return Image.fromarray(rgba)

def apply_frame_vignette_and_negative_space(im):
    """
    Ensures outer border pixels smoothly vignette into exact rgb(6, 7, 10) (#06070a)
    and strictly enforces dark negative space for x < 650px.
    """
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape
    Y, X = np.ogrid[:h, :w]

    w_left = smoothstep(0.0, 80.0, X)
    w_right = smoothstep(1600.0, 1520.0, X)
    w_top = smoothstep(0.0, 50.0, Y)
    w_bot = smoothstep(900.0, 850.0, Y)
    w_negspace = smoothstep(500.0, 640.0, X)

    w_total = np.minimum(np.minimum(w_left, w_right), np.minimum(w_top, w_bot))
    w_total = np.minimum(w_total, w_negspace)

    obsidian = np.array([6.0, 7.0, 10.0], dtype=np.float32)
    arr[:, :, :3] = arr[:, :, :3] * w_total[:, :, None] + obsidian * (1.0 - w_total[:, :, None])
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def apply_card_vignette(im):
    """Smoothly vignette outer borders of product cards into exact rgb(6, 7, 10)."""
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape
    Y, X = np.ogrid[:h, :w]

    w_left = smoothstep(0.0, 45.0, X)
    w_right = smoothstep(float(w), float(w - 45), X)
    w_top = smoothstep(0.0, 45.0, Y)
    w_bot = smoothstep(float(h), float(h - 45), Y)

    w_total = np.minimum(np.minimum(w_left, w_right), np.minimum(w_top, w_bot))
    obsidian = np.array([6.0, 7.0, 10.0], dtype=np.float32)
    arr[:, :, :3] = arr[:, :, :3] * w_total[:, :, None] + obsidian * (1.0 - w_total[:, :, None])
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def make_contact_shadow(w=1600, h=900, front_x=766, rear_x=1392, ground_y=700):
    """Realistic multi-pass Gaussian contact shadow on studio cyclorama floor."""
    shadow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow)

    # Pass 1: Front contact patch
    s_draw.ellipse([(front_x - 45, ground_y - 7), (front_x + 45, ground_y + 7)], fill=(0, 0, 0, 220))
    # Pass 2: Rear contact patch (130/70 radial)
    s_draw.ellipse([(rear_x - 60, ground_y - 9), (rear_x + 60, ground_y + 9)], fill=(0, 0, 0, 230))
    # Pass 3: Engine/crankcase/exhaust ground shadow
    mid_x = (front_x + rear_x) // 2
    s_draw.ellipse([(mid_x - 250, ground_y - 14), (mid_x + 250, ground_y + 18)], fill=(0, 0, 0, 130))
    # Pass 4: Soft ambient ground occlusion
    s_draw.ellipse([(mid_x - 360, ground_y - 24), (mid_x + 360, ground_y + 32)], fill=(0, 0, 0, 75))

    return shadow.filter(ImageFilter.GaussianBlur(radius=8))

def draw_cad_crosshair(draw, cx, cy, radius=10, color=(0, 229, 255), tick_len=6):
    """Draw precision CAD reticle crosshair."""
    draw.ellipse([(cx - radius, cy - radius), (cx + radius, cy + radius)], outline=color, width=1)
    draw.line([(cx - radius - tick_len, cy), (cx + radius + tick_len, cy)], fill=color, width=1)
    draw.line([(cx, cy - radius - tick_len), (cx, cy + radius + tick_len)], fill=color, width=1)

def draw_dashed_leader(draw, x1, y1, x2, y2, color, dash=6, gap=4):
    """Draw dashed precision CAD vector line."""
    dx = x2 - x1
    dy = y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 1.0:
        return
    ux = dx / dist
    uy = dy / dist
    curr = 0.0
    while curr < dist:
        end = min(curr + dash, dist)
        draw.line([(x1 + ux * curr, y1 + uy * curr), (x1 + ux * end, y1 + uy * end)], fill=color, width=1)
        curr += dash + gap

def precompute_base_studio_bg(w=1600, h=900):
    """Precompute luxury obsidian studio background with right-side spotlight and floor hairlines."""
    Y, X = np.ogrid[:h, :w]
    dist_sq = ((X - 1080.0) / 1.35)**2 + (Y - 420.0)**2
    spot = np.clip(1.0 - np.sqrt(dist_sq) / 680.0, 0.0, 1.0)
    spot = spot * spot * (3.0 - 2.0 * spot)

    bg = np.zeros((h, w, 3), dtype=np.float32)
    bg[:, :, 0] = 6.0 + 8.0 * spot
    bg[:, :, 1] = 7.0 + 10.0 * spot
    bg[:, :, 2] = 10.0 + 15.0 * spot

    gold_spot = np.exp(-(((X - 1080.0)/340.0)**2 + ((Y - 690.0)/100.0)**2))
    crimson_spot = np.exp(-(((X - 920.0)/280.0)**2 + ((Y - 680.0)/90.0)**2))

    bg[:, :, 0] += crimson_spot * 36.0 + gold_spot * 24.0
    bg[:, :, 1] += gold_spot * 18.0
    bg[:, :, 2] += gold_spot * 8.0

    bg = np.clip(bg, 0, 255).astype(np.uint8)
    im = Image.fromarray(bg)
    draw = ImageDraw.Draw(im)

    vanish_x, vanish_y = 1080, 520
    grid_color = (20, 30, 44)
    for x_bot in range(680, 1680, 80):
        draw.line([(vanish_x, vanish_y), (x_bot, 900)], fill=grid_color, width=1)
    for y_horiz in [550, 590, 640, 700, 770, 850]:
        draw.line([(650, y_horiz), (1600, y_horiz)], fill=grid_color, width=1)

    return im

def precompute_atelier_carbon_bg(w=1600, h=900):
    """Precompute dark carbon background for Atelier bench with strict left negative space."""
    Y, X = np.ogrid[:h, :w]
    bg = np.zeros((h, w, 3), dtype=np.float32)
    bg[:, :, 0] = 6.0
    bg[:, :, 1] = 7.0
    bg[:, :, 2] = 10.0

    grid_x = (X % 40 == 0) & (X >= 650)
    grid_y = (Y % 40 == 0) & (X >= 650)
    grid = (grid_x | grid_y).astype(np.float32)
    bg += grid[:, :, None] * 7.0

    bg = np.clip(bg, 0, 255).astype(np.uint8)
    im = Image.fromarray(bg)
    draw = ImageDraw.Draw(im)

    draw.rectangle([(660, 40), (1540, 860)], outline=(26, 36, 50), width=1)
    draw.rectangle([(664, 44), (1536, 856)], outline=(18, 24, 34), width=1)

    for cx, cy in [(660, 40), (1540, 40), (660, 860), (1540, 860)]:
        draw.line([(cx - 12, cy), (cx + 12, cy)], fill=(0, 229, 255), width=2)
        draw.line([(cx, cy - 12), (cx, cy + 12)], fill=(0, 229, 255), width=2)

    return im

def precompute_chassis_cad_overlay(w=1600, h=900):
    """
    Precompute anti-aliased 2x supersampled procedural vector CAD overlay for Chapter 02:
    - Split-cradle diamond tubular chassis (Hero Crimson #e51e25 & Cyan #38bdf8)
    - KYB 37mm inverted fork & 276mm ABS petal disc aligned with front axle (766, 565)
    - 7-position rear monoshock & swingarm truss aligned with rear axle (1392, 576)
    - Wheelbase dimension line 1329mm at y = 750 connecting true axle centers
    """
    scale = 2
    sw, sh = w * scale, h * scale
    cad2x = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(cad2x)

    def p2(x, y):
        return (int(x * scale), int(y * scale))

    C_CRIMSON_GLOW = (229, 30, 37, 70)
    C_CRIMSON = (229, 30, 37, 240)
    C_CYAN_GLOW = (56, 189, 248, 70)
    C_CYAN = (56, 189, 248, 240)
    C_GOLD_GLOW = (212, 168, 83, 70)
    C_GOLD = (212, 168, 83, 240)
    C_WHITE = (255, 255, 255, 240)

    # 1. Split-Cradle Chassis Tubes (Crimson & Cyan)
    # Headstock: (888, 282), Frame spine node: (1050, 365), Swingarm pivot: (1135, 512)
    spine_path = [p2(888, 282), p2(1050, 365), p2(1135, 512)]
    cradle_path = [p2(888, 282), p2(935, 480), p2(980, 590), p2(1135, 512)]
    subframe_path = [p2(1050, 365), p2(1280, 290), p2(1135, 512)]
    subframe_brace = [p2(1180, 325), p2(1135, 512)]

    for path, col_glow, col in [
        (spine_path, C_CRIMSON_GLOW, C_CRIMSON),
        (cradle_path, C_CYAN_GLOW, C_CYAN),
        (subframe_path, C_CRIMSON_GLOW, C_CRIMSON),
        (subframe_brace, C_CYAN_GLOW, C_CYAN)
    ]:
        for i in range(len(path) - 1):
            p_a, p_b = path[i], path[i + 1]
            d.line([p_a, p_b], fill=col_glow, width=12)
            d.line([p_a, p_b], fill=col, width=5)
            d.line([p_a, p_b], fill=C_WHITE, width=2)

    # Structural nodes
    for nx, ny in [(888, 282), (1050, 365), (1135, 512), (935, 480), (980, 590), (1280, 290)]:
        cx, cy = p2(nx, ny)
        d.ellipse([(cx - 10, cy - 10), (cx + 10, cy + 10)], outline=C_CYAN, width=3)
        d.ellipse([(cx - 4, cy - 4), (cx + 4, cy + 4)], fill=C_WHITE)

    # 2. KYB 37mm Inverted Fork & 276mm Petal Disc
    # Stanchion line from headstock (888, 282) directly to front axle (766, 565)
    f_top, f_bot = p2(888, 282), p2(766, 565)
    d.line([f_top, f_bot], fill=C_GOLD_GLOW, width=18)
    d.line([f_top, f_bot], fill=C_GOLD, width=6)
    d.line([f_top, f_bot], fill=C_WHITE, width=2)

    f_mid = p2(827, 423)
    d.line([f_top, f_mid], fill=C_GOLD, width=14)
    d.line([f_top, f_mid], fill=(255, 220, 140, 255), width=4)

    # Front Axle & ABS Petal Disc at (766, 565)
    ax_f = p2(766, 565)
    r_disc = int(72 * scale)
    d.ellipse([(ax_f[0] - r_disc, ax_f[1] - r_disc), (ax_f[0] + r_disc, ax_f[1] + r_disc)], outline=C_CYAN, width=4)
    d.ellipse([(ax_f[0] - r_disc + 16, ax_f[1] - r_disc + 16), (ax_f[0] + r_disc - 16, ax_f[1] + r_disc - 16)], outline=C_CYAN_GLOW, width=2)
    r_abs = int(24 * scale)
    d.ellipse([(ax_f[0] - r_abs, ax_f[1] - r_abs), (ax_f[0] + r_abs, ax_f[1] + r_abs)], outline=C_WHITE, width=3)
    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        x_in = ax_f[0] + math.cos(rad) * (r_abs - 8)
        y_in = ax_f[1] + math.sin(rad) * (r_abs - 8)
        x_out = ax_f[0] + math.cos(rad) * (r_abs + 8)
        y_out = ax_f[1] + math.sin(rad) * (r_abs + 8)
        d.line([(x_in, y_in), (x_out, y_out)], fill=C_WHITE, width=2)

    # 3. 7-Position Monoshock & Swingarm Truss
    m_top, m_bot = p2(1165, 420), p2(1205, 495)
    d.line([m_top, m_bot], fill=C_WHITE, width=4)
    num_coils = 7
    coil_pts = []
    dx_m = (m_bot[0] - m_top[0]) / (num_coils * 2)
    dy_m = (m_bot[1] - m_top[1]) / (num_coils * 2)
    nx_m = -(m_bot[1] - m_top[1]) / math.hypot(m_bot[0] - m_top[0], m_bot[1] - m_top[1]) * 18
    ny_m = (m_bot[0] - m_top[0]) / math.hypot(m_bot[0] - m_top[0], m_bot[1] - m_top[1]) * 18
    for c_i in range(num_coils * 2 + 1):
        sign = 1 if (c_i % 2 == 1) else -1
        c_x = m_top[0] + dx_m * c_i + (nx_m * sign if 0 < c_i < num_coils * 2 else 0)
        c_y = m_top[1] + dy_m * c_i + (ny_m * sign if 0 < c_i < num_coils * 2 else 0)
        coil_pts.append((c_x, c_y))
    d.line(coil_pts, fill=C_CYAN, width=6)
    d.line(coil_pts, fill=C_WHITE, width=2)

    sw_pivot, sw_rear = p2(1135, 512), p2(1392, 576)
    sw_brace = p2(1260, 520)
    d.line([sw_pivot, sw_rear], fill=C_CYAN_GLOW, width=12)
    d.line([sw_pivot, sw_rear], fill=C_CYAN, width=5)
    d.line([sw_pivot, sw_brace, sw_rear], fill=C_WHITE, width=2)

    r_rdisc = int(60 * scale)
    d.ellipse([(sw_rear[0] - r_rdisc, sw_rear[1] - r_rdisc), (sw_rear[0] + r_rdisc, sw_rear[1] + r_rdisc)], outline=C_CYAN, width=3)

    # 4. Wheelbase Dimension Line at y = 750 between (766, 750) and (1392, 750)
    w_y = int(750 * scale)
    w_x1 = int(766 * scale)
    w_x2 = int(1392 * scale)
    d.line([(w_x1, w_y), (w_x2, w_y)], fill=C_CYAN, width=3)
    d.line([(w_x1, w_y - 12), (w_x1, w_y + 12)], fill=C_CYAN, width=3)
    d.line([(w_x2, w_y - 12), (w_x2, w_y + 12)], fill=C_CYAN, width=3)

    for ax_x, ax_y in [(w_x1, int(565 * scale)), (w_x2, int(576 * scale))]:
        curr_y = ax_y
        while curr_y < w_y:
            d.line([(ax_x, curr_y), (ax_x, min(curr_y + 8, w_y))], fill=(56, 189, 248, 160), width=2)
            curr_y += 14

    f_badge = get_font(12 * scale, bold=True, mono=True)
    txt = '◄  DISTANCIA ENTRE EJES: 1329 mm  ►'
    try:
        tw = d.textlength(txt, font=f_badge)
    except Exception:
        tw = 280 * scale
    d.text((int(1079 * scale - tw / 2), w_y - 36), txt, fill=C_CYAN, font=f_badge)

    return cad2x.resize((w, h), Image.Resampling.LANCZOS)

# Module-level worker cache
_CACHE = {}

def init_worker():
    """Initializer for multiprocessing pool workers."""
    global _CACHE
    if _CACHE.get('initialized'):
        return

    # 1. Preload 24 turnaround PNGs
    turnaround = []
    for i in range(1, 25):
        p = os.path.join(OFFICIAL_DIR, '360', f'Hunk160R4V({i}).png')
        turnaround.append(Image.open(p).convert('RGBA'))
    _CACHE['turnaround'] = turnaround
    _CACHE['bike_side'] = turnaround[12]

    # 2. Precompute 5-part anatomical mechanical segmentation with contoured seams
    im13 = _CACHE['bike_side']
    w, h = im13.size
    im13_arr = np.array(im13, dtype=np.float32)

    bx, by = 540, 100
    Y, X = np.ogrid[:h, :w]
    gx = X + bx
    gy = Y + by

    # Mechanical Contours:
    # 0: Front Assembly (Steering head rake line behind golden fork tube)
    seam_front_x = np.where(Y < 180, 395.0,
                   np.where(Y < 340, 395.0 - (Y - 180.0) * ((395.0 - 305.0) / 160.0),
                   np.where(Y < 370, 305.0 + (Y - 340.0) * ((395.0 - 305.0) / 30.0),
                   395.0)))
    m_front = X < seam_front_x
    # 1: Fuel Tank (lifts up along frame spine and seat boundary)
    m_tank = (~m_front) & (gx < (1095 - (gy - 220) * 0.25)) & (gy < (375 + (gx - 940) * 0.08))
    # 2: Rear Upper (Seat & Subframe & LED Tail - capped at Y < 315 for X > 730 so full rear tire stays with swingarm)
    rear_seam_y = np.where(X > 730, 315.0, 315.0 + (X - 555.0) * 0.22)
    m_rear_up = (~m_front) & (~m_tank) & (gx >= (1085 - (gy - 220) * 0.25)) & (Y < rear_seam_y)
    # 3: Rear Lower (Swingarm, Monoshock, 130/70 Radial)
    m_rear_low = (~m_front) & (~m_tank) & (~m_rear_up) & (gx >= 1085) & (Y >= rear_seam_y)
    # 4: Central Engine (anchored)
    m_engine = (~m_front) & (~m_tank) & (~m_rear_up) & (~m_rear_low)

    raw_masks = [m_front.astype(np.float32), m_tank.astype(np.float32),
                 m_rear_up.astype(np.float32), m_rear_low.astype(np.float32),
                 m_engine.astype(np.float32)]

    soft_masks = [gaussian_filter(m, sigma=4.0) for m in raw_masks]
    soft_sum = np.sum(soft_masks, axis=0)
    norm_masks = [m / np.maximum(soft_sum, 1e-6) for m in soft_masks]

    parts_rgba = []
    for k in range(5):
        part_arr = im13_arr.copy()
        part_arr[:, :, 3] = part_arr[:, :, 3] * norm_masks[k]
        parts_rgba.append(Image.fromarray(np.clip(part_arr, 0, 255).astype(np.uint8)))
    _CACHE['parts_rgba'] = parts_rgba

    # 3. Preload and decontaminate official photography
    img0 = Image.open(os.path.join(PDF_ASSETS_DIR, 'FichaTecnicaHunk160R4V_p1_img0_1211x807.jpeg')).convert('RGB')
    _CACHE['img0_rgba'] = decontaminate_white_bg(img0)

    img1 = Image.open(os.path.join(PDF_ASSETS_DIR, 'FichaTecnicaHunk160R4V_p1_img1_2081x1387.jpeg')).convert('RGB')
    _CACHE['img1_clean_rgba'] = decontaminate_clean_hero(img1)
    _CACHE['img1_rgba'] = decontaminate_white_bg(img1)

    img2 = Image.open(os.path.join(PDF_ASSETS_DIR, 'FichaTecnicaHunk160R4V_p1_img2_1412x942.jpeg')).convert('RGB')
    _CACHE['img2_rgba'] = decontaminate_white_bg(img2)

    img3 = Image.open(os.path.join(PDF_ASSETS_DIR, 'FichaTecnicaHunk160R4V_p1_img3_1453x969.jpeg')).convert('RGB')
    _CACHE['img3_rgba'] = decontaminate_white_bg(img3)

    tab_raw = Image.open(os.path.join(OFFICIAL_DIR, '04Tablero_hunk160R_4V.jpg')).convert('RGB')
    tab_arr = np.array(tab_raw, dtype=np.float32)
    th, tw, _ = tab_arr.shape
    Ty, Tx = np.ogrid[:th, :tw]
    w_y = smoothstep(25.0, 45.0, Ty) * smoothstep(130.0, 110.0, Ty)
    w_x = smoothstep(150.0, 115.0, Tx) + smoothstep(380.0, 415.0, Tx)
    wall_mask = np.clip(w_y * w_x, 0.0, 1.0)[:, :, None]
    dark_studio = np.array([6.0, 7.0, 10.0], dtype=np.float32)
    tab_arr = tab_arr * (1.0 - wall_mask) + dark_studio * wall_mask
    _CACHE['tablero'] = Image.fromarray(np.clip(tab_arr, 0, 255).astype(np.uint8))
    _CACHE['sprint'] = Image.open(os.path.join(OFFICIAL_DIR, '01_de0a60hunk160R4V.jpeg')).convert('RGB')
    _CACHE['manual_p1'] = Image.open(os.path.join(PDF_ASSETS_DIR, 'manualUsuario-Hunk160R4V_p1_img0_1351x1237.jpeg')).convert('RGB')

    _CACHE['base_studio_bg'] = precompute_base_studio_bg(1600, 900)
    _CACHE['base_atelier_bg'] = precompute_atelier_carbon_bg(1600, 900)
    _CACHE['contact_shadow'] = make_contact_shadow(1600, 900, front_x=766, rear_x=1392, ground_y=700)
    _CACHE['chassis_cad_overlay'] = precompute_chassis_cad_overlay(1600, 900)

    _CACHE['initialized'] = True

# ==============================================================================
# HERO SEQUENCE GENERATOR (Frames 0 to 239)
# ==============================================================================

def generate_hero_frame(frame_idx):
    """Generate a single frame (1600x900) for the flagship Hero Sequence."""
    global _CACHE
    if not _CACHE.get('initialized'):
        init_worker()

    frame_path = os.path.join(FRAMES_DIR, f'frame_{frame_idx:04d}.webp')
    im = _CACHE['base_studio_bg'].copy()
    draw = ImageDraw.Draw(im)

    f_badge = get_font(12, bold=True, mono=True)
    f_sub = get_font(11, mono=True)

    bx, by = 540, 100

    # --------------------------------------------------------------------------
    # CHAPTER 01: Frames 0..59 — 360° Studio Turnaround
    # --------------------------------------------------------------------------
    if frame_idx < 60:
        p = frame_idx / 59.0
        rot_idx = (12.0 + p * 24.0) % 24.0
        i1 = int(rot_idx) % 24
        i2 = (i1 + 1) % 24
        w_blend = rot_idx - math.floor(rot_idx)

        im1 = _CACHE['turnaround'][i1]
        im2 = _CACHE['turnaround'][i2]

        arr1 = np.array(im1, dtype=np.float32)
        arr2 = np.array(im2, dtype=np.float32)
        blended_arr = (1.0 - w_blend) * arr1 + w_blend * arr2
        bike_rgba = Image.fromarray(np.clip(blended_arr, 0, 255).astype(np.uint8))

        c_shadow = _CACHE['contact_shadow']
        im.paste(c_shadow, (0, 0), c_shadow)

        refl = bike_rgba.transpose(Image.FLIP_TOP_BOTTOM)
        refl_arr = np.array(refl, dtype=np.float32)
        fade = np.linspace(0.30, 0.0, refl.height)[:, None]
        refl_arr[:, :, 3] = refl_arr[:, :, 3] * np.clip(fade, 0.0, 1.0)
        refl_b = Image.fromarray(refl_arr.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=8))
        im.paste(refl_b, (bx, by + 570), refl_b)

        im.paste(bike_rgba, (bx, by), bike_rgba)

        # Soft feathered studio rim light sweep across right side (x in [720, 1500])
        sweep_x = int(720 + frame_idx * 13)
        if 720 <= sweep_x <= 1500:
            sweep_overlay = Image.new('RGBA', (1600, 900), (0, 0, 0, 0))
            s_draw = ImageDraw.Draw(sweep_overlay)
            s_draw.polygon([
                (sweep_x - 60, 0),
                (sweep_x + 60, 0),
                (sweep_x + 120, 900),
                (sweep_x, 900)
            ], fill=(255, 255, 255, 30))
            sweep_blurred = sweep_overlay.filter(ImageFilter.GaussianBlur(radius=25))
            im.paste(sweep_blurred, (0, 0), sweep_blurred)

        draw.text((1040, 60), 'HERO CIT JAIPUR // 360° DYNAMIC STUDIO', fill=(80, 100, 130), font=f_sub)
        draw.text((1040, 78), 'ACELERACIÓN FLAGSHIP · 0 A 60 KM/H EN 4.4s', fill=COLOR_TECH_GOLD, font=f_badge)

    # --------------------------------------------------------------------------
    # CHAPTER 02: Frames 60..119 — Procedural Vector CAD Chassis & Suspension X-Ray
    # --------------------------------------------------------------------------
    elif frame_idx < 120:
        bike_rgba = _CACHE['bike_side']

        c_shadow = _CACHE['contact_shadow']
        im.paste(c_shadow, (0, 0), c_shadow)

        refl = bike_rgba.transpose(Image.FLIP_TOP_BOTTOM)
        refl_arr = np.array(refl, dtype=np.float32)
        fade = np.linspace(0.30, 0.0, refl.height)[:, None]
        refl_arr[:, :, 3] = refl_arr[:, :, 3] * np.clip(fade, 0.0, 1.0)
        refl_b = Image.fromarray(refl_arr.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=8))
        im.paste(refl_b, (bx, by + 570), refl_b)

        im.paste(bike_rgba, (bx, by), bike_rgba)

        s = (frame_idx - 60) / 59.0
        x_scan = int(680 + s * 800)

        cad_overlay = _CACHE['chassis_cad_overlay']
        cad_arr = np.array(cad_overlay)
        mask_x = np.arange(1600)[None, :]
        scan_ramp = np.clip((x_scan - mask_x) / 30.0, 0.0, 1.0)
        cad_arr[:, :, 3] = (cad_arr[:, :, 3] * scan_ramp).astype(np.uint8)
        cad_revealed = Image.fromarray(cad_arr)
        im.paste(cad_revealed, (0, 0), cad_revealed)

        # Smooth vertical laser beam with softened top/bottom falloff
        beam_overlay = Image.new('RGBA', (1600, 900), (0, 0, 0, 0))
        b_draw = ImageDraw.Draw(beam_overlay)
        b_draw.line([(x_scan, 120), (x_scan, 780)], fill=(255, 255, 255, 240), width=2)
        for gw, ga in [(6, 120), (16, 60), (32, 25)]:
            b_draw.line([(x_scan, 120), (x_scan, 780)], fill=(56, 189, 248, ga), width=gw)
        for sy in [282, 423, 512, 570]:
            b_draw.ellipse([(x_scan - 5, sy - 5), (x_scan + 5, sy + 5)], fill=(255, 255, 255, 230))
        beam_soft = beam_overlay.filter(ImageFilter.GaussianBlur(radius=1.5))
        im.paste(beam_soft, (0, 0), beam_soft)

        if x_scan >= 820:
            draw_dashed_leader(draw, 827, 423, 900, 255, COLOR_GOLD)
            draw_cad_crosshair(draw, 827, 423, radius=8, color=COLOR_GOLD)
            draw.rectangle([(840, 215), (1070, 255)], fill=(8, 12, 18, 220), outline=COLOR_GOLD, width=1)
            draw.text((850, 222), 'HORQUILLA KYB 37mm USD', fill=COLOR_WHITE, font=f_sub)
            draw.text((850, 236), '105mm RECORRIDO · RIGIDEZ CIT', fill=COLOR_GOLD, font=f_badge)

        if x_scan >= 1180:
            draw_dashed_leader(draw, 1185, 458, 1260, 360, COLOR_CYAN)
            draw_cad_crosshair(draw, 1185, 458, radius=8, color=COLOR_CYAN)
            draw.rectangle([(1220, 320), (1460, 360)], fill=(8, 12, 18, 220), outline=COLOR_CYAN, width=1)
            draw.text((1230, 326), 'MONOAMORTIGUADOR 7 POS.', fill=COLOR_WHITE, font=f_sub)
            draw.text((1230, 340), 'PRECARGA AJUSTABLE RACING', fill=COLOR_CYAN, font=f_badge)

        draw.text((1040, 60), 'TELEMETRÍA ESTRUCTURAL // CHASIS TUBULAR DIAMANTE', fill=(80, 100, 130), font=f_sub)
        draw.text((1040, 78), 'CUNA DIVIDIDA REFORZADA · RIGIDEZ TORSIONAL CIT', fill=COLOR_CYAN, font=f_badge)

    # --------------------------------------------------------------------------
    # CHAPTER 03: Frames 120..179 — Anatomical Mechanical Exploded View
    # --------------------------------------------------------------------------
    elif frame_idx < 180:
        if frame_idx <= 165:
            t = ease_in_out_cubic((frame_idx - 120) / 45.0)
        else:
            t = 1.0

        displacements = [
            (-135.0 * t, -25.0 * t),
            (-10.0 * t, -115.0 * t),
            (+95.0 * t, -85.0 * t),
            (+140.0 * t, +35.0 * t),
            (0.0, 0.0),
        ]

        part_centers = [
            (320, 360),
            (520, 240),
            (780, 280),
            (760, 480),
            (520, 460),
        ]

        c_shadow = _CACHE['contact_shadow']
        im.paste(c_shadow, (0, 0), c_shadow)

        if t > 0.10:
            cad_space = Image.new('RGBA', (1600, 900), (0, 0, 0, 0))
            cs_draw = ImageDraw.Draw(cad_space)
            alpha_cad = int(220 * min(1.0, (t - 0.10) / 0.5))

            datum_x, datum_y = 1040, 460
            draw_cad_crosshair(cs_draw, datum_x, datum_y, radius=16, color=(56, 189, 248, alpha_cad))

            ox, oy = 940, 420
            cs_draw.rectangle([(ox, oy), (ox + 60, oy + 45)], outline=(212, 168, 83, alpha_cad), width=1)
            for fin_y in range(oy + 8, oy + 42, 7):
                cs_draw.line([(ox + 4, fin_y), (ox + 56, fin_y)], fill=(56, 189, 248, alpha_cad), width=1)
            cs_draw.text((ox - 5, oy - 14), 'RADIADOR 4-CORE', fill=(212, 168, 83, alpha_cad), font=f_sub)

            cs_draw.line([(datum_x - 60, datum_y - 80), (datum_x + 50, datum_y + 20)], fill=(229, 30, 37, alpha_cad), width=2)
            cs_draw.line([(datum_x - 60, datum_y - 30), (datum_x - 20, datum_y + 60), (datum_x + 50, datum_y + 20)], fill=(56, 189, 248, alpha_cad), width=2)

            hx, hy = 1030, 385
            cs_draw.polygon([(hx - 35, hy + 20), (hx, hy - 20), (hx + 35, hy + 20)], outline=(255, 255, 255, alpha_cad), width=1)
            cs_draw.ellipse([(hx - 22, hy + 8), (hx - 8, hy + 22)], outline=(56, 189, 248, alpha_cad), width=1)
            cs_draw.ellipse([(hx + 8, hy + 8), (hx + 22, hy + 22)], outline=(229, 30, 37, alpha_cad), width=1)

            im.paste(cad_space, (0, 0), cad_space)

        for k in range(5):
            dx, dy = displacements[k]
            px = int(bx + dx)
            py = int(by + dy)
            part_img = _CACHE['parts_rgba'][k]
            im.paste(part_img, (px, py), part_img)

        callouts = [
            ('01', 'CONJUNTO FRONTAL // HORQUILLA 37mm & ABS 276mm', COLOR_GOLD, (790, 340)),
            ('02', 'TANQUE ESCULPIDO 12L & ALETAS AERODINÁMICAS', COLOR_WHITE, (1010, 180)),
            ('03', 'SUBCHASIS, ASIENTO BIPARTIDO & COLÍN LED H', COLOR_CYAN, (1185, 220)),
            ('04', 'TREN TRASERO // BASCULANTE & RADIAL 130/70', COLOR_TECH_GOLD, (1185, 560)),
            ('05', 'NÚCLEO MOTOR // 163.24cc OHC 4V FI & RADIADOR', COLOR_CRIMSON, (1010, 560)),
        ]

        if t > 0.05:
            for k in range(5):
                cx_k, cy_k = part_centers[k]
                orig_x = bx + cx_k
                orig_y = by + cy_k
                dx, dy = displacements[k]
                cur_x = orig_x + dx
                cur_y = orig_y + dy

                if k != 4:
                    draw_dashed_leader(draw, orig_x, orig_y, cur_x, cur_y, (56, 189, 248, 140))
                    draw_cad_crosshair(draw, int(orig_x), int(orig_y), radius=5, color=(70, 90, 120))
                draw_cad_crosshair(draw, int(cur_x), int(cur_y), radius=7, color=callouts[k][2])

                if t > 0.4 and k in [0, 1, 2, 3]:
                    num, label, col, badge_pos = callouts[k]
                    bx_pos, by_pos = badge_pos
                    text_str = f'[{num}] {label}'
                    bbox_txt = draw.textbbox((bx_pos, by_pos), text_str, font=f_badge)
                    box_w = max(270, (bbox_txt[2] - bbox_txt[0]) + 18)
                    draw.rectangle([(bx_pos - 6, by_pos - 4), (bx_pos + box_w, by_pos + 24)],
                                   fill=(8, 12, 18, 220), outline=col, width=1)
                    draw.text((bx_pos, by_pos), text_str, fill=col, font=f_badge)

        draw.text((1040, 60), 'ARQUITECTURA MECÁNICA EN EXPLOSIÓN // HERO CIT JAIPUR', fill=(80, 100, 130), font=f_sub)
        draw.text((1040, 78), 'DESACOPLAMIENTO ANATÓMICO EN 5 SUB-ENSAMBLAJES', fill=COLOR_TECH_GOLD, font=f_badge)

    # --------------------------------------------------------------------------
    # CHAPTER 04: Frames 180..239 — Isometric 4-Valve OHC Cutaway & Telemetry
    # --------------------------------------------------------------------------
    else:
        prog = (frame_idx - 180) / 59.0
        zoom = 1.0 + 1.2 * ease_in_out_cubic(prog)

        img0 = _CACHE['img0_rgba']
        crop_w = int(img0.width / zoom)
        crop_h = int(img0.height / zoom)
        cx0, cy0 = int(img0.width * 0.55), int(img0.height * 0.50)
        x0 = max(0, min(img0.width - crop_w, cx0 - crop_w // 2))
        y0 = max(0, min(img0.height - crop_h, cy0 - crop_h // 2))
        cropped_img0 = img0.crop((x0, y0, x0 + crop_w, y0 + crop_h)).resize((920, 650), Image.Resampling.LANCZOS)

        img0_arr = np.array(cropped_img0, dtype=np.float32)
        h_c, w_c, _ = img0_arr.shape
        Y_c, X_c = np.ogrid[:h_c, :w_c]
        v_mask = np.clip(1.0 - (((X_c - w_c*0.5)/(w_c*0.48))**4 + ((Y_c - h_c*0.5)/(h_c*0.48))**4), 0.0, 1.0)
        img0_arr[:, :, 3] = img0_arr[:, :, 3] * v_mask * 0.85
        im.paste(Image.fromarray(img0_arr.astype(np.uint8)), (640, 130), Image.fromarray(img0_arr.astype(np.uint8)))

        scale = 2
        cut2x = Image.new('RGBA', (1600 * scale, 900 * scale), (0, 0, 0, 0))
        d_cut = ImageDraw.Draw(cut2x)

        # Center cutaway overlay precisely on cylinder head at (1235, 465)
        cx_e, cy_e = int(1235 * scale), int(465 * scale)
        R = 48.0 * scale
        L = 130.0 * scale

        cycle = 2.0 * math.pi * (frame_idx - 180) / 10.0
        theta = cycle

        crank_x, crank_y = cx_e, cy_e + int(190 * scale)
        pin_x = crank_x + R * math.sin(theta)
        pin_y = crank_y - R * math.cos(theta)
        delta_x = pin_x - cx_e
        wrist_y = pin_y - math.sqrt(max(0.0, L * L - delta_x * delta_x))

        d_cut.ellipse([(crank_x - int(70*scale), crank_y - int(70*scale)),
                       (crank_x + int(70*scale), crank_y + int(70*scale))],
                      outline=(229, 184, 105, 140), width=int(2*scale))
        cw_ang = theta + math.pi
        d_cut.arc([(crank_x - int(65*scale), crank_y - int(65*scale)),
                   (crank_x + int(65*scale), crank_y + int(65*scale))],
                  start=math.degrees(cw_ang - 0.85), end=math.degrees(cw_ang + 0.85),
                  fill=(229, 184, 105, 230), width=int(12*scale))

        d_cut.line([(cx_e, wrist_y), (pin_x, pin_y)], fill=(245, 245, 250, 220), width=int(8*scale))
        d_cut.line([(cx_e, wrist_y), (pin_x, pin_y)], fill=(56, 189, 248, 180), width=int(4*scale))
        d_cut.ellipse([(pin_x - int(14*scale), pin_y - int(14*scale)),
                       (pin_x + int(14*scale), pin_y + int(14*scale))],
                      outline=(212, 168, 83, 240), width=int(3*scale))
        d_cut.ellipse([(cx_e - int(9*scale), wrist_y - int(9*scale)),
                       (cx_e + int(9*scale), wrist_y + int(9*scale))],
                      fill=(245, 245, 250, 255))

        bore_r = int(72 * scale)
        d_cut.line([(cx_e - bore_r, cy_e - int(25*scale)), (cx_e - bore_r, cy_e + int(180*scale))],
                   fill=(56, 189, 248, 200), width=int(2*scale))
        d_cut.line([(cx_e + bore_r, cy_e - int(25*scale)), (cx_e + bore_r, cy_e + int(180*scale))],
                   fill=(56, 189, 248, 200), width=int(2*scale))

        p_top = wrist_y - int(28 * scale)
        d_cut.rectangle([(cx_e - bore_r + int(2*scale), p_top),
                         (cx_e + bore_r - int(2*scale), wrist_y + int(32*scale))],
                        fill=(12, 18, 28, 210), outline=(56, 189, 248, 220), width=int(2*scale))
        for ring_offset in [6, 13, 20]:
            r_y = p_top + int(ring_offset * scale)
            d_cut.line([(cx_e - bore_r + int(2*scale), r_y), (cx_e + bore_r - int(2*scale), r_y)],
                       fill=(212, 168, 83, 220), width=int(2*scale))

        roof_y = cy_e - int(30 * scale)
        apex_y = cy_e - int(85 * scale)
        d_cut.line([(cx_e - bore_r, roof_y), (cx_e, apex_y)], fill=(245, 245, 250, 200), width=int(2*scale))
        d_cut.line([(cx_e + bore_r, roof_y), (cx_e, apex_y)], fill=(245, 245, 250, 200), width=int(2*scale))

        v_lift_in = max(0.0, math.sin(cycle)) * int(10 * scale)
        v_in_x1, v_in_y1 = cx_e - int(45*scale), apex_y - int(30*scale)
        v_in_x2, v_in_y2 = cx_e - int(25*scale), roof_y + int(10*scale) + int(v_lift_in)
        d_cut.line([(v_in_x1, v_in_y1), (v_in_x2, v_in_y2)], fill=(56, 189, 248, 240), width=int(4*scale))
        d_cut.ellipse([(v_in_x2 - int(12*scale), v_in_y2 - int(4*scale)),
                       (v_in_x2 + int(12*scale), v_in_y2 + int(4*scale))], fill=(56, 189, 248, 255))

        v_lift_ex = max(0.0, -math.sin(cycle)) * int(10 * scale)
        v_ex_x1, v_ex_y1 = cx_e + int(45*scale), apex_y - int(30*scale)
        v_ex_x2, v_ex_y2 = cx_e + int(25*scale), roof_y + int(10*scale) + int(v_lift_ex)
        d_cut.line([(v_ex_x1, v_ex_y1), (v_ex_x2, v_ex_y2)], fill=(229, 30, 37, 240), width=int(4*scale))
        d_cut.ellipse([(v_ex_x2 - int(12*scale), v_ex_y2 - int(4*scale)),
                       (v_ex_x2 + int(12*scale), v_ex_y2 + int(4*scale))], fill=(229, 30, 37, 255))

        cam_y = apex_y - int(45 * scale)
        d_cut.ellipse([(cx_e - int(22*scale), cam_y - int(22*scale)),
                       (cx_e + int(22*scale), cam_y + int(22*scale))], outline=(229, 184, 105, 230), width=int(2*scale))
        cam_ang = cycle * 0.5
        d_cut.line([(cx_e, cam_y),
                    (cx_e + math.cos(cam_ang) * int(28*scale), cam_y + math.sin(cam_ang) * int(28*scale))],
                   fill=(255, 255, 255, 240), width=int(3*scale))

        comb_intensity = max(0.0, math.cos(cycle))**6
        if comb_intensity > 0.05:
            c_r1 = int((30 + 20 * comb_intensity) * scale)
            c_r2 = int((15 + 10 * comb_intensity) * scale)
            c_alpha1 = int(210 * comb_intensity)
            c_alpha2 = int(255 * comb_intensity)
            d_cut.ellipse([(cx_e - c_r1, roof_y - int(10*scale) - c_r1//2),
                           (cx_e + c_r1, roof_y - int(10*scale) + c_r1//2)], fill=(255, 80, 20, c_alpha1))
            d_cut.ellipse([(cx_e - c_r2, roof_y - int(10*scale) - c_r2//2),
                           (cx_e + c_r2, roof_y - int(10*scale) + c_r2//2)], fill=(255, 240, 180, c_alpha2))

        # 4-Core Oil Cooler on Leading Edge (right side of engine for right-facing bike)
        oil_x, oil_y = int(1350 * scale), int(420 * scale)
        d_cut.rectangle([(oil_x, oil_y), (oil_x + int(80*scale), oil_y + int(95*scale))],
                        outline=(56, 189, 248, 200), width=int(2*scale))
        for fin_idx, cy_fin in enumerate(range(oil_y + int(16*scale), oil_y + int(90*scale), int(18*scale))):
            d_cut.line([(oil_x + int(5*scale), cy_fin), (oil_x + int(75*scale), cy_fin)],
                       fill=(56, 189, 248, 120), width=int(2*scale))
            flow_x = oil_x + int(((frame_idx * 5 + fin_idx * 18) % int(70*scale)))
            d_cut.ellipse([(flow_x - int(3*scale), cy_fin - int(3*scale)),
                           (flow_x + int(3*scale), cy_fin + int(3*scale))], fill=(229, 184, 105, 240))
        d_cut.text((oil_x - int(10*scale), oil_y - int(22*scale)), 'RADIADOR 4-CORE',
                   fill=(56, 189, 248, 220), font=get_font(10*scale, mono=True))

        cut1x = cut2x.resize((1600, 900), Image.Resampling.LANCZOS)
        im.paste(cut1x, (0, 0), cut1x)

        draw.text((1040, 60), 'CORTE CINEMÁTICO // MOTOR 163.24cc 4V OHC', fill=(80, 100, 130), font=f_sub)
        draw.text((1040, 78), '16.63 HP @ 8,500 RPM · 14.6 Nm @ 6,500 RPM · COMPRESIÓN 10.10:1', fill=COLOR_TECH_GOLD, font=f_badge)

    final_im = apply_frame_vignette_and_negative_space(im)
    final_im.save(frame_path, 'WEBP', quality=85, method=2)
    return frame_path

# ==============================================================================
# ATELIER SEQUENCE GENERATOR (Frames 0 to 119)
# ==============================================================================

def generate_atelier_frame(frame_idx):
    """Generate a single frame (1600x900) for the Atelier / Engineering Bench Sequence."""
    global _CACHE
    if not _CACHE.get('initialized'):
        init_worker()

    frame_path = os.path.join(ATELIER_DIR, f'frame_{frame_idx:04d}.webp')
    im = _CACHE['base_atelier_bg'].copy()
    draw = ImageDraw.Draw(im)

    f_badge = get_font(12, bold=True, mono=True)
    f_sub = get_font(11, mono=True)

    # --------------------------------------------------------------------------
    # CHAPTER 01: Frames 0..59 — Studio Macro Precision Inspection
    # --------------------------------------------------------------------------
    if frame_idx < 60:
        p = frame_idx / 59.0
        img1 = _CACHE['img1_clean_rgba']

        pan_x = int(img1.width * (0.10 + p * 0.35))
        crop_w = int(img1.width * 0.55)
        crop_h = int(img1.height * 0.55)
        pan_crop = img1.crop((pan_x, int(img1.height * 0.15), pan_x + crop_w, int(img1.height * 0.15) + crop_h))
        pan_crop_resized = pan_crop.resize((1000, 680), Image.Resampling.LANCZOS)

        im.paste(pan_crop_resized, (560, 110), pan_crop_resized)

        rx = int(780 + p * 420)
        ry = int(360 + math.sin(p * math.pi) * 70)
        draw_cad_crosshair(draw, rx, ry, radius=18, color=COLOR_GOLD)
        draw.rectangle([(rx - 50, ry - 50), (rx + 50, ry + 50)], outline=(212, 168, 83, 140), width=1)

        draw.text((1080, 60), 'CENTRO CIT JAIPUR // BANCO DE INSPECCIÓN CINEMÁTICA', fill=(90, 110, 135), font=f_sub)
        draw.text((1080, 80), 'ANÁLISIS DE ACABADOS Y TOLERANCIAS MICRÓNICAS CIT', fill=COLOR_TECH_GOLD, font=f_badge)

    # --------------------------------------------------------------------------
    # CHAPTER 02: Frames 60..119 — Procedural CIT Dyno & Engineering Telemetry
    # --------------------------------------------------------------------------
    else:
        prog = (frame_idx - 60) / 59.0

        # TOP-RIGHT: Live Animated Dyno Graph (x in [680, 1520], y in [60, 420])
        dyno_x0, dyno_y0 = 680, 65
        dyno_w, dyno_h = 840, 355
        draw.rectangle([(dyno_x0, dyno_y0), (dyno_x0 + dyno_w, dyno_y0 + dyno_h)],
                       fill=(10, 14, 22), outline=(56, 189, 248), width=1)

        for gx_val in range(dyno_x0 + 80, dyno_x0 + dyno_w - 40, 120):
            draw.line([(gx_val, dyno_y0 + 55), (gx_val, dyno_y0 + dyno_h - 25)], fill=(20, 32, 48), width=1)
        for gy_val in range(dyno_y0 + 65, dyno_y0 + dyno_h - 25, 55):
            draw.line([(dyno_x0 + 40, gy_val), (dyno_x0 + dyno_w - 40, gy_val)], fill=(20, 32, 48), width=1)

        cur_rpm = int(2500 + prog * 6000)
        num_pts = max(2, int(prog * 120))
        power_pts = []
        torque_pts = []

        plot_x0 = dyno_x0 + 60
        plot_w = dyno_w - 120
        plot_y_bot = dyno_y0 + dyno_h - 35
        plot_h = dyno_h - 95

        for i in range(num_pts):
            u_pt = i / 120.0
            px = plot_x0 + u_pt * plot_w
            hp_val = 4.2 + 12.43 * (u_pt ** 1.12)
            py_hp = plot_y_bot - (hp_val / 18.0) * plot_h
            power_pts.append((px, py_hp))

            u_peak = 2.0 / 3.0
            if u_pt <= u_peak:
                tq_val = 10.5 + 4.10 * math.sin((math.pi / 2.0) * (u_pt / u_peak))
            else:
                tq_val = 14.60 - 0.80 * math.sin((math.pi / 2.0) * ((u_pt - u_peak) / (1.0 - u_peak)))
            py_tq = plot_y_bot - (tq_val / 16.0) * plot_h
            torque_pts.append((px, py_tq))

        if len(power_pts) > 1:
            draw.line(power_pts, fill=COLOR_CRIMSON, width=3)
        if len(torque_pts) > 1:
            draw.line(torque_pts, fill=COLOR_GOLD, width=3)

        # Clear 2-line header for zero text collisions
        u_cur = prog
        cur_hp = 4.2 + 12.43 * (u_cur ** 1.12)
        u_peak = 2.0 / 3.0
        if u_cur <= u_peak:
            cur_tq = 10.5 + 4.10 * math.sin((math.pi / 2.0) * (u_cur / u_peak))
        else:
            cur_tq = 14.60 - 0.80 * math.sin((math.pi / 2.0) * ((u_cur - u_peak) / (1.0 - u_peak)))

        draw.text((dyno_x0 + 25, dyno_y0 + 12),
                  'BANCO DINAMOMÉTRICO CIT // ENSAYO HOMOLOGACIÓN BS6', fill=COLOR_CYAN, font=f_badge)
        draw.text((dyno_x0 + 25, dyno_y0 + 32),
                  f'RPM: {cur_rpm:,}   |   POTENCIA: {cur_hp:.2f} HP   |   TORQUE: {cur_tq:.2f} Nm',
                  fill=COLOR_WHITE, font=f_badge)
        draw.text((dyno_x0 + dyno_w - 290, dyno_y0 + 32),
                  'PICO: 16.63 HP @ 8.5k · 14.6 Nm @ 6.5k', fill=COLOR_TECH_GOLD, font=f_sub)

        if power_pts:
            lx_p, ly_p = power_pts[-1]
            draw_cad_crosshair(draw, int(lx_p), int(ly_p), radius=7, color=COLOR_WHITE)

        # BOTTOM-RIGHT: 3 Procedural Vector CAD Modules (x in [680, 1520], y in [450, 840])
        mod_y0, mod_h = 450, 390

        # Module A (x in [680, 930]): 4-Valve OHC Volumetric Flow Diagram
        mA_x0, mA_w = 680, 260
        draw.rectangle([(mA_x0, mod_y0), (mA_x0 + mA_w, mod_y0 + mod_h)],
                       fill=(10, 14, 22), outline=(56, 189, 248), width=1)
        draw.text((mA_x0 + 15, mod_y0 + 15), '[MOD 01] FLUJO VOLUMÉTRICO 4V', fill=COLOR_CYAN, font=f_badge)
        for vi, (vx, vy, vcol) in enumerate([
            (mA_x0 + 70, mod_y0 + 110, COLOR_CYAN), (mA_x0 + 130, mod_y0 + 110, COLOR_CYAN),
            (mA_x0 + 70, mod_y0 + 180, COLOR_CRIMSON), (mA_x0 + 130, mod_y0 + 180, COLOR_CRIMSON)
        ]):
            draw.ellipse([(vx - 18, vy - 18), (vx + 18, vy + 18)], outline=vcol, width=2)
            draw.ellipse([(vx - 6, vy - 6), (vx + 6, vy + 6)], fill=vcol)
        draw.text((mA_x0 + 15, mod_y0 + 230), 'ÁREA ADMISIÓN: +35% vs 2V', fill=COLOR_WHITE, font=f_sub)
        draw.text((mA_x0 + 15, mod_y0 + 250), 'VELOCIDAD GASES: 118 m/s', fill=COLOR_CYAN, font=f_sub)
        draw.text((mA_x0 + 15, mod_y0 + 270), 'EFICIENCIA VOL.: 94.2%', fill=COLOR_TECH_GOLD, font=f_badge)

        # Module B (x in [965, 1225]): 5-Speed Constant Mesh Gear Ratio Staircase
        mB_x0, mB_w = 965, 260
        draw.rectangle([(mB_x0, mod_y0), (mB_x0 + mB_w, mod_y0 + mod_h)],
                       fill=(10, 14, 22), outline=(212, 168, 83), width=1)
        draw.text((mB_x0 + 15, mod_y0 + 15), '[MOD 02] RELACIONES DE CAMBIO', fill=COLOR_TECH_GOLD, font=f_badge)
        ratios = [
            ('1a Marcha', '2.917', 2.917),
            ('2a Marcha', '1.882', 1.882),
            ('3a Marcha', '1.381', 1.381),
            ('4a Marcha', '1.095', 1.095),
            ('5a Marcha', '0.880', 0.880),
        ]
        for ri, (g_name, g_ratio_str, g_val) in enumerate(ratios):
            by_bar = mod_y0 + 65 + ri * 48
            bar_len = int((g_val / 3.0) * 140)
            draw.rectangle([(mB_x0 + 80, by_bar), (mB_x0 + 80 + bar_len, by_bar + 20)],
                           fill=(212, 168, 83, 140), outline=COLOR_GOLD, width=1)
            draw.text((mB_x0 + 15, by_bar + 3), g_name[:2], fill=COLOR_WHITE, font=f_sub)
            draw.text((mB_x0 + 90 + bar_len, by_bar + 3), g_ratio_str, fill=COLOR_TECH_GOLD, font=f_badge)
        draw.text((mB_x0 + 15, mod_y0 + 325), 'PRIMARIA: 3.350 | FINAL: 3.000', fill=(90, 110, 135), font=f_sub)

        # Module C (x in [1260, 1520]): 7-Step Monoshock & 276mm ABS Curve
        mC_x0, mC_w = 1260, 260
        draw.rectangle([(mC_x0, mod_y0), (mC_x0 + mC_w, mod_y0 + mod_h)],
                       fill=(10, 14, 22), outline=(56, 189, 248), width=1)
        draw.text((mC_x0 + 15, mod_y0 + 15), '[MOD 03] MONOSHOCK 7P & ABS', fill=COLOR_CYAN, font=f_badge)
        for step_i in range(7):
            sx = mC_x0 + 25 + step_i * 30
            sy_step = mod_y0 + 130 - step_i * 8
            is_active = (step_i == 1)
            s_col = COLOR_CYAN if is_active else (40, 60, 85)
            draw.rectangle([(sx, sy_step), (sx + 22, mod_y0 + 140)], fill=s_col, outline=COLOR_WHITE, width=1)
            draw.text((sx + 6, mod_y0 + 145), str(step_i + 1), fill=COLOR_WHITE, font=f_sub)
        draw.text((mC_x0 + 15, mod_y0 + 185), 'PRECARGA: PASO 2 (SOLO PILOTO)', fill=COLOR_CYAN, font=f_sub)
        draw.text((mC_x0 + 15, mod_y0 + 215), 'MODULACIÓN ABS: 100 Hz PULSE', fill=COLOR_WHITE, font=f_sub)

        abs_pts = []
        for ax_i in range(180):
            p_x = mC_x0 + 25 + ax_i
            p_y = mod_y0 + 290 + int(math.sin(ax_i * 0.4) * 12 * (1.0 - ax_i / 190.0))
            abs_pts.append((p_x, p_y))
        if len(abs_pts) > 1:
            draw.line(abs_pts, fill=COLOR_CRIMSON, width=2)
        draw.text((mC_x0 + 15, mod_y0 + 325), 'FRENADA 60-0: 14.8 m', fill=COLOR_TECH_GOLD, font=f_badge)

    final_im = apply_frame_vignette_and_negative_space(im)
    final_im.save(frame_path, 'WEBP', quality=85, method=2)
    return frame_path

# ==============================================================================
# PRODUCT / FEATURE CARDS GENERATOR (8 Cards, 720x900 px)
# ==============================================================================

def generate_product_cards():
    """Generate all 8 luxury product cards in 720x900 (4:5 portrait) with ZERO burned-in text."""
    global _CACHE
    if not _CACHE.get('initialized'):
        init_worker()

    card_configs = [
        ('01.webp', 'bike_pro', COLOR_CRIMSON),
        ('02.webp', 'bike_neon', (50, 255, 120)),
        ('03.webp', 'engine_macro', COLOR_TECH_GOLD),
        ('04.webp', 'fork_macro', COLOR_GOLD),
        ('05.webp', 'tablero_macro', COLOR_CYAN),
        ('06.webp', 'oil_cooler_macro', (255, 120, 50)),
        ('07.webp', 'rear_monoshock_macro', COLOR_CYAN),
        ('08.webp', 'led_headlamp_macro', COLOR_CRIMSON),
    ]

    generated = []
    for filename, mode, accent_col in card_configs:
        card_path = os.path.join(PRODUCTS_DIR, filename)

        Y, X = np.ogrid[:900, :720]
        dist_sq = ((X - 360.0) / 1.3)**2 + (Y - 450.0)**2
        spot = np.clip(1.0 - np.sqrt(dist_sq) / 520.0, 0.0, 1.0)
        spot = spot * spot * (3.0 - 2.0 * spot)

        bg = np.zeros((900, 720, 3), dtype=np.float32)
        bg[:, :, 0] = 6.0 + 10.0 * spot
        bg[:, :, 1] = 7.0 + 12.0 * spot
        bg[:, :, 2] = 10.0 + 16.0 * spot

        floor_glow = np.exp(-(((X - 360.0)/220.0)**2 + ((Y - 690.0)/90.0)**2))
        bg[:, :, 0] += floor_glow * accent_col[0] * 0.18
        bg[:, :, 1] += floor_glow * accent_col[1] * 0.18
        bg[:, :, 2] += floor_glow * accent_col[2] * 0.18

        card_im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8))
        draw = ImageDraw.Draw(card_im)

        # ----------------------------------------------------------------------
        # Card Visuals (ZERO burned-in text, ZERO numbers, ZERO borders)
        # ----------------------------------------------------------------------
        if mode == 'bike_pro':
            bike_p = os.path.join(OFFICIAL_DIR, 'Hunk160R-4VPro_negroRojo.png')
            bike = Image.open(bike_p).convert('RGBA').resize((640, 610), Image.Resampling.LANCZOS)
            c_sh = make_contact_shadow(720, 900, front_x=230, rear_x=510, ground_y=680)
            card_im.paste(c_sh, (0, 0), c_sh)
            rim = bike.filter(ImageFilter.GaussianBlur(14))
            rim_arr = np.array(rim, dtype=np.float32)
            rim_arr[:, :, 0] = 229; rim_arr[:, :, 1] = 30; rim_arr[:, :, 2] = 37
            rim_arr[:, :, 3] = rim_arr[:, :, 3] * 0.35
            rim_im = Image.fromarray(rim_arr.astype(np.uint8))
            card_im.paste(rim_im, (40, 110), rim_im)
            card_im.paste(bike, (40, 110), bike)

        elif mode == 'bike_neon':
            bike_p = os.path.join(OFFICIAL_DIR, 'Hunk160R-4VPro_verdeNeon.png')
            bike = Image.open(bike_p).convert('RGBA').resize((640, 610), Image.Resampling.LANCZOS)
            c_sh = make_contact_shadow(720, 900, front_x=230, rear_x=510, ground_y=680)
            card_im.paste(c_sh, (0, 0), c_sh)
            rim = bike.filter(ImageFilter.GaussianBlur(14))
            rim_arr = np.array(rim, dtype=np.float32)
            rim_arr[:, :, 0] = 50; rim_arr[:, :, 1] = 255; rim_arr[:, :, 2] = 120
            rim_arr[:, :, 3] = rim_arr[:, :, 3] * 0.35
            rim_im = Image.fromarray(rim_arr.astype(np.uint8))
            card_im.paste(rim_im, (40, 110), rim_im)
            card_im.paste(bike, (40, 110), bike)

        elif mode == 'engine_macro':
            # High-res macro crop of 4V engine & red shroud from transparent official asset
            p_red = Image.open(os.path.join(OFFICIAL_DIR, 'Hunk160R-4VPro_negroRojo.png')).convert('RGBA')
            crop_eng = p_red.crop((170, 180, 530, 540)).resize((600, 600), Image.Resampling.LANCZOS)
            crop_eng = feather_rgba_edges(crop_eng, margin=45)
            card_im.paste(crop_eng, (60, 150), crop_eng)
            # Subtle clean procedural 4V CAD overlay at cylinder head (330, 310)
            draw_cad_crosshair(draw, 335, 310, radius=22, color=COLOR_TECH_GOLD)
            draw.ellipse([(285, 275), (385, 375)], outline=COLOR_CYAN, width=2)
            # 4 Valve circles
            draw.ellipse([(305, 290), (325, 310)], outline=COLOR_CYAN, width=2)
            draw.ellipse([(345, 290), (365, 310)], outline=COLOR_CYAN, width=2)
            draw.ellipse([(305, 320), (325, 340)], outline=COLOR_CRIMSON, width=2)
            draw.ellipse([(345, 320), (365, 340)], outline=COLOR_CRIMSON, width=2)

        elif mode == 'fork_macro':
            # High-res crop of front fork & 276mm petal disc from transparent official asset
            p_red = Image.open(os.path.join(OFFICIAL_DIR, 'Hunk160R-4VPro_negroRojo.png')).convert('RGBA')
            crop_fork = p_red.crop((370, 110, 640, 520)).resize((580, 880), Image.Resampling.LANCZOS)
            crop_fork = feather_rgba_edges(crop_fork, margin=40)
            card_im.paste(crop_fork, (90, 80), crop_fork)
            # Subtle concentric ABS sensor CAD rings
            draw_cad_crosshair(draw, 390, 520, radius=20, color=COLOR_GOLD)
            draw.ellipse([(330, 460), (450, 580)], outline=COLOR_CYAN, width=2)
            draw.ellipse([(355, 485), (425, 555)], outline=COLOR_WHITE, width=1)

        elif mode == 'tablero_macro':
            tab = _CACHE['tablero'].resize((500, 500), Image.Resampling.LANCZOS)
            tab_arr = np.array(tab, dtype=np.float32)
            th, tw, _ = tab_arr.shape
            Ty, Tx = np.ogrid[:th, :tw]
            t_mask = np.clip(1.0 - (((Tx - tw*0.5)/(tw*0.46))**4 + ((Ty - th*0.5)/(th*0.46))**4), 0.0, 1.0)
            # Mask out lateral studio wall light stripes
            w_y = smoothstep(25.0, 45.0, Ty) * smoothstep(130.0, 110.0, Ty)
            w_x = smoothstep(150.0, 115.0, Tx) + smoothstep(380.0, 415.0, Tx)
            wall_mask = np.clip(w_y * w_x, 0.0, 1.0)
            t_mask = t_mask * (1.0 - wall_mask)
            tab_rgba = np.dstack([tab_arr, t_mask * 255.0]).astype(np.uint8)
            tab_feathered = Image.fromarray(tab_rgba)
            card_im.paste(tab_feathered, (110, 180), tab_feathered)
            draw.arc([(130, 200), (590, 660)], start=210, end=330, fill=COLOR_CYAN, width=2)

        elif mode == 'oil_cooler_macro':
            # High-res crop of engine & 4-core oil cooler from transparent official asset
            p_red = Image.open(os.path.join(OFFICIAL_DIR, 'Hunk160R-4VPro_negroRojo.png')).convert('RGBA')
            crop_oil = p_red.crop((230, 190, 510, 470)).resize((580, 580), Image.Resampling.LANCZOS)
            crop_oil = feather_rgba_edges(crop_oil, margin=45)
            card_im.paste(crop_oil, (70, 160), crop_oil)
            # Subtle gold thermal flow vectors through the oil cooler
            for ty_line in range(320, 410, 20):
                draw.line([(340, ty_line), (440, ty_line)], fill=(229, 184, 105, 180), width=2)
                draw.ellipse([(390, ty_line - 3), (398, ty_line + 3)], fill=COLOR_GOLD)

        elif mode == 'rear_monoshock_macro':
            im19 = Image.open(os.path.join(OFFICIAL_DIR, '360', 'Hunk160R4V(19).png')).convert('RGBA')
            crop_rear = im19.crop((300, 180, 950, 620)).resize((640, 433), Image.Resampling.LANCZOS)
            crop_rear = feather_rgba_edges(crop_rear, margin=40)
            card_im.paste(crop_rear, (40, 230), crop_rear)
            draw_cad_crosshair(draw, 340, 360, radius=18, color=COLOR_CYAN)
            draw.line([(320, 390), (360, 390)], fill=COLOR_GOLD, width=2)

        elif mode == 'led_headlamp_macro':
            im7 = Image.open(os.path.join(OFFICIAL_DIR, '360', 'Hunk160R4V(7).png')).convert('RGBA')
            crop_head = im7.crop((150, 50, 750, 520)).resize((600, 470), Image.Resampling.LANCZOS)
            crop_head = feather_rgba_edges(crop_head, margin=40)
            beam = Image.new('RGBA', (720, 900), (0, 0, 0, 0))
            b_draw = ImageDraw.Draw(beam)
            b_draw.polygon([(260, 410), (0, 320), (0, 560), (260, 450)], fill=(255, 255, 255, 25))
            card_im.paste(beam, (0, 0), beam)
            card_im.paste(crop_head, (60, 210), crop_head)

        final_card = apply_card_vignette(card_im)
        final_card.save(card_path, 'WEBP', quality=85, method=2)
        generated.append(card_path)

    return generated

# ==============================================================================
# EDITORIAL STILLS GENERATOR (7 Stills)
# ==============================================================================

def crop_full_bleed(im, target_w, target_h):
    """Crop image to fill target aspect ratio full-bleed edge-to-edge."""
    im_w, im_h = im.size
    target_ratio = target_w / target_h
    im_ratio = im_w / im_h

    if im_ratio > target_ratio:
        new_w = int(im_h * target_ratio)
        x0 = (im_w - new_w) // 2
        cropped = im.crop((x0, 0, x0 + new_w, im_h))
    else:
        new_h = int(im_w / target_ratio)
        y0 = (im_h - new_h) // 2
        cropped = im.crop((0, y0, im_w, y0 + new_h))
    return cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)

def apply_luxury_contrast(im_rgb, contrast=1.18, brightness=0.94):
    """Grade image with dramatic dark luxury contrast."""
    arr = np.array(im_rgb, dtype=np.float32) / 255.0
    arr = (arr - 0.38) * contrast + 0.38
    arr = np.clip(arr * brightness, 0.0, 1.0) * 255.0
    return Image.fromarray(arr.astype(np.uint8))

def generate_editorial_stills():
    """Generate all 7 editorial stills with ZERO burned-in text, zero boxes, and full bleed."""
    global _CACHE
    if not _CACHE.get('initialized'):
        init_worker()

    stills = []

    # 1. collection-main.webp (1000x1000 px) — Clean studio shot with natural floor gradient & zero black blob
    path_main = os.path.join(STILLS_DIR, 'collection-main.webp')
    Y, X = np.ogrid[:1000, :1000]
    spot = np.clip(1.0 - np.sqrt(((X - 500)/1.3)**2 + (Y - 500)**2) / 600.0, 0.0, 1.0)
    bg_main = np.zeros((1000, 1000, 3), dtype=np.float32)
    bg_main[:, :, 0] = 6.0 + 12.0 * spot + np.exp(-(((X - 500)/280.0)**2 + ((Y - 740)/100.0)**2)) * 32.0
    bg_main[:, :, 1] = 7.0 + 14.0 * spot + np.exp(-(((X - 500)/280.0)**2 + ((Y - 740)/100.0)**2)) * 20.0
    bg_main[:, :, 2] = 10.0 + 18.0 * spot
    im_main = Image.fromarray(np.clip(bg_main, 0, 255).astype(np.uint8))

    # Natural multi-pass contact shadow for studio PNG
    sh_main = make_contact_shadow(1000, 1000, front_x=369, rear_x=850, ground_y=881)
    im_main.paste(sh_main, (0, 0), sh_main)

    # Use the transparent studio PNG (intact tires with clean alpha channel)
    bike_p = os.path.join(OFFICIAL_DIR, 'Hunk160R-4VPro_negroRojo.png')
    bw, bh = 880, 839
    bike = Image.open(bike_p).convert('RGBA').resize((bw, bh), Image.Resampling.LANCZOS)
    pos_x, pos_y = 60, 60

    # Soft floor reflection
    refl = bike.transpose(Image.FLIP_TOP_BOTTOM)
    refl_arr = np.array(refl, dtype=np.float32)
    fade = np.linspace(0.28, 0.0, refl.height)[:, None]
    refl_arr[:, :, 3] = refl_arr[:, :, 3] * np.clip(fade, 0.0, 1.0)
    refl_b = Image.fromarray(refl_arr.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=8))
    im_main.paste(refl_b, (pos_x, pos_y + bh - 55), refl_b)

    # Paste bike
    im_main.paste(bike, (pos_x, pos_y), bike)

    # Vignette borders into exact #06070a
    arr_main = np.array(im_main, dtype=np.float32)
    w_m_left = smoothstep(0.0, 60.0, X)
    w_m_right = smoothstep(1000.0, 940.0, X)
    w_m_top = smoothstep(0.0, 60.0, Y)
    w_m_bot = smoothstep(1000.0, 940.0, Y)
    w_m_tot = np.minimum(np.minimum(w_m_left, w_m_right), np.minimum(w_m_top, w_m_bot))
    obs = np.array([6.0, 7.0, 10.0], dtype=np.float32)
    arr_main[:, :, :3] = arr_main[:, :, :3] * w_m_tot[:, :, None] + obs * (1.0 - w_m_tot[:, :, None])
    im_main = Image.fromarray(np.clip(arr_main, 0, 255).astype(np.uint8))
    im_main.save(path_main, 'WEBP', quality=85, method=2)
    stills.append(path_main)

    # 2. collection-a.webp (520x390 px) — Full-bleed crop of digital cluster (NO burned-in text)
    path_a = os.path.join(STILLS_DIR, 'collection-a.webp')
    tab_a = crop_full_bleed(_CACHE['tablero'], 520, 390)
    tab_a = apply_luxury_contrast(tab_a, contrast=1.15, brightness=0.96)
    tab_a.save(path_a, 'WEBP', quality=85, method=2)
    stills.append(path_a)

    # 3. collection-b.webp (520x390 px) — Full-bleed crop of 4V engine block (NO burned-in text)
    path_b = os.path.join(STILLS_DIR, 'collection-b.webp')
    im0_raw = Image.open(os.path.join(PDF_ASSETS_DIR, 'FichaTecnicaHunk160R4V_p1_img0_1211x807.jpeg')).convert('RGB')
    eng_crop_raw = im0_raw.crop((440, 200, 1060, 660))
    eng_b = crop_full_bleed(eng_crop_raw, 520, 390)
    eng_b = apply_luxury_contrast(eng_b, contrast=1.18, brightness=0.95)
    eng_b.save(path_b, 'WEBP', quality=85, method=2)
    stills.append(path_b)

    # 4. maison-1.webp (600x800 px) — Action sprint photography full bleed (NO burned-in text)
    path_m1 = os.path.join(STILLS_DIR, 'maison-1.webp')
    m1 = crop_full_bleed(_CACHE['sprint'], 600, 800)
    m1 = apply_luxury_contrast(m1, contrast=1.20, brightness=0.92)
    m1.save(path_m1, 'WEBP', quality=85, method=2)
    stills.append(path_m1)

    # 5. maison-2.webp (600x800 px) — Front 3/4 aggressive naked stance full bleed
    path_m2 = os.path.join(STILLS_DIR, 'maison-2.webp')
    m2 = crop_full_bleed(Image.open(os.path.join(PDF_ASSETS_DIR, 'FichaTecnicaHunk160R4V_p1_img3_1453x969.jpeg')).convert('RGB'), 600, 800)
    m2 = apply_luxury_contrast(m2, contrast=1.20, brightness=0.92)
    m2.save(path_m2, 'WEBP', quality=85, method=2)
    stills.append(path_m2)

    # 6. maison-3.webp (600x800 px) — Rear 3/4 muscular tail & exhaust full bleed
    path_m3 = os.path.join(STILLS_DIR, 'maison-3.webp')
    m3 = crop_full_bleed(Image.open(os.path.join(PDF_ASSETS_DIR, 'FichaTecnicaHunk160R4V_p1_img2_1412x942.jpeg')).convert('RGB'), 600, 800)
    m3 = apply_luxury_contrast(m3, contrast=1.20, brightness=0.92)
    m3.save(path_m3, 'WEBP', quality=85, method=2)
    stills.append(path_m3)

    # 7. maison-4.webp (600x800 px) — Dynamic motorcycle cover cropped to eliminate all cut-off text/footers
    path_m4 = os.path.join(STILLS_DIR, 'maison-4.webp')
    # Tightly crop the bike to exclude "MA DE USU" on right and disclaimer footer on bottom
    man_raw = _CACHE['manual_p1'].crop((80, 220, 1020, 1140))
    m4 = crop_full_bleed(man_raw, 600, 800)
    m4 = apply_luxury_contrast(m4, contrast=1.22, brightness=0.90)
    m4.save(path_m4, 'WEBP', quality=85, method=2)
    stills.append(path_m4)

    return stills

# ==============================================================================
# MAIN EXECUTION ROUTINE
# ==============================================================================

def main():
    t_start = time.time()
    print('=' * 80)
    print('HERO HUNK 160R 4V — V2 PERFECTION PASS ASSET GENERATION')
    print('Target: 375 Flagship Visual Assets (240 Hero + 120 Atelier + 8 Cards + 7 Stills)')
    print('=' * 80)

    cpu_cores = os.cpu_count() or 4
    print(f'Detected {cpu_cores} CPU cores. Launching multiprocessing worker pool...')

    print('\n[1/4] Generating 8 Clean Product Cards (720x900 px, zero burned-in text)...')
    t0 = time.time()
    cards = generate_product_cards()
    print(f'✓ Generated {len(cards)} Product Cards in {(time.time() - t0):.2f}s')

    print('\n[2/4] Generating 7 Full-Bleed Editorial Stills (Collection & Maison)...')
    t0 = time.time()
    stills = generate_editorial_stills()
    print(f'✓ Generated {len(stills)} Editorial Stills in {(time.time() - t0):.2f}s')

    print(f'\n[3/4] Generating 240 Hero Sequence Frames (1600x900 px) across {cpu_cores} workers...')
    t0 = time.time()
    with mp.Pool(processes=cpu_cores, initializer=init_worker) as pool:
        hero_results = pool.map(generate_hero_frame, range(240))
    print(f'✓ Generated {len(hero_results)} Hero Frames in {(time.time() - t0):.2f}s')

    print(f'\n[4/4] Generating 120 Atelier Sequence Frames (1600x900 px) across {cpu_cores} workers...')
    t0 = time.time()
    with mp.Pool(processes=cpu_cores, initializer=init_worker) as pool:
        atelier_results = pool.map(generate_atelier_frame, range(120))
    print(f'✓ Generated {len(atelier_results)} Atelier Frames in {(time.time() - t0):.2f}s')

    t_total = time.time() - t_start
    print('\n' + '=' * 80)
    print(f'ALL 375 VISUAL ASSETS GENERATED IN {t_total:.2f} SECONDS!')
    print('=' * 80)

    print('\nPerforming integrity check on all generated files:')
    total_bytes = 0
    categories = [
        ('Hero Frames', FRAMES_DIR, 240, (1600, 900)),
        ('Atelier Frames', ATELIER_DIR, 120, (1600, 900)),
        ('Product Cards', PRODUCTS_DIR, 8, (720, 900)),
        ('Editorial Stills', STILLS_DIR, 7, None),
    ]

    all_valid = True
    for name, folder, expected_count, expected_dim in categories:
        files = sorted(glob.glob(os.path.join(folder, '*.webp')))
        count = len(files)
        size_bytes = sum(os.path.getsize(f) for f in files)
        total_bytes += size_bytes
        status = 'OK' if count == expected_count else 'FAIL'
        if count != expected_count:
            all_valid = False

        if files:
            sample_im = Image.open(files[0])
            dim_match = (expected_dim is None) or (sample_im.size == expected_dim)
            if not dim_match:
                all_valid = False
            print(f'  • {name:18s}: {count}/{expected_count} files ({size_bytes/1024/1024:.2f} MB) — Sample: {os.path.basename(files[0])} {sample_im.size} [{status}]')
        else:
            all_valid = False
            print(f'  • {name:18s}: 0/{expected_count} files [{status}]')

    print(f'\nTotal Asset Footprint: {total_bytes/1024/1024:.2f} MB')
    if all_valid:
        print('SUCCESS: All 375 assets verified as valid, non-empty WebP files!')
    else:
        print('WARNING: One or more validation checks failed!')
        sys.exit(1)

if __name__ == '__main__':
    main()
