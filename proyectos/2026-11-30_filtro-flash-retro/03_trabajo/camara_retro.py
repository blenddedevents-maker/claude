"""Efecto 'foto de cámara desechable de los 90': aberración cromática en bordes,
viñeta, fuga de luz naranja y fecha impresa en naranja tipo 7 segmentos.
Uso: python3 camara_retro.py entrada salida ["'98 11 30"] [naranja|rojo]"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

src, dst = sys.argv[1], sys.argv[2]
fecha = sys.argv[3] if len(sys.argv) > 3 else "'98 11 30"
tono = sys.argv[4] if len(sys.argv) > 4 else "naranja"   # naranja | rojo
FUGA = {"naranja": [1.0, 0.42, 0.10], "rojo": [1.0, 0.10, 0.06]}[tono]
FECHA = {"naranja": [1.0, 0.52, 0.12], "rojo": [1.0, 0.16, 0.10]}[tono]
im = Image.open(src).convert("RGB")
w, h = im.size
a = np.asarray(im).astype(np.float32) / 255.0
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
nx, ny = (xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)
r = np.sqrt(nx ** 2 + ny ** 2)

# 1) Aberración cromática: rojo y azul se separan hacia los bordes
def shift(ch, s):
    img = Image.fromarray((ch * 255).astype(np.uint8))
    big = img.resize((int(w * s), int(h * s)), Image.BICUBIC)
    l, t = (big.width - w) // 2, (big.height - h) // 2
    return np.asarray(big.crop((l, t, l + w, t + h))).astype(np.float32) / 255
a[..., 0] = shift(a[..., 0], 1.004)
a[..., 2] = shift(a[..., 2], 0.996)

# 2) Esquinas blandas (lente de plástico)
soft = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
m = np.clip((r - 0.75) / 0.6, 0, 1)[..., None]
a = a * (1 - m) + soft * m

# 3) Viñeta redondeada de lente barata
a *= np.clip(1.05 - 0.38 * r ** 2.4, 0.45, 1)[..., None]

# 4) Fuga de luz naranja/roja en el borde derecho, arriba
leak = np.exp(-((xx - w * 1.02) / (w * 0.16)) ** 2) * np.exp(-((yy - h * 0.18) / (h * 0.30)) ** 2)
leak2 = np.exp(-((xx - w * 1.0) / (w * 0.05)) ** 2) * np.exp(-((yy - h * 0.25) / (h * 0.5)) ** 2)
L = (0.55 * leak + 0.5 * leak2)[..., None]
a = 1 - (1 - a) * (1 - L * np.array(FUGA))   # modo "trama"

# 5) Fecha impresa en naranja, 7 segmentos con brillo
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
       "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
dh = int(h * 0.028); dw = int(dh * 0.55); th = max(3, dh // 8); gap = int(dw * 0.55)
stamp = Image.new("L", (w, h), 0); d = ImageDraw.Draw(stamp)
def digit(x, y, ch):
    s = SEG[ch]; hh = dh // 2
    segs = {"a": (x, y, x + dw, y + th), "g": (x, y + hh - th // 2, x + dw, y + hh + th // 2),
            "d": (x, y + dh - th, x + dw, y + dh), "f": (x, y, x + th, y + hh),
            "b": (x + dw - th, y, x + dw, y + hh), "e": (x, y + hh, x + th, y + dh),
            "c": (x + dw - th, y + hh, x + dw, y + dh)}
    for k in s:
        x0, y0, x1, y1 = segs[k]
        d.polygon([(x0 + (y1 - y) * 0.12 - (y0 - y) * 0 , y0), (x1 + (y1 - y) * 0.12, y0),
                   (x1, y1), (x0, y1)], fill=255) if False else d.rectangle(segs[k], fill=255)
total = sum((dw + gap) if c.isdigit() else (th + gap if c == "'" else gap * 1.6) for c in fecha)
x = int(w * 0.93 - total); y = int(h * 0.935)
for c in fecha:
    if c.isdigit(): digit(x, y, c); x += dw + gap
    elif c == "'": d.rectangle((x, y, x + th, y + dh // 4), fill=255); x += th + gap
    else: x += int(gap * 1.6)
stamp = stamp.transform((w, h), Image.AFFINE, (1, 0.12, -0.12 * y, 0, 1, 0), Image.BICUBIC)
core = np.asarray(stamp.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[..., None] / 255
glow = np.asarray(stamp.filter(ImageFilter.GaussianBlur(dh * 0.35))).astype(np.float32)[..., None] / 255
col = np.array(FECHA)
a = a + glow * 0.55 * col * (1 - a)
a = a * (1 - core * 0.85) + core * 0.85 * col

# 6) Grano extra muy fino y compresión de rango (copia en papel)
rng = np.random.default_rng(11)
a += rng.normal(0, 0.018, (h, w, 1))
a = 0.03 + np.clip(a, 0, 1) * 0.94
Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(dst, quality=93)
print("ok", dst)
