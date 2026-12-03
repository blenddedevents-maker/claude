"""Lista en una columna (base v12) + 04/12 QUIJOTE PUB, VINARÒS. 12/12 VACACIONES en rojo + 23/12 BLENDDED.EVENTS + 31/12 por confirmar (texto o 'BARRA'). Sobre v03: inserta '12/12 VACACIONES' entre el 05/12 y el 18/12.
Se separa el texto del fondo (alpha por desmezcla de color), se limpia el fondo
y se recolocan las filas con interlineado algo más justo para que quepan 6."""
import sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

SRC = '04_salidas/borradores/cartel-diciembre_v03.png'
OUT = sys.argv[1]
COL = np.array([48, 19, 23], np.float32)
RED = np.array([200, 22, 34], np.float32)   # línea 12/12 destacada

im = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
g = im.mean(2)
X0, X1 = 295, 790
TOPS = [263, 323, 383, 443, 503]          # parte alta de mayúsculas de cada fila
UP, DOWN = 12, 38                          # banda: acentos arriba / descendentes+coma abajo

# 1) fondo limpio (inpaint de todo el texto de la lista)
mask = np.zeros(g.shape, np.uint8)
for t in TOPS:
    b = g[t - UP:t + DOWN, X0:X1]
    mask[t - UP:t + DOWN, X0:X1] = (b < 165).astype(np.uint8) * 255
mask = cv2.dilate(mask, np.ones((7, 7), np.uint8))
bg = cv2.inpaint(im.astype(np.uint8), mask, 6, cv2.INPAINT_TELEA).astype(np.float32)
bg = cv2.GaussianBlur(bg, (0, 0), 1.2)

# 2) alpha del texto original: px = bg*(1-a) + COL*a
d = bg - COL
alpha = np.clip(((bg - im) * d).sum(2) / np.maximum((d * d).sum(2), 1), 0, 1)
alpha[mask == 0] = 0

# 3) fila nueva renderizada en Oswald con la misma calibración que v03
S = 4
font = ImageFont.truetype('03_trabajo/fuentes/oswald-500.ttf', 38 * S)
ref_w = font.getbbox('OSCARS PUB, VINAROS')[2] - font.getbbox('OSCARS PUB, VINAROS')[0]
sx = (755 - 419 + 1) * S / ref_w
Hb = font.getbbox('H'); sy = 31 * S / (Hb[3] - Hb[1])
def render(text, x_ink):
    lay = Image.new('L', (2400, 300), 0)
    ImageDraw.Draw(lay).text((20 * S, 20 * S - Hb[1]), text, font=font, fill=255)
    lay = lay.resize((int(2400 * sx), int(300 * sy)), Image.LANCZOS)
    lay = np.asarray(lay.resize((lay.width // S, lay.height // S), Image.LANCZOS)) / 255.0
    ink = np.where(lay.max(0) > 0.08)[0][0] + 1
    top = int(round(20 * sy))
    return lay[top - UP:top + DOWN], x_ink - ink
def line(date, venue, extra=None, k=0.6, gap=10):
    new = np.zeros((UP + DOWN, im.shape[1]), np.float32)
    for txt, x in ((date, 307), (venue, 420)):
        if txt == 'BARRA':   # tachón tipo documento censurado
            new[UP - 4:UP + 35, x:x + BAR_W] = 1.0
            continue
        lay, ox = render(txt, x)
        w = min(lay.shape[1], im.shape[1] - ox)
        new[:, ox:ox + w] = np.maximum(new[:, ox:ox + w], lay[:, :w])
    if extra:   # texto secundario más pequeño, alineado a la línea base
        x_end = np.where(new.max(0) > 0.08)[0].max() + gap
        lay, _ = render(extra, 0)
        lay = lay[:, np.where(lay.max(0) > 0.08)[0][0]:]
        lay = cv2.resize(lay, (int(lay.shape[1] * k), int(lay.shape[0] * k)), interpolation=cv2.INTER_AREA)
        dy = int(round((UP + 31) * (1 - k)))
        h = min(lay.shape[0], new.shape[0] - dy); w = min(lay.shape[1], im.shape[1] - x_end)
        new[dy:dy + h, x_end:x_end + w] = np.maximum(new[dy:dy + h, x_end:x_end + w], lay[:h, :w])
    new = cv2.GaussianBlur(new, (0, 0), 0.6)
    return np.maximum(new, np.roll(new, 3, axis=1) * 0.25)   # estela como el resto
new = line('12/12', 'VACACIONES')
TEXT_31 = sys.argv[2] if len(sys.argv) > 2 else '¿DÓNDE ACABA EL AÑO?'
BAR_W = 240  # ancho de la barra si TEXT_31 == 'BARRA'

# 4) recolocar: 6 filas, interlineado 54 px (antes 60)
rows = [alpha[t - UP:t + DOWN] for t in TOPS]
rows.insert(2, new)
rows.insert(5, line('23/12', 'BLENDDED.EVENTS'))
rows.append(line('31/12', TEXT_31))
rows.insert(0, line('04/12', 'QUIJOTE PUB, VINARÒS'))
# 9 filas: lista al 92 % y algo más arriba para no tapar la cara ni pisar acentos
K, TOP, STEP, XL = 0.92, 252, 42, 300
out_a = np.zeros_like(alpha)
red_a = np.zeros_like(alpha)
for i, r in enumerate(rows):
    sub = r[:, XL:]
    sub = cv2.resize(sub, (int(sub.shape[1] * K), int(sub.shape[0] * K)), interpolation=cv2.INTER_AREA)
    t = TOP + i * STEP
    y0 = t - int(round(UP * K))
    dst = red_a if i == 3 else out_a
    h, w = sub.shape
    w = min(w, dst.shape[1] - XL)
    dst[y0:y0 + h, XL:XL + w] = np.maximum(dst[y0:y0 + h, XL:XL + w], sub[:, :w])

rng = np.random.default_rng(3)
area = cv2.GaussianBlur(mask, (9, 9), 0)[..., None] / 255.0
base = bg + rng.normal(0, 9, bg.shape) * area            # grano en el parche
base = np.where(area > 0, base, im)
out = base * (1 - out_a[..., None]) + COL * out_a[..., None]
out = out * (1 - red_a[..., None]) + RED * red_a[..., None]
out += rng.normal(0, 5, out.shape) * np.maximum(out_a, red_a)[..., None]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT)
