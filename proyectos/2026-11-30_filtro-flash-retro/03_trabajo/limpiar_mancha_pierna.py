"""Quita la mancha gris junto al vaquero (resto del retoque de la línea) y
devuelve la foto limpia en su encuadre original 1620x1080.
Uso: python3 limpiar_mancha_pierna.py entrada_4x5 salida_original [offset_arriba=396]"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, gaussian_filter, label

src, dst = sys.argv[1], sys.argv[2]
top = int(sys.argv[3]) if len(sys.argv) > 3 else 396
a = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
lum = a.mean(2)
x0, x1, y0, y1 = 1110, 1260, 1150, 1260
reg = a[y0:y1, x0:x1]; l = lum[y0:y1, x0:x1]
osc = l < 125
lab, n = label(osc)
if n > 1:  # el vaquero es la pieza oscura más grande; lo demás son motas
    sizes = np.bincount(lab.ravel()); sizes[0] = 0
    osc = lab == sizes.argmax()
vaquero = binary_dilation(osc, iterations=3)
# fondo limpio: media por fila de la franja de fondo a la derecha
ref = a[y0:y1, 1270:1330].mean(1, keepdims=True)
ref = gaussian_filter(np.repeat(ref, x1 - x0, 1), (4, 0, 0))
m = (~vaquero).astype(np.float32)
borde = np.ones_like(m); borde[:8] = borde[-8:] = 0; borde[:, :8] = borde[:, -8:] = 0
m = gaussian_filter(m * gaussian_filter(borde, 4), 1.2)
# no tocar el contorno del vaquero
m *= ~binary_dilation(osc, iterations=1)
noise = np.random.default_rng(4).normal(0, 1.5, reg.shape)
a[y0:y1, x0:x1] = reg * (1 - m[..., None]) + (ref + noise) * m[..., None]
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).crop((0, top, a.shape[1], top + 1080)).save(dst, quality=95)
print("ok")
