"""Recorta la foto a cuadrado y le añade un marco antiguo naranja/marrón.
Uso: python3 marco.py <entrada.jpg> <salida.jpg>
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

SRC, DST = sys.argv[1], sys.argv[2]
S = 2160          # lado final (Instagram lo reescala a 1080 con buena nitidez)
F = 200           # grosor total del marco
rng = np.random.default_rng(7)

# ---------- 1. Recorte cuadrado centrado en la acción (botella + boca) ----------
img = Image.open(SRC).convert("RGB")
w, h = img.size
side = min(w, h)
cy = int(h * 0.57)                       # centro vertical del recorte
y0 = max(0, min(h - side, cy - side // 2))
x0 = (w - side) // 2
photo = img.crop((x0, y0, x0 + side, y0 + side)).resize((S - 2 * F, S - 2 * F), Image.LANCZOS)

# ---------- 2. Textura de madera (vetas) ----------
def wood(size, base, dark, horizontal=True):
    n = size[0] if horizontal else size[1]
    m = size[1] if horizontal else size[0]
    t = np.linspace(0, 1, m)[:, None]
    x = np.linspace(0, 1, n)[None, :]
    grain = (np.sin((t * 90 + np.sin(x * 6 + t * 3) * 2.5) * np.pi) * 0.5 + 0.5) ** 3
    noise = rng.normal(0, 0.06, (m, n))
    k = np.clip(grain * 0.55 + noise + 0.2, 0, 1)[..., None]
    arr = np.array(base)[None, None, :] * (1 - k) + np.array(dark)[None, None, :] * k
    arr = arr.astype(np.uint8)
    im = Image.fromarray(arr)
    return im if horizontal else im.transpose(Image.TRANSPOSE)

canvas = Image.new("RGB", (S, S))
wood_h = wood((S, F), (196, 104, 40), (98, 48, 18), True)
wood_v = wood((S, F), (196, 104, 40), (98, 48, 18), False)

# Bandas con inglete (esquinas a 45°)
mask = Image.new("L", (S, S), 0)
d = ImageDraw.Draw(mask)
for poly, tex, pos in [
    ([(0, 0), (S, 0), (S - F, F), (F, F)], wood_h, (0, 0)),
    ([(0, S), (S, S), (S - F, S - F), (F, S - F)], wood_h.transpose(Image.FLIP_TOP_BOTTOM), (0, S - F)),
    ([(0, 0), (F, F), (F, S - F), (0, S)], wood_v.resize((F, S)), (0, 0)),
    ([(S, 0), (S - F, F), (S - F, S - F), (S, S)], wood_v.resize((F, S)).transpose(Image.FLIP_LEFT_RIGHT), (S - F, 0)),
]:
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    layer = Image.new("RGB", (S, S))
    layer.paste(tex, pos)
    canvas.paste(layer, (0, 0), m)

# ---------- 3. Molduras (relieve por anillos de luz/sombra) ----------
def shade_ring(inset, width, light, dark, alpha=150):
    """Anillo biselado: arriba/izquierda claro, abajo/derecha oscuro."""
    ov = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    a, b = inset, S - inset - 1
    for i in range(width):
        f = 1 - i / width
        od.line([(a + i, a + i), (b - i, a + i)], fill=light + (int(alpha * f),))
        od.line([(a + i, a + i), (a + i, b - i)], fill=light + (int(alpha * f),))
        od.line([(a + i, b - i), (b - i, b - i)], fill=dark + (int(alpha * f),))
        od.line([(b - i, a + i), (b - i, b - i)], fill=dark + (int(alpha * f),))
    return ov

def flat_ring(inset, width, color):
    ov = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rectangle([inset, inset, S - inset - 1, S - inset - 1], outline=color, width=width)
    return ov

canvas = canvas.convert("RGBA")
LIGHT, DARK = (255, 214, 150), (40, 16, 4)
# borde exterior
canvas.alpha_composite(shade_ring(0, 26, LIGHT, DARK, 170))
canvas.alpha_composite(flat_ring(26, 4, (60, 26, 8, 200)))
# canal hundido
canvas.alpha_composite(shade_ring(58, 22, DARK, LIGHT, 140))
# listón de cuentas (perlas) doradas-anaranjadas
beads = Image.new("RGBA", (S, S), (0, 0, 0, 0))
bd = ImageDraw.Draw(beads)
r, ring = 9, 100
step = 2 * r + 6
for t in range(ring, S - ring + 1, step):
    for cx, cyy in [(t, ring), (t, S - ring), (ring, t), (S - ring, t)]:
        bd.ellipse([cx - r + 2, cyy - r + 3, cx + r + 2, cyy + r + 3], fill=(40, 16, 4, 160))   # sombra
        bd.ellipse([cx - r, cyy - r, cx + r, cyy + r], fill=(214, 128, 48, 255))
        bd.ellipse([cx - r + 3, cyy - r + 3, cx + 1, cyy + 1], fill=(255, 205, 130, 200))       # brillo
canvas.alpha_composite(beads)
# moldura interior elevada
canvas.alpha_composite(shade_ring(128, 30, LIGHT, DARK, 160))
canvas.alpha_composite(flat_ring(158, 8, (230, 150, 60, 230)))      # filete dorado-naranja
canvas.alpha_composite(shade_ring(158, 8, (255, 230, 170), (120, 60, 20), 180))
canvas.alpha_composite(shade_ring(166, 34, DARK, LIGHT, 170))       # bisel hacia la foto

# Pátina: oscurecer un poco las esquinas del marco
vign = Image.new("L", (S, S), 0)
ImageDraw.Draw(vign).rectangle([0, 0, S, S], fill=0)
yy, xx = np.mgrid[0:S, 0:S]
dist = np.sqrt(((xx - S / 2) / (S / 2)) ** 2 + ((yy - S / 2) / (S / 2)) ** 2)
pat = np.clip((dist - 1.0) * 220, 0, 110).astype(np.uint8)
canvas.alpha_composite(Image.merge("RGBA", [Image.new("L", (S, S), 30)] * 3 + [Image.fromarray(pat)]))

# ---------- 4. Foto + sombra interior ----------
canvas = canvas.convert("RGB")
canvas.paste(photo, (F, F))
sh = Image.new("L", (S, S), 0)
ImageDraw.Draw(sh).rectangle([F, F, S - F, S - F], outline=255, width=14)
sh = sh.filter(ImageFilter.GaussianBlur(14))
inner = Image.new("L", (S, S), 0)
ImageDraw.Draw(inner).rectangle([F, F, S - F - 1, S - F - 1], fill=255)
sh = Image.fromarray((np.array(sh) * (np.array(inner) / 255) * 0.75).astype(np.uint8))
canvas.paste(Image.new("RGB", (S, S), (25, 10, 2)), (0, 0), sh)
ImageDraw.Draw(canvas).rectangle([F - 2, F - 2, S - F + 1, S - F + 1], outline=(50, 22, 6), width=3)

canvas.save(DST, quality=95, subsampling=0)
print("ok", DST)
