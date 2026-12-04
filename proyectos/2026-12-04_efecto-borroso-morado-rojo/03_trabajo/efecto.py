"""Efecto 'ghost blur' tipo cartel dimelogarba, con grade morado-rojizo.

Uso: python3 efecto.py entrada.jpg salida.jpg [variante]
variantes: mix (morado+rojo), rojo (más rojizo)
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

src, dst = sys.argv[1], sys.argv[2]
variante = sys.argv[3] if len(sys.argv) > 3 else "mix"
rng = np.random.default_rng(7)

img = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255.0
h, w, _ = img.shape
s = w / 1080.0  # escala respecto al tamaño original


def motion_h(a, length):
    return nd.uniform_filter1d(a, size=max(3, int(length)), axis=1, mode="nearest")


def motion_diag(a, length, angle_deg):
    # rota, aplica blur horizontal y deshace la rotación
    r = nd.rotate(a, angle_deg, axes=(1, 0), reshape=False, order=1, mode="nearest")
    r = motion_h(r, length)
    return nd.rotate(r, -angle_deg, axes=(1, 0), reshape=False, order=1, mode="nearest")


# 1) Desenfoque de movimiento + fantasma (doble exposición desplazada)
soft = nd.gaussian_filter(img, sigma=(0.6 * s, 0.6 * s, 0))
smear = motion_h(img, 55 * s)
smear2 = motion_diag(img, 35 * s, 8)
ghost = np.roll(motion_h(img, 25 * s), int(-40 * s), axis=1)
ghost2 = np.roll(nd.gaussian_filter(img, sigma=(6 * s, 6 * s, 0)), int(30 * s), axis=1)

# máscara: zona central algo más nítida, bordes y parte alta más arrastrados
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
cx, cy = w * 0.62, h * 0.42  # aprox. la gorra
d = np.sqrt(((xx - cx) / w) ** 2 + ((yy - cy) / h) ** 2)
m = np.clip((d - 0.18) / 0.45, 0, 1)[..., None]
m = 0.05 + 0.4 * m  # nunca 100 % nítido

base = soft * (1 - m) + (0.6 * smear + 0.4 * smear2) * m
base = 0.88 * base + 0.07 * ghost + 0.05 * ghost2
# "lighten" del fantasma para que los blancos se coman las formas
base = np.maximum(base, 0.85 * ghost) * 0.15 + base * 0.85

# 2) Glow de altas luces (bloom)
lum = base @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
hi = np.clip((lum - 0.6) / 0.4, 0, 1)[..., None] * base
bloom = motion_h(nd.gaussian_filter(hi, sigma=(18 * s, 18 * s, 0)), 120 * s)
base = 1 - (1 - base) * (1 - 0.22 * bloom)  # screen

# 3) Grade: desaturar, levantar negros, mapear a degradado de color
lum = base @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
sat_keep = 0.35
gray = np.repeat(lum[..., None], 3, axis=2)
base = gray + (base - gray) * sat_keep

if variante == "rojo":
    stops = [
        (0.00, (0.10, 0.02, 0.05)),   # negro vino
        (0.30, (0.30, 0.12, 0.16)),   # granate
        (0.55, (0.60, 0.40, 0.42)),   # rojo rosado
        (0.80, (0.88, 0.78, 0.78)),   # rosa pálido
        (1.00, (0.98, 0.94, 0.93)),   # blanco cálido
    ]
    halo_col = np.array([0.95, 0.12, 0.22], dtype=np.float32)
else:  # mix morado + rojizo
    stops = [
        (0.00, (0.08, 0.03, 0.09)),   # negro ciruela
        (0.30, (0.27, 0.13, 0.24)),   # berenjena
        (0.55, (0.58, 0.40, 0.54)),   # magenta / morado rojizo
        (0.80, (0.86, 0.79, 0.88)),   # lavanda rosada
        (1.00, (0.96, 0.95, 0.97)),   # blanco lila
    ]
    halo_col = np.array([0.85, 0.15, 0.55], dtype=np.float32)

xs = np.array([p for p, _ in stops], dtype=np.float32)
cols = np.array([c for _, c in stops], dtype=np.float32)
L = np.clip(lum * 0.86 + 0.08, 0, 1)  # bajar contraste / negros lavados
mapped = np.stack([np.interp(L, xs, cols[:, i]) for i in range(3)], axis=2)
graded = 0.70 * mapped + 0.30 * base

# 4) Halo de color en los bordes del arrastre (aberración / fuga de luz)
edge = np.abs(smear - soft).mean(axis=2)
edge = nd.gaussian_filter(edge, sigma=10 * s)
edge = np.clip(edge / (edge.max() + 1e-6) * 1.6, 0, 1)[..., None]
graded = graded + edge * halo_col * 0.15 - edge * 0.03

# separación cromática horizontal sutil
r = np.roll(graded[..., 0], int(3 * s), axis=1)
b = np.roll(graded[..., 2], int(-3 * s), axis=1)
graded = np.stack([r, graded[..., 1], b], axis=2)

# fuga de color en la parte superior (como el cielo morado del cartel)
top = np.clip(1 - yy / (h * 0.45), 0, 1)[..., None] ** 2
graded = 1 - (1 - graded) * (1 - top * halo_col * 0.12)

# 5) Viñeta suave
vd = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
graded *= (1 - 0.22 * np.clip(vd - 0.55, 0, 1))[..., None]

# 6) Grano
grain = rng.normal(0, 1, (h, w)).astype(np.float32)
grain = nd.gaussian_filter(grain, 0.7 * s)
grain = grain / grain.std()
graded = graded + grain[..., None] * 0.028

out = (np.clip(graded, 0, 1) * 255 + 0.5).astype(np.uint8)
Image.fromarray(out).save(dst, quality=95)
print("ok", dst, out.shape)
