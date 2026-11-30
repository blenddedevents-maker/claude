"""Extiende la foto horizontal a vertical 4:5 continuando el fondo de estudio
(pared arriba, cubo/suelo abajo). Uso: python3 extender_vertical.py entrada salida [ratio=4:5] [recorte_x=x0:x1]"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d

src, dst = sys.argv[1], sys.argv[2]
ratio = sys.argv[3] if len(sys.argv) > 3 else "4:5"          # ancho:alto final
crop_x = sys.argv[4] if len(sys.argv) > 4 else None           # p.ej. "110:1470"
im = Image.open(src).convert("RGB")
if crop_x:
    cx0, cx1 = map(int, crop_x.split(":")); im = im.crop((cx0, 0, cx1, im.height))
a = np.asarray(im).astype(np.float32)
h, w, _ = a.shape
rw, rh = map(int, ratio.split(":"))
H = int(round(w * rh / rw))
top = int((H - h) * 0.42)
bot = H - h - top
rng = np.random.default_rng(3)

# Arriba: pared. Color medio de las primeras filas por columna, suavizado,
# con un ligero oscurecimiento hacia arriba (el fondo se aleja de la luz).
ref_top = gaussian_filter1d(a[:30].mean(0), 25, axis=0)          # (w,3)
t = np.linspace(1, 0, top)[:, None, None]                         # 1 arriba
ext_top = ref_top[None] * (1 - 0.10 * t ** 1.3)
# Abajo: prolonga cubo y suelo columna a columna, sin cambios bruscos.
ref_bot = gaussian_filter1d(a[-6:].mean(0), 2, axis=0)
tb = np.linspace(0, 1, bot)[:, None, None]
ext_bot = ref_bot[None] * (1 - 0.06 * tb)

out = np.concatenate([ext_top, a, ext_bot], 0)
# Fundido suave en las costuras
for y0 in (top, top + h):
    band = slice(max(y0 - 12, 0), y0 + 12)
    out[band] = gaussian_filter(out[band], (4, 0, 0))
# Ruido fino para igualar la textura de la foto
noise = rng.normal(0, 1.6, out.shape).astype(np.float32)
mask = np.zeros((H, 1, 1), np.float32); mask[:top] = 1; mask[top + h:] = 1
out = np.clip(out + noise * mask, 0, 255).astype(np.uint8)
Image.fromarray(out).save(dst, quality=95)
print("ok", dst, w, H, "top", top, "bot", bot)
