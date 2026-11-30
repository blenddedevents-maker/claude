"""Sustituye 'KINTOS, ULLDECONA' por 'QUIJOTE PUB, VINARÒS' en la línea del 19/12."""
import sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = '02_assets/entrada/cartel-diciembre_original.png'
OUT = sys.argv[1]
TXT = 'QUIJOTE PUB, VINARÒS'

im = np.asarray(Image.open(SRC).convert('RGB')).copy()
g = im.mean(2)

# Inicio del nombre del local (fila 1 como referencia) y fila 4
def venue_start(y0, y1):
    cols = np.where((g[y0:y1, 300:800] < 90).any(0))[0] + 300
    gaps = np.where(np.diff(cols) > 15)[0]
    return cols[gaps[0] + 1]
x_venue = venue_start(443, 474)
x_end_ref = np.where((g[263:294, 300:800] < 90).any(0))[0].max() + 300
print('venue x', x_venue, 'ref end', x_end_ref)

# x_venue se calcula antes de borrar
# 1) Borrar texto antiguo (incluida su estela) con inpainting
y0, y1 = 432, 482
mask = np.zeros(g.shape, np.uint8)
band = g[y0:y1, x_venue - 4:800]
mask[y0:y1, x_venue - 4:800] = (band < 150).astype(np.uint8) * 255
mask = cv2.dilate(mask, np.ones((7, 7), np.uint8))
mask[:y0] = 0; mask[y1:] = 0
clean = cv2.inpaint(im, mask, 6, cv2.INPAINT_TELEA)
# grano para que el parche no quede liso
rng = np.random.default_rng(1)
noise = rng.normal(0, 9, clean.shape)
m3 = (cv2.GaussianBlur(mask, (9, 9), 0)[..., None] / 255.0)
clean = np.clip(clean + noise * m3, 0, 255).astype(np.uint8)

# 2) Texto nuevo en Oswald, mismo cuerpo/peso que las otras líneas
S = 4
font = ImageFont.truetype('03_trabajo/fuentes/oswald-500.ttf', 38 * S)
ref = 'OSCARS PUB, VINARÒS'
ref_w = font.getbbox(ref.replace('Ò', 'O'))[2] - font.getbbox(ref)[0]
sx = (x_end_ref - venue_start(263, 294) + 1) * S / ref_w   # ajuste de anchura
H = font.getbbox('H'); cap = H[3] - H[1]
sy = 31 * S / cap
W, Hh = 2000, 300
layer = Image.new('L', (W, Hh), 0)
d = ImageDraw.Draw(layer)
d.text((20 * S, 20 * S - H[1]), TXT, font=font, fill=255)
layer = layer.resize((int(W * sx), int(Hh * sy)), Image.LANCZOS)
layer = layer.resize((layer.width // S, layer.height // S), Image.LANCZOS)
ink = np.where(np.asarray(layer).max(0) > 20)[0][0] + 1
ox = x_venue - ink
oy = 443 - int(20 * sy)
a = np.zeros(g.shape, np.float32)
a[oy:oy + layer.height, ox:ox + layer.width] = np.asarray(layer)[: a.shape[0] - oy, : a.shape[1] - ox] / 255.0
a = cv2.GaussianBlur(a, (0, 0), 0.6)
# estela horizontal suave como en el resto de líneas
ghost = np.roll(a, 3, axis=1) * 0.25
alpha = np.clip(np.maximum(a, ghost), 0, 1)[..., None]
col = np.array([48, 19, 23], np.float32)
out = clean * (1 - alpha) + col * alpha
noise2 = rng.normal(0, 6, out.shape) * alpha
out = np.clip(out + noise2, 0, 255).astype(np.uint8)
Image.fromarray(out).save(OUT)
