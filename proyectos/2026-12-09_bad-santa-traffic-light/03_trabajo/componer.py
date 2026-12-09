"""Añade 'TRAFFIC LIGHT PARTY' y un semáforo de 3 luces al cartel Bad Santa.
Uso: python3 componer.py <salida.png>
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

BASE = Path(__file__).resolve().parents[1]
SRC = BASE / "02_assets/entrada/cartel-bad-santa_original.jpg"
FONT = BASE / "02_assets/generados/fuentes/rubik-wet-paint.ttf"
OUT = Path(sys.argv[1])

S = 3  # supermuestreo para bordes limpios
img = Image.open(SRC).convert("RGB")
W, H = img.size
canvas = img.resize((W * S, H * S), Image.LANCZOS).convert("RGBA")

RED = (196, 20, 28)


def spray_text(text, size, center, fill=RED, glow=True, shadow=False):
    font = ImageFont.truetype(str(FONT), size * S)
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    l, t, r, b = d.textbbox((0, 0), text, font=font)
    x = center[0] * S - (r - l) / 2 - l
    y = center[1] * S - (b - t) / 2 - t
    d.text((x, y), text, font=font, fill=fill + (255,))
    alpha = layer.split()[3]
    if shadow:  # sombra oscura para legibilidad sobre la foto
        sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        sh.putalpha(alpha.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(5 * S)).point(lambda v: min(255, v * 1.6)))
        canvas.alpha_composite(sh)
    if glow:  # halo de pintura difuminada, como el spray original
        halo = Image.new("RGBA", canvas.size, fill + (0,))
        halo.putalpha(alpha.filter(ImageFilter.GaussianBlur(6 * S)).point(lambda v: v * 0.55))
        canvas.alpha_composite(halo)
    # textura: oscurecer ligeramente con multiply para integrarlo en la foto
    canvas.alpha_composite(layer)


def traffic_light(cx, top, r, gap):
    """Semáforo vertical: carcasa negra + 3 luces con brillo."""
    pad = int(r * 0.55)
    w = 2 * (r + pad)
    h = 3 * 2 * r + 2 * gap + 2 * pad
    x0, y0 = cx - w // 2, top
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [(x0 + 4) * S, (y0 + 6) * S, (x0 + w + 4) * S, (y0 + h + 6) * S], radius=pad * S, fill=(0, 0, 0, 150))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5 * S)))
    house = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(house)
    hd.rounded_rectangle([x0 * S, y0 * S, (x0 + w) * S, (y0 + h) * S], radius=pad * S,
                         fill=(22, 20, 18, 245), outline=(70, 64, 55, 255), width=2 * S)
    # poste
    hd.rectangle([(cx - 5) * S, (y0 + h) * S, (cx + 5) * S, (y0 + h + 26) * S], fill=(30, 28, 25, 245))
    canvas.alpha_composite(house)

    colors = [(255, 40, 30), (255, 190, 20), (40, 230, 90)]
    for i, c in enumerate(colors):
        cy = y0 + pad + r + i * (2 * r + gap)
        # visera
        vd = ImageDraw.Draw(canvas)
        vd.pieslice([(cx - r - 6) * S, (cy - r - 6) * S, (cx + r + 6) * S, (cy + r + 6) * S],
                    180, 360, fill=(10, 10, 10, 255))
        # brillo exterior
        glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([(cx - r * 2.2) * S, (cy - r * 2.2) * S, (cx + r * 2.2) * S, (cy + r * 2.2) * S],
                                      fill=c + (150,))
        canvas.alpha_composite(glow.filter(ImageFilter.GaussianBlur(r * 0.9 * S)))
        # lente
        lens = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lens)
        ld.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=c + (255,))
        hr = r * 0.45
        ld.ellipse([(cx - hr) * S, (cy - hr - r * 0.15) * S, (cx + hr) * S, (cy + hr - r * 0.15) * S],
                   fill=(255, 255, 230, 170))
        canvas.alpha_composite(lens.filter(ImageFilter.GaussianBlur(r * 0.12 * S)))


# --- composición ---
traffic_light(cx=210, top=300, r=27, gap=12)
spray_text("TRAFFIC LIGHT PARTY", 50, (598, 978), fill=(245, 238, 222), glow=False, shadow=True)

out = canvas.resize((W, H), Image.LANCZOS).convert("RGB")
OUT.parent.mkdir(parents=True, exist_ok=True)
out.save(OUT)
print("ok", OUT)
