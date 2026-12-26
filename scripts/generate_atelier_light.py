#!/usr/bin/env python3
"""
Generate 120 Light Mode Atelier Sequence Frames (1600x900 px) in public/atelier-light/
Matching the Studio White theme (#f6f5f1) for the CIT Jaipur dynamometer and engineering bench.
"""

import os, sys, time, math, multiprocessing as mp
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLIC_DIR = os.path.join(PROJECT_ROOT, 'public')
OFFICIAL_DIR = os.path.join(PUBLIC_DIR, 'official')
PDF_ASSETS_DIR = os.path.join(OFFICIAL_DIR, 'extracted_pdf_assets')
ATELIER_LIGHT_DIR = os.path.join(PUBLIC_DIR, 'atelier-light')
os.makedirs(ATELIER_LIGHT_DIR, exist_ok=True)

COLOR_LIGHT_BG = (246, 245, 241)
COLOR_CRIMSON = (229, 30, 37)
COLOR_BLUE = (2, 132, 199)
COLOR_DARK = (15, 23, 42)
COLOR_GOLD = (180, 83, 9)
COLOR_MUTED = (100, 116, 139)

def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def get_font(size, bold=False, mono=False):
    names = []
    if mono:
        names.extend(['JetBrainsMono-Bold.ttf' if bold else 'JetBrainsMono-Regular.ttf', 'Courier New.ttf', 'DejaVuSansMono.ttf'])
    elif bold:
        names.extend(['ChakraPetch-Bold.ttf', 'Jost-Bold.ttf', 'Arial Bold.ttf', 'Helvetica Bold.ttf'])
    else:
        names.extend(['ChakraPetch-Regular.ttf', 'Jost-Regular.ttf', 'Arial.ttf', 'Helvetica.ttf'])
    for n in names:
        try:
            return ImageFont.truetype(n, int(size))
        except Exception:
            continue
    return ImageFont.load_default()

def decontaminate_clean_hero(img_rgb):
    arr = np.array(img_rgb, dtype=np.float32)
    h, w, _ = arr.shape
    lum = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
    diff_rg = np.abs(arr[:, :, 0] - arr[:, :, 1])
    diff_gb = np.abs(arr[:, :, 1] - arr[:, :, 2])
    chroma = np.maximum(diff_rg, diff_gb)
    is_wh = (lum > 230.0) & (chroma < 18.0)
    alpha = np.where(is_wh, np.clip(1.0 - (lum - 230.0) / 20.0, 0.0, 1.0), 1.0)
    alpha[:int(h * 0.04), :] = 0.0
    alpha[int(h * 0.96):, :] = 0.0
    alpha[:, :int(w * 0.03)] = 0.0
    alpha[:, int(w * 0.97):] = 0.0
    rgba = np.dstack((arr, alpha * 255.0))
    return Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8))

def precompute_atelier_light_bg(w=1600, h=900):
    Y, X = np.ogrid[:h, :w]
    bg = np.zeros((h, w, 3), dtype=np.float32)
    bg[:, :, 0] = 246.0
    bg[:, :, 1] = 245.0
    bg[:, :, 2] = 241.0

    # Grid lines on right half
    grid_x = (X % 40 == 0) & (X >= 650)
    grid_y = (Y % 40 == 0) & (X >= 650)
    grid = (grid_x | grid_y).astype(np.float32)
    bg -= grid[:, :, None] * 12.0

    bg = np.clip(bg, 0, 255).astype(np.uint8)
    im = Image.fromarray(bg)
    draw = ImageDraw.Draw(im)

    draw.rectangle([(660, 40), (1540, 860)], outline=(218, 222, 230), width=1)
    draw.rectangle([(664, 44), (1536, 856)], outline=(230, 232, 238), width=1)

    for cx, cy in [(660, 40), (1540, 40), (660, 860), (1540, 860)]:
        draw.line([(cx - 12, cy), (cx + 12, cy)], fill=(2, 132, 199), width=2)
        draw.line([(cx, cy - 12), (cx, cy + 12)], fill=(2, 132, 199), width=2)

    return im

def draw_cad_crosshair_light(draw, cx, cy, radius=18, color=COLOR_BLUE):
    draw.ellipse([(cx - radius, cy - radius), (cx + radius, cy + radius)], outline=color, width=2)
    draw.line([(cx - radius - 8, cy), (cx + radius + 8, cy)], fill=color, width=2)
    draw.line([(cx, cy - radius - 8), (cx, cy + radius + 8)], fill=color, width=2)

def apply_frame_vignette_and_negative_space_light(im):
    if im.mode != 'RGB':
        im = im.convert('RGB')
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape
    Y, X = np.ogrid[:h, :w]

    w_left = smoothstep(0.0, 60.0, X)
    w_right = smoothstep(1600.0, 1540.0, X)
    w_top = smoothstep(0.0, 40.0, Y)
    w_bot = smoothstep(900.0, 860.0, Y)
    vignette = w_left * w_right * w_top * w_bot

    base_ground = np.array([246.0, 245.0, 241.0], dtype=np.float32)
    arr = arr * vignette[:, :, None] + base_ground * (1.0 - vignette[:, :, None])

    left_alpha = smoothstep(450.0, 680.0, X)
    arr = arr * left_alpha[:, :, None] + base_ground * (1.0 - left_alpha[:, :, None])

    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

_CACHE = {}

def init_worker():
    global _CACHE
    if _CACHE.get('initialized'):
        return

    img1 = Image.open(os.path.join(PDF_ASSETS_DIR, 'FichaTecnicaHunk160R4V_p1_img1_2081x1387.jpeg')).convert('RGB')
    _CACHE['img1_clean_rgba'] = decontaminate_clean_hero(img1)
    _CACHE['base_atelier_light_bg'] = precompute_atelier_light_bg(1600, 900)
    _CACHE['initialized'] = True

def generate_atelier_frame_light(frame_idx):
    global _CACHE
    if not _CACHE.get('initialized'):
        init_worker()

    frame_path = os.path.join(ATELIER_LIGHT_DIR, f'frame_{frame_idx:04d}.webp')
    im = _CACHE['base_atelier_light_bg'].copy()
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

        # Soft shadow behind the bike
        shadow = Image.new('RGBA', (1000, 680), (0, 0, 0, 0))
        sh_draw = ImageDraw.Draw(shadow)
        sh_draw.ellipse([(150, 620), (850, 670)], fill=(0, 0, 0, 70))
        shadow = shadow.filter(ImageFilter.GaussianBlur(radius=12))
        im.paste(shadow, (560, 110), shadow)

        im.paste(pan_crop_resized, (560, 110), pan_crop_resized)

        rx = int(780 + p * 420)
        ry = int(360 + math.sin(p * math.pi) * 70)
        draw_cad_crosshair_light(draw, rx, ry, radius=18, color=COLOR_GOLD)
        draw.rectangle([(rx - 50, ry - 50), (rx + 50, ry + 50)], outline=(180, 83, 9, 180), width=1)

        draw.text((1080, 60), 'CENTRO CIT JAIPUR // BANCO DE INSPECCIÓN CINEMÁTICA', fill=COLOR_MUTED, font=f_sub)
        draw.text((1080, 80), 'ANÁLISIS DE ACABADOS Y TOLERANCIAS MICRÓNICAS CIT', fill=COLOR_GOLD, font=f_badge)

    # --------------------------------------------------------------------------
    # CHAPTER 02: Frames 60..119 — Procedural CIT Dyno & Engineering Telemetry
    # --------------------------------------------------------------------------
    else:
        prog = (frame_idx - 60) / 59.0

        # TOP-RIGHT: Live Animated Dyno Graph (x in [680, 1520], y in [60, 420])
        dyno_x0, dyno_y0 = 680, 65
        dyno_w, dyno_h = 840, 355
        draw.rectangle([(dyno_x0, dyno_y0), (dyno_x0 + dyno_w, dyno_y0 + dyno_h)],
                       fill=(255, 255, 255), outline=(2, 132, 199), width=1)

        for gx_val in range(dyno_x0 + 80, dyno_x0 + dyno_w - 40, 120):
            draw.line([(gx_val, dyno_y0 + 55), (gx_val, dyno_y0 + dyno_h - 25)], fill=(238, 242, 246), width=1)
        for gy_val in range(dyno_y0 + 65, dyno_y0 + dyno_h - 25, 55):
            draw.line([(dyno_x0 + 40, gy_val), (dyno_x0 + dyno_w - 40, gy_val)], fill=(238, 242, 246), width=1)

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

        u_cur = prog
        cur_hp = 4.2 + 12.43 * (u_cur ** 1.12)
        u_peak = 2.0 / 3.0
        if u_cur <= u_peak:
            cur_tq = 10.5 + 4.10 * math.sin((math.pi / 2.0) * (u_cur / u_peak))
        else:
            cur_tq = 14.60 - 0.80 * math.sin((math.pi / 2.0) * ((u_cur - u_peak) / (1.0 - u_peak)))

        draw.text((dyno_x0 + 25, dyno_y0 + 12),
                  'BANCO DINAMOMÉTRICO CIT // ENSAYO HOMOLOGACIÓN BS6', fill=COLOR_BLUE, font=f_badge)
        draw.text((dyno_x0 + 25, dyno_y0 + 32),
                  f'RPM: {cur_rpm:,}   |   POTENCIA: {cur_hp:.2f} HP   |   TORQUE: {cur_tq:.2f} Nm',
                  fill=COLOR_DARK, font=f_badge)
        draw.text((dyno_x0 + dyno_w - 290, dyno_y0 + 32),
                  'PICO: 16.63 HP @ 8.5k · 14.6 Nm @ 6.5k', fill=COLOR_GOLD, font=f_sub)

        if power_pts:
            lx_p, ly_p = power_pts[-1]
            draw_cad_crosshair_light(draw, int(lx_p), int(ly_p), radius=7, color=COLOR_BLUE)

        # BOTTOM-RIGHT: 3 Procedural Vector CAD Modules
        mod_y0, mod_h = 450, 390

        # Module A: 4-Valve OHC Volumetric Flow Diagram
        mA_x0, mA_w = 680, 260
        draw.rectangle([(mA_x0, mod_y0), (mA_x0 + mA_w, mod_y0 + mod_h)],
                       fill=(255, 255, 255), outline=(203, 213, 225), width=1)
        draw.text((mA_x0 + 15, mod_y0 + 15), '[MOD 01] FLUJO VOLUMÉTRICO 4V', fill=COLOR_BLUE, font=f_badge)
        for vi, (vx, vy, vcol) in enumerate([
            (mA_x0 + 70, mod_y0 + 110, COLOR_BLUE), (mA_x0 + 130, mod_y0 + 110, COLOR_BLUE),
            (mA_x0 + 70, mod_y0 + 180, COLOR_CRIMSON), (mA_x0 + 130, mod_y0 + 180, COLOR_CRIMSON)
        ]):
            draw.ellipse([(vx - 18, vy - 18), (vx + 18, vy + 18)], outline=vcol, width=2)
            draw.ellipse([(vx - 6, vy - 6), (vx + 6, vy + 6)], fill=vcol)
        draw.text((mA_x0 + 15, mod_y0 + 230), 'ÁREA ADMISIÓN: +35% vs 2V', fill=COLOR_DARK, font=f_sub)
        draw.text((mA_x0 + 15, mod_y0 + 250), 'VELOCIDAD GASES: 118 m/s', fill=COLOR_BLUE, font=f_sub)
        draw.text((mA_x0 + 15, mod_y0 + 270), 'EFICIENCIA VOL.: 94.2%', fill=COLOR_GOLD, font=f_badge)

        # Module B: 5-Speed Constant Mesh Gear Ratio Staircase
        mB_x0, mB_w = 965, 260
        draw.rectangle([(mB_x0, mod_y0), (mB_x0 + mB_w, mod_y0 + mod_h)],
                       fill=(255, 255, 255), outline=(203, 213, 225), width=1)
        draw.text((mB_x0 + 15, mod_y0 + 15), '[MOD 02] RELACIONES DE CAMBIO', fill=COLOR_GOLD, font=f_badge)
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
                           fill=(254, 243, 199), outline=COLOR_GOLD, width=1)
            draw.text((mB_x0 + 15, by_bar + 3), g_name[:2], fill=COLOR_DARK, font=f_sub)
            draw.text((mB_x0 + 90 + bar_len, by_bar + 3), g_ratio_str, fill=COLOR_GOLD, font=f_badge)
        draw.text((mB_x0 + 15, mod_y0 + 325), 'PRIMARIA: 3.350 | FINAL: 3.000', fill=COLOR_MUTED, font=f_sub)

        # Module C: 7-Step Monoshock & 276mm ABS Curve
        mC_x0, mC_w = 1260, 260
        draw.rectangle([(mC_x0, mod_y0), (mC_x0 + mC_w, mod_y0 + mod_h)],
                       fill=(255, 255, 255), outline=(203, 213, 225), width=1)
        draw.text((mC_x0 + 15, mod_y0 + 15), '[MOD 03] MONOSHOCK 7P & ABS', fill=COLOR_BLUE, font=f_badge)
        for step_i in range(7):
            sx = mC_x0 + 25 + step_i * 30
            sy_step = mod_y0 + 130 - step_i * 8
            is_active = (step_i == 1)
            s_col = COLOR_BLUE if is_active else (226, 232, 240)
            draw.rectangle([(sx, sy_step), (sx + 22, mod_y0 + 140)], fill=s_col, outline=COLOR_BLUE if is_active else (203, 213, 225), width=1)
            draw.text((sx + 6, mod_y0 + 145), str(step_i + 1), fill=COLOR_DARK, font=f_sub)
        draw.text((mC_x0 + 15, mod_y0 + 185), 'PRECARGA: PASO 2 (SOLO PILOTO)', fill=COLOR_BLUE, font=f_sub)
        draw.text((mC_x0 + 15, mod_y0 + 215), 'MODULACIÓN ABS: 100 Hz PULSE', fill=COLOR_DARK, font=f_sub)

        abs_pts = []
        for ax_i in range(180):
            p_x = mC_x0 + 25 + ax_i
            p_y = mod_y0 + 290 + int(math.sin(ax_i * 0.4) * 12 * (1.0 - ax_i / 190.0))
            abs_pts.append((p_x, p_y))
        if len(abs_pts) > 1:
            draw.line(abs_pts, fill=COLOR_CRIMSON, width=2)
        draw.text((mC_x0 + 15, mod_y0 + 325), 'FRENADA 60-0: 14.8 m', fill=COLOR_GOLD, font=f_badge)

    final_im = apply_frame_vignette_and_negative_space_light(im)
    final_im.save(frame_path, 'WEBP', quality=85, method=2)
    return frame_path

def main():
    t0 = time.time()
    num_cpus = max(1, mp.cpu_count() - 1)
    print(f'Starting Atelier Light frame generation using {num_cpus} cores...')
    with mp.Pool(num_cpus, initializer=init_worker) as pool:
        results = pool.map(generate_atelier_frame_light, range(120))
    print(f'✓ Successfully generated {len(results)} Atelier Light Frames in {time.time() - t0:.2f}s!')

if __name__ == '__main__':
    main()
