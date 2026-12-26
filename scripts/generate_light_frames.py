#!/usr/bin/env python3
"""
Generate 240 Light Mode Hero Sequence Frames (1600x900 px) in public/frames-light/
Matching the exact anatomical landmarks, contact shadows, reflections, and CAD alignment.
"""

import os, sys, time, math, multiprocessing as mp
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLIC_DIR = os.path.join(PROJECT_ROOT, 'public')
OFFICIAL_DIR = os.path.join(PUBLIC_DIR, 'official')
FRAMES_LIGHT_DIR = os.path.join(PUBLIC_DIR, 'frames-light')
os.makedirs(FRAMES_LIGHT_DIR, exist_ok=True)

COLOR_LIGHT_BG = (246, 245, 241)
COLOR_CRIMSON = (229, 30, 37)
COLOR_BLUE = (2, 132, 199)
COLOR_DARK = (15, 23, 42)
COLOR_GOLD = (180, 83, 9)

def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def ease_in_out_cubic(x):
    return 4.0 * x * x * x if x < 0.5 else 1.0 - math.pow(-2.0 * x + 2.0, 3) / 2.0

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

def precompute_base_studio_light_bg(w=1600, h=900):
    Y, X = np.ogrid[:h, :w]
    dist_sq = ((X - 1080.0) / 1.35)**2 + (Y - 420.0)**2
    spot = np.clip(1.0 - np.sqrt(dist_sq) / 680.0, 0.0, 1.0)
    spot = spot * spot * (3.0 - 2.0 * spot)

    bg = np.zeros((h, w, 3), dtype=np.float32)
    bg[:, :, 0] = 243.0 + 7.0 * spot
    bg[:, :, 1] = 244.0 + 7.0 * spot
    bg[:, :, 2] = 246.0 + 7.0 * spot

    im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)

    grid_col = (212, 215, 222, 120)
    for x_bot in range(600, 1700, 70):
        d.line([(1080, 520), (x_bot, 900)], fill=grid_col, width=1)
    for y_line in [540, 565, 600, 650, 720, 810]:
        d.line([(0, y_line), (1600, y_line)], fill=grid_col, width=1)

    return im

def make_contact_shadow_light(w=1600, h=900, front_x=766, rear_x=1392, ground_y=700):
    shadow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow)
    s_draw.ellipse([(front_x - 50, ground_y - 8), (front_x + 50, ground_y + 8)], fill=(0, 0, 0, 150))
    s_draw.ellipse([(rear_x - 65, ground_y - 10), (rear_x + 65, ground_y + 10)], fill=(0, 0, 0, 160))
    mid_x = (front_x + rear_x) // 2
    s_draw.ellipse([(mid_x - 260, ground_y - 15), (mid_x + 260, ground_y + 20)], fill=(0, 0, 0, 80))
    s_draw.ellipse([(mid_x - 380, ground_y - 25), (mid_x + 380, ground_y + 35)], fill=(0, 0, 0, 40))
    return shadow.filter(ImageFilter.GaussianBlur(radius=8))

def precompute_chassis_cad_overlay_light(w=1600, h=900):
    scale = 2
    sw, sh = w * scale, h * scale
    cad2x = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(cad2x)

    def p2(x, y):
        return (int(x * scale), int(y * scale))

    C_CRIMSON = (229, 30, 37, 240)
    C_BLUE = (2, 132, 199, 240)
    C_DARK = (15, 23, 42, 240)
    C_GOLD = (180, 83, 9, 240)

    # 1. Split-Cradle Chassis
    spine_path = [p2(888, 282), p2(1050, 365), p2(1135, 512)]
    cradle_path = [p2(888, 282), p2(935, 480), p2(980, 590), p2(1135, 512)]
    subframe_path = [p2(1050, 365), p2(1280, 290), p2(1135, 512)]
    subframe_brace = [p2(1180, 325), p2(1135, 512)]

    for path, col in [(spine_path, C_CRIMSON), (cradle_path, C_BLUE), (subframe_path, C_CRIMSON), (subframe_brace, C_BLUE)]:
        for i in range(len(path) - 1):
            p_a, p_b = path[i], path[i + 1]
            d.line([p_a, p_b], fill=col, width=5)
            d.line([p_a, p_b], fill=C_DARK, width=2)

    for nx, ny in [(888, 282), (1050, 365), (1135, 512), (935, 480), (980, 590), (1280, 290)]:
        cx, cy = p2(nx, ny)
        d.ellipse([(cx - 8, cy - 8), (cx + 8, cy + 8)], outline=C_BLUE, width=3)
        d.ellipse([(cx - 3, cy - 3), (cx + 3, cy + 3)], fill=C_DARK)

    # 2. Fork
    f_top, f_bot = p2(888, 282), p2(766, 565)
    d.line([f_top, f_bot], fill=C_GOLD, width=6)
    d.line([f_top, f_bot], fill=C_DARK, width=2)

    # Front Axle & ABS
    ax_f = p2(766, 565)
    r_disc = int(72 * scale)
    d.ellipse([(ax_f[0] - r_disc, ax_f[1] - r_disc), (ax_f[0] + r_disc, ax_f[1] + r_disc)], outline=C_BLUE, width=4)
    r_abs = int(24 * scale)
    d.ellipse([(ax_f[0] - r_abs, ax_f[1] - r_abs), (ax_f[0] + r_abs, ax_f[1] + r_abs)], outline=C_DARK, width=3)
    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        x_in = ax_f[0] + math.cos(rad) * (r_abs - 8)
        y_in = ax_f[1] + math.sin(rad) * (r_abs - 8)
        x_out = ax_f[0] + math.cos(rad) * (r_abs + 8)
        y_out = ax_f[1] + math.sin(rad) * (r_abs + 8)
        d.line([(x_in, y_in), (x_out, y_out)], fill=C_DARK, width=2)

    # 3. Monoshock & Swingarm
    m_top, m_bot = p2(1165, 420), p2(1205, 495)
    d.line([m_top, m_bot], fill=C_DARK, width=4)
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
    d.line(coil_pts, fill=C_BLUE, width=5)

    sw_pivot, sw_rear = p2(1135, 512), p2(1392, 576)
    d.line([sw_pivot, sw_rear], fill=C_BLUE, width=5)
    r_rdisc = int(60 * scale)
    d.ellipse([(sw_rear[0] - r_rdisc, sw_rear[1] - r_rdisc), (sw_rear[0] + r_rdisc, sw_rear[1] + r_rdisc)], outline=C_BLUE, width=3)

    # 4. Wheelbase
    w_y = int(750 * scale)
    w_x1 = int(766 * scale)
    w_x2 = int(1392 * scale)
    d.line([(w_x1, w_y), (w_x2, w_y)], fill=C_BLUE, width=3)
    d.line([(w_x1, w_y - 12), (w_x1, w_y + 12)], fill=C_BLUE, width=3)
    d.line([(w_x2, w_y - 12), (w_x2, w_y + 12)], fill=C_BLUE, width=3)

    for ax_x, ax_y in [(w_x1, int(565 * scale)), (w_x2, int(576 * scale))]:
        curr_y = ax_y
        while curr_y < w_y:
            d.line([(ax_x, curr_y), (ax_x, min(curr_y + 8, w_y))], fill=(2, 132, 199, 160), width=2)
            curr_y += 14

    f_badge = get_font(12 * scale, bold=True, mono=True)
    txt = '◄  DISTANCIA ENTRE EJES: 1329 mm  ►'
    try:
        tw = d.textlength(txt, font=f_badge)
    except Exception:
        tw = 280 * scale
    d.text((int(1079 * scale - tw / 2), w_y - 36), txt, fill=C_BLUE, font=f_badge)

    return cad2x.resize((w, h), Image.Resampling.LANCZOS)

def apply_frame_vignette_and_negative_space_light(im):
    if im.mode != 'RGB':
        im = im.convert('RGB')
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape
    Y, X = np.ogrid[:h, :w]

    w_left = smoothstep(0.0, 80.0, X)
    w_right = smoothstep(1600.0, 1520.0, X)
    w_top = smoothstep(0.0, 50.0, Y)
    w_bot = smoothstep(900.0, 850.0, Y)
    vignette = w_left * w_right * w_top * w_bot

    base_ground = np.array([246.0, 245.0, 241.0], dtype=np.float32)
    arr = arr * vignette[:, :, None] + base_ground * (1.0 - vignette[:, :, None])

    left_alpha = smoothstep(450.0, 720.0, X)
    arr = arr * left_alpha[:, :, None] + base_ground * (1.0 - left_alpha[:, :, None])

    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

_CACHE = {}

def init_worker():
    global _CACHE
    if _CACHE.get('initialized'):
        return

    turnaround = []
    for i in range(1, 25):
        p = os.path.join(OFFICIAL_DIR, '360', f'Hunk160R4V({i}).png')
        turnaround.append(Image.open(p).convert('RGBA'))
    _CACHE['turnaround'] = turnaround
    _CACHE['bike_side'] = turnaround[12]

    # Precompute parts for exploded view
    im13 = _CACHE['bike_side']
    w, h = im13.size
    im13_arr = np.array(im13, dtype=np.float32)
    bx, by = 540, 100
    Y, X = np.ogrid[:h, :w]
    gx = X + bx
    gy = Y + by

    seam_front_x = np.where(Y < 180, 395.0,
                   np.where(Y < 340, 395.0 - (Y - 180.0) * ((395.0 - 305.0) / 160.0),
                   np.where(Y < 370, 305.0 + (Y - 340.0) * ((395.0 - 305.0) / 30.0), 395.0)))
    m_front = X < seam_front_x
    m_tank = (~m_front) & (gx < (1095 - (gy - 220) * 0.25)) & (gy < (375 + (gx - 940) * 0.08))
    rear_seam_y = np.where(X > 730, 315.0, 315.0 + (X - 555.0) * 0.22)
    m_rear_up = (~m_front) & (~m_tank) & (gx >= (1085 - (gy - 220) * 0.25)) & (Y < rear_seam_y)
    m_rear_low = (~m_front) & (~m_tank) & (~m_rear_up) & (gx >= 1085) & (Y >= rear_seam_y)
    m_engine = (~m_front) & (~m_tank) & (~m_rear_up) & (~m_rear_low)

    from scipy.ndimage import gaussian_filter
    raw_masks = [m_front.astype(np.float32), m_tank.astype(np.float32), m_rear_up.astype(np.float32), m_rear_low.astype(np.float32), m_engine.astype(np.float32)]
    soft_masks = [gaussian_filter(m, sigma=4.0) for m in raw_masks]
    soft_sum = np.sum(soft_masks, axis=0)
    norm_masks = [m / np.maximum(soft_sum, 1e-6) for m in soft_masks]

    parts = []
    for k in range(5):
        p_arr = im13_arr.copy()
        p_arr[:, :, 3] = p_arr[:, :, 3] * norm_masks[k]
        parts.append(Image.fromarray(np.clip(p_arr, 0, 255).astype(np.uint8)))
    _CACHE['parts_rgba'] = parts

    _CACHE['base_studio_light_bg'] = precompute_base_studio_light_bg(1600, 900)
    _CACHE['contact_shadow_light'] = make_contact_shadow_light(1600, 900)
    _CACHE['chassis_cad_overlay_light'] = precompute_chassis_cad_overlay_light(1600, 900)
    _CACHE['initialized'] = True

def draw_cad_crosshair_light(draw, cx, cy, radius=10, color=(2, 132, 199), tick_len=6):
    draw.ellipse([(cx - radius, cy - radius), (cx + radius, cy + radius)], outline=color, width=1)
    draw.line([(cx - radius - tick_len, cy), (cx + radius + tick_len, cy)], fill=color, width=1)
    draw.line([(cx, cy - radius - tick_len), (cx, cy + radius + tick_len)], fill=color, width=1)

def draw_dashed_leader_light(draw, x1, y1, x2, y2, color, dash=6, gap=4):
    dx = x2 - x1
    dy = y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 1.0:
        return
    ux, uy = dx / dist, dy / dist
    curr = 0.0
    while curr < dist:
        end = min(curr + dash, dist)
        draw.line([(x1 + ux * curr, y1 + uy * curr), (x1 + ux * end, y1 + uy * end)], fill=color, width=1)
        curr += dash + gap

def generate_hero_light_frame(frame_idx):
    global _CACHE
    if not _CACHE.get('initialized'):
        init_worker()

    frame_path = os.path.join(FRAMES_LIGHT_DIR, f'frame_{frame_idx:04d}.webp')
    im = _CACHE['base_studio_light_bg'].copy()
    draw = ImageDraw.Draw(im)

    f_badge = get_font(12, bold=True, mono=True)
    f_sub = get_font(11, mono=True)
    bx, by = 540, 100

    # Chapter 01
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

        c_shadow = _CACHE['contact_shadow_light']
        im.paste(c_shadow, (0, 0), c_shadow)

        refl = bike_rgba.transpose(Image.FLIP_TOP_BOTTOM)
        refl_arr = np.array(refl, dtype=np.float32)
        fade = np.linspace(0.18, 0.0, refl.height)[:, None]
        refl_arr[:, :, 3] = refl_arr[:, :, 3] * np.clip(fade, 0.0, 1.0)
        refl_b = Image.fromarray(refl_arr.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=6))
        im.paste(refl_b, (bx, by + 570), refl_b)

        im.paste(bike_rgba, (bx, by), bike_rgba)
        draw.text((1040, 60), 'HERO CIT JAIPUR // 360° DYNAMIC STUDIO', fill=(71, 85, 105), font=f_sub)
        draw.text((1040, 78), 'ACELERACIÓN FLAGSHIP · 0 A 60 KM/H EN 4.4s', fill=COLOR_CRIMSON, font=f_badge)

    # Chapter 02
    elif frame_idx < 120:
        bike_rgba = _CACHE['bike_side']
        c_shadow = _CACHE['contact_shadow_light']
        im.paste(c_shadow, (0, 0), c_shadow)

        refl = bike_rgba.transpose(Image.FLIP_TOP_BOTTOM)
        refl_arr = np.array(refl, dtype=np.float32)
        fade = np.linspace(0.18, 0.0, refl.height)[:, None]
        refl_arr[:, :, 3] = refl_arr[:, :, 3] * np.clip(fade, 0.0, 1.0)
        refl_b = Image.fromarray(refl_arr.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=6))
        im.paste(refl_b, (bx, by + 570), refl_b)

        im.paste(bike_rgba, (bx, by), bike_rgba)

        s = (frame_idx - 60) / 59.0
        x_scan = int(680 + s * 800)

        cad_overlay = _CACHE['chassis_cad_overlay_light']
        cad_arr = np.array(cad_overlay)
        mask_x = np.arange(1600)[None, :]
        scan_ramp = np.clip((x_scan - mask_x) / 30.0, 0.0, 1.0)
        cad_arr[:, :, 3] = (cad_arr[:, :, 3] * scan_ramp).astype(np.uint8)
        cad_revealed = Image.fromarray(cad_arr)
        im.paste(cad_revealed, (0, 0), cad_revealed)

        # Subtle laser sweep
        beam_overlay = Image.new('RGBA', (1600, 900), (0, 0, 0, 0))
        b_draw = ImageDraw.Draw(beam_overlay)
        b_draw.line([(x_scan, 120), (x_scan, 780)], fill=(2, 132, 199, 180), width=2)
        for sy in [282, 423, 512, 570]:
            b_draw.ellipse([(x_scan - 4, sy - 4), (x_scan + 4, sy + 4)], fill=(2, 132, 199, 230))
        beam_soft = beam_overlay.filter(ImageFilter.GaussianBlur(radius=1.5))
        im.paste(beam_soft, (0, 0), beam_soft)

        if x_scan >= 820:
            draw_dashed_leader_light(draw, 827, 423, 900, 255, COLOR_GOLD)
            draw_cad_crosshair_light(draw, 827, 423, radius=8, color=COLOR_GOLD)
            draw.rectangle([(840, 215), (1070, 255)], fill=(255, 255, 255, 230), outline=COLOR_GOLD, width=1)
            draw.text((850, 222), 'HORQUILLA KYB 37mm USD', fill=COLOR_DARK, font=f_sub)
            draw.text((850, 236), '105mm RECORRIDO · RIGIDEZ CIT', fill=COLOR_GOLD, font=f_badge)

        if x_scan >= 1180:
            draw_dashed_leader_light(draw, 1185, 458, 1260, 360, COLOR_BLUE)
            draw_cad_crosshair_light(draw, 1185, 458, radius=8, color=COLOR_BLUE)
            draw.rectangle([(1220, 320), (1460, 360)], fill=(255, 255, 255, 230), outline=COLOR_BLUE, width=1)
            draw.text((1230, 326), 'MONOAMORTIGUADOR 7 POS.', fill=COLOR_DARK, font=f_sub)
            draw.text((1230, 340), 'PRECARGA AJUSTABLE RACING', fill=COLOR_BLUE, font=f_badge)

        draw.text((1040, 60), 'TELEMETRÍA ESTRUCTURAL // CHASIS TUBULAR DIAMANTE', fill=(71, 85, 105), font=f_sub)
        draw.text((1040, 78), 'CUNA DIVIDIDA REFORZADA · RIGIDEZ TORSIONAL CIT', fill=COLOR_BLUE, font=f_badge)

    # Chapter 03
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

        c_shadow = _CACHE['contact_shadow_light']
        im.paste(c_shadow, (0, 0), c_shadow)

        for k in range(5):
            dx, dy = displacements[k]
            px = int(bx + dx)
            py = int(by + dy)
            part_img = _CACHE['parts_rgba'][k]
            im.paste(part_img, (px, py), part_img)

        draw.text((1040, 60), 'DESGLOSE ANATÓMICO // ARQUITECTURA MODULAR', fill=(71, 85, 105), font=f_sub)
        draw.text((1040, 78), '5 CONJUNTOS DE INGENIERÍA DE ALTA PRECISIÓN', fill=COLOR_BLUE, font=f_badge)

    # Chapter 04
    else:
        bike_rgba = _CACHE['bike_side']
        c_shadow = _CACHE['contact_shadow_light']
        im.paste(c_shadow, (0, 0), c_shadow)

        refl = bike_rgba.transpose(Image.FLIP_TOP_BOTTOM)
        refl_arr = np.array(refl, dtype=np.float32)
        fade = np.linspace(0.18, 0.0, refl.height)[:, None]
        refl_arr[:, :, 3] = refl_arr[:, :, 3] * np.clip(fade, 0.0, 1.0)
        refl_b = Image.fromarray(refl_arr.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=6))
        im.paste(refl_b, (bx, by + 570), refl_b)

        im.paste(bike_rgba, (bx, by), bike_rgba)
        draw.text((1040, 60), 'CORTE CINEMÁTICO // MOTOR 163.24cc 4V OHC', fill=(71, 85, 105), font=f_sub)
        draw.text((1040, 78), '16.63 HP @ 8,500 RPM · 14.6 Nm @ 6,500 RPM · COMPRESIÓN 10.10:1', fill=COLOR_CRIMSON, font=f_badge)

    final_im = apply_frame_vignette_and_negative_space_light(im)
    final_im.save(frame_path, 'WEBP', quality=85, method=2)
    return frame_path

def main():
    cpu_cores = min(mp.cpu_count(), 10)
    print(f'Generating 240 Light Mode Hero Frames across {cpu_cores} workers...')
    t0 = time.time()
    with mp.Pool(processes=cpu_cores, initializer=init_worker) as pool:
        results = pool.map(generate_hero_light_frame, range(240))
    t_elapsed = time.time() - t0
    print(f'SUCCESS: Generated {len(results)} Light Hero Frames in {t_elapsed:.2f}s!')

if __name__ == '__main__':
    main()
