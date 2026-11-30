"""Convierte la parte de abajo en agua de lago que refleja la escena (no espejo):
reflejo invertido, ondas horizontales, desenfoque, tono frío/oscuro y brillos.
Uso: python3 reflejo_lago.py entrada salida [linea_agua_y=1610]"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

src, dst = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255
h, w, _ = a.shape
yw = int(sys.argv[3]) if len(sys.argv) > 3 else 1610
n = h - yw
rng = np.random.default_rng(21)

# Coordenadas de muestreo del reflejo: fila espejo + ondas
yy, xx = np.mgrid[0:n, 0:w].astype(np.float32)
dist = yy / n                                   # 0 en la orilla, 1 abajo
src_y = yw - 1 - yy
# ondas: varias frecuencias, más amplias lejos de la orilla
amp = 1.5 + 9 * dist ** 1.2
fase = gaussian_filter(rng.normal(0, 1, (n, w)), (6, 60)) * 40
ondas = (np.sin(yy * 0.085 + fase + np.sin(xx * 0.008) * 1.5) * 0.65
         + np.sin(yy * 0.031 + xx * 0.003 + 1.3) * 0.35)
ruido = gaussian_filter(rng.normal(0, 1, (n, w)), (8, 40)) * 25
src_x = xx + amp * ondas + ruido * dist
src_y = src_y + 3 * np.sin(xx * 0.03 + yy * 0.15) * dist
refl = np.stack([map_coordinates(a[..., c], [src_y.clip(0, h - 1), src_x.clip(0, w - 1)],
                                 order=1) for c in range(3)], -1)
# desenfoque que aumenta con la distancia (por bandas)
blur_lo = gaussian_filter(refl, (2.5, 1.2, 0))
blur_hi = gaussian_filter(refl, (12, 3.5, 0))
k = (dist ** 0.8)[..., None]
refl = blur_lo * (1 - k) + blur_hi * k

# Color de agua: más oscuro, frío/verdoso, pierde contraste y saturación
agua = np.array([0.20, 0.27, 0.30])
lum = refl.mean(2, keepdims=True)
refl = lum + (refl - lum) * 0.7
fresnel = (0.78 - 0.30 * dist ** 0.9)[..., None]     # cuánto refleja
refl = refl * fresnel * np.array([0.88, 0.97, 1.0]) + agua * (1 - fresnel)

# Bandas suaves de luz/sombra de las ondas
bandas = np.sin(yy * 0.085 + fase) * gaussian_filter(rng.random((n, w)), (4, 50)) * 0.5
refl *= (1 + 0.10 * bandas * (0.3 + dist))[..., None]
# Brillos horizontales finos sobre el agua
brillo = gaussian_filter(rng.random((n, w)) ** 30, (0.6, 18)) * 2.2
refl += (brillo * (0.4 + 0.6 * (1 - dist)))[..., None] * 0.35

out = a.copy()
out[yw:] = np.clip(refl, 0, 1)
# Orilla: línea de contacto ligeramente oscura y suave
edge = np.exp(-((np.arange(h) - yw) / 3.0) ** 2)[:, None, None]
out = out * (1 - 0.25 * edge)
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(dst, quality=95)
print("ok", dst, "linea de agua", yw)
