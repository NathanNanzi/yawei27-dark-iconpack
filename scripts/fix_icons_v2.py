import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WORKDIR = os.environ.get("YAWEI_ICON_WORKDIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work"))
OUT_DIR = os.path.join(WORKDIR, "final_icons")
CROP_DIR = os.path.join(WORKDIR, "crops")
REF_DIR = os.path.join(WORKDIR, "ref_icons")

BASE_PLATE = Image.open(os.path.join(WORKDIR, "base_plate_1024.png")).convert("RGBA")
BASE_ARR = np.array(BASE_PLATE).astype(np.float32)
BASE_ALPHA = BASE_PLATE.split()[3]

# Pure glass rim additive layer (for full-bleed artwork so the iOS27 glass rim sits cleanly on top!)
RIM_DELTA = np.clip(BASE_ARR[:, :, :3] - np.array([14.0, 14.0, 16.0])[None, None, :], 0, 255)
yy, xx = np.mgrid[0:1024, 0:1024]
dist_edge = np.minimum(np.minimum(xx, 1023 - xx), np.minimum(yy, 1023 - yy))
rim_zone = np.clip((48.0 - dist_edge) / 22.0, 0.0, 1.0)
RIM_ADD = RIM_DELTA * rim_zone[..., None]

def make_gradient(size, c1, c2, angle_deg=135.0):
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / (size - 1)
    rad = math.radians(angle_deg)
    t = np.clip((x - 0.5) * math.cos(rad) + (y - 0.5) * math.sin(rad) + 0.5, 0.0, 1.0)[..., None]
    c1, c2 = np.array(c1, np.float32)[None, None, :], np.array(c2, np.float32)[None, None, :]
    return c1 * (1 - t) + c2 * t

def make_3stop_gradient(size, c1, c2, c3, angle_deg=135.0):
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / (size - 1)
    rad = math.radians(angle_deg)
    t = np.clip((x - 0.5) * math.cos(rad) + (y - 0.5) * math.sin(rad) + 0.5, 0.0, 1.0)
    res = np.zeros((size, size, 3), dtype=np.float32)
    c1, c2, c3 = [np.array(c, np.float32) for c in (c1, c2, c3)]
    m1 = t <= 0.5
    t1 = (t[m1] * 2.0)[..., None]
    res[m1] = c1 * (1 - t1) + c2 * t1
    t2 = ((t[~m1] - 0.5) * 2.0)[..., None]
    res[~m1] = c2 * (1 - t2) + c3 * t2
    return res

def apply_glass_rim_and_alpha(img_rgba):
    # Overlay the original iOS27 Liquid Glass rim cleanly on top & clip to exact squircle alpha
    arr = np.array(img_rgba.convert("RGBA")).astype(np.float32)
    arr[:, :, :3] = np.clip(arr[:, :, :3] + RIM_ADD * 0.92, 0, 255)
    out = Image.fromarray(arr.astype(np.uint8), "RGBA")
    out.putalpha(BASE_ALPHA)
    return out

def compose_on_base(fg_rgba, glow_color=None, glow_radius=36, glow_strength=0.22, add_rim_top=False):
    out = BASE_PLATE.copy()
    if glow_color is not None and glow_strength > 0:
        alpha = fg_rgba.split()[3]
        glow_a = alpha.filter(ImageFilter.GaussianBlur(glow_radius))
        ga = np.array(glow_a).astype(np.float32) * glow_strength
        glow_layer = np.zeros((1024, 1024, 4), dtype=np.uint8)
        glow_layer[:, :, :3] = glow_color
        glow_layer[:, :, 3] = np.clip(ga, 0, 255).astype(np.uint8)
        out = Image.alpha_composite(out, Image.fromarray(glow_layer, "RGBA"))
    out = Image.alpha_composite(out, fg_rgba)
    if add_rim_top:
        return apply_glass_rim_and_alpha(out)
    out.putalpha(BASE_ALPHA)
    return out

def render_mask_with_gradient(mask_1024, grad_rgb, glow_color=None, glow_strength=0.24, add_rim_top=False):
    rgb = grad_rgb.copy()
    m_img = Image.fromarray(np.clip(mask_1024 * 255, 0, 255).astype(np.uint8), "L")
    shifted = Image.new("L", (1024, 1024), 0)
    shifted.paste(m_img, (0, 5))
    edge = np.clip(mask_1024 - np.array(shifted).astype(np.float32) / 255.0, 0, 1)
    edge_blur = np.array(Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255.0
    rgb = np.clip(rgb + edge_blur[..., None] * 40.0, 0, 255)
    rgba = np.zeros((1024, 1024, 4), dtype=np.uint8)
    rgba[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(mask_1024 * 255, 0, 255).astype(np.uint8)
    return compose_on_base(Image.fromarray(rgba, "RGBA"), glow_color=glow_color, glow_strength=glow_strength, add_rim_top=add_rim_top)

def smooth_mask(mask_f, out_size=1024, blur_r=3.5, steepness=18.0, mid=0.50):
    m_img = Image.fromarray(np.clip(mask_f * 255, 0, 255).astype(np.uint8), "L")
    m_big = m_img.resize((out_size, out_size), Image.LANCZOS)
    if blur_r > 0:
        m_big = m_big.filter(ImageFilter.GaussianBlur(blur_r))
    arr = np.array(m_big).astype(np.float32) / 255.0
    sig = 1.0 / (1.0 + np.exp(-steepness * (arr - mid)))
    lo = 1.0 / (1.0 + np.exp(-steepness * (0.0 - mid)))
    hi = 1.0 / (1.0 + np.exp(-steepness * (1.0 - mid)))
    return np.clip((sig - lo) / (hi - lo), 0.0, 1.0)

def cubic_bezier(p0, p1, p2, p3, n=120):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        x = mt**3*p0[0] + 3*mt**2*t*p1[0] + 3*mt*t**2*p2[0] + t**3*p3[0]
        y = mt**3*p0[1] + 3*mt**2*t*p1[1] + 3*mt*t**2*p2[1] + t**3*p3[1]
        pts.append((x, y))
    return pts

def draw_thick_curve(draw, pts, width, fill=255):
    r = width / 2.0
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i+1]
        draw.line([(x0, y0), (x1, y1)], fill=fill, width=int(width))
        draw.ellipse([x0-r, y0-r, x0+r, y0+r], fill=fill)
    x1, y1 = pts[-1]
    draw.ellipse([x1-r, y1-r, x1+r, y1+r], fill=fill)

# ==========================================================
# 1. Muse: 100% pure vector Bezier handwritten 'M' (zero crop residue!)
# ==========================================================
S = 2048
m_muse = Image.new("L", (S, S), 0)
md = ImageDraw.Draw(m_muse)
# Match the exact bouncy handwritten blue 'm' stroke from screenshot
seg1 = cubic_bezier((385, 865), (475, 620), (575, 600), (620, 740), 100)
seg2 = cubic_bezier((620, 740), (665, 880), (585, 1180), (630, 1340), 100)
seg3 = cubic_bezier((630, 1340), (675, 1460), (840, 1020), (960, 770), 100)
seg4 = cubic_bezier((960, 770), (1055, 595), (1120, 680), (1085, 920), 100)
seg5 = cubic_bezier((1085, 920), (1050, 1140), (1020, 1345), (1095, 1380), 100)
seg6 = cubic_bezier((1095, 1380), (1175, 1415), (1325, 960), (1410, 875), 100)
seg7 = cubic_bezier((1410, 875), (1490, 795), (1475, 1020), (1450, 1190), 100)
seg8 = cubic_bezier((1450, 1190), (1430, 1335), (1535, 1390), (1685, 1185), 100)
all_pts = seg1 + seg2[1:] + seg3[1:] + seg4[1:] + seg5[1:] + seg6[1:] + seg7[1:] + seg8[1:]
draw_thick_curve(md, all_pts, width=155, fill=255)
m_muse_1024 = np.array(m_muse.resize((1024, 1024), Image.LANCZOS)).astype(np.float32) / 255.0
out_muse = render_mask_with_gradient(m_muse_1024, make_gradient(1024, (56, 182, 255), (22, 102, 255), 135), glow_color=(36, 132, 255), glow_strength=0.26)
out_muse.save(os.path.join(OUT_DIR, "muse.png"), "PNG", optimize=True)
print("Rebuilt spotless vector: muse.png")

# ==========================================================
# 2. Mira: 100% pure vector Bezier two-tone 'M' (silver-white left arch + electric blue right arch)
# ==========================================================
S = 2048
m_left = Image.new("L", (S, S), 0)
m_right = Image.new("L", (S, S), 0)
dl = ImageDraw.Draw(m_left)
dr = ImageDraw.Draw(m_right)
# Left arch (titanium silver-white): starts bottom-left, arcs up and down to middle valley
l1 = cubic_bezier((370, 1320), (420, 890), (540, 770), (650, 820), 100)
l2 = cubic_bezier((650, 820), (755, 870), (775, 1120), (850, 1265), 100)
draw_thick_curve(dl, l1 + l2[1:], width=168, fill=255)
# Right arch + tail (electric blue): rises tall from middle valley, drops down, kicks up a playful small right hook
r1 = cubic_bezier((840, 1255), (950, 860), (1125, 585), (1265, 625), 100)
r2 = cubic_bezier((1265, 625), (1405, 665), (1390, 1135), (1440, 1320), 100)
r3 = cubic_bezier((1440, 1320), (1480, 1445), (1590, 1125), (1685, 1085), 100)
draw_thick_curve(dr, r1 + r2[1:] + r3[1:], width=168, fill=255)

ml = np.array(m_left.resize((1024, 1024), Image.LANCZOS)).astype(np.float32) / 255.0
mr = np.array(m_right.resize((1024, 1024), Image.LANCZOS)).astype(np.float32) / 255.0
# Right blue overlaps cleanly over left silver at the join
tot = np.clip(np.maximum(ml, mr), 0, 1)
g_sil = make_gradient(1024, (248, 250, 255), (178, 188, 204), 140)
g_blu = make_gradient(1024, (82, 166, 255), (38, 92, 246), 140)
w_b = mr[..., None]
rgb_m = g_sil * (1 - w_b) + g_blu * w_b
rgba_m = np.zeros((1024, 1024, 4), dtype=np.uint8)
rgba_m[:, :, :3] = np.clip(rgb_m, 0, 255).astype(np.uint8)
rgba_m[:, :, 3] = np.clip(tot * 255, 0, 255).astype(np.uint8)
out_mira = compose_on_base(Image.fromarray(rgba_m, "RGBA"), glow_color=(64, 130, 255), glow_strength=0.22)
out_mira.save(os.path.join(OUT_DIR, "mira.png"), "PNG", optimize=True)
print("Rebuilt spotless vector: mira.png")

# ==========================================================
# 3. 新浪财经: 100% pure vector (clean Sina eye + bold typography + glowing blue K-line + golden peak)
# ==========================================================
S = 2048
# Draw crisp Sina eye + "sina" in pure vector at top-left
eye_m = Image.new("L", (S, S), 0)
ed = ImageDraw.Draw(eye_m)
# Stylized Sina eye: almond outer + bold pupil + 2 eyelashes
ed.arc([340, 355, 760, 620], start=195, end=345, fill=255, width=44)
ed.arc([340, 370, 760, 640], start=15, end=165, fill=255, width=44)
ed.ellipse([485, 425, 615, 555], fill=255)
ed.ellipse([522, 462, 560, 500], fill=0)
# Classic 3 radiating lashes on top-right of eye
ed.line([(550, 355), (550, 295)], fill=255, width=32)
ed.line([(655, 385), (705, 330)], fill=255, width=32)
ed.line([(445, 385), (395, 330)], fill=255, width=32)
# Crisp "sina" text underneath eye
try:
    f_sina = ImageFont.truetype("/System/Library/Fonts/SFNSRounded.ttf", 190)
except Exception:
    f_sina = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 190)
ed.text((550, 690), "sina", font=f_sina, fill=255, anchor="mm")

# Trend line + subtle vertical guide
ln_m = Image.new("L", (S, S), 0)
ld = ImageDraw.Draw(ln_m)
pts = [(260, 1300), (600, 1500), (1240, 1020), (1520, 1230), (1790, 990)]
ld.line(pts, fill=255, width=104, joint="curve")
for px, py in pts:
    ld.ellipse([px-52, py-52, px+52, py+52], fill=255)

vl_m = Image.new("L", (S, S), 0)
vd = ImageDraw.Draw(vl_m)
vd.line([(1240, 360), (1240, 1710)], fill=125, width=22)

em = np.array(eye_m).astype(np.float32) / 255.0
lm = np.array(ln_m).astype(np.float32) / 255.0
vm = np.array(vl_m).astype(np.float32) / 255.0
tot_b = np.clip(np.maximum(np.maximum(em, lm), vm * 0.52), 0, 1)
g_sf = make_gradient(S, (80, 184, 255), (32, 112, 248), 135)
sf_arr = np.zeros((S, S, 4), dtype=np.uint8)
sf_arr[:, :, :3] = g_sf.astype(np.uint8)
sf_arr[:, :, 3] = (tot_b * 255).astype(np.uint8)
sf_img = Image.fromarray(sf_arr, "RGBA")
# Golden peak dot
dot = Image.new("RGBA", (S, S), (0,0,0,0))
dd = ImageDraw.Draw(dot)
dd.ellipse([1240-82, 1020-82, 1240+82, 1020+82], fill=(255, 176, 32, 255))
dd.ellipse([1240-40, 1020-40, 1240+40, 1020+40], fill=(255, 226, 128, 255))
sf_img = Image.alpha_composite(sf_img, dot).resize((1024, 1024), Image.LANCZOS)
out_sf = compose_on_base(sf_img, glow_color=(45, 138, 255), glow_strength=0.25)
out_sf.save(os.path.join(OUT_DIR, "sina_finance.png"), "PNG", optimize=True)
print("Rebuilt spotless vector: sina_finance.png")

# ==========================================================
# 4. 富途牛牛 (futu): FULL-BLEED dark orange bull extending cleanly from bottom-left!
# ==========================================================
c_futu = Image.open(os.path.join(CROP_DIR, "futu.png")).convert("RGB")
arr_f = np.array(c_futu).astype(np.float32)
r, g, b = arr_f[:,:,0], arr_f[:,:,1], arr_f[:,:,2]
# Pure white bull on orange bg: blue channel is high ONLY on the white bull! (orange has b < 40, white has b > 190)
m_bull = np.clip((b - 115.0) / 85.0, 0.0, 1.0)
# Keep FULL BLEED — DO NOT crop_tight_and_fit! Preserve exact full-bleed proportion touching bottom-left edge!
m_bull_1024 = smooth_mask(m_bull, out_size=1024, blur_r=4.0, steepness=16.0, mid=0.48)
# Subtle warm dark-orange ambient radial glow behind bull + vivid orange-gold bull foreground
out_futu = render_mask_with_gradient(
    m_bull_1024,
    make_gradient(1024, (255, 168, 46), (255, 86, 12), 130),
    glow_color=(255, 112, 18),
    glow_strength=0.28,
    add_rim_top=True
)
out_futu.save(os.path.join(OUT_DIR, "futu.png"), "PNG", optimize=True)
print("Rebuilt full-bleed dark icon: futu.png")

# ==========================================================
# 5. 新加坡盈立证券 (usmart_sg): FULL-BLEED dolphin + original corner-flush diagonal SG ribbon!
# ==========================================================
c_us = Image.open(os.path.join(CROP_DIR, "usmart_sg.png")).convert("RGB")
arr_u = np.array(c_us).astype(np.float32)
r, g, b = arr_u[:,:,0], arr_u[:,:,1], arr_u[:,:,2]
# Blue dolphin & blue SG corner have high (b - r) on white background!
m_blue_all = np.clip(((b - r) - 28.0) / 55.0, 0.0, 1.0)
# Exclude the outer rounded-corner dark wallpaper pixels (where r,g,b are all low < 110)
not_wall = np.clip((np.maximum(np.maximum(r, g), b) - 110.0) / 50.0, 0.0, 1.0)
m_us = m_blue_all * not_wall
# Separate dolphin from bottom-right SG ribbon (x + y > 312)
yy_c, xx_c = np.mgrid[0:210, 0:210]
m_dol = m_us.copy()
m_dol[xx_c + yy_c > 310] = 0
# Keep FULL-BLEED scale (no shrinking! just scale up slightly 1.06x so dolphin fills the icon boldly)
m_dol_1024 = smooth_mask(m_dol, out_size=1024, blur_r=3.8, steepness=16.0, mid=0.46)
# Render dolphin on dark glass
out_us = render_mask_with_gradient(
    m_dol_1024,
    make_gradient(1024, (58, 212, 255), (16, 120, 255), 135),
    glow_color=(24, 160, 255),
    glow_strength=0.26,
    add_rim_top=False
)
# Add sleek FULL-BLEED bottom-right diagonal SG ribbon flush with the corner (matches original layout!)
rib = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
rd = ImageDraw.Draw(rib)
rd.polygon([(1024, 650), (650, 1024), (1024, 1024)], fill=(18, 92, 210, 235))
rd.line([(1024, 650), (650, 1024)], fill=(95, 215, 255, 230), width=6)
try:
    f_sg = ImageFont.truetype("/System/Library/Fonts/SFNSRounded.ttf", 118)
except Exception:
    f_sg = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 118)
# Rotated "SG" text along the diagonal ribbon
txt_sg = Image.new("RGBA", (360, 180), (0, 0, 0, 0))
ImageDraw.Draw(txt_sg).text((180, 90), "SG", font=f_sg, fill=(235, 248, 255, 255), anchor="mm")
txt_sg_rot = txt_sg.rotate(45, expand=True, resample=Image.BICUBIC)
rib.paste(txt_sg_rot, (875 - txt_sg_rot.width // 2, 875 - txt_sg_rot.height // 2), txt_sg_rot)
out_us = Image.alpha_composite(out_us, rib)
out_us = apply_glass_rim_and_alpha(out_us)
out_us.save(os.path.join(OUT_DIR, "usmart_sg.png"), "PNG", optimize=True)
print("Rebuilt full-bleed dark icon: usmart_sg.png")

# ==========================================================
# 6. AlipayHK & 财联社: upgrade corner badges to flush diagonal ribbons matching original layout!
# ==========================================================
# AlipayHK: keep the 3D cyan-violet '支' + flush top-left diagonal HK ribbon
ali_orig = Image.open(os.path.join(REF_DIR, "icon46d9859d.png")).convert("RGBA")
ali_arr = np.array(ali_orig).astype(np.float32)
diff = np.abs(ali_arr[:,:,:3] - BASE_ARR[:,:,:3]).max(axis=2)
m_zhi = np.clip((diff - 12.0) / 35.0, 0, 1)
m_zhi[:55,:] = 0; m_zhi[-55:,:] = 0; m_zhi[:,:55] = 0; m_zhi[:,-55:] = 0
zhi_lum = (0.299*ali_arr[:,:,0] + 0.587*ali_arr[:,:,1] + 0.114*ali_arr[:,:,2]) / 255.0
zhi_shade = np.clip(0.55 + zhi_lum * 0.72, 0.45, 1.15)[..., None]
g_hk = make_3stop_gradient(1024, (36, 208, 255), (64, 132, 255), (168, 92, 255), 135)
zhi_rgba = np.zeros((1024, 1024, 4), dtype=np.uint8)
zhi_rgba[:,:,:3] = np.clip(g_hk * zhi_shade, 0, 255).astype(np.uint8)
zhi_rgba[:,:,3] = np.clip(m_zhi * 255, 0, 255).astype(np.uint8)
out_hk = compose_on_base(Image.fromarray(zhi_rgba, "RGBA"), glow_color=(86, 145, 255), glow_strength=0.22)
rib_hk = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
rhd = ImageDraw.Draw(rib_hk)
rhd.polygon([(0, 0), (380, 0), (0, 380)], fill=(34, 118, 232, 232))
rhd.line([(380, 0), (0, 380)], fill=(120, 224, 255, 230), width=6)
txt_hk = Image.new("RGBA", (360, 180), (0, 0, 0, 0))
ImageDraw.Draw(txt_hk).text((180, 90), "HK", font=f_sg, fill=(238, 248, 255, 255), anchor="mm")
txt_hk_rot = txt_hk.rotate(45, expand=True, resample=Image.BICUBIC)
rib_hk.paste(txt_hk_rot, (152 - txt_hk_rot.width // 2, 152 - txt_hk_rot.height // 2), txt_hk_rot)
out_hk = apply_glass_rim_and_alpha(Image.alpha_composite(out_hk, rib_hk))
out_hk.save(os.path.join(OUT_DIR, "alipay_hk.png"), "PNG", optimize=True)
print("Upgraded flush-ribbon icon: alipay_hk.png")

# 财联社: bold crimson C + flush bottom-right diagonal 电报 ribbon
c_cls = Image.open(os.path.join(CROP_DIR, "cls.png")).convert("RGB")
arr_c = np.array(c_cls).astype(np.float32)
r, g, b = arr_c[:,:,0], arr_c[:,:,1], arr_c[:,:,2]
m_c = np.clip(((g + b) * 0.5 - 125.0) / 80.0, 0.0, 1.0)
m_c[xx_c + yy_c > 312] = 0
m_c[:14,:] = 0; m_c[-14:,:] = 0; m_c[:,:14] = 0; m_c[:,-14:] = 0
m_c_1024 = smooth_mask(m_c, out_size=1024, blur_r=3.5, steepness=16.0, mid=0.48)
out_cls = render_mask_with_gradient(m_c_1024, make_gradient(1024, (255, 82, 68), (222, 22, 34), 135), glow_color=(245, 42, 48), glow_strength=0.26)
rib_cls = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
rcd = ImageDraw.Draw(rib_cls)
rcd.polygon([(1024, 650), (650, 1024), (1024, 1024)], fill=(26, 106, 232, 238))
rcd.line([(1024, 650), (650, 1024)], fill=(115, 205, 255, 230), width=6)
try:
    f_db = ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", 92, index=1)
except Exception:
    f_db = ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", 92)
txt_db = Image.new("RGBA", (360, 180), (0, 0, 0, 0))
ImageDraw.Draw(txt_db).text((180, 90), "电报", font=f_db, fill=(238, 248, 255, 255), anchor="mm")
txt_db_rot = txt_db.rotate(45, expand=True, resample=Image.BICUBIC)
rib_cls.paste(txt_db_rot, (872 - txt_db_rot.width // 2, 872 - txt_db_rot.height // 2), txt_db_rot)
out_cls = apply_glass_rim_and_alpha(Image.alpha_composite(out_cls, rib_cls))
out_cls.save(os.path.join(OUT_DIR, "cls.png"), "PNG", optimize=True)
print("Upgraded flush-ribbon icon: cls.png")
