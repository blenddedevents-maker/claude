"""Borra la línea diagonal del fondo (unión pared/suelo del ciclorama) a la derecha
de la pierna, interpolando el fondo por encima y por debajo de la línea.
Uso: python3 quitar_linea_fondo.py entrada salida"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d

src, dst = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
h, w, _ = a.shape
lum = a.mean(2)
out = a.copy()
B = 26
mask = np.zeros((h, w), np.float32)
xs = range(1150, w)
# localiza la línea en cada columna (mínimo de luz cerca de la recta aproximada)
ys = []
for x in xs:
    y0 = int(1170 - (x - 1260) * 0.33)
    seg = gaussian_filter1d(lum[y0 - 30:y0 + 30, x], 2)
    ys.append(y0 - 30 + int(np.argmin(seg)))
ys = np.array(ys, float)
fit = np.polyval(np.polyfit(np.array(list(xs))[110:], ys[110:], 1), np.array(list(xs)))
for i, x in enumerate(xs):
    yc = int(round(fit[i])); t0, t1 = yc - B, yc + B
    top = a[t0 - 6:t0, x].mean(0); bot = a[t1:t1 + 6, x].mean(0)
    k = np.linspace(0, 1, t1 - t0)[:, None]
    out[t0:t1, x] = top * (1 - k) + bot * k
    mask[t0:t1, x] = 1
# solo fondo claro (no tocar vaquero ni zapatillas)
bg = gaussian_filter((lum > 160).astype(np.float32) * (np.abs(a[..., 0] - a[..., 2]) < 25), 1.5)
m = gaussian_filter(mask, 3) * np.clip((bg - 0.5) * 3, 0, 1)
# suaviza la zona rellenada para que no queden franjas
sm = gaussian_filter(out, (3, 6, 0))
out = sm * m[..., None] + a * (1 - m[..., None])
out += np.random.default_rng(5).normal(0, 1.6, out.shape) * m[..., None]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst, quality=95)
print("ok")

# Retoque de restos puntuales: sustituye píxeles más oscuros que el fondo
# vecino (solo fondo claro, nunca vaquero) en la zona de la antigua línea.
a2 = np.asarray(Image.open(dst).convert("RGB")).astype(np.float32)
l2 = a2.mean(2)
from scipy.ndimage import median_filter
ref = np.stack([median_filter(a2[..., c], size=41) for c in range(3)], 2)
zona = np.zeros((h, w), bool); zona[1000:1260, 1140:w] = True
oscuro = (ref.mean(2) - l2 > 4) & (l2 > 150) & zona
m2 = gaussian_filter(oscuro.astype(np.float32), 2.5).clip(0, 1)[..., None]
a2 = a2 * (1 - m2) + ref * m2
Image.fromarray(np.clip(a2, 0, 255).astype(np.uint8)).save(dst, quality=95)
print("retoque ok", int(oscuro.sum()), "px")

# Parches finales sobre dos restos concretos (mota a la derecha y sombra junto a la pierna)
a3 = np.asarray(Image.open(dst).convert("RGB")).astype(np.float32)
l3 = a3.mean(2)
for (x0, x1, y0, y1) in [(1530, 1610, 1055, 1105), (1150, 1230, 1170, 1235)]:
    rm = np.zeros((h, w), np.float32); rm[y0:y1, x0:x1] = 1
    rm = gaussian_filter(rm, 6) * (l3 > 165)
    ref = gaussian_filter(np.where((l3 > 165)[..., None], a3, np.nan_to_num(a3)), (25, 25, 0))
    wts = gaussian_filter((l3 > 165).astype(np.float32), 25)[..., None] + 1e-6
    ref = gaussian_filter(a3 * (l3 > 165)[..., None], (25, 25, 0)) / wts
    a3 = a3 * (1 - rm[..., None]) + ref * rm[..., None]
a3 += np.random.default_rng(9).normal(0, 1.4, a3.shape) * (a3.mean(2) > 165)[..., None] * 0.6
Image.fromarray(np.clip(a3, 0, 255).astype(np.uint8)).save(dst, quality=95)
print("parches ok")
