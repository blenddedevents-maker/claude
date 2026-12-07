"""Revelado del render: halo de lente, oscurecido editorial, viñeteado, aberración y grano.
Uso: python3 revelado.py ENTRADA.png SALIDA.png [CAPA_LUZ.png|-] [DECORACION_RGBA.png|-] [OSO_RGBA.png]
LAYOUT=centro (env) -> composición v07: se oscurecen bandas superior e inferior en vez de la columna izquierda.
"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

src, dst = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src)).astype(np.float32)
im = im[..., :3] / (65535.0 if im.max() > 255 else 255.0)
import os
LAYOUT = os.environ.get("LAYOUT", "columna")
def arg(i): return sys.argv[i] if len(sys.argv) > i and sys.argv[i] != "-" else None
def rgba(p):
    x = np.asarray(Image.open(p).convert("RGBA") if Image.open(p).mode not in ("RGBA", "I;16") else Image.open(p)).astype(np.float32)
    return x / (65535.0 if x.max() > 255 else 255.0)
if arg(3):   # capa de luz navideña (mismo encuadre, sobre negro): suma en modo trama
    ly = np.asarray(Image.open(arg(3))).astype(np.float32)
    ly = ly[..., :3] / (65535.0 if ly.max() > 255 else 255.0)
    ly = np.clip(ly - np.median(ly, axis=(0, 1)), 0, 1)        # quita el nivel de negro del cielo
    im = 1 - (1 - im) * (1 - ly)
capas_sup = [rgba(p) for p in (arg(5), arg(4)) if p]   # oso, después decoración (encima)
if LAYOUT == "columna":   # comportamiento v06: se componen antes del revelado
    for c in capas_sup:
        im = c[..., :3] * c[..., 3:4] + im * (1 - c[..., 3:4])
    capas_sup = []
# rojo de señal más intenso: solo tonos rojos (el ámbar y el verde no se tocan)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
redness = np.clip((r - np.maximum(g, b)) / (r + 1e-4) * 1.6 - 0.35, 0, 1) * np.clip(1 - (g / (r + 1e-4) - 0.35) * 4, 0, 1)
mn = np.minimum(g, b)[..., None]
im = im - (im - mn) * 0 - redness[..., None] * np.stack([np.zeros_like(r), (g - mn[..., 0]) * 0.45 + mn[..., 0] * 0.35, (b - mn[..., 0]) * 0.45 + mn[..., 0] * 0.35], -1)
H, W, _ = im.shape
rng = np.random.default_rng(23)

lin = im ** 2.2
lum = lin @ np.array([0.2126, 0.7152, 0.0722])

# 1. halo de lente (halation): solo de las altas luces, dos radios, muy contenido
hi = np.clip((lum - 0.35) / 0.65, 0, 1)[..., None] * lin
glow = sum(w * np.stack([gaussian_filter(hi[..., c], s * W / 1080) for c in range(3)], -1)
           for s, w in ((6, 0.20), (28, 0.22)))
lin = lin + glow

# 2. luz de lectura: se apaga suavemente la columna izquierda y la base para el texto
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
u, v = xx / W, yy / H
def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
if LAYOUT == "centro":   # título arriba a todo el ancho, datos abajo
    left = np.ones_like(u)
    top = 0.30 + 0.70 * smooth(0.20, 0.38, v)
    base = 1.0 - 0.72 * smooth(0.78, 0.92, v)
    vig = 1.0 - 0.28 * (((u - 0.55) / 0.75) ** 2 + ((v - 0.55) / 0.8) ** 2)
else:
    left = 0.42 + 0.58 * smooth(0.18, 0.62, u)
    base = 1.0 - 0.55 * smooth(0.80, 1.0, v)
    top = 1.0 - 0.35 * (1 - smooth(0.0, 0.16, v))
    vig = 1.0 - 0.30 * (((u - 0.62) / 0.75) ** 2 + ((v - 0.5) / 0.75) ** 2)
lin = lin * (left * base * top * np.clip(vig, 0, 1))[..., None]
# capas de primer plano (oso, decoración): tras el oscurecido, antes de aberración y grano
for c in capas_sup:
    cl = c[..., :3] ** 2.2; ca = c[..., 3:4]
    lin = cl * ca + lin * (1 - ca)

# 3. aberración cromática lateral mínima (lente real), crece hacia los bordes
cx, cy = W * 0.5, H * 0.5
dx, dy = (xx - cx) / W, (yy - cy) / W
out = np.empty_like(lin)
for c, k in ((0, 1.0015), (1, 1.0), (2, 0.9985)):
    out[..., c] = map_coordinates(lin[..., c], [cy + (yy - cy) / k, cx + (xx - cx) / k], order=1, mode="nearest")
lin = out

# 3b. oro navideño: solo luces cálidas poco saturadas (bombillas); lentes y luces frías no se tocan
L0 = lin @ np.array([0.2126, 0.7152, 0.0722])
mx_, mn_ = lin.max(-1), lin.min(-1)
sat = (mx_ - mn_) / (mx_ + 1e-5)
warm = np.clip((lin[..., 0] - lin[..., 2]) / (lin[..., 0] + 1e-5) * 3, 0, 1)
gold = np.clip((L0 - 0.02) * 12, 0, 1) * np.clip(1 - (sat - 0.62) * 4, 0, 1) * warm
lin = lin * (1 + gold[..., None] * (np.array([1.16, 0.98, 0.58]) - 1))

# 4. curva de película: negros levantados un pelo (no negro digital), blancos suaves
img = np.clip(lin, 0, None) ** (1 / 2.2)
img = 0.012 + (1 - 0.012) * img
img = img / (1 + 0.08 * img) * 1.08

# 5. grano fotográfico (más en sombras-medios, algo de tamaño)
g = rng.normal(0, 1, (H, W)).astype(np.float32)
g = gaussian_filter(g, 0.65) * 2.2
gc = rng.normal(0, 1, (H, W, 3)).astype(np.float32)
gc = np.stack([gaussian_filter(gc[..., c], 0.8) for c in range(3)], -1)
L = img.mean(-1, keepdims=True)
amt = 0.022 * (1 - np.abs(L - 0.35) * 0.9)
img = img + amt * (g[..., None] + 0.35 * gc)

Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(dst)
print("OK", dst, W, H)
