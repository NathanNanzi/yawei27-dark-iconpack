import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageOps

WORKDIR = os.environ.get("YAWEI_ICON_WORKDIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work"))
OUT_DIR = os.path.join(WORKDIR, "final_icons")
CROP_DIR = os.path.join(WORKDIR, "crops")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(CROP_DIR, exist_ok=True)

BASE_PLATE = Image.open(os.path.join(WORKDIR, "base_plate_1024.png")).convert("RGBA")
BASE_ALPHA = BASE_PLATE.split()[3]

IMGS = {
    1: Image.open("/Users/mimi/.mirasim/chat/blobs/sha256/08/166d8979b30c9c10072f8e04ba8f81c6f5d99a1b70ee8c5b25eb378f9e6a21").convert("RGB"),
    2: Image.open("/Users/mimi/.mirasim/chat/blobs/sha256/6d/9515968f060bd8adf5d6685f05d50c3906ab7c1fe0d26bcdd2d1eb66381163").convert("RGB"),
    3: Image.open("/Users/mimi/.mirasim/chat/blobs/sha256/72/2512338ddffeecb0ac10c27387d2f3a040f548959f59e8013a9e570513d6a9").convert("RGB"),
    4: Image.open("/Users/mimi/.mirasim/chat/blobs/sha256/dc/9700ec83c391da798b1be2d6eb70afa3ad3ff6319ef940ac818e8f18bcef05").convert("RGB"),
    5: Image.open("/Users/mimi/.mirasim/chat/blobs/sha256/13/6297e7388419044397cff18e5234172457539e84e8e51ad5d716b0b2619a4b").convert("RGB"),
    6: Image.open("/Users/mimi/.mirasim/chat/blobs/sha256/ab/575e4495304eb8b51016543af1b09029b5eed3bb5b781f191c10d2ea2b8610").convert("RGB"),
    7: Image.open("/Users/mimi/.mirasim/chat/blobs/sha256/83/566b13da9da1420fb3ee531e5c8d145149c14fa8cb80ad97509e0ea8091928").convert("RGB"),
}

# Exact folder grid (3x4, 210x210 each)
FOLDER_X = [168, 503, 837]
FOLDER_Y = [629, 1011, 1393, 1775]
ICON_SZ = 210

def crop_folder(img_id, r, c):
    x, y = FOLDER_X[c], FOLDER_Y[r]
    return IMGS[img_id].crop((x, y, x + ICON_SZ, y + ICON_SZ))

# Find exact home screen icon y positions in img 6
def find_box_home6(r, c):
    # 4 cols on home screen: let's measure col3 white box at r3 (Mira) -> x=917..1127, y~1774..1984
    xs = [88, 364, 641, 917]
    # measure exact y for r1 (吉利汽车) and r3 (Mira)
    ys = [834, 1148, 1461, 1774]
    x, y = xs[c], ys[r]
    return IMGS[6].crop((x, y, x + ICON_SZ, y + ICON_SZ))

# Save all reference crops for inspection
crops = {
    "hail": IMGS[1].crop((414, 94, 414 + ICON_SZ, 94 + ICON_SZ)),
    "klook": crop_folder(2, 1, 1),
    "boyu": crop_folder(2, 2, 0),
    "beike_rent": crop_folder(2, 2, 1),
    "zhuxiaobang": crop_folder(2, 2, 2),
    "home_assistant": crop_folder(2, 3, 1),
    "petkit": crop_folder(3, 0, 0),
    "idaily": crop_folder(3, 0, 1),
    "petsnowy": crop_folder(3, 1, 1),
    "muse": crop_folder(4, 0, 1),
    "grok_bot": crop_folder(4, 3, 1),
    "discord": crop_folder(4, 3, 2),
    "sina_finance": crop_folder(5, 0, 0),
    "xueqiu": crop_folder(5, 0, 1),
    "guosen": crop_folder(5, 1, 1),
    "ths_futures": crop_folder(5, 1, 2),
    "usmart_sg": crop_folder(5, 2, 1),
    "futu": crop_folder(5, 2, 2),
    "cls": crop_folder(5, 3, 2),
    "geely": find_box_home6(1, 3),
    "mira": find_box_home6(3, 3),
}
for k, im in crops.items():
    im.save(os.path.join(CROP_DIR, f"{k}.png"))

# Helper: smooth vectorize binary/soft mask from 210x210 crop to 1024x1024
def smooth_mask(mask_f, out_size=1024, blur_r=4.0, steepness=14.0, mid=0.48):
    # mask_f: float32 [0..1]
    m_img = Image.fromarray(np.clip(mask_f * 255, 0, 255).astype(np.uint8), "L")
    m_big = m_img.resize((out_size, out_size), Image.LANCZOS)
    if blur_r > 0:
        m_big = m_big.filter(ImageFilter.GaussianBlur(blur_r))
    arr = np.array(m_big).astype(np.float32) / 255.0
    # Sigmoid sharpen for crisp vector-like AA edges
    sig = 1.0 / (1.0 + np.exp(-steepness * (arr - mid)))
    # Normalize 0..1 cleanly
    lo = 1.0 / (1.0 + np.exp(-steepness * (0.0 - mid)))
    hi = 1.0 / (1.0 + np.exp(-steepness * (1.0 - mid)))
    sig = np.clip((sig - lo) / (hi - lo), 0.0, 1.0)
    return sig

def make_gradient(size, c1, c2, angle_deg=135.0):
    # Returns (size, size, 3) float32
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / (size - 1)
    rad = math.radians(angle_deg)
    t = (x - 0.5) * math.cos(rad) + (y - 0.5) * math.sin(rad) + 0.5
    t = np.clip(t, 0.0, 1.0)[..., None]
    c1 = np.array(c1, dtype=np.float32)[None, None, :]
    c2 = np.array(c2, dtype=np.float32)[None, None, :]
    return c1 * (1 - t) + c2 * t

def make_3stop_gradient(size, c1, c2, c3, angle_deg=135.0):
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / (size - 1)
    rad = math.radians(angle_deg)
    t = np.clip((x - 0.5) * math.cos(rad) + (y - 0.5) * math.sin(rad) + 0.5, 0.0, 1.0)
    res = np.zeros((size, size, 3), dtype=np.float32)
    c1, c2, c3 = [np.array(c, dtype=np.float32) for c in (c1, c2, c3)]
    m1 = t <= 0.5
    t1 = (t[m1] * 2.0)[..., None]
    res[m1] = c1 * (1 - t1) + c2 * t1
    t2 = ((t[~m1] - 0.5) * 2.0)[..., None]
    res[~m1] = c2 * (1 - t2) + c3 * t2
    return res

def crop_tight_and_fit(mask_1024, target_frac=0.68, y_offset=0):
    # Find bbox of mask > 0.15, scale to fit target_frac * 1024, center on 1024x1024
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
    # Clip strictly to original base plate alpha (exact iOS27 squircle)
    out.putalpha(BASE_ALPHA)
    return out

def render_mask_with_gradient(mask_1024, grad_rgb, glow_color=None, glow_strength=0.22, inner_bevel=True):
    rgb = grad_rgb.copy()
    if inner_bevel:
        # Subtle top-edge highlight for Apple iOS27 depth
        m_img = Image.fromarray(np.clip(mask_1024 * 255, 0, 255).astype(np.uint8), "L")
        shifted = Image.new("L", (1024, 1024), 0)
        shifted.paste(m_img, (0, 5))
        edge = np.clip(mask_1024 - np.array(shifted).astype(np.float32) / 255.0, 0, 1)
        edge_blur = np.array(Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255.0
        rgb = np.clip(rgb + edge_blur[..., None] * 42.0, 0, 255)
    rgba = np.zeros((1024, 1024, 4), dtype=np.uint8)
    rgba[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(mask_1024 * 255, 0, 255).astype(np.uint8)
    return compose_on_base(Image.fromarray(rgba, "RGBA"), glow_color=glow_color, glow_strength=glow_strength)

def extract_white_fg(crop_im, margin=12, sat_max=45, lum_min=195):
    arr = np.array(crop_im).astype(np.float32)
    r, g, b = arr[:,:,0], arr[:,:,1], arr[:,:,2]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = mx - mn
    lum = 0.299*r + 0.587*g + 0.114*b
    # Soft score
    s_lum = np.clip((lum - (lum_min - 40)) / 60.0, 0, 1)
    s_sat = np.clip(((sat_max + 35) - sat) / 50.0, 0, 1)
    m = s_lum * s_sat
    # Zero out outer rounded corners
    if margin > 0:
        m[:margin, :] = 0; m[-margin:, :] = 0; m[:, :margin] = 0; m[:, -margin:] = 0
    return m

def extract_nonwhite_fg(crop_im, margin=12, lum_max=225):
    arr = np.array(crop_im).astype(np.float32)
    r, g, b = arr[:,:,0], arr[:,:,1], arr[:,:,2]
    lum = 0.299*r + 0.587*g + 0.114*b
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = mx - mn
    # Either darker than white OR colorful
    m = np.maximum(np.clip((lum_max - lum) / 45.0, 0, 1), np.clip((sat - 25) / 40.0, 0, 1))
    if margin > 0:
        m[:margin, :] = 0; m[-margin:, :] = 0; m[:, :margin] = 0; m[:, -margin:] = 0
    return m

def save_icon(name, im):
    p = os.path.join(OUT_DIR, f"{name}.png")
    im.save(p, "PNG", optimize=True)
    print(f"Generated {name}.png")

# ==========================================================
# 1. 雹 (Hail): crisp vector-like dark theme (ice-blue/silver lines + glowing cyan triangle)
# ==========================================================
arr = np.array(crops["hail"]).astype(np.float32)
r, g, b = arr[:,:,0], arr[:,:,1], arr[:,:,2]
# Black strokes: low luminance
m_black = np.clip((120 - (0.299*r + 0.587*g + 0.114*b)) / 60.0, 0, 1)
m_black[:15,:] = 0; m_black[-15:,:] = 0; m_black[:,:15] = 0; m_black[:,-15:] = 0
# Blue triangle: high b - r
m_blue = np.clip(((b - r) - 35) / 50.0, 0, 1)
m_blue[:15,:] = 0; m_blue[-15:,:] = 0; m_blue[:,:15] = 0; m_blue[:,-15:] = 0
mb = smooth_mask(m_black, blur_r=3.5, steepness=16)
mc = smooth_mask(m_blue, blur_r=3.5, steepness=16)
# Fit together using combined bbox
comb = np.maximum(mb, mc)
ys, xs = np.where(comb > 0.15)
x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1
scale = int(1024 * 0.62) / max(x1-x0, y1-y0)
nw, nh = int((x1-x0)*scale), int((y1-y0)*scale)
ox, oy = (1024-nw)//2, (1024-nh)//2
def place_sub(m):
    c = Image.new("L", (1024, 1024), 0)
    s = Image.fromarray((m[y0:y1, x0:x1]*255).astype(np.uint8)).resize((nw, nh), Image.LANCZOS)
    c.paste(s, (ox, oy))
    return np.array(c).astype(np.float32) / 255.0
mb2, mc2 = place_sub(mb), place_sub(mc)
g_line = make_gradient(1024, (215, 240, 255), (125, 195, 245), 135)
g_tri = make_gradient(1024, (80, 225, 255), (30, 165, 255), 135)
rgba = np.zeros((1024, 1024, 4), dtype=np.uint8)
tot = np.clip(mb2 + mc2, 0, 1)
w_tri = np.where(tot > 1e-4, mc2 / np.maximum(tot, 1e-4), 0)[..., None]
rgb = g_line * (1 - w_tri) + g_tri * w_tri
rgba[:,:,:3] = np.clip(rgb, 0, 255).astype(np.uint8)
rgba[:,:,3] = np.clip(tot * 255, 0, 255).astype(np.uint8)
save_icon("hail", compose_on_base(Image.fromarray(rgba, "RGBA"), glow_color=(56, 189, 248), glow_strength=0.22))

# ==========================================================
# 2. 客路旅行 (klook)
# ==========================================================
m = extract_white_fg(crops["klook"], margin=14, sat_max=50, lum_min=200)
m = crop_tight_and_fit(smooth_mask(m, blur_r=3.0, steepness=16), target_frac=0.72)
save_icon("klook", render_mask_with_gradient(m, make_gradient(1024, (255, 130, 45), (255, 72, 18), 135), glow_color=(255, 95, 25), glow_strength=0.24))

# ==========================================================
# 3. 泊寓 (boyu)
# ==========================================================
m = extract_white_fg(crops["boyu"], margin=14, sat_max=55, lum_min=195)
m = crop_tight_and_fit(smooth_mask(m, blur_r=2.8, steepness=16), target_frac=0.68)
save_icon("boyu", render_mask_with_gradient(m, make_gradient(1024, (255, 132, 72), (242, 78, 42), 135), glow_color=(250, 96, 52), glow_strength=0.22))

# ==========================================================
# 4. 贝壳租房 (beike_rent): Clean vector roof-smile + glowing cyan-blue base arc
# ==========================================================
# Extract the exact white roof-smile from top half of crop
crop_bk = crops["beike_rent"]
m_bk = extract_white_fg(crop_bk, margin=12, sat_max=55, lum_min=205)
m_bk[128:, :] = 0  # exclude bottom "轻享租房" small text so it stays super clean iOS icon
m_bk = crop_tight_and_fit(smooth_mask(m_bk, blur_r=3.5, steepness=15), target_frac=0.62, y_offset=-28)
# Add a sleek downward-curving glowing accent underline below to distinguish from 贝壳找房
bar = Image.new("L", (1024, 1024), 0)
bd = ImageDraw.Draw(bar)
bd.rounded_rectangle([340, 765, 684, 815], radius=25, fill=255)
m_bar = np.array(bar.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255.0
comb_bk = np.clip(m_bk + m_bar * 0.95, 0, 1)
save_icon("beike_rent", render_mask_with_gradient(comb_bk, make_3stop_gradient(1024, (56, 210, 255), (30, 136, 255), (50, 95, 245), 135), glow_color=(36, 150, 255), glow_strength=0.24))

# ==========================================================
# 5. 住小帮 (zhuxiaobang): preserve iconic 4-color 住 glyph on dark glass
# ==========================================================
arr = np.array(crops["zhuxiaobang"]).astype(np.float32)
m_fg = extract_nonwhite_fg(crops["zhuxiaobang"], margin=14, lum_max=232)
m_s = smooth_mask(m_fg, blur_r=3.0, steepness=16)
# Upscale original colors with high saturation boost
rgb_big = np.array(crops["zhuxiaobang"].resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
# Boost vibrancy slightly for dark bg
hsv_im = ImageEnhance.Color(Image.fromarray(rgb_big.astype(np.uint8))).enhance(1.22)
hsv_im = ImageEnhance.Brightness(hsv_im).enhance(1.06)
rgb_big = np.array(hsv_im).astype(np.float32)
# Crop & center tightly
ys, xs = np.where(m_s > 0.15)
x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1
scale = int(1024 * 0.64) / max(x1-x0, y1-y0)
nw, nh = int((x1-x0)*scale), int((y1-y0)*scale)
ox, oy = (1024-nw)//2, (1024-nh)//2
rgba_sub = np.zeros((y1-y0, x1-x0, 4), dtype=np.uint8)
rgba_sub[:,:,:3] = rgb_big[y0:y1, x0:x1]
rgba_sub[:,:,3] = (m_s[y0:y1, x0:x1]*255).astype(np.uint8)
fg_zxb = Image.new("RGBA", (1024, 1024), (0,0,0,0))
fg_zxb.paste(Image.fromarray(rgba_sub, "RGBA").resize((nw, nh), Image.LANCZOS), (ox, oy))
save_icon("zhuxiaobang", compose_on_base(fg_zxb, glow_color=(75, 165, 255), glow_strength=0.18))

# ==========================================================
# 6. Home Assistant
# ==========================================================
m = extract_white_fg(crops["home_assistant"], margin=14, sat_max=55, lum_min=200)
m = crop_tight_and_fit(smooth_mask(m, blur_r=3.0, steepness=16), target_frac=0.66)
save_icon("home_assistant", render_mask_with_gradient(m, make_gradient(1024, (65, 212, 255), (18, 150, 245), 135), glow_color=(24, 188, 242), glow_strength=0.25))

# ==========================================================
# 7. 小佩宠物 (Petkit): iconic multi-color gradient dog-play glyph
# ==========================================================
m = extract_white_fg(crops["petkit"], margin=14, sat_max=55, lum_min=200)
m = crop_tight_and_fit(smooth_mask(m, blur_r=3.2, steepness=16), target_frac=0.66)
grad_pk = make_3stop_gradient(1024, (255, 62, 130), (255, 118, 56), (72, 148, 255), 130)
save_icon("petkit", render_mask_with_gradient(m, grad_pk, glow_color=(255, 78, 128), glow_strength=0.24))

# ==========================================================
# 8. iDaily: dark glowing earth arc + crisp silver-white iDaily typography
# ==========================================================
id_big = crops["idaily"].resize((1024, 1024), Image.LANCZOS)
id_arr = np.array(id_big).astype(np.float32)
# Keep bottom glowing earth arc (smooth radial fade into #0E0E10)
yy, xx = np.mgrid[0:1024, 0:1024].astype(np.float32)
# Soft mask that preserves the earth glow at bottom & stars slightly, fades borders cleanly
earth_mask = np.clip((yy - 560) / 260.0, 0, 1) * np.clip(1.0 - ((xx - 512) / 480.0)**2, 0, 1)
earth_layer = np.zeros((1024, 1024, 4), dtype=np.uint8)
earth_layer[:,:,:3] = np.clip(id_arr * 1.1, 0, 255).astype(np.uint8)
earth_layer[:,:,3] = np.clip(earth_mask * 235, 0, 255).astype(np.uint8)
# Crisp white iDaily text extracted from upper-mid
m_id = extract_white_fg(crops["idaily"], margin=12, sat_max=40, lum_min=205)
m_id[130:, :] = 0; m_id[:45, :] = 0
m_id = smooth_mask(m_id, blur_r=2.5, steepness=16)
# Re-center text nicely slightly above middle
m_id = crop_tight_and_fit(m_id, target_frac=0.72, y_offset=-60)
txt_rgba = np.zeros((1024, 1024, 4), dtype=np.uint8)
txt_rgba[:,:,:3] = make_gradient(1024, (255, 255, 255), (195, 215, 235), 180).astype(np.uint8)
txt_rgba[:,:,3] = (m_id * 255).astype(np.uint8)
out_id = compose_on_base(Image.fromarray(earth_layer, "RGBA"), glow_color=(56, 180, 255), glow_strength=0.15)
out_id = Image.alpha_composite(out_id, Image.fromarray(txt_rgba, "RGBA"))
out_id.putalpha(BASE_ALPHA)
save_icon("idaily", out_id)

# ==========================================================
# 9. 糯雪宠物 (PetSnowy): warm pearl-milk-tea cloud + star
# ==========================================================
m = extract_white_fg(crops["petsnowy"], margin=14, sat_max=35, lum_min=210)
m = crop_tight_and_fit(smooth_mask(m, blur_r=3.2, steepness=16), target_frac=0.68)
save_icon("petsnowy", render_mask_with_gradient(m, make_gradient(1024, (255, 248, 236), (218, 198, 174), 140), glow_color=(230, 210, 185), glow_strength=0.18))

# ==========================================================
# 10. Muse: electric blue handwritten M
# ==========================================================
m = extract_nonwhite_fg(crops["muse"], margin=14, lum_max=220)
m = crop_tight_and_fit(smooth_mask(m, blur_r=3.2, steepness=16), target_frac=0.66)
save_icon("muse", render_mask_with_gradient(m, make_gradient(1024, (56, 178, 255), (26, 104, 255), 135), glow_color=(36, 130, 255), glow_strength=0.26))

# ==========================================================
# 11. Grok Bot: sleek pearl-silver round ghost character with dark slanted eyes
# ==========================================================
m = extract_white_fg(crops["grok_bot"], margin=8, sat_max=30, lum_min=190)
m = crop_tight_and_fit(smooth_mask(m, blur_r=3.5, steepness=16), target_frac=0.68, y_offset=20)
save_icon("grok_bot", render_mask_with_gradient(m, make_gradient(1024, (252, 252, 255), (188, 194, 206), 150), glow_color=(210, 220, 240), glow_strength=0.14))

# ==========================================================
# 12. Discord: iconic Blurple gradient Clyde
# ==========================================================
m = extract_white_fg(crops["discord"], margin=14, sat_max=45, lum_min=205)
m = crop_tight_and_fit(smooth_mask(m, blur_r=3.2, steepness=16), target_frac=0.68)
save_icon("discord", render_mask_with_gradient(m, make_gradient(1024, (126, 140, 255), (88, 101, 242), 135), glow_color=(105, 118, 255), glow_strength=0.28))

# ==========================================================
# 13. 新浪财经 (sina_finance): glowing blue K-line + golden dot + sina eye logo
# ==========================================================
# Draw ultra-crisp 2048x2048 vector for Sina Finance
S = 2048
sf_fg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
sd = ImageDraw.Draw(sf_fg)
# Extract crisp "sina" eye+text from top-left of crop
c_sf = crops["sina_finance"]
m_sina = extract_white_fg(c_sf, margin=8, sat_max=55, lum_min=205)
m_sina[110:, :] = 0; m_sina[:, 125:] = 0
m_sina_big = smooth_mask(m_sina, out_size=S, blur_r=5.0, steepness=16)
# Place sina logo nicely in upper-left inside safe margin
ys, xs = np.where(m_sina_big > 0.15)
if len(xs) > 0:
    x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1
    sc = 620 / max(x1-x0, y1-y0)
    nw, nh = int((x1-x0)*sc), int((y1-y0)*sc)
    sub = Image.fromarray((m_sina_big[y0:y1, x0:x1]*255).astype(np.uint8)).resize((nw, nh), Image.LANCZOS)
    sina_canvas = Image.new("L", (S, S), 0)
    sina_canvas.paste(sub, (340, 390))
    sina_m = np.array(sina_canvas).astype(np.float32) / 255.0
else:
    sina_m = np.zeros((S, S), dtype=np.float32)

# Draw glowing blue trend line + vertical grid line + orange-gold peak dot
line_m = Image.new("L", (S, S), 0)
ld = ImageDraw.Draw(line_m)
pts = [(300, 1280), (620, 1460), (1240, 1020), (1500, 1220), (1748, 1000)]
ld.line(pts, fill=255, width=96, joint="curve")
for px, py in pts:
    ld.ellipse([px-48, py-48, px+48, py+48], fill=255)
# Subtle vertical cursor line through peak
vline_m = Image.new("L", (S, S), 0)
vd = ImageDraw.Draw(vline_m)
vd.line([(1240, 420), (1240, 1660)], fill=140, width=22)

# Compose Sina Finance layers
g_sf = make_gradient(S, (76, 178, 255), (34, 114, 248), 135)
lm = np.array(line_m).astype(np.float32) / 255.0
vm = np.array(vline_m).astype(np.float32) / 255.0
tot_blue = np.clip(np.maximum(np.maximum(lm, sina_m), vm * 0.55), 0, 1)
sf_arr = np.zeros((S, S, 4), dtype=np.uint8)
sf_arr[:,:,:3] = g_sf.astype(np.uint8)
sf_arr[:,:,3] = (tot_blue * 255).astype(np.uint8)
sf_img = Image.fromarray(sf_arr, "RGBA")
# Add golden highlight dot at (1240, 1020)
dot_img = Image.new("RGBA", (S, S), (0,0,0,0))
dd = ImageDraw.Draw(dot_img)
dd.ellipse([1240-74, 1020-74, 1240+74, 1020+74], fill=(255, 178, 36, 255))
dd.ellipse([1240-36, 1020-36, 1240+36, 1020+36], fill=(255, 224, 120, 255))
sf_img = Image.alpha_composite(sf_img, dot_img).resize((1024, 1024), Image.LANCZOS)
save_icon("sina_finance", compose_on_base(sf_img, glow_color=(45, 138, 255), glow_strength=0.25))

# ==========================================================
# 14. 雪球 (xueqiu)
# ==========================================================
m = extract_nonwhite_fg(crops["xueqiu"], margin=22, lum_max=215)
m = crop_tight_and_fit(smooth_mask(m, blur_r=3.2, steepness=16), target_frac=0.66)
save_icon("xueqiu", render_mask_with_gradient(m, make_gradient(1024, (74, 198, 255), (28, 116, 255), 135), glow_color=(40, 145, 255), glow_strength=0.25))

# ==========================================================
# 15. 国信金太阳 (guosen)
# ==========================================================
m = extract_white_fg(crops["guosen"], margin=14, sat_max=55, lum_min=195)
m = crop_tight_and_fit(smooth_mask(m, blur_r=3.0, steepness=16), target_frac=0.68)
save_icon("guosen", render_mask_with_gradient(m, make_gradient(1024, (255, 108, 52), (235, 36, 48), 135), glow_color=(245, 58, 48), glow_strength=0.26))

# ==========================================================
# 16. 同花顺期货通 (ths_futures): crisp cyan-green crosshair + glowing cyan-white trend line
# ==========================================================
S = 2048
tf_img = Image.new("RGBA", (S, S), (0,0,0,0))
# Crosshair lines in mint-green
ch = Image.new("RGBA", (S, S), (0,0,0,0))
cd = ImageDraw.Draw(ch)
cx, cy = 780, 920
cd.line([(cx, 320), (cx, 1728)], fill=(48, 235, 180, 155), width=26)
cd.line([(300, cy), (1748, cy)], fill=(48, 235, 180, 155), width=26)
# Trend line
ln = Image.new("L", (S, S), 0)
ld = ImageDraw.Draw(ln)
pts = [(310, 1280), (cx, cy), (1080, 1120), (1380, 1340), (1740, 740)]
ld.line(pts, fill=255, width=88, joint="curve")
for px, py in pts:
    ld.ellipse([px-44, py-44, px+44, py+44], fill=255)
lm = np.array(ln).astype(np.float32) / 255.0
g_tf = make_gradient(S, (125, 238, 255), (46, 156, 255), 135)
l_arr = np.zeros((S, S, 4), dtype=np.uint8)
l_arr[:,:,:3] = g_tf.astype(np.uint8)
l_arr[:,:,3] = (lm * 255).astype(np.uint8)
# Glowing mint node at crosshair
node = Image.new("RGBA", (S, S), (0,0,0,0))
nd = ImageDraw.Draw(node)
nd.ellipse([cx-95, cy-95, cx+95, cy+95], fill=(38, 240, 178, 120))
nd.ellipse([cx-58, cy-58, cx+58, cy+58], fill=(80, 255, 200, 255))
tf_img = Image.alpha_composite(ch, Image.fromarray(l_arr, "RGBA"))
tf_img = Image.alpha_composite(tf_img, node).resize((1024, 1024), Image.LANCZOS)
save_icon("ths_futures", compose_on_base(tf_img, glow_color=(45, 210, 225), glow_strength=0.24))

# ==========================================================
# 17. AlipayHK: inherit exact 3D '支' from original pack's Alipay, recolor cyan->violet + crisp HK badge
# ==========================================================
ali_orig = Image.open(os.path.join(WORKDIR, "ref_icons", "icon46d9859d.png")).convert("RGBA")
ali_arr = np.array(ali_orig).astype(np.float32)
base_arr = np.array(BASE_PLATE).astype(np.float32)
# Extract foreground mask where ali_orig differs from base_plate in interior
diff = np.abs(ali_arr[:,:,:3] - base_arr[:,:,:3]).max(axis=2)
m_zhi = np.clip((diff - 12.0) / 35.0, 0, 1)
m_zhi[:55,:] = 0; m_zhi[-55:,:] = 0; m_zhi[:,:55] = 0; m_zhi[:,-55:] = 0
# Preserve the 3D shading luminance of original '支' while shifting hue to AlipayHK cyan-blue -> vibrant violet!
zhi_lum = (0.299*ali_arr[:,:,0] + 0.587*ali_arr[:,:,1] + 0.114*ali_arr[:,:,2]) / 255.0
zhi_shade = np.clip(0.55 + zhi_lum * 0.72, 0.45, 1.15)[..., None]
g_hk = make_3stop_gradient(1024, (36, 208, 255), (64, 132, 255), (168, 92, 255), 135)
zhi_rgba = np.zeros((1024, 1024, 4), dtype=np.uint8)
zhi_rgba[:,:,:3] = np.clip(g_hk * zhi_shade, 0, 255).astype(np.uint8)
zhi_rgba[:,:,3] = np.clip(m_zhi * 255, 0, 255).astype(np.uint8)
# Add sleek HK pill badge in top-left
hk_badge = Image.new("RGBA", (1024, 1024), (0,0,0,0))
hd = ImageDraw.Draw(hk_badge)
try:
    f_hk = ImageFont.truetype("/System/Library/Fonts/SFNSRounded.ttf", 118)
except Exception:
    f_hk = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 118)
hd.rounded_rectangle([125, 125, 365, 258], radius=42, fill=(24, 34, 52, 230), outline=(72, 200, 255, 220), width=6)
hd.text((245, 192), "HK", font=f_hk, fill=(135, 225, 255, 255), anchor="mm")
out_hk = compose_on_base(Image.fromarray(zhi_rgba, "RGBA"), glow_color=(86, 145, 255), glow_strength=0.22)
out_hk = Image.alpha_composite(out_hk, hk_badge)
out_hk.putalpha(BASE_ALPHA)
save_icon("alipay_hk", out_hk)

# ==========================================================
# 18. 新加坡盈立证券 (uSMART SG): blue dolphin + sleek SG badge
# ==========================================================
c_us = crops["usmart_sg"]
arr_u = np.array(c_us).astype(np.float32)
# Exclude bottom-right SG ribbon so dolphin is super clean, then draw crisp SG badge
m_dol = extract_nonwhite_fg(c_us, margin=22, lum_max=215)
# Mask out bottom-right corner triangle (x + y > 315)
yy_c, xx_c = np.mgrid[0:210, 0:210]
m_dol[xx_c + yy_c > 315] = 0
m_dol = crop_tight_and_fit(smooth_mask(m_dol, blur_r=3.2, steepness=16), target_frac=0.66, y_offset=-18)
out_us = render_mask_with_gradient(m_dol, make_gradient(1024, (56, 205, 255), (18, 120, 255), 135), glow_color=(28, 155, 255), glow_strength=0.24)
# Sleek SG badge bottom-right
sg_b = Image.new("RGBA", (1024, 1024), (0,0,0,0))
sgd = ImageDraw.Draw(sg_b)
sgd.rounded_rectangle([650, 745, 875, 868], radius=38, fill=(18, 36, 56, 235), outline=(56, 195, 255, 225), width=6)
sgd.text((762, 807), "SG", font=f_hk, fill=(130, 225, 255, 255), anchor="mm")
out_us = Image.alpha_composite(out_us, sg_b)
out_us.putalpha(BASE_ALPHA)
save_icon("usmart_sg", out_us)

# ==========================================================
# 19. 富途牛牛 (futu): iconic glowing orange bull head
# ==========================================================
m = extract_white_fg(crops["futu"], margin=10, sat_max=55, lum_min=200)
m = crop_tight_and_fit(smooth_mask(m, blur_r=3.2, steepness=16), target_frac=0.68)
save_icon("futu", render_mask_with_gradient(m, make_gradient(1024, (255, 162, 42), (255, 88, 12), 135), glow_color=(255, 115, 20), glow_strength=0.26))

# ==========================================================
# 20. 财联社 (cls): bold crimson-red C + crisp blue 电报 badge
# ==========================================================
c_cls = crops["cls"]
m_c = extract_white_fg(c_cls, margin=12, sat_max=50, lum_min=205)
m_c[xx_c + yy_c > 315] = 0  # exclude bottom-right ribbon
m_c = crop_tight_and_fit(smooth_mask(m_c, blur_r=3.2, steepness=16), target_frac=0.64, y_offset=-12)
out_cls = render_mask_with_gradient(m_c, make_gradient(1024, (255, 82, 68), (222, 22, 34), 135), glow_color=(245, 42, 48), glow_strength=0.26)
# Crisp blue 电报 badge at bottom-right
db = Image.new("RGBA", (1024, 1024), (0,0,0,0))
dbd = ImageDraw.Draw(db)
try:
    f_zh = ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", 86, index=1)
except Exception:
    f_zh = ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", 86)
dbd.rounded_rectangle([615, 745, 885, 872], radius=38, fill=(20, 42, 86, 238), outline=(72, 168, 255, 230), width=6)
dbd.text((750, 808), "电报", font=f_zh, fill=(140, 212, 255, 255), anchor="mm")
out_cls = Image.alpha_composite(out_cls, db)
out_cls.putalpha(BASE_ALPHA)
save_icon("cls", out_cls)

# ==========================================================
# 21. 吉利汽车 (geely): sleek metallic ice-blue smiling grille emblem
# ==========================================================
m = extract_white_fg(crops["geely"], margin=16, sat_max=32, lum_min=220)
m[:68, :] = 0
m[146:, :] = 0
m = crop_tight_and_fit(smooth_mask(m, blur_r=3.0, steepness=16), target_frac=0.74)
save_icon("geely", render_mask_with_gradient(m, make_gradient(1024, (195, 232, 255), (86, 168, 255), 145), glow_color=(110, 185, 255), glow_strength=0.24))

# ==========================================================
# 22. Mira: two-tone handwritten M (titanium silver left + electric blue right)
# ==========================================================
arr_m = np.array(crops["mira"]).astype(np.float32)
r, g, b = arr_m[:,:,0], arr_m[:,:,1], arr_m[:,:,2]
m_all = extract_nonwhite_fg(crops["mira"], margin=14, lum_max=220)
# Blue part has b - r > 35; dark/black part has low lum & low b - r
m_blue = m_all * np.clip(((b - r) - 20) / 40.0, 0, 1)
m_dark = m_all * (1.0 - np.clip(((b - r) - 20) / 40.0, 0, 1))
mb = smooth_mask(m_blue, blur_r=3.2, steepness=15)
md = smooth_mask(m_dark, blur_r=3.2, steepness=15)
comb = np.maximum(mb, md)
ys, xs = np.where(comb > 0.15)
x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1
sc = int(1024 * 0.68) / max(x1-x0, y1-y0)
nw, nh = int((x1-x0)*sc), int((y1-y0)*sc)
ox, oy = (1024-nw)//2, (1024-nh)//2
def place_m(mk):
    c = Image.new("L", (1024, 1024), 0)
    s = Image.fromarray((mk[y0:y1, x0:x1]*255).astype(np.uint8)).resize((nw, nh), Image.LANCZOS)
    c.paste(s, (ox, oy))
    return np.array(c).astype(np.float32) / 255.0
mb2, md2 = place_m(mb), place_m(md)
tot = np.clip(mb2 + md2, 0, 1)
w_b = np.where(tot > 1e-4, mb2 / np.maximum(tot, 1e-4), 0)[..., None]
g_sil = make_gradient(1024, (245, 248, 255), (175, 185, 200), 140)
g_blu = make_gradient(1024, (78, 160, 255), (42, 92, 245), 140)
rgba = np.zeros((1024, 1024, 4), dtype=np.uint8)
rgba[:,:,:3] = np.clip(g_sil * (1 - w_b) + g_blu * w_b, 0, 255).astype(np.uint8)
rgba[:,:,3] = (tot * 255).astype(np.uint8)
save_icon("mira", compose_on_base(Image.fromarray(rgba, "RGBA"), glow_color=(64, 130, 255), glow_strength=0.22))

# ==========================================================
# 23. 弥乐 (MeloX): exact 1254px local asset mask -> vibrant crimson-rose gradient
# ==========================================================
melox_im = Image.open("/Users/mimi/Documents/MeloX-Android/弥乐MeloX.png").convert("RGB")
m_arr = np.array(melox_im).astype(np.float32)
# White glyph on red bg -> high green & blue channels!
m_mx = np.clip(((m_arr[:,:,1] + m_arr[:,:,2]) * 0.5 - 110) / 80.0, 0, 1)
m_mx = smooth_mask(m_mx, out_size=1024, blur_r=1.8, steepness=16)
m_mx = crop_tight_and_fit(m_mx, target_frac=0.68)
save_icon("melox", render_mask_with_gradient(m_mx, make_gradient(1024, (255, 78, 108), (225, 20, 48), 135), glow_color=(248, 42, 72), glow_strength=0.26))

# ==========================================================
# 24. 芝麻养基 (sesame_fund): local RGBA cat + red chart foreground cleanly integrated on dark glass
# ==========================================================
ses_im = Image.open("/Users/mimi/Documents/sesame-fund/android/app/src/main/res/mipmap-xxxhdpi/ic_sesame_fund_foreground.png").convert("RGBA")
s_arr = np.array(ses_im).astype(np.float32)
# Flood-fill / detect the bright warm-white backdrop around the cat & red chart line
sr, sg, sb, sa = s_arr[:,:,0], s_arr[:,:,1], s_arr[:,:,2], s_arr[:,:,3]
slum = 0.299*sr + 0.587*sg + 0.114*sb
ssat = np.maximum(np.maximum(sr, sg), sb) - np.minimum(np.minimum(sr, sg), sb)
# Background in the upper 70% around the red line and ears is very bright low-sat off-white (lum > 218, sat < 28)
is_white_bg = (slum > 218) & (ssat < 30)
# Connected-component flood fill from the perimeter of the non-transparent square so we NEVER erase white fur inside the cat!
from collections import deque
H_s, W_s = is_white_bg.shape
visited = np.zeros((H_s, W_s), dtype=bool)
q = deque()
# Seed from all transparent pixels and outer ring of the square
for y in range(H_s):
    for x in range(W_s):
        if sa[y, x] < 20:
            visited[y, x] = True
            q.append((y, x))
while q:
    cy, cx = q.popleft()
    for dy, dx in ((-1,0),(1,0),(0,-1),(0,1)):
        ny, nx = cy+dy, cx+dx
        if 0 <= ny < H_s and 0 <= nx < W_s and not visited[ny, nx]:
            if is_white_bg[ny, nx] or (sa[ny, nx] < 200 and slum[ny, nx] > 180):
                visited[ny, nx] = True
                q.append((ny, nx))
# Soft alpha feathering for clean cutout
fg_mask = (~visited).astype(np.float32) * (sa / 255.0)
# Also remove thin white halo at bottom edge of the cat card by softening bottom fade slightly
fg_m_img = Image.fromarray((fg_mask * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(1.2))
s_arr[:, :, 3] = np.minimum(sa, np.array(fg_m_img).astype(np.float32))
ses_clean = Image.fromarray(np.clip(s_arr, 0, 255).astype(np.uint8), "RGBA")
bbox = ses_clean.getbbox()
ses_crop = ses_clean.crop(bbox)
sw, sh = ses_crop.size
sc = int(1024 * 0.74) / max(sw, sh)
nw, nh = int(sw * sc), int(sh * sc)
ses_big = ses_crop.resize((nw, nh), Image.LANCZOS)
rgb_s = ImageEnhance.Contrast(ses_big.convert("RGB")).enhance(1.10)
rgb_s = ImageEnhance.Color(rgb_s).enhance(1.15)
ses_big = Image.merge("RGBA", (*rgb_s.split(), ses_big.split()[3]))
fg_ses = Image.new("RGBA", (1024, 1024), (0,0,0,0))
fg_ses.paste(ses_big, ((1024 - nw)//2, (1024 - nh)//2 + 16))
save_icon("sesame_fund", compose_on_base(fg_ses, glow_color=(245, 92, 82), glow_strength=0.20))

# ==========================================================
# 25. BiniBini (PiliPlus): crisp neon sakura-pink small TV with playful face
# ==========================================================
S = 2048
tv = Image.new("L", (S, S), 0)
td = ImageDraw.Draw(tv)
# Antennas
td.line([(680, 430), (910, 670)], fill=255, width=76)
td.line([(1368, 430), (1138, 670)], fill=255, width=76)
for ax, ay in [(680, 430), (1368, 430)]:
    td.ellipse([ax-38, ay-38, ax+38, ay+38], fill=255)
# TV rounded frame (hollow)
td.rounded_rectangle([390, 630, 1658, 1545], radius=210, fill=255)
td.rounded_rectangle([505, 745, 1543, 1430], radius=125, fill=0)
# Playful eyes & smile inside TV
td.line([(690, 1020), (860, 960)], fill=255, width=68)
td.line([(1358, 1020), (1188, 960)], fill=255, width=68)
for ex, ey in [(690, 1020), (860, 960), (1358, 1020), (1188, 960)]:
    td.ellipse([ex-34, ey-34, ex+34, ey+34], fill=255)
# Cute 'w' mouth
td.arc([875, 1110, 1030, 1245], start=10, end=175, fill=255, width=54)
td.arc([1018, 1110, 1173, 1245], start=5, end=170, fill=255, width=54)
# Tiny bottom feet
td.rounded_rectangle([590, 1520, 740, 1615], radius=40, fill=255)
td.rounded_rectangle([1308, 1520, 1458, 1615], radius=40, fill=255)
m_tv = np.array(tv.resize((1024, 1024), Image.LANCZOS)).astype(np.float32) / 255.0
save_icon("binibini", render_mask_with_gradient(m_tv, make_gradient(1024, (255, 138, 185), (242, 72, 132), 135), glow_color=(251, 114, 153), glow_strength=0.25))

print("ALL 25 ICONS GENERATED!")
