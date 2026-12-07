"""Integra el oso (recorte RGBA aportado por el usuario) en la escena nocturna.
Re-ilumina: exposición de noche, luz de color del semáforo por la derecha (rojo/ámbar/verde
según la altura de cada lente), contraluz cálido de las guirnaldas y fundido inferior a sombra.
Salida: capa RGBA a tamaño cartel para revelado.py.
Uso: python3 integrar_oso.py OSO_RECORTE.png SALIDA.png X Y ANCHO
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

src, dst = sys.argv[1], sys.argv[2]
X, Y, ANCHO = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
W, H = 1080, 1350
# alturas (px de cartel) de las lentes del semáforo en el encuadre v07
LENTES = [(580, (1.0, 0.06, 0.02)), (810, (1.0, 0.42, 0.04)), (1065, (0.10, 1.0, 0.45))]

im = Image.open(src).convert("RGBA")
im = im.crop(im.getbbox())
h = round(im.height * ANCHO / im.width)
im = im.resize((ANCHO, h), Image.LANCZOS)
a = np.asarray(im).astype(np.float32) / 255
rgb, al = a[..., :3], a[..., 3]
lin = rgb ** 2.2
alb = lin                                     # el color original hace de albedo
hh, ww = al.shape
yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
gy = yy + Y                                   # altura en el cartel

# 1. noche: luz ambiente fría y baja + luz cálida suave de frente-izquierda (guirnaldas)
amb = np.array([0.55, 0.62, 0.80]) * 0.10
key = np.array([1.0, 0.70, 0.42]) * 0.24 * (1 - 0.55 * xx / ww)[..., None]
out = alb * (amb + key)

# 2. semáforo a la derecha: cada lente ilumina la franja a su altura, más en el lado derecho
lado = np.clip((xx / ww - 0.35) / 0.65, 0, 1) ** 1.6
for yc, col in LENTES:
    f = np.exp(-((gy - yc) / 230.0) ** 2)
    out += alb * np.array(col) * (0.38 * f * lado)[..., None]

# 3. contraluz: borde del recorte, cálido a la izquierda/arriba, del color del semáforo a la derecha
dist = ndi.distance_transform_edt(al > 0.5)
borde = np.exp(-dist / 7.0) * (al > 0.05)
rim_c = np.array([1.0, 0.72, 0.45])[None, None] * (1 - lado[..., None])
for yc, col in LENTES:
    rim_c = rim_c + np.array(col) * (np.exp(-((gy - yc) / 200.0) ** 2) * lado)[..., None]
out += (rgb ** 1.5) * rim_c * (borde * 0.32)[..., None]

# 4. fundido inferior a sombra (el oso "sale" de la oscuridad de la base)
fade = np.clip((hh - yy) / (hh * 0.42), 0, 1) ** 1.5
out *= (0.25 + 0.75 * fade)[..., None]
al = al * np.clip((hh - yy) / (hh * 0.26), 0, 1) ** 1.2

res = np.zeros((H, W, 4), np.float32)
x0, y0 = max(X, 0), max(Y, 0)
x1, y1 = min(X + ww, W), min(Y + hh, H)
sx, sy = x0 - X, y0 - Y
res[y0:y1, x0:x1, :3] = np.clip(out, 0, 1)[sy:sy + y1 - y0, sx:sx + x1 - x0] ** (1 / 2.2)
res[y0:y1, x0:x1, 3] = al[sy:sy + y1 - y0, sx:sx + x1 - x0]
Image.fromarray((res * 255 + 0.5).astype(np.uint8)).save(dst)
print("OK", dst)
