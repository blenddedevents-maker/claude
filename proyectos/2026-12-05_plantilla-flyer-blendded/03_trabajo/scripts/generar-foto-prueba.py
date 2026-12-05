"""Genera una foto de prueba sintetica (escena de club) para el borrador.
No es una foto real: solo sirve para probar la plantilla hasta tener fotos de BLENDDED.
Uso: python3 generar-foto-prueba.py salida.jpg
"""
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

random.seed(7)
W, H = 1600, 2000
img = np.zeros((H, W, 3), np.float32)

# fondo: degradado oscuro
y = np.linspace(0, 1, H)[:, None]
img += np.dstack([0.05 + 0.05 * y, 0.02 + 0.02 * y, 0.10 + 0.08 * y]) * np.ones((H, W, 1))

# haces de luz desde arriba
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
beams = [(300, -0.35, (0.4, 0.5, 1.0)), (800, 0.05, (0.9, 0.3, 1.0)), (1300, 0.4, (0.3, 0.6, 1.0)),
         (550, 0.25, (1.0, 0.25, 0.6)), (1050, -0.2, (0.6, 0.4, 1.0))]
for x0, ang, col in beams:
    dx = xx - (x0 + yy * math.tan(ang))
    width = 18 + yy * 0.09
    inten = np.exp(-(dx / width) ** 2) * np.clip(1.1 - yy / H, 0, 1) * 0.55
    img += inten[..., None] * np.array(col, np.float32)

# bokeh
layer = Image.new("RGB", (W, H))
d = ImageDraw.Draw(layer)
for _ in range(90):
    r = random.randint(10, 55)
    cx, cy = random.randint(0, W), random.randint(0, int(H * 0.75))
    c = random.choice([(120, 90, 255), (255, 90, 200), (90, 160, 255), (255, 200, 120)])
    k = random.uniform(0.25, 0.7)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=tuple(int(v * k) for v in c))
layer = layer.filter(ImageFilter.GaussianBlur(6))
img += np.asarray(layer, np.float32) / 255

# publico en silueta con brazos levantados
crowd = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(crowd)
for row, (base, scale) in enumerate([(1500, 0.8), (1650, 1.0), (1820, 1.25)]):
    x = -60
    while x < W + 60:
        s = scale * random.uniform(0.85, 1.15)
        hy = base - 230 * s + random.randint(-30, 30)
        hr = 38 * s
        d.ellipse([x - hr, hy - hr, x + hr, hy + hr], fill=255)
        d.rounded_rectangle([x - 85 * s, hy + hr * 0.6, x + 85 * s, H], radius=int(50 * s), fill=255)
        if random.random() < 0.45:
            side = random.choice([-1, 1])
            ax = x + side * 70 * s
            d.line([(ax, hy + 60 * s), (ax + side * random.randint(10, 60) * s, hy - 170 * s)],
                   fill=255, width=int(26 * s))
        x += random.randint(110, 170) * scale
crowd = crowd.filter(ImageFilter.GaussianBlur(2))
m = np.asarray(crowd, np.float32)[..., None] / 255
img = img * (1 - m) + np.array([0.02, 0.01, 0.04]) * m

# grano
img += np.random.default_rng(1).normal(0, 0.018, img.shape)
out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
out.save(sys.argv[1] if len(sys.argv) > 1 else "foto-prueba.jpg", quality=90)
