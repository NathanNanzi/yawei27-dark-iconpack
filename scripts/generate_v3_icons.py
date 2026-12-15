import os, math
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

WORKDIR = os.environ.get(
    "YAWEI_ICON_WORKDIR",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work"),
)
CROP_DIR = os.path.join(WORKDIR, "v3_crops")
OUT_DIR = os.path.join(WORKDIR, "final_icons_v3")
os.makedirs(OUT_DIR, exist_ok=True)

BASE_PLATE = Image.open(os.path.join(WORKDIR, "base_plate_1024.png")).convert("RGBA")
BASE_ALPHA = BASE_PLATE.split()[3]


def load_crop(key):
    return Image.open(os.path.join(CROP_DIR, f"{key}.png")).convert("RGB")


def squircle_safe_mask(size=210, inset=10, radius=48):
    """Mask out the 4 rounded corners of a 210x210 launcher screenshot so wallpaper pixels never leak."""
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((inset, inset, size - 1 - inset, size - 1 - inset), radius=radius, fill=255)
    return np.array(m).astype(np.float32) / 255.0


SAFE_210 = squircle_safe_mask(210, inset=10, radius=50)


def filter_small_components(mask_f, min_area_frac=0.0006, thresh=0.35):
    """Remove tiny isolated corner/dust speckles from a mask."""
    h, w = mask_f.shape
    bin_m = mask_f > thresh
    visited = np.zeros_like(bin_m, dtype=bool)
    min_area = max(6, int(h * w * min_area_frac))
    keep = np.zeros_like(bin_m, dtype=bool)
    for y in range(h):
        for x in range(w):
            if bin_m[y, x] and not visited[y, x]:
                q = deque([(y, x)])
                visited[y, x] = True
                comp = []
                while q:
                    cy, cx = q.popleft()
                    comp.append((cy, cx))
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and bin_m[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            q.append((ny, nx))
                if len(comp) >= min_area:
                    for cy, cx in comp:
                        keep[cy, cx] = True
    # Softly dilate keep by 2px so anti-aliased edges stay intact
    k_img = Image.fromarray((keep * 255).astype(np.uint8), "L").filter(ImageFilter.MaxFilter(5))
    return mask_f * (np.array(k_img).astype(np.float32) / 255.0)


def smooth_mask(mask_f, out_size=1024, blur_r=3.2, steepness=14.5, mid=0.48):
    m_img = Image.fromarray(np.clip(mask_f * 255, 0, 255).astype(np.uint8), "L")
    m_big = m_img.resize((out_size, out_size), Image.LANCZOS)
    if blur_r > 0:
        m_big = m_big.filter(ImageFilter.GaussianBlur(blur_r))
    arr = np.array(m_big).astype(np.float32) / 255.0
    sig = 1.0 / (1.0 + np.exp(-steepness * (arr - mid)))
    lo = 1.0 / (1.0 + np.exp(-steepness * (0.0 - mid)))
    hi = 1.0 / (1.0 + np.exp(-steepness * (1.0 - mid)))
    return np.clip((sig - lo) / (hi - lo), 0.0, 1.0)


def make_gradient(size, c1, c2, angle_deg=135.0):
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / (size - 1)
    rad = math.radians(angle_deg)
    t = np.clip((x - 0.5) * math.cos(rad) + (y - 0.5) * math.sin(rad) + 0.5, 0.0, 1.0)[..., None]
    c1 = np.array(c1, dtype=np.float32)[None, None, :]
    c2 = np.array(c2, dtype=np.float32)[None, None, :]
    return c1 * (1 - t) + c2 * t


def crop_tight_and_fit(mask_1024, target_frac=0.68, y_offset=0):
    ys, xs = np.where(mask_1024 > 0.15)
    if len(xs) == 0:
        return mask_1024
    x0, x1 = xs.min(), xs.max() + 1
    y0, y1 = ys.min(), ys.max() + 1
    bw, bh = x1 - x0, y1 - y0
    max_dim = int(1024 * target_frac)
    scale = max_dim / max(bw, bh)
    nw, nh = max(1, int(round(bw * scale))), max(1, int(round(bh * scale)))
    sub = Image.fromarray(np.clip(mask_1024[y0:y1, x0:x1] * 255, 0, 255).astype(np.uint8), "L")
    sub_r = sub.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("L", (1024, 1024), 0)
    ox = (1024 - nw) // 2
    oy = (1024 - nh) // 2 + y_offset
    canvas.paste(sub_r, (ox, oy))
    return np.array(canvas).astype(np.float32) / 255.0


def fit_rgba_tight(rgba_img, target_frac=0.72, y_offset=0):
    arr = np.array(rgba_img)
    ys, xs = np.where(arr[:, :, 3] > 28)
    if len(xs) == 0:
        return rgba_img
    x0, x1 = xs.min(), xs.max() + 1
    y0, y1 = ys.min(), ys.max() + 1
    bw, bh = x1 - x0, y1 - y0
    max_dim = int(1024 * target_frac)
    scale = max_dim / max(bw, bh)
    nw, nh = max(1, int(round(bw * scale))), max(1, int(round(bh * scale)))
    sub = rgba_img.crop((x0, y0, x1, y1)).resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    canvas.paste(sub, ((1024 - nw) // 2, (1024 - nh) // 2 + y_offset), sub)
    return canvas


def compose_on_base(fg_rgba, glow_color=None, glow_radius=36, glow_strength=0.22):
    out = BASE_PLATE.copy()
    if glow_color is not None and glow_strength > 0:
        alpha = fg_rgba.split()[3]
        glow_a = alpha.filter(ImageFilter.GaussianBlur(glow_radius))
        ga = np.array(glow_a).astype(np.float32) * glow_strength
        glow_layer = np.zeros((1024, 1024, 4), dtype=np.uint8)
        glow_layer[:, :, 0] = glow_color[0]
        glow_layer[:, :, 1] = glow_color[1]
        glow_layer[:, :, 2] = glow_color[2]
        glow_layer[:, :, 3] = np.clip(ga, 0, 255).astype(np.uint8)
        out = Image.alpha_composite(out, Image.fromarray(glow_layer, "RGBA"))
    out = Image.alpha_composite(out, fg_rgba)
    out.putalpha(BASE_ALPHA)
    return out


def render_mask_with_gradient(mask_1024, grad_rgb, glow_color=None, glow_strength=0.22, inner_bevel=True):
    rgb = grad_rgb.copy()
    if inner_bevel:
        m_img = Image.fromarray(np.clip(mask_1024 * 255, 0, 255).astype(np.uint8), "L")
        shifted = Image.new("L", (1024, 1024), 0)
        shifted.paste(m_img, (0, 5))
        edge = np.clip(mask_1024 - np.array(shifted).astype(np.float32) / 255.0, 0, 1)
        edge_blur = np.array(
            Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
        ).astype(np.float32) / 255.0
        rgb = np.clip(rgb + edge_blur[..., None] * 42.0, 0, 255)
    rgba = np.zeros((1024, 1024, 4), dtype=np.uint8)
    rgba[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(mask_1024 * 255, 0, 255).astype(np.uint8)
    return compose_on_base(Image.fromarray(rgba, "RGBA"), glow_color=glow_color, glow_strength=glow_strength)


def extract_white_fg(crop_im, safe_mask=SAFE_210, sat_max=48, lum_min=195, min_area_frac=0.0005):
    arr = np.array(crop_im).astype(np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = mx - mn
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    s_lum = np.clip((lum - (lum_min - 40)) / 60.0, 0, 1)
    s_sat = np.clip(((sat_max + 35) - sat) / 50.0, 0, 1)
    m = s_lum * s_sat * safe_mask
    if min_area_frac > 0:
        m = filter_small_components(m, min_area_frac=min_area_frac)
    return m


def extract_nonwhite_fg(crop_im, safe_mask=SAFE_210, lum_max=228, sat_min=22, min_area_frac=0.0005):
    arr = np.array(crop_im).astype(np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = mx - mn
    m = np.maximum(np.clip((lum_max - lum) / 42.0, 0, 1), np.clip((sat - sat_min) / 36.0, 0, 1))
    m = m * safe_mask
    if min_area_frac > 0:
        m = filter_small_components(m, min_area_frac=min_area_frac)
    return m


def extract_dark_fg(crop_im, safe_mask=SAFE_210, lum_max=150, min_area_frac=0.0005):
    arr = np.array(crop_im).astype(np.float32)
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    m = np.clip((lum_max - lum) / 55.0, 0, 1) * safe_mask
    if min_area_frac > 0:
        m = filter_small_components(m, min_area_frac=min_area_frac)
    return m


def extract_colorful_from_white(
    key,
    target_frac=0.72,
    lum_max=224,
    sat_min=24,
    sat_boost=1.18,
    bright_boost=1.08,
    glow_color=None,
    glow_strength=0.20,
    unpremultiply=True,
    invert_dark_strokes=False,
    erode_px=0,
):
    im = load_crop(key)
    m = extract_nonwhite_fg(im, safe_mask=SAFE_210, lum_max=lum_max, sat_min=sat_min)
    m_big = smooth_mask(m, 1024, blur_r=2.5, steepness=15.0, mid=0.47)
    if erode_px > 0:
        mi = Image.fromarray(np.clip(m_big * 255, 0, 255).astype(np.uint8), "L")
        mi = mi.filter(ImageFilter.MinFilter(erode_px * 2 + 1)).filter(ImageFilter.GaussianBlur(1.5))
        m_big = np.array(mi).astype(np.float32) / 255.0

    im_big = im.resize((1024, 1024), Image.LANCZOS)
    if sat_boost != 1.0:
        im_big = ImageEnhance.Color(im_big).enhance(sat_boost)
    if bright_boost != 1.0:
        im_big = ImageEnhance.Brightness(im_big).enhance(bright_boost)
    rgb = np.array(im_big).astype(np.float32)

    if unpremultiply:
        a_safe = np.clip(m_big, 0.25, 1.0)[..., None]
        rgb = np.clip((rgb - 255.0 * (1.0 - a_safe)) / a_safe, 0, 255)

    if invert_dark_strokes:
        lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
        sat = rgb.max(axis=2) - rgb.min(axis=2)
        dark_neutral = np.clip((115.0 - lum) / 70.0, 0, 1) * np.clip((55.0 - sat) / 35.0, 0, 1)
        for ch, val in enumerate([236.0, 240.0, 248.0]):
            rgb[:, :, ch] = rgb[:, :, ch] * (1 - dark_neutral) + val * dark_neutral

    rgba = np.zeros((1024, 1024, 4), dtype=np.uint8)
    rgba[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(m_big * 255, 0, 255).astype(np.uint8)
    fg = fit_rgba_tight(Image.fromarray(rgba, "RGBA"), target_frac=target_frac)

    if glow_color is None:
        f_arr = np.array(fg).astype(np.float32)
        sel = f_arr[:, :, 3] > 180
        glow_color = tuple(int(np.clip(c, 40, 255)) for c in f_arr[sel, :3].mean(axis=0)) if sel.any() else (180, 200, 255)
    return compose_on_base(fg, glow_color=glow_color, glow_strength=glow_strength)


def render_white_fg_inverted(
    key, c1, c2, glow_color, target_frac=0.68, sat_max=50, lum_min=195, angle=135.0, glow_strength=0.24, safe_mask=SAFE_210
):
    im = load_crop(key)
    m = extract_white_fg(im, safe_mask=safe_mask, sat_max=sat_max, lum_min=lum_min)
    m_big = crop_tight_and_fit(smooth_mask(m, 1024, blur_r=3.0, steepness=15.0, mid=0.48), target_frac=target_frac)
    grad = make_gradient(1024, c1, c2, angle_deg=angle)
    return render_mask_with_gradient(m_big, grad, glow_color=glow_color, glow_strength=glow_strength)


def render_dark_fg_inverted(
    key, c1, c2, glow_color, target_frac=0.66, lum_max=150, angle=135.0, glow_strength=0.20, safe_mask=SAFE_210
):
    im = load_crop(key)
    m = extract_dark_fg(im, safe_mask=safe_mask, lum_max=lum_max)
    m_big = crop_tight_and_fit(smooth_mask(m, 1024, blur_r=3.0, steepness=15.0, mid=0.48), target_frac=target_frac)
    grad = make_gradient(1024, c1, c2, angle_deg=angle)
    return render_mask_with_gradient(m_big, grad, glow_color=glow_color, glow_strength=glow_strength)


def load_font(size, bold=True):
    candidates = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/System/Library/Fonts/SFNS.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ]
    if not bold:
        candidates = candidates[1:] + candidates[:1]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def draw_4point_star(draw, cx, cy, r_outer, r_inner, fill):
    pts = []
    for i in range(8):
        ang = i * math.pi / 4.0 - math.pi / 2.0
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(pts, fill=fill)


def save_icon(key, im):
    im.save(os.path.join(OUT_DIR, f"{key}.png"), "PNG", optimize=True)


generated = []

# 1. Accounts
generated.append(("accounts", render_white_fg_inverted(
    "accounts", (145, 195, 255), (75, 125, 215), (100, 160, 255), target_frac=0.66, lum_min=200
)))

# 2. Alibaba.com
generated.append(("alibaba", render_white_fg_inverted(
    "alibaba", (255, 165, 50), (255, 92, 10), (255, 115, 20), target_frac=0.76, sat_max=65, lum_min=190
)))

# 3. AliExpress
im = load_crop("aliexpress")
arr = np.array(im).astype(np.float32)
r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
m_yel = np.clip((g - 135) / 55.0, 0, 1) * np.clip((115 - b) / 45.0, 0, 1) * SAFE_210
m_wht = extract_white_fg(im, safe_mask=SAFE_210, sat_max=55, lum_min=195)
m_wht_s = smooth_mask(m_wht, 1024, 3.0, 15.0, 0.48)
m_yel_s = smooth_mask(m_yel, 1024, 3.0, 15.0, 0.48)
fg_ae = np.zeros((1024, 1024, 4), dtype=np.uint8)
fg_ae[:, :, :3] = make_gradient(1024, (255, 80, 105), (235, 30, 65), 135).astype(np.uint8)
fg_ae[:, :, 3] = np.clip(m_wht_s * 255, 0, 255).astype(np.uint8)
yel_rgba = np.zeros((1024, 1024, 4), dtype=np.uint8)
yel_rgba[:, :, :3] = make_gradient(1024, (255, 228, 70), (255, 175, 15), 135).astype(np.uint8)
yel_rgba[:, :, 3] = np.clip(m_yel_s * 255, 0, 255).astype(np.uint8)
ae_comp = Image.alpha_composite(Image.fromarray(fg_ae, "RGBA"), Image.fromarray(yel_rgba, "RGBA"))
generated.append(("aliexpress", compose_on_base(fit_rgba_tight(ae_comp, 0.72), (255, 65, 90), 36, 0.24)))

# 4. AppShare (REFINED: larger scale 0.66 + zero corner dots)
generated.append(("appshare", render_dark_fg_inverted(
    "appshare", (248, 250, 255), (170, 185, 212), (175, 205, 255), target_frac=0.66, lum_max=160
)))

# 5. APKPure
generated.append(("apkpure", extract_colorful_from_white(
    "apkpure", target_frac=0.70, sat_boost=1.22, bright_boost=1.08, glow_color=(50, 225, 110), glow_strength=0.24
)))

# 6. Arts & Culture
im = load_crop("arts_culture")
m = extract_dark_fg(im, safe_mask=SAFE_210, lum_max=140)
m_big = crop_tight_and_fit(smooth_mask(m, 1024, 3.0, 15.0, 0.48), target_frac=0.68)
generated.append(("arts_culture", render_mask_with_gradient(
    m_big, make_gradient(1024, (242, 244, 248), (175, 182, 196), 135), (190, 200, 220), 0.18
)))

# 7. Authenticator
generated.append(("authenticator", extract_colorful_from_white(
    "authenticator", target_frac=0.72, sat_boost=1.18, bright_boost=1.10, glow_color=(45, 155, 255), glow_strength=0.25
)))

# 8. 阿里云
generated.append(("aliyun", render_white_fg_inverted(
    "aliyun", (255, 158, 42), (255, 88, 12), (255, 110, 20), target_frac=0.72, sat_max=65, lum_min=195
)))

# 9. 爱玩机工具箱
generated.append(("aiwanji", render_white_fg_inverted(
    "aiwanji", (135, 195, 255), (75, 130, 225), (90, 155, 255), target_frac=0.68, sat_max=50, lum_min=195
)))

# 10. BDV 排球记分 (REFINED: pure vector neon scoreboard on dark glass, no border box!)
bdv = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
d = ImageDraw.Draw(bdv)
# Volleyball at top center (crisp white lines)
vcx, vcy, vr = 512, 265, 92
d.ellipse((vcx - vr, vcy - vr, vcx + vr, vcy + vr), outline=(235, 242, 255, 255), width=12)
d.arc((vcx - vr, vcy - vr + 15, vcx + vr, vcy + vr + 55), 200, 340, fill=(220, 230, 255, 245), width=10)
d.arc((vcx - vr - 40, vcy - vr, vcx + vr - 30, vcy + vr), 300, 75, fill=(220, 230, 255, 245), width=10)
d.arc((vcx - vr + 30, vcy - vr, vcx + vr + 40, vcy + vr), 105, 240, fill=(220, 230, 255, 245), width=10)
# Red & Blue glowing score bars
d.rounded_rectangle((175, 425, 465, 445), radius=10, fill=(255, 72, 118, 255))
d.rounded_rectangle((559, 425, 849, 445), radius=10, fill=(65, 165, 255, 255))
d.rounded_rectangle((175, 725, 465, 745), radius=10, fill=(255, 72, 118, 255))
d.rounded_rectangle((559, 725, 849, 745), radius=10, fill=(65, 165, 255, 255))
# Crisp "25 : 23" typography
f_score = load_font(215, bold=True)
d.text((320, 580), "25", font=f_score, fill=(250, 252, 255, 255), anchor="mm")
d.text((704, 580), "23", font=f_score, fill=(250, 252, 255, 255), anchor="mm")
d.ellipse((496, 520, 528, 552), fill=(255, 95, 130, 255))
d.ellipse((496, 610, 528, 642), fill=(75, 175, 255, 255))
generated.append(("bdv_volleyball", compose_on_base(bdv, (135, 110, 255), 38, 0.25)))

# 11. Bili Play
generated.append(("bili_play", extract_colorful_from_white(
    "bili_play", target_frac=0.74, sat_boost=1.18, bright_boost=1.08, glow_color=(80, 175, 255), glow_strength=0.22
)))

# 12. BoC Pay+
generated.append(("boc_pay", render_white_fg_inverted(
    "boc_pay", (255, 82, 120), (210, 22, 72), (235, 45, 95), target_frac=0.70, sat_max=60, lum_min=195
)))

# 13. BOCHK 中银香港
generated.append(("bochk", extract_colorful_from_white(
    "bochk", target_frac=0.68, sat_boost=1.25, bright_boost=1.18, glow_color=(230, 45, 80), glow_strength=0.24
)))

# 14. Business Suite
generated.append(("business_suite", extract_colorful_from_white(
    "business_suite", target_frac=0.70, sat_boost=1.18, bright_boost=1.12, glow_color=(35, 145, 255), glow_strength=0.25
)))

# 15. 北京公积金 (REFINED: crisp vector orange ring + iconic triangular pavilion emblem, no blurry text!)
bj = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
d = ImageDraw.Draw(bj)
# Outer clean ring
d.ellipse((152, 152, 872, 872), outline=(255, 145, 48, 255), width=26)
# Inner orange-gold dome/circle
d.ellipse((215, 215, 809, 809), fill=(245, 125, 32, 255))
# Cutout crisp white geometric house/pavilion + rising sun rays inside
# Roof triangle
d.polygon([(512, 290), (295, 520), (355, 520), (512, 355), (669, 520), (729, 520)], fill=(255, 248, 238, 255))
# Lower chevron/pillars
d.polygon([(512, 415), (345, 595), (415, 595), (512, 490), (609, 595), (679, 595)], fill=(255, 248, 238, 255))
# Bottom vertical pillar + base arc cutout
d.rectangle((476, 545, 548, 720), fill=(255, 248, 238, 255))
d.rounded_rectangle((335, 685, 689, 735), radius=24, fill=(255, 248, 238, 255))
generated.append(("bj_gjj", compose_on_base(bj, (255, 130, 35), 38, 0.25)))

# 16. 标准计分器 (REFINED: pure vector dark scoreboard, zero stray dots or gray edge lines!)
sb = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
d = ImageDraw.Draw(sb)
bx0, by0, bx1, by1 = 165, 200, 859, 835
d.rounded_rectangle((bx0, by0, bx1, by1), radius=88, fill=(34, 36, 44, 255))
# Yellow top header band clipped to top rounded corners
hdr = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
hd = ImageDraw.Draw(hdr)
hd.rounded_rectangle((bx0, by0, bx1, by0 + 185), radius=88, fill=(252, 214, 38, 255))
hd.rectangle((bx0, by0 + 95, bx1, by0 + 185), fill=(252, 214, 38, 255))
sb = Image.alpha_composite(sb, hdr)
d = ImageDraw.Draw(sb)
# 5 coral-pink binding tabs
for cx in [262, 387, 512, 637, 762]:
    d.rounded_rectangle((cx - 24, by0 - 36, cx + 24, by0 + 50), radius=24, fill=(248, 122, 152, 255))
# Pure crisp vector "0:0"
f_sb = load_font(270, bold=True)
d.text((512, 595), "0:0", font=f_sb, fill=(248, 250, 255, 255), anchor="mm")
generated.append(("std_scoreboard", compose_on_base(sb, (252, 210, 42), 36, 0.22)))

# 17. 表盘自定义工具
generated.append(("watchface_tool", extract_colorful_from_white(
    "watchface_tool", target_frac=0.72, sat_boost=1.20, bright_boost=1.05, glow_color=(150, 140, 255), glow_strength=0.22
)))

# 18. cosav (REFINED: sleek neon pink-violet cat-ear COS emblem on dark glass, zero white slab!)
cos = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
d = ImageDraw.Draw(cos)
# Glowing pink cat ears above rounded badge outline
d.polygon([(250, 350), (300, 175), (430, 290)], fill=(255, 108, 178, 255))
d.polygon([(285, 325), (315, 225), (395, 295)], fill=(38, 24, 38, 255))
d.polygon([(774, 350), (724, 175), (594, 290)], fill=(255, 108, 178, 255))
d.polygon([(739, 325), (709, 225), (629, 295)], fill=(38, 24, 38, 255))
# Rounded neon frame
d.rounded_rectangle((200, 285, 824, 795), radius=145, fill=(36, 20, 38, 235), outline=(255, 115, 185, 255), width=22)
f_cos = load_font(215, bold=True)
f_sub = load_font(105, bold=True)
d.text((512, 475), "COS", font=f_cos, fill=(255, 235, 246, 255), anchor="mm")
d.text((512, 668), "天 堂", font=f_sub, fill=(255, 130, 195, 255), anchor="mm")
generated.append(("cosav", compose_on_base(cos, (255, 95, 175), 40, 0.28)))

# 19. Carrier IMS
im = load_crop("carrier_ims")
arr = np.array(im).astype(np.float32)
r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
m_w = extract_white_fg(im, safe_mask=SAFE_210, sat_max=50, lum_min=200)
m_org = np.clip((r - 170) / 50.0, 0, 1) * np.clip((90 - b) / 45.0, 0, 1) * SAFE_210
m_w_s = smooth_mask(m_w, 1024, 2.5, 16.0, 0.48)
m_o_s = smooth_mask(m_org, 1024, 2.5, 16.0, 0.48)
l1 = np.zeros((1024, 1024, 4), dtype=np.uint8)
l1[:, :, :3] = make_gradient(1024, (75, 195, 255), (25, 125, 245), 135).astype(np.uint8)
l1[:, :, 3] = np.clip(m_w_s * 255, 0, 255).astype(np.uint8)
l2 = np.zeros((1024, 1024, 4), dtype=np.uint8)
l2[:, :, :3] = make_gradient(1024, (255, 180, 45), (245, 120, 15), 135).astype(np.uint8)
l2[:, :, 3] = np.clip(m_o_s * 255, 0, 255).astype(np.uint8)
comp = Image.alpha_composite(Image.fromarray(l1, "RGBA"), Image.fromarray(l2, "RGBA"))
generated.append(("carrier_ims", compose_on_base(fit_rgba_tight(comp, 0.70), (50, 160, 255), 36, 0.24)))

# 20. Clash
im = load_crop("clash")
m = extract_nonwhite_fg(im, safe_mask=SAFE_210, lum_max=220, sat_min=20)
m_big = crop_tight_and_fit(smooth_mask(m, 1024, 3.0, 15.0, 0.48), target_frac=0.68)
generated.append(("clash", render_mask_with_gradient(
    m_big, make_gradient(1024, (90, 160, 255), (48, 95, 215), 135), (70, 130, 255), 0.26
)))

# 21. Creators' App (REFINED v3.2: 100% pure vector tri-color capsule + crisp C', zero residue!)
cr = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
d = ImageDraw.Draw(cr)
# Sleek Sony tri-color capsule bar on top
d.rounded_rectangle((225, 195, 435, 243), radius=24, fill=(75, 128, 255, 255))
d.rounded_rectangle((395, 195, 565, 243), radius=24, fill=(165, 82, 255, 255))
d.rounded_rectangle((525, 195, 650, 243), radius=24, fill=(255, 75, 128, 255))
# Crisp pure vector "C'" centered cleanly
m_c = Image.new("L", (1024, 1024), 0)
cd = ImageDraw.Draw(m_c)
f_c = load_font(480, bold=True)
cd.text((468, 575), "C", font=f_c, fill=255, anchor="mm")
# Bold apostrophe/prime mark
cd.polygon([(688, 345), (758, 345), (710, 515), (658, 515)], fill=255)
m_c_f = np.array(m_c).astype(np.float32) / 255.0
c_rgba = np.zeros((1024, 1024, 4), dtype=np.uint8)
c_rgba[:, :, :3] = make_gradient(1024, (252, 253, 255), (195, 206, 224), 135).astype(np.uint8)
c_rgba[:, :, 3] = np.clip(m_c_f * 255, 0, 255).astype(np.uint8)
cr = Image.alpha_composite(cr, Image.fromarray(c_rgba, "RGBA"))
generated.append(("creators_app", compose_on_base(cr, (130, 115, 255), 36, 0.24)))

# 22. 查找中心
generated.append(("find_hub", extract_colorful_from_white(
    "find_hub", target_frac=0.70, sat_boost=1.20, bright_boost=1.08, glow_color=(66, 155, 245), glow_strength=0.24
)))

# 23. Dhizuku
generated.append(("dhizuku", render_white_fg_inverted(
    "dhizuku", (95, 240, 145), (30, 188, 92), (45, 220, 115), target_frac=0.66, lum_min=200
)))

# 24. Dock 壁纸 (REFINED: pure vector luminous emerald rounded square at clean 58% scale!)
dk = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
d = ImageDraw.Draw(dk)
# Subtle frosted dock bar underneath + vibrant emerald rounded square
pad_s = 225
sq_mask = Image.new("L", (1024, 1024), 0)
ImageDraw.Draw(sq_mask).rounded_rectangle((pad_s, pad_s, 1024 - pad_s, 1024 - pad_s), radius=120, fill=255)
sq_m = np.array(sq_mask).astype(np.float32) / 255.0
generated.append(("dock_wallpaper", render_mask_with_gradient(
    sq_m, make_gradient(1024, (65, 232, 142), (18, 178, 95), 135), (35, 215, 125), 0.26
)))

# 25. DSHAN
generated.append(("dshan", extract_colorful_from_white(
    "dshan", target_frac=0.72, sat_boost=1.20, bright_boost=1.15, glow_color=(75, 130, 255), glow_strength=0.25
)))

# 26. 大象银行
generated.append(("daxiang_bank", extract_colorful_from_white(
    "daxiang_bank", target_frac=0.68, sat_boost=1.22, bright_boost=1.18, glow_color=(95, 115, 255), glow_strength=0.25
)))

# 27. FlClash
generated.append(("flclash", extract_colorful_from_white(
    "flclash", target_frac=0.68, sat_boost=1.22, bright_boost=1.12, glow_color=(95, 145, 255), glow_strength=0.25
)))

# 28. F-Droid (REFINED: pure crisp vector green-head + blue-body Android robot on dark glass, ZERO blue box!)
fd = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
d = ImageDraw.Draw(fd)
# Antennae (bright lime green)
d.line([(365, 280), (295, 180)], fill=(158, 224, 62, 255), width=32)
d.ellipse((279, 164, 311, 196), fill=(158, 224, 62, 255))
d.line([(659, 280), (729, 180)], fill=(158, 224, 62, 255), width=32)
d.ellipse((713, 164, 745, 196), fill=(158, 224, 62, 255))
# Head (rounded lime-green rectangle)
d.rounded_rectangle((245, 258, 779, 445), radius=54, fill=(142, 212, 48, 255))
# White eyes
d.ellipse((345, 315, 421, 391), fill=(252, 254, 255, 255))
d.ellipse((603, 315, 679, 391), fill=(252, 254, 255, 255))
# Body (vivid F-Droid sky-blue rounded rectangle)
d.rounded_rectangle((245, 472, 779, 825), radius=58, fill=(42, 152, 245, 255))
# Iconic circular F-Droid badge in body center
d.ellipse((388, 526, 636, 774), outline=(185, 232, 255, 255), width=26)
d.ellipse((460, 598, 564, 702), fill=(160, 226, 70, 255))
generated.append(("fdroid", compose_on_base(fd, (95, 200, 140), 38, 0.26)))

# 29. 番茄 ToDo (REFINED: strict red+green color extraction to completely drop brown diagonal shadow!)
im = load_crop("tomato_todo")
arr = np.array(im).astype(np.float32)
r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
# Red tomato body: R > 155 and R - G > 35 and R - B > 55
m_red = np.clip((r - 140) / 40.0, 0, 1) * np.clip((r - g - 28) / 30.0, 0, 1) * np.clip((r - b - 45) / 35.0, 0, 1)
# Green leafy stem on top: G > R + 15 and G > B + 18 and y < 95
yy = np.arange(210)[:, None]
m_grn = np.clip((g - r - 10) / 25.0, 0, 1) * np.clip((g - b - 15) / 25.0, 0, 1) * (yy < 105).astype(np.float32)
m_tm = filter_small_components(np.maximum(m_red, m_grn) * SAFE_210, min_area_frac=0.001)
m_tm_s = smooth_mask(m_tm, 1024, 2.5, 15.0, 0.48)
# Slight erode 2px to strip any pink fringe
mi = Image.fromarray(np.clip(m_tm_s * 255, 0, 255).astype(np.uint8), "L").filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
m_tm_s = np.array(mi).astype(np.float32) / 255.0
im_big = ImageEnhance.Color(im.resize((1024, 1024), Image.LANCZOS)).enhance(1.22)
tm_rgba = np.zeros((1024, 1024, 4), dtype=np.uint8)
tm_rgba[:, :, :3] = np.array(im_big)
tm_rgba[:, :, 3] = np.clip(m_tm_s * 255, 0, 255).astype(np.uint8)
generated.append(("tomato_todo", compose_on_base(fit_rgba_tight(Image.fromarray(tm_rgba, "RGBA"), 0.72), (245, 78, 52), 36, 0.24)))

# 30. 番茄作家助手
generated.append(("fanqie_writer", extract_colorful_from_white(
    "fanqie_writer", target_frac=0.72, sat_boost=1.18, bright_boost=1.08, glow_color=(255, 95, 45), glow_strength=0.25
)))

# 31. 繁花剧场
generated.append(("fanhua_theater", render_white_fg_inverted(
    "fanhua_theater", (255, 130, 50), (245, 58, 30), (255, 90, 35), target_frac=0.72, sat_max=65, lum_min=195
)))

# 32. GKD
generated.append(("gkd", render_dark_fg_inverted(
    "gkd", (245, 248, 255), (175, 188, 210), (180, 205, 255), target_frac=0.66, lum_max=150
)))

# 33. Grok Bot (REFINED: pure symmetrical vector cute white dome robot, no clipped left edge!)
gb = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
d = ImageDraw.Draw(gb)
# Smooth dome-shaped robot body centered nicely
d.rounded_rectangle((205, 245, 819, 800), radius=260, fill=(248, 250, 255, 255))
# Subtle lower body fullness
d.rounded_rectangle((205, 480, 819, 800), radius=140, fill=(248, 250, 255, 255))
# Two expressive tilted dark eyes
eye_l = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
ImageDraw.Draw(eye_l).ellipse((60, 35, 160, 185), fill=(18, 20, 26, 255))
eye_l = eye_l.rotate(-14, resample=Image.BICUBIC)
eye_r = eye_l.transpose(Image.FLIP_LEFT_RIGHT)
gb.paste(eye_l, (315, 365), eye_l)
gb.paste(eye_r, (489, 365), eye_r)
# Slight top-to-bottom silver gradient shading on white body
gb_arr = np.array(gb).astype(np.float32)
grad_s = make_gradient(1024, (255, 255, 255), (210, 218, 232), 180) / 255.0
gb_arr[:, :, :3] = np.clip(gb_arr[:, :, :3] * grad_s, 0, 255)
generated.append(("grok_bot", compose_on_base(Image.fromarray(gb_arr.astype(np.uint8), "RGBA"), (205, 220, 255), 38, 0.20)))

# 34. 国铁吉讯
generated.append(("gtjx", render_white_fg_inverted(
    "gtjx", (95, 195, 255), (30, 118, 255), (45, 150, 255), target_frac=0.72, sat_max=55, lum_min=195
)))

# 35. 黑阈 (Brevent)
generated.append(("brevent", render_white_fg_inverted(
    "brevent", (248, 250, 255), (170, 182, 205), (175, 195, 235), target_frac=0.68, sat_max=45, lum_min=185
)))

# 36. 葫芦侠 (REFINED: vivid emerald hood + crisp white face mask + sharp dark eyes, zero murky face or corner dots!)
im = load_crop("huluxia")
arr = np.array(im).astype(np.float32)
r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
# Green hood/body: G > R + 22 and G > B + 22
m_grn = np.clip((g - r - 18) / 30.0, 0, 1) * np.clip((g - b - 18) / 30.0, 0, 1) * SAFE_210
# Fill enclosed interior (face) of green hood so the face stays clean bright white!
bin_g = m_grn > 0.3
# Flood-fill outside from border
h_i, w_i = bin_g.shape
outside = np.zeros_like(bin_g, dtype=bool)
q = deque()
for x in range(w_i):
    if not bin_g[0, x]: outside[0, x] = True; q.append((0, x))
    if not bin_g[h_i - 1, x]: outside[h_i - 1, x] = True; q.append((h_i - 1, x))
for y in range(h_i):
    if not bin_g[y, 0]: outside[y, 0] = True; q.append((y, 0))
    if not bin_g[y, w_i - 1]: outside[y, w_i - 1] = True; q.append((y, w_i - 1))
while q:
    cy, cx = q.popleft()
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        ny, nx = cy + dy, cx + dx
        if 0 <= ny < h_i and 0 <= nx < w_i and not bin_g[ny, nx] and not outside[ny, nx]:
            outside[ny, nx] = True
            q.append((ny, nx))
m_solid = filter_small_components((~outside).astype(np.float32) * SAFE_210, min_area_frac=0.002)
m_solid_s = smooth_mask(m_solid, 1024, 2.5, 16.0, 0.48)
im_big = ImageEnhance.Contrast(ImageEnhance.Color(im.resize((1024, 1024), Image.LANCZOS)).enhance(1.25)).enhance(1.15)
hlx_rgba = np.zeros((1024, 1024, 4), dtype=np.uint8)
hlx_rgba[:, :, :3] = np.array(im_big)
hlx_rgba[:, :, 3] = np.clip(m_solid_s * 255, 0, 255).astype(np.uint8)
generated.append(("huluxia", compose_on_base(fit_rgba_tight(Image.fromarray(hlx_rgba, "RGBA"), 0.70), (35, 225, 115), 36, 0.25)))

# 37. 欢太工具箱
generated.append(("heytap_toolbox", extract_colorful_from_white(
    "heytap_toolbox", target_frac=0.70, sat_boost=1.20, bright_boost=1.08, glow_color=(255, 95, 80), glow_strength=0.24
)))

# 38. 汇丰银行
generated.append(("hsbc_cn", extract_colorful_from_white(
    "hsbc_cn", target_frac=0.72, sat_boost=1.22, bright_boost=1.10, glow_color=(235, 35, 45), glow_strength=0.24, invert_dark_strokes=True
)))

# 39. iOS27·尝鲜 (REFINED: floating champagne-gold metallic "27" on dark liquid glass, zero beige slab!)
f27 = load_font(440, bold=True)
m27 = Image.new("L", (1024, 1024), 0)
ImageDraw.Draw(m27).text((512, 512), "27", font=f27, fill=255, anchor="mm")
m27_f = np.array(m27).astype(np.float32) / 255.0
generated.append(("ios27_preview", render_mask_with_gradient(
    m27_f, make_gradient(1024, (255, 236, 198), (195, 152, 95), 135), (235, 195, 130), 0.26
)))

# 40. IBKR Mobile
im = load_crop("ibkr")
arr = np.array(im).astype(np.float32)
r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
m_red = np.clip((r - 120) / 60.0, 0, 1) * np.clip((90 - g) / 45.0, 0, 1) * SAFE_210
m_red_big = crop_tight_and_fit(smooth_mask(m_red, 1024, 3.0, 15.0, 0.45), target_frac=0.68)
generated.append(("ibkr", render_mask_with_gradient(
    m_red_big, make_gradient(1024, (255, 62, 72), (205, 18, 32), 135), (235, 35, 45), 0.25
)))

# 41. Imaging Edge
generated.append(("imaging_edge", render_white_fg_inverted(
    "imaging_edge", (255, 78, 88), (220, 22, 42), (240, 40, 55), target_frac=0.72, sat_max=60, lum_min=195
)))

# 42. IOS 高清
generated.append(("ios_hd", extract_colorful_from_white(
    "ios_hd", target_frac=0.72, sat_boost=1.25, bright_boost=1.05, glow_color=(255, 145, 90), glow_strength=0.22
)))

# 43. IOS26-标准版 (REFINED: circular radial mask so outer corner arcs are 100% gone!)
yy, xx = np.mgrid[0:210, 0:210]
circ_mask = (((xx - 105) ** 2 + (yy - 105) ** 2) <= 84 ** 2).astype(np.float32)
generated.append(("ios26_std", render_white_fg_inverted(
    "ios26_std", (238, 242, 250), (152, 162, 182), (175, 190, 215), target_frac=0.70, sat_max=40, lum_min=195, safe_mask=circ_mask
)))

# 44. JMComic3 (REFINED v3.2: circular medallion portrait preserving intact silver hair, dark-balanced with luminous rim!)
im = load_crop("jmcomic3").crop((10, 10, 200, 200))
sz = 740
art = im.resize((sz, sz), Image.LANCZOS)
# Gently tone down highlights & boost color so silver hair stays rich without harsh white glare
art = ImageEnhance.Brightness(ImageEnhance.Contrast(ImageEnhance.Color(art).enhance(1.16)).enhance(1.06)).enhance(0.86)
cmask = Image.new("L", (sz, sz), 0)
ImageDraw.Draw(cmask).ellipse((4, 4, sz - 5, sz - 5), fill=255)
cmask = cmask.filter(ImageFilter.GaussianBlur(1.5))
art_rgba = art.convert("RGBA")
art_rgba.putalpha(cmask)
# Subtle icy-blue glass rim around circular medallion
rim = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
ImageDraw.Draw(rim).ellipse((6, 6, sz - 7, sz - 7), outline=(170, 210, 255, 140), width=10)
art_rgba = Image.alpha_composite(art_rgba, rim)
jm_canvas = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
ox = (1024 - sz) // 2
jm_canvas.paste(art_rgba, (ox, ox), art_rgba)
generated.append(("jmcomic3", compose_on_base(jm_canvas, (125, 185, 255), 40, 0.24)))

# 45. 吉利行车助手
generated.append(("geely_drive", render_white_fg_inverted(
    "geely_drive", (240, 246, 255), (155, 178, 215), (150, 185, 245), target_frac=0.66, sat_max=45, lum_min=185
)))

# 46. 极简记物
generated.append(("minimal_inventory", render_dark_fg_inverted(
    "minimal_inventory", (245, 248, 255), (175, 186, 208), (180, 200, 240), target_frac=0.68, lum_max=155
)))

# 47 & 48. 冀时办(政务) & 冀时办(生活) (REFINED: crisp vector Great Wall emblem on dark glass, zero fuzzy text/white halo!)
def make_jishiban_emblem(with_blue_pill=False):
    canvas = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    cy = 485 if with_blue_pill else 512
    r_out = 305 if with_blue_pill else 340
    # Crimson outer ring + warm red inner circle
    d.ellipse((512 - r_out, cy - r_out, 512 + r_out, cy + r_out), outline=(228, 62, 55, 255), width=26)
    r_in = r_out - 50
    d.ellipse((512 - r_in, cy - r_in, 512 + r_in, cy + r_in), fill=(195, 42, 40, 255))
    # Stylized Great Wall ramparts + watchtower in crisp cream-white
    w_base = int(r_in * 1.45)
    y_bot = cy + int(r_in * 0.48)
    y_mid = cy + int(r_in * 0.08)
    # Curved wall base
    d.polygon([
        (512 - w_base // 2, y_bot),
        (512 - int(w_base * 0.36), y_mid),
        (512 + int(w_base * 0.36), y_mid),
        (512 + w_base // 2, y_bot),
    ], fill=(252, 244, 232, 255))
    # Central watchtower
    tw = int(r_in * 0.38)
    th = int(r_in * 0.56)
    d.rectangle((512 - tw // 2, y_mid - th, 512 + tw // 2, y_mid + 10), fill=(252, 244, 232, 255))
    # Crenellations on tower
    for i in range(-1, 2):
        cx_b = 512 + i * int(tw * 0.34)
        d.rectangle((cx_b - 14, y_mid - th - 26, cx_b + 14, y_mid - th + 2), fill=(252, 244, 232, 255))
    # Archway doorway cutout
    d.rounded_rectangle((512 - 26, y_mid - 42, 512 + 26, y_mid + 48), radius=24, fill=(195, 42, 40, 255))
    # Rising sun glow behind tower
    d.arc((512 - 125, y_mid - th - 55, 512 + 125, y_mid - th + 125), 195, 345, fill=(255, 205, 115, 255), width=16)

    if with_blue_pill:
        # Clean blue pill bar below emblem for "政务·生活"
        d.rounded_rectangle((220, 748, 804, 858), radius=55, fill=(38, 145, 245, 255))
        f_js = load_font(62, bold=True)
        d.text((512, 803), "政务 · 生活", font=f_js, fill=(252, 254, 255, 255), anchor="mm")
        return compose_on_base(canvas, (70, 145, 240), 38, 0.24)
    return compose_on_base(canvas, (225, 65, 55), 38, 0.25)

generated.append(("jishiban_old", make_jishiban_emblem(with_blue_pill=False)))
generated.append(("jishiban_new", make_jishiban_emblem(with_blue_pill=True)))

# 49. 节拍器 Cat (REFINED: strict threshold to drop gray shadow blocks + crisp silver metronome & magenta pendulum!)
im = load_crop("metronome_cat")
arr = np.array(im).astype(np.float32)
lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
sat = arr.max(axis=2) - arr.min(axis=2)
# Only keep genuinely dark metronome/stars (lum < 115) OR vivid purple/pink pendulum (sat > 48)
m_blk = np.clip((115.0 - lum) / 45.0, 0, 1) * SAFE_210
m_pur = np.clip((sat - 42.0) / 35.0, 0, 1) * SAFE_210
m_mc = filter_small_components(np.maximum(m_blk, m_pur), min_area_frac=0.0005)
m_blk_s = smooth_mask(m_blk * (m_mc > 0.1), 1024, 2.5, 16.0, 0.48)
m_pur_s = smooth_mask(m_pur * (m_mc > 0.1), 1024, 2.5, 16.0, 0.48)
l_blk = np.zeros((1024, 1024, 4), dtype=np.uint8)
l_blk[:, :, :3] = make_gradient(1024, (248, 250, 255), (175, 185, 210), 135).astype(np.uint8)
l_blk[:, :, 3] = np.clip(m_blk_s * 255, 0, 255).astype(np.uint8)
l_pur = np.zeros((1024, 1024, 4), dtype=np.uint8)
l_pur[:, :, :3] = make_gradient(1024, (245, 95, 225), (145, 65, 245), 135).astype(np.uint8)
l_pur[:, :, 3] = np.clip(m_pur_s * 255, 0, 255).astype(np.uint8)
mc_comp = Image.alpha_composite(Image.fromarray(l_blk, "RGBA"), Image.fromarray(l_pur, "RGBA"))
generated.append(("metronome_cat", compose_on_base(fit_rgba_tight(mc_comp, 0.72), (195, 95, 245), 36, 0.24)))

# 50. 净值估算助手 (REFINED: pure crisp vector glowing blue wave banknote + sharp white $!)
fe = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
d = ImageDraw.Draw(fe)
# Wavy blue banknote card
card_pts = []
for i in range(41):
    t = i / 40.0
    x = 150 + t * 724
    y = 305 + math.sin(t * math.pi * 2.0) * 28
    card_pts.append((x, y))
for i in range(40, -1, -1):
    t = i / 40.0
    x = 150 + t * 724
    y = 715 + math.sin(t * math.pi * 2.0) * 28
    card_pts.append((x, y))
# Draw filled translucent blue glass wave bill + luminous electric-blue border
d.polygon(card_pts, fill=(28, 95, 210, 185))
d.line(card_pts + [card_pts[0]], fill=(85, 185, 255, 255), width=20, joint="curve")
# Rising NAV chart line inside left-to-center
chart_pts = [(220, 615), (340, 485), (455, 560), (595, 395)]
d.line(chart_pts, fill=(130, 232, 255, 255), width=24, joint="curve")
for px, py in chart_pts:
    d.ellipse((px - 16, py - 16, px + 16, py + 16), fill=(215, 248, 255, 255))
# Crisp glowing "$" emblem on right
f_dol = load_font(225, bold=True)
d.text((715, 520), "$", font=f_dol, fill=(248, 252, 255, 255), anchor="mm")
generated.append(("fund_estimator", compose_on_base(fe, (55, 165, 255), 40, 0.28)))

# 51. 九号出行 (REFINED: circular inner mask completely drops outer dark corners, zero white triangles!)
yy, xx = np.mgrid[0:210, 0:210]
nb_mask = (((xx - 105) ** 2 + (yy - 105) ** 2) <= 72 ** 2).astype(np.float32)
im = load_crop("ninebot")
m = extract_dark_fg(im, safe_mask=nb_mask, lum_max=105)
m_big = crop_tight_and_fit(smooth_mask(m, 1024, 3.0, 15.0, 0.48), target_frac=0.66)
generated.append(("ninebot", render_mask_with_gradient(
    m_big, make_gradient(1024, (248, 252, 255), (165, 212, 240), 135), (130, 205, 245), 0.24
)))

# 52. Keep (REFINED: strict white K extraction + pure vector glowing violet 4-point star, zero dither block!)
im = load_crop("keep")
m_k_only = extract_white_fg(im, safe_mask=SAFE_210, sat_max=32, lum_min=205)
m_k_big = crop_tight_and_fit(smooth_mask(m_k_only, 1024, 3.0, 16.0, 0.48), target_frac=0.60, y_offset=20)
k_rgba = np.zeros((1024, 1024, 4), dtype=np.uint8)
k_rgba[:, :, :3] = make_gradient(1024, (250, 246, 255), (205, 175, 255), 135).astype(np.uint8)
k_rgba[:, :, 3] = np.clip(m_k_big * 255, 0, 255).astype(np.uint8)
kp_img = Image.fromarray(k_rgba, "RGBA")
# Add crisp vector glowing violet 4-point star at top right
kd = ImageDraw.Draw(kp_img)
draw_4point_star(kd, 760, 250, 74, 24, (195, 132, 255, 255))
generated.append(("keep", compose_on_base(kp_img, (180, 120, 255), 38, 0.26)))

# 53. 开盘啦
generated.append(("kaipanla", render_white_fg_inverted(
    "kaipanla", (255, 82, 72), (225, 24, 24), (245, 45, 40), target_frac=0.72, sat_max=60, lum_min=195
)))

# 54. 扣子
generated.append(("coze", extract_colorful_from_white(
    "coze", target_frac=0.72, sat_boost=1.20, bright_boost=1.08, glow_color=(175, 95, 255), glow_strength=0.25
)))

for key, icon in generated:
    save_icon(key, icon)

print(f"Successfully regenerated all {len(generated)} v3.1 refined icons in {OUT_DIR}")

# Rebuild preview grid
cols, rows = 9, 6
thumb = 180
pad = 16
grid = Image.new("RGB", (cols * (thumb + pad) + pad, rows * (thumb + pad + 24) + pad), (16, 16, 20))
draw = ImageDraw.Draw(grid)
for idx, (key, icon) in enumerate(generated):
    r, c = divmod(idx, cols)
    x = pad + c * (thumb + pad)
    y = pad + r * (thumb + pad + 24)
    t = icon.resize((thumb, thumb), Image.LANCZOS)
    grid.paste(t, (x, y), t)
    draw.text((x + 4, y + thumb + 4), key[:18], fill=(215, 220, 232))

preview_path = os.path.join(os.path.dirname(WORKDIR), "preview", "icons_preview_grid_v3.png")
grid.save(preview_path, "PNG", optimize=True)
print(f"Updated preview grid: {preview_path}")
