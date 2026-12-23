import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKDIR = os.environ.get("YAWEI_ICON_WORKDIR", os.path.join(REPO_ROOT, "work"))
OUT_DIR = os.path.join(WORKDIR, "final_icons_v3_2")
os.makedirs(OUT_DIR, exist_ok=True)

BASE_PLATE = Image.open(os.path.join(WORKDIR, "base_plate_1024.png")).convert("RGBA")
BASE_ALPHA = BASE_PLATE.split()[3]


def compose_on_base(fg_rgba, glow_color=None, glow_radius=38, glow_strength=0.26):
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


def make_gradient(size, c1, c2, angle_deg=135.0):
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / (size - 1)
    rad = math.radians(angle_deg)
    t = np.clip((x - 0.5) * math.cos(rad) + (y - 0.5) * math.sin(rad) + 0.5, 0.0, 1.0)[..., None]
    c1 = np.array(c1, dtype=np.float32)[None, None, :]
    c2 = np.array(c2, dtype=np.float32)[None, None, :]
    return c1 * (1 - t) + c2 * t


def smooth_mask(mask_f, out_size=1024, blur_r=2.8, steepness=15.0, mid=0.46):
    m_img = Image.fromarray(np.clip(mask_f * 255, 0, 255).astype(np.uint8), "L")
    m_big = m_img.resize((out_size, out_size), Image.LANCZOS)
    if blur_r > 0:
        m_big = m_big.filter(ImageFilter.GaussianBlur(blur_r))
    arr = np.array(m_big).astype(np.float32) / 255.0
    sig = 1.0 / (1.0 + np.exp(-steepness * (arr - mid)))
    lo = 1.0 / (1.0 + np.exp(-steepness * (0.0 - mid)))
    hi = 1.0 / (1.0 + np.exp(-steepness * (1.0 - mid)))
    return np.clip((sig - lo) / (hi - lo), 0.0, 1.0)


def fit_rgba_tight(rgba_img, target_frac=0.68, y_offset=0):
    arr = np.array(rgba_img)
    ys, xs = np.where(arr[:, :, 3] > 28)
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


# ==========================================================
# 1. Antigravity: extract exact multicolor glowing arch 'A' from screenshot
# ==========================================================
src_ag = Image.open("/var/folders/r2/trg511ds1hz6mst2yl0_ryk00000gn/T/mirasim-att-de3cd385.jpg").convert("RGB")
arr_full = np.array(src_ag)
# Find exact 210x210 white icon box by finding the largest contiguous white horizontal/vertical band in y=1100..1380, x=600..900
sub_w = arr_full[1120:1360, 620:880]
is_w = (sub_w[:, :, 0] > 245) & (sub_w[:, :, 1] > 245) & (sub_w[:, :, 2] > 245)
row_cnt = is_w.sum(axis=1)
col_cnt = is_w.sum(axis=0)
ys_box = np.where(row_cnt > 120)[0]
xs_box = np.where(col_cnt > 120)[0]
y0_ag, y1_ag = 1120 + ys_box.min(), 1120 + ys_box.max() + 1
x0_ag, x1_ag = 620 + xs_box.min(), 620 + xs_box.max() + 1
print(f"Exact Antigravity icon box: x={x0_ag}..{x1_ag}, y={y0_ag}..{y1_ag} (size={x1_ag-x0_ag}x{y1_ag-y0_ag})")

crop_ag = src_ag.crop((x0_ag, y0_ag, x1_ag, y1_ag))
cw, ch = crop_ag.size
# Strictly inner safe mask (inset 18px) so outer icon edge & labels are 100% excluded
sm = Image.new("L", (cw, ch), 0)
ImageDraw.Draw(sm).rounded_rectangle((18, 18, cw - 19, ch - 19), radius=42, fill=255)
sm_f = np.array(sm).astype(np.float32) / 255.0

a_arr = np.array(crop_ag).astype(np.float32)
r, g, b = a_arr[:, :, 0], a_arr[:, :, 1], a_arr[:, :, 2]
lum = 0.299 * r + 0.587 * g + 0.114 * b
sat = a_arr.max(axis=2) - a_arr.min(axis=2)
m_ag = np.maximum(np.clip((232.0 - lum) / 40.0, 0, 1), np.clip((sat - 20.0) / 30.0, 0, 1)) * sm_f
m_ag_big = smooth_mask(m_ag, 1024, blur_r=2.5, steepness=15.0, mid=0.45)

ag_big = ImageEnhance.Brightness(ImageEnhance.Color(crop_ag.resize((1024, 1024), Image.LANCZOS)).enhance(1.25)).enhance(1.06)
rgb_ag = np.array(ag_big).astype(np.float32)
a_safe = np.clip(m_ag_big, 0.25, 1.0)[..., None]
rgb_ag = np.clip((rgb_ag - 255.0 * (1.0 - a_safe)) / a_safe, 0, 255)

rgba_ag = np.zeros((1024, 1024, 4), dtype=np.uint8)
rgba_ag[:, :, :3] = rgb_ag.astype(np.uint8)
rgba_ag[:, :, 3] = np.clip(m_ag_big * 255, 0, 255).astype(np.uint8)
fg_ag = fit_rgba_tight(Image.fromarray(rgba_ag, "RGBA"), target_frac=0.66)
icon_ag = compose_on_base(fg_ag, glow_color=(85, 155, 255), glow_radius=40, glow_strength=0.28)
icon_ag.save(os.path.join(OUT_DIR, "antigravity.png"), "PNG", optimize=True)


# ==========================================================
# 2. Suflyor: 100% pure crisp vector amber-gold teleprompter lines on dark glass
#    Faithful to original proportions: top dot + 3 graduated rounded horizontal bars
#    (brightest gold on top dot & bar 1, warm amber on bar 2, soft deep gold on bar 3)
# ==========================================================
def draw_beveled_shape(mask_img, c1, c2, alpha_scale=1.0):
    m = np.array(mask_img).astype(np.float32) / 255.0
    grad = make_gradient(1024, c1, c2, angle_deg=135.0)
    # Subtle Apple iOS27 top-edge bevel highlight
    shifted = Image.new("L", (1024, 1024), 0)
    shifted.paste(mask_img, (0, 5))
    edge = np.clip(m - np.array(shifted).astype(np.float32) / 255.0, 0, 1)
    edge_blur = np.array(Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5))).astype(np.float32) / 255.0
    rgb = np.clip(grad + edge_blur[..., None] * 45.0, 0, 255)
    rgba = np.zeros((1024, 1024, 4), dtype=np.uint8)
    rgba[:, :, :3] = rgb.astype(np.uint8)
    rgba[:, :, 3] = np.clip(m * 255.0 * alpha_scale, 0, 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


# Proportions measured directly from Suflyor icon:
# Dot centered at y=288, r=56
# Bar 1 (longest, full bright): y=412..498 (h=86), w=590 -> x=217..807
# Bar 2 (medium, warm amber):   y=548..634 (h=86), w=466 -> x=279..745
# Bar 3 (short, soft dim gold): y=684..770 (h=86), w=324 -> x=350..674
m_dot_bar1 = Image.new("L", (1024, 1024), 0)
d1 = ImageDraw.Draw(m_dot_bar1)
d1.ellipse((512 - 58, 224, 512 + 58, 340), fill=255)
d1.rounded_rectangle((217, 408, 807, 496), radius=44, fill=255)

m_bar2 = Image.new("L", (1024, 1024), 0)
ImageDraw.Draw(m_bar2).rounded_rectangle((277, 548, 747, 636), radius=44, fill=255)

m_bar3 = Image.new("L", (1024, 1024), 0)
ImageDraw.Draw(m_bar3).rounded_rectangle((352, 688, 672, 776), radius=44, fill=255)

sf_fg = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
sf_fg = Image.alpha_composite(sf_fg, draw_beveled_shape(m_dot_bar1, (255, 220, 68), (255, 165, 20), 1.0))
sf_fg = Image.alpha_composite(sf_fg, draw_beveled_shape(m_bar2, (242, 164, 34), (212, 118, 18), 0.90))
sf_fg = Image.alpha_composite(sf_fg, draw_beveled_shape(m_bar3, (186, 112, 26), (145, 78, 16), 0.78))

icon_sf = compose_on_base(sf_fg, glow_color=(255, 178, 35), glow_radius=42, glow_strength=0.26)
icon_sf.save(os.path.join(OUT_DIR, "suflyor.png"), "PNG", optimize=True)

# Side-by-side preview
prev = Image.new("RGB", (560, 310), (16, 16, 20))
prev.paste(icon_ag.resize((240, 240), Image.LANCZOS), (25, 25), icon_ag.resize((240, 240), Image.LANCZOS))
prev.paste(icon_sf.resize((240, 240), Image.LANCZOS), (295, 25), icon_sf.resize((240, 240), Image.LANCZOS))
d_p = ImageDraw.Draw(prev)
d_p.text((105, 278), "Antigravity", fill=(230, 235, 245))
d_p.text((385, 278), "Suflyor", fill=(230, 235, 245))
prev_path = os.path.join(REPO_ROOT, "preview", "icons_preview_v3_2.png")
prev.save(prev_path, "PNG", optimize=True)
print("Saved Antigravity & Suflyor icons and preview:", prev_path)
