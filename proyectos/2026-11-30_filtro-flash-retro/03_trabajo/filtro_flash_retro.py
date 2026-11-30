"""Filtro 'flash directo + película retro' inspirado en la referencia.
Uso: python3 filtro_flash_retro.py entrada.jpg salida.jpg [centro_x centro_y]
"""
import sys
import numpy as np
from PIL import Image, ImageFilter

src, dst = sys.argv[1], sys.argv[2]
CX = float(sys.argv[3]) if len(sys.argv) > 3 else 0.42
CY = float(sys.argv[4]) if len(sys.argv) > 4 else 0.55
rng = np.random.default_rng(7)
im = Image.open(src).convert("RGB")
w, h = im.size
# leve suavizado, como óptica barata / escaneo
im = im.filter(ImageFilter.GaussianBlur(0.8))
a = np.asarray(im).astype(np.float32) / 255.0

# 1) Caída de luz del flash: centro (sujeto) quemado, bordes oscuros
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
cx, cy = CX * w, CY * h
d = np.sqrt(((xx - cx) / (0.62 * w)) ** 2 + ((yy - cy) / (0.62 * h)) ** 2)
falloff = np.clip(1.18 - 0.75 * d ** 1.6, 0.30, 1.18)
a = a * falloff[..., None]

# 2) Contraste duro tipo flash (curva S) + sobreexposición en altas
a = np.clip(a, 0, 1)
a = a + 0.22 * (a - a**2) * (2 * a - 1) * -1  # S suave
a = np.clip((a - 0.5) * 1.18 + 0.52, 0, 1)

# 3) Color de película: sombras frías/verdosas, altas cálidas, menos saturación
lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])[..., None]
a = lum + (a - lum) * 0.82
shadow = np.clip(1 - lum * 1.8, 0, 1)
high = np.clip((lum - 0.55) * 2.2, 0, 1)
a += shadow * np.array([-0.03, 0.025, 0.045])
a += high * np.array([0.035, 0.015, -0.03])

# 4) Negros levantados (lavado de película) y blancos ligeramente apagados
a = 0.055 + a * (0.955 - 0.055)
a = np.clip(a, 0, 1)

# 5) Grano de película (luminancia + un poco de color), más fuerte en sombras
g = rng.normal(0, 1, (h, w)).astype(np.float32)
gc = rng.normal(0, 1, (h, w, 3)).astype(np.float32)
gimg = Image.fromarray(((g * 0.5 + 0.5).clip(0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
g = np.asarray(gimg).astype(np.float32) / 255.0 - 0.5
strength = 0.085 * (1.2 - lum)
a = a + g[..., None] * strength * 2 + gc * 0.012
a = np.clip(a, 0, 1)

out = Image.fromarray((a * 255).astype(np.uint8))
out.save(dst, quality=92)
print("ok", dst)
