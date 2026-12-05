"""Genera "BLENDDED" al estilo de la referencia SHARK:
sans geométrica muy gruesa, rosa pastel, textura gastada, fondo degradado azul.
Uso: python3 render_blended.py <version>   (ej. v01)
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "02_assets/generados/fuentes/montserrat-black.ttf"
OUT = ROOT / "04_salidas/borradores"
VER = sys.argv[1] if len(sys.argv) > 1 else "v01"

TEXT = "BLENDDED"
W, H = 3000, 900
ROSA = (242, 200, 222)
AZUL_CLARO = (128, 155, 200)
AZUL_OSCURO = (40, 72, 130)
TRACKING = -0.02  # proporción del tamaño de letra (letras juntas como SHARK)
rng = np.random.default_rng(7)


def text_mask(size):
    font = ImageFont.truetype(str(FONT), size)
    widths = [font.getlength(c) for c in TEXT]
    total = sum(widths) + TRACKING * size * (len(TEXT) - 1)
    asc, desc = font.getmetrics()
    m = Image.new("L", (int(total) + 40, asc + desc + 40), 0)
    d = ImageDraw.Draw(m)
    x = 20
    for c, w in zip(TEXT, widths):
        d.text((x, 20), c, font=font, fill=255)
        x += w + TRACKING * size
    return m.crop(m.getbbox())


def distress(mask):
    """Textura de impresión gastada: grano fino + motas y rayas sueltas."""
    a = np.asarray(mask, dtype=np.float32) / 255
    h, w = a.shape
    grain = rng.random((h, w))
    a = a * (grain > 0.06)                      # poros finos
    blots = Image.fromarray((rng.random((h // 6, w // 6)) * 255).astype(np.uint8))
    blots = np.asarray(blots.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
    a = a * (blots > 0.12)                      # motas más grandes
    for _ in range(60):                         # rayitas finas
        x0, y0 = rng.integers(0, w), rng.integers(0, h)
        ang = rng.uniform(-1.2, -0.3)
        L = rng.integers(15, 70)
        for t in range(L):
            x, y = int(x0 + t * np.cos(ang)), int(y0 + t * np.sin(ang))
            if 0 <= x < w and 0 <= y < h:
                a[y, x] = 0
    # borde ligeramente irregular
    edge = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    e = np.asarray(edge, np.float32) / 255
    e = (e + (rng.random((h, w)) - 0.5) * 0.35) > 0.5
    return Image.fromarray((e * 255).astype(np.uint8))


def gradient():
    x = np.linspace(0, 1, W)[None, :, None]
    t = np.clip(x * 1.6, 0, 1) ** 0.8
    c = np.array(AZUL_CLARO) * (1 - t) + np.array(AZUL_OSCURO) * t
    img = np.repeat(c, H, axis=0)
    img += (rng.random((H, W, 1)) - 0.5) * 14   # grano de papel
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


mask = text_mask(560)
scale = (W * 0.86) / mask.width
mask = mask.resize((int(mask.width * scale), int(mask.height * scale)), Image.LANCZOS)
mask = distress(mask)

OUT.mkdir(parents=True, exist_ok=True)
pos = ((W - mask.width) // 2, (H - mask.height) // 2)

bg = gradient()
bg.paste(Image.new("RGB", mask.size, ROSA), pos, mask)
bg.save(OUT / f"blended-tipo-shark-fondo-azul_{VER}.png")

trans = Image.new("RGBA", (W, H), (0, 0, 0, 0))
trans.paste(Image.new("RGBA", mask.size, ROSA + (255,)), pos, mask)
trans.save(OUT / f"blended-tipo-shark-transparente_{VER}.png")
print("ok", OUT)
