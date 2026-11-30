"""Versión teaser: cartel v03 desenfocado + 'MAÑANA' encima."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = '04_salidas/borradores/cartel-diciembre_v03.png'
OUT = sys.argv[1]
COL = (48, 19, 23)

im = Image.open(SRC).convert('RGB')
W, H = im.size
blur = im.filter(ImageFilter.GaussianBlur(16))

# texto en capa propia con un poco de suavizado para que "flote" en el difuminado
txt = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(txt)
big = ImageFont.truetype('03_trabajo/fuentes/playfair-900.ttf', 190)
small = ImageFont.truetype('03_trabajo/fuentes/oswald-500.ttf', 44)

def center(text, font, y, spacing=0):
    if spacing:
        widths = [font.getlength(c) for c in text]
        total = sum(widths) + spacing * (len(text) - 1)
        x = (W - total) / 2
        for c, w in zip(text, widths):
            d.text((x, y), c, font=font, fill=COL + (255,))
            x += w + spacing
    else:
        b = font.getbbox(text)
        d.text(((W - (b[2] - b[0])) / 2 - b[0], y), text, font=font, fill=COL + (255,))

center('MAÑANA', big, 760)
center('FECHAS DE DICIEMBRE', small, 990, spacing=10)
txt = txt.filter(ImageFilter.GaussianBlur(0.8))

out = Image.alpha_composite(blur.convert('RGBA'), txt).convert('RGB')
# grano por encima de todo (el original lo tiene)
a = np.asarray(out).astype(np.float32)
a += np.random.default_rng(2).normal(0, 10, a.shape[:2])[..., None]
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(OUT)
