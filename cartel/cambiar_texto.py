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

# 1) borrar el texto original (y su sombra) solo donde hay letras,
#    para que el resto del fondo siga siendo el original y no se note el parche
# zona a reconstruir: rectángulo redondeado que cubre letras + halo de sombra
yy, xx = np.mgrid[0:H, 0:W]
cy, cx = (TOP - 36 + BASE + 34) / 2, (X0 + X1) / 2 + 25   # de 827 a 984 aprox.
ry, rx = (BASE + 34 - (TOP - 36)) / 2, (X1 - X0) / 2 + 85
p = 8  # forma "superelipse": casi rectángulo pero sin esquinas ni bordes rectos
mask = (((np.abs(yy - cy) / ry) ** p + (np.abs(xx - cx) / rx) ** p) <= 1).astype(np.float32)
keep = 1 - mask

def gblur(x, r):  # desenfoque ~gaussiano en float (3 pasadas de caja)
    for _ in range(3):
        x = motion_blur(motion_blur(x, r, axis=1), r, axis=0)
    return x

# fondo sin grano, para rellenar con color liso y luego poner grano nuevo
y0, y1 = TOP - 220, BASE + 220
reg = a[y0:y1]
base = gblur(reg, 4)                                # quita el grano
kp = keep[y0:y1, :, None]
# para no arrastrar el color oscuro de las letras al suavizar, difusión
# arranca con interpolación vertical entre el borde de arriba y el de abajo de cada columna
f = base.copy()
m2 = kp[..., 0] < 0.5
for x in range(W):
    col = np.where(m2[:, x])[0]
    if len(col) == 0:
        continue
    t0, t1 = col.min() - 1, col.max() + 1
    u = ((np.arange(t0 + 1, t1) - t0) / (t1 - t0))[:, None]
    f[t0 + 1:t1, x] = base[t0, x] * (1 - u) + base[t1, x] * u
# y luego suaviza respetando siempre los píxeles originales de fuera
f[..., :] = f  # (columnas ya interpoladas)
f = base * kp + gblur(f, 6) * (1 - kp)   # suaviza solo lo justo en horizontal
for r in (6, 3):
    for _ in range(3):
        f = gblur(base * kp + f * (1 - kp), r)
f = base * kp + f * (1 - kp)
fill = a.copy()
fill[y0:y1] = f

# grano nuevo con la misma intensidad y tamaño que el de la foto
hp = reg - base
ref = hp[kp[..., 0] > 0.5]
std = ref.std(0)
rng0 = np.random.default_rng(5)
lum_n = rng0.normal(0, 1, (H, W)).astype(np.float32)
col_n = rng0.normal(0, 1, (H, W, 3)).astype(np.float32)
n = lum_n[..., None] * 0.85 + col_n * 0.5
n = np.stack([gblur(n[..., c], 1) for c in range(3)], -1)  # grano algo blando, como el original
n = n / n[y0:y1].reshape(-1, 3).std(0) * std
ms = gblur(mask, 10)[..., None]
ms = np.clip(ms * 1.6 - 0.3, 0, 1)
ms = np.maximum(ms, mask[..., None] * 0.0)
a = a * (1 - ms) + (fill + n) * ms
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
