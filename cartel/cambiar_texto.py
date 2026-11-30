"""Cambia 'PERO ANTES...' por otro texto en el cartel rosa, imitando el estilo.

Uso: python3 cambiar_texto.py antes.png manana.png "MAÑANA..."
"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from cartel import motion_blur

HERE = os.path.dirname(os.path.abspath(__file__))
src, out = sys.argv[1], sys.argv[2]
NUEVO = sys.argv[3] if len(sys.argv) > 3 else "MAÑANA..."
VIEJO = "PERO ANTES..."
TOP, BASE, X0, X1 = 863, 950, 91, 984        # caja del texto original
COLOR = np.array([52, 10, 14], np.float32) / 255

im = Image.open(src).convert("RGB")
W, H = im.size
a = np.asarray(im, np.float32) / 255

# 1) borrar el texto original (y su sombra) rellenando con el fondo de alrededor
mask = np.zeros((H, W), np.float32)
mask[TOP - 22:BASE + 24, X0 - 25:X1 + 70] = 1
keep = 1 - mask
def gblur(x, r):  # desenfoque ~gaussiano en float (3 pasadas de caja)
    for _ in range(3):
        x = motion_blur(motion_blur(x, r, axis=1), r, axis=0)
    return x
# difusión: rellena el hueco desde los bordes, de escala grande a pequeña
y0, y1 = TOP - 160, BASE + 160
reg, kp = a[y0:y1].copy(), keep[y0:y1, :, None]
f = reg.copy()
for r in (64, 32, 16, 8, 4):
    for _ in range(4):
        f = gblur(reg * kp + f * (1 - kp), r)
fill = a.copy()
fill[y0:y1] = f
# grano: copiamos el ruido de una franja limpia justo encima
smooth_a = np.asarray(im.filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
noise = a - smooth_a
hgt = BASE + 24 - (TOP - 22)
patch = noise[TOP - 22 - hgt - 10:TOP - 32]
grain = np.zeros_like(a)
grain[TOP - 22:BASE + 24] = patch[:hgt]
# borde suave de la máscara
ms = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10)),
                np.float32)[..., None] / 255
ms = np.maximum(ms, mask[..., None])
a = a * (1 - ms) + (fill + grain) * ms
if os.environ.get('DEBUG'):
    Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).crop((0,760,1080,1060)).save(os.environ['DEBUG'])

# 2) escribir el texto nuevo con la misma letra, tamaño, color y sombra
fpath = os.path.join(HERE, "fonts", "Playfair.ttf")
def F(size):
    f = ImageFont.truetype(fpath, size)
    f.set_variation_by_name("ExtraBold")
    return f
size = 60
while True:  # mismo alto de mayúscula que el original
    b = F(size).getbbox("E")
    if b[3] - b[1] >= BASE - TOP:
        break
    size += 1
font = F(size)

def width(txt, tr):
    return sum(font.getlength(ch) for ch in txt) + tr * (len(txt) - 1)
# espaciado entre letras igual al del original
tr = ((X1 - X0) - width(VIEJO, 0)) / (len(VIEJO) - 1)

SS = 2
L = Image.new("L", (W * SS, H * SS), 0)
d = ImageDraw.Draw(L)
fs = F(size * SS)
x = (W - width(NUEVO, tr)) / 2 * SS
ascent_off = F(size).getbbox("E")[1]
y = (TOP - ascent_off) * SS
for ch in NUEVO:
    d.text((x, y), ch, font=fs, fill=255)
    x += fs.getlength(ch) + tr * SS
m = np.asarray(L.resize((W, H), Image.LANCZOS), np.float32) / 255

# sombra gris desplazada y estirada a la derecha, como en el original
sh = np.roll(np.roll(m, 14, axis=1), 6, axis=0)
sh = np.maximum(sh, np.roll(motion_blur(sh, 18), 18, axis=1) * 0.9)
sh = np.asarray(Image.fromarray((sh * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)),
                np.float32) / 255
a = a * (1 - sh[..., None] * 0.5) + np.array([0.42, 0.37, 0.37]) * sh[..., None] * 0.5
a = a * (1 - m[..., None]) + COLOR * m[..., None]
# un poco de grano encima del texto para que no quede "pegado"
rng = np.random.default_rng(1)
a = a + rng.normal(0, 0.025, (H, W, 1)) * m[..., None]

Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(out)
print("guardado", out, "tamaño fuente", size, "tracking", round(tr, 1))
