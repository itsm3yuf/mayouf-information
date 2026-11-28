"""Draws the app icons and the home picture: the ship's-wheel M and the ship at dusk."""
import numpy as np, random, math, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FONT = os.environ.get("BITTER", "/usr/share/fonts/truetype/google-fonts/ofl/bitter/Bitter[wght].ttf")
random.seed(3); np.random.seed(3)
# ---------- hero: a ship at dusk ----------
W, H, HZ = 1080, 640, 300
sky_top, sky_low, glow = np.array([5, 16, 30.]), np.array([20, 62, 84.]), np.array([255, 150, 60.])
img = np.zeros((H, W, 3), np.float32)
t = np.clip(np.arange(H) / HZ, 0, 1)[:, None, None]
img[:] = sky_top * (1 - t) + sky_low * t
xx = np.linspace(0, 1, W)[None, :, None]; yy = (np.arange(H)[:, None, None] - HZ) / H
img += glow * np.exp(-(((xx - 0.72) / 0.42) ** 2 + (yy / 0.10) ** 2)) * 0.55
sea = np.arange(H)[:, None, None] > HZ
d = np.clip((np.arange(H) - HZ) / (H - HZ), 0, 1)[:, None, None]
seacol = np.array([10, 40, 54.]) * (1 - d) + np.array([3, 12, 18.]) * d
img = np.where(sea, seacol + glow * np.exp(-((xx - 0.72) / 0.25) ** 2) * (1 - d) ** 3 * 0.25, img)
im = Image.fromarray(img.clip(0, 255).astype(np.uint8))
dr = ImageDraw.Draw(im, "RGBA")
dr.polygon([(250, HZ - 40), (835, HZ - 40), (870, HZ - 62), (878, HZ - 62), (850, HZ + 2), (262, HZ + 2)], fill=(4, 9, 14, 255))
dr.rectangle([278, HZ - 118, 340, HZ - 40], fill=(6, 12, 18, 255))
dr.rectangle([268, HZ - 132, 352, HZ - 116], fill=(6, 12, 18, 255))
dr.rectangle([292, HZ - 150, 306, HZ - 132], fill=(4, 9, 14, 255))
dr.rectangle([308, HZ - 176, 311, HZ - 132], fill=(4, 9, 14, 255))
dr.rectangle([842, HZ - 108, 845, HZ - 62], fill=(4, 9, 14, 255))
x = 360
while x < 800:
    h = random.choice([28, 38, 38, 48])
    dr.rectangle([x, HZ - 40 - h, x + 34, HZ - 40], fill=(random.choice([10, 16, 22]), random.choice([14, 20, 24]), random.choice([20, 26, 30]), 255))
    x += 37
lights = [(309, HZ - 178, (255, 240, 205)), (843, HZ - 110, (255, 240, 205)), (350, HZ - 124, (60, 255, 120))]
for r in range(4):
    for c in range(5):
        lights.append((284 + c * 11, HZ - 108 + r * 16, (255, 190, 100)))
glowl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glowl)
for lx, ly, col in lights:
    gd.ellipse([lx - 9, ly - 9, lx + 9, ly + 9], fill=col + (150,))
    for k in range(1, 26):   # broken reflection on the water
        ry = HZ + 6 + k * 9 + random.randint(-2, 2)
        if ry < H - 10 and random.random() < 0.75:
            w = random.randint(3, 12)
            gd.line([(lx - w + random.randint(-4, 4), ry), (lx + w, ry)], fill=col + (max(10, 150 - k * 6),), width=2)
im = Image.alpha_composite(im.convert("RGBA"), glowl.filter(ImageFilter.GaussianBlur(5)))
dl = ImageDraw.Draw(im)
for lx, ly, col in lights:
    dl.ellipse([lx - 2, ly - 2, lx + 2, ly + 2], fill=col)
a = np.asarray(im.convert("RGB")).astype(np.float32)
a += np.random.normal(0, 2.2, a.shape)
# The home picture is now the owner's own photo (hero.jpg); this drawing is no longer written over it.

# ---------- icon: ship's wheel ring with the letter M ----------
def icon(S, scale, rounded):
    ic = Image.new("RGBA", (S, S), (6, 19, 27, 0 if rounded else 255)); d = ImageDraw.Draw(ic)
    if rounded: d.rounded_rectangle([0, 0, S - 1, S - 1], int(S * 112 / 512), fill=(6, 19, 27, 255))
    u = S / 512 * scale; c = S / 2
    d.ellipse([c - 200 * u, c - 200 * u, c + 200 * u, c + 200 * u], outline=(255, 176, 46, 255), width=max(2, round(18 * u)))
    for k in range(8):
        ang = math.pi * k / 4
        d.line([(c + math.cos(ang) * 200 * u, c + math.sin(ang) * 200 * u), (c + math.cos(ang) * 236 * u, c + math.sin(ang) * 236 * u)], fill=(255, 176, 46, 255), width=max(2, round(20 * u)))
    f = ImageFont.truetype(FONT, round(250 * u))
    try: f.set_variation_by_axes([800])
    except Exception: pass
    bb = d.textbbox((0, 0), "M", font=f)
    d.text(((S - (bb[2] - bb[0])) / 2 - bb[0], (S - (bb[3] - bb[1])) / 2 - bb[1] - 4 * u), "M", font=f, fill=(244, 247, 248, 255))
    return ic
big = icon(2048, 1, True)
big.resize((512, 512), Image.LANCZOS).save(os.path.join(ROOT, "icon-512.png"))
big.resize((192, 192), Image.LANCZOS).save(os.path.join(ROOT, "icon-192.png"))
icon(2048, 0.72, False).resize((512, 512), Image.LANCZOS).convert("RGB").save(os.path.join(ROOT, "icon-maskable-512.png"))
icon(2048, 0.9, False).resize((180, 180), Image.LANCZOS).convert("RGB").save(os.path.join(ROOT, "apple-touch-icon.png"))
print("art ok")
