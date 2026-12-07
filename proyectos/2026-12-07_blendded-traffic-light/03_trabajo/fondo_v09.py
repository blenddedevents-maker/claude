"""Fondo v09 (base: cartel del usuario): lila con luz de estudio, pieza central del usuario
(oso + semáforos + monitor) con sombra de contacto, nieve suave y decoración navideña renderizada.
Uso: python3 fondo_v08.py CENTRO_RGBA.png GORRO_RGBA|-.png SALIDA.png
"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

centro_p, deco_p, out_p = sys.argv[1:4]
W, H = 1080, 1350
rng = np.random.default_rng(1223)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# 1. lila del cartel original, con caída de luz de estudio (centro más claro, bordes algo más densos)
base = np.array([0.900, 0.858, 0.950])
r = np.sqrt(((xx - 540) / 760) ** 2 + ((yy - 640) / 900) ** 2)
img = base[None, None] * (1.03 - 0.13 * r ** 1.6)[..., None]
img *= (1 - 0.05 * (yy / H))[..., None]

def over(dst, src_rgba, x, y):
    h, w = src_rgba.shape[:2]
    a = src_rgba[..., 3:4]
    dst[y:y + h, x:x + w] = src_rgba[..., :3] * a + dst[y:y + h, x:x + w] * (1 - a)

# 2. pieza central del usuario, escalada y centrada
c = Image.open(centro_p).convert("RGBA")
c = c.crop(c.getbbox())
ESC = 0.86
c = c.resize((round(c.width * ESC), round(c.height * ESC)), Image.LANCZOS)
ca = np.asarray(c).astype(np.float32) / 255
cx, cy = (W - c.width) // 2, 452
# sombra de contacto suave bajo monitor y bases de los semáforos
sh = np.zeros((H, W), np.float32)
al = ca[..., 3]
sh[cy:cy + c.height, cx:cx + c.width] = al
sh = np.roll(sh, 14, axis=0)
sh = gaussian_filter(sh, 16) * 0.22
img *= (1 - sh)[..., None]
over(img, ca, cx, cy)

# 3. gorro de Papá Noel (render 3D transparente) con sombra suave sobre la cabeza
if deco_p != "-":
    d = np.asarray(Image.open(deco_p)).astype(np.float32)
    d = d / (65535.0 if d.max() > 255 else 255.0)
    dsh = gaussian_filter(np.roll(np.roll(d[..., 3], 9, 0), 4, 1), 7) * 0.35
    img *= (1 - dsh)[..., None]
    img = d[..., :3] * d[..., 3:4] + img * (1 - d[..., 3:4])

# 5. grano fino común a todo (unifica foto, render y fondo)
g = gaussian_filter(rng.normal(0, 1, (H, W)).astype(np.float32), 0.6)
img = img + 0.010 * g[..., None]
Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out_p)
print("OK", out_p)
