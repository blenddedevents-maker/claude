"""Lista de fechas en 3 columnas: día pegado a la izquierda, sitio centrado,
ciudad pegada a la derecha. Parte del cartel original (fondo limpio por inpainting)."""
import sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

SRC = '02_assets/entrada/cartel-diciembre_original.png'
OUT = sys.argv[1]
MARGIN = int(sys.argv[2]) if len(sys.argv) > 2 else 60
COL = np.array([48, 19, 23], np.float32)
RED = np.array([200, 22, 34], np.float32)

ROWS = [  # (día, sitio, texto pequeño junto al sitio, ciudad, rojo)
    ('05/12', 'OSCARS PUB', None, 'VINARÒS', False),
    ('05/12', 'FRENESÍ CLUB', None, 'VINARÒS', False),
    ('12/12', 'VACACIONES', None, '', True),
    ('18/12', 'OSCARS PUB', None, 'VINARÒS', False),
    ('19/12', 'QUIJOTE PUB', None, 'VINARÒS', False),
    ('23/12', 'BLENDDED.EVENTS', '(@FRENESI_CLUB)', 'VINARÒS', False),
    ('24/12', 'OSCARS PUB', None, 'VINARÒS', False),
    ('31/12', '¿¿¿¿¿¿...........??????', None, '', False),
]
TOP0, STEP = 263, 45
UP, DOWN = 12, 38

im = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
W = im.shape[1]
g = im.mean(2)

# 1) fondo limpio: quitar la lista original
mask = np.zeros(g.shape, np.uint8)
for t in [263, 323, 383, 443, 503]:
    b = g[t - UP:t + DOWN, 295:800]
    mask[t - UP:t + DOWN, 295:800] = (b < 165).astype(np.uint8) * 255
mask = cv2.dilate(mask, np.ones((7, 7), np.uint8))
bg = cv2.inpaint(im.astype(np.uint8), mask, 6, cv2.INPAINT_TELEA).astype(np.float32)
bg = cv2.GaussianBlur(bg, (0, 0), 1.2)
rng = np.random.default_rng(4)
area = cv2.GaussianBlur(mask, (9, 9), 0)[..., None] / 255.0
base = np.where(area > 0, bg + rng.normal(0, 9, bg.shape) * area, im)

# 2) render Oswald calibrado al cartel (mayúsculas 31 px)
S = 4
font = ImageFont.truetype('03_trabajo/fuentes/oswald-500.ttf', 38 * S)
ref_w = font.getbbox('OSCARS PUB, VINAROS')[2] - font.getbbox('OSCARS PUB, VINAROS')[0]
sx = (755 - 419 + 1) * S / ref_w
Hb = font.getbbox('H'); sy = 31 * S / (Hb[3] - Hb[1])
def render(text, k=1.0):
    lay = Image.new('L', (2400, 300), 0)
    ImageDraw.Draw(lay).text((20 * S, 20 * S - Hb[1]), text, font=font, fill=255)
    lay = lay.resize((int(2400 * sx), int(300 * sy)), Image.LANCZOS)
    lay = np.asarray(lay.resize((lay.width // S, lay.height // S), Image.LANCZOS)) / 255.0
    top = int(round(20 * sy))
    lay = lay[top - UP:top + DOWN]
    cols = np.where(lay.max(0) > 0.08)[0]
    lay = lay[:, cols[0]:cols[-1] + 1]
    if k != 1.0:
        small = cv2.resize(lay, (int(lay.shape[1] * k), int(lay.shape[0] * k)), interpolation=cv2.INTER_AREA)
        lay = np.zeros((UP + DOWN, small.shape[1]), np.float32)
        dy = int(round((UP + 31) * (1 - k)))     # misma línea base
        h = min(small.shape[0], lay.shape[0] - dy)
        lay[dy:dy + h] = small[:h]
    return lay
def paste(dst, lay, x):
    x = int(round(x)); w = min(lay.shape[1], W - x)
    dst[:, x:x + w] = np.maximum(dst[:, x:x + w], lay[:, :w])

out_a = np.zeros(g.shape, np.float32); red_a = np.zeros_like(out_a)
for i, (day, venue, extra, city, red) in enumerate(ROWS):
    row = np.zeros((UP + DOWN, W), np.float32)
    paste(row, render(day), MARGIN)
    v = render(venue)
    if extra:
        e = render(extra, 0.6); gap = 10
        total = v.shape[1] + gap + e.shape[1]
        x0 = (W - total) / 2
        paste(row, v, x0); paste(row, e, x0 + v.shape[1] + gap)
    else:
        paste(row, v, (W - v.shape[1]) / 2)
    if city:
        c = render(city); paste(row, c, W - MARGIN - c.shape[1])
    row = cv2.GaussianBlur(row, (0, 0), 0.6)
    row = np.maximum(row, np.roll(row, 3, axis=1) * 0.25)   # estela como el original
    t = TOP0 + i * STEP
    dst = red_a if red else out_a
    dst[t - UP:t + DOWN] = np.maximum(dst[t - UP:t + DOWN], row)

out = base * (1 - out_a[..., None]) + COL * out_a[..., None]
out = out * (1 - red_a[..., None]) + RED * red_a[..., None]
out += rng.normal(0, 5, out.shape) * np.maximum(out_a, red_a)[..., None]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT)
