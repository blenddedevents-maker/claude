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


def traffic_light(cx, top, r, gap, aged=True, seed=7):
    """Semáforo vertical: carcasa + 3 luces. Con aged=True se envejece como el cartel."""
    import numpy as np
    rng = np.random.default_rng(seed)
    L = Image.new("RGBA", canvas.size, (0, 0, 0, 0))  # capa propia del semáforo
    pad = int(r * 0.55)
    w = 2 * (r + pad)
    h = 3 * 2 * r + 2 * gap + 2 * pad
    x0, y0 = cx - w // 2, top
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [(x0 + 3) * S, (y0 + 4) * S, (x0 + w + 3) * S, (y0 + h + 4) * S], radius=pad * S, fill=(0, 0, 0, 90))
    L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4 * S)))
    hd = ImageDraw.Draw(L)
    hd.rounded_rectangle([x0 * S, y0 * S, (x0 + w) * S, (y0 + h) * S], radius=pad * S,
                         fill=(24, 22, 19, 255), outline=(78, 70, 55, 255), width=2 * S)
    hd.rectangle([(cx - 5) * S, (y0 + h) * S, (cx + 5) * S, (y0 + h + 26) * S], fill=(42, 39, 33, 255))

    colors = [(225, 45, 35), (235, 175, 35), (60, 200, 95)]
    for i, c in enumerate(colors):
        cy = y0 + pad + r + i * (2 * r + gap)
        ImageDraw.Draw(L).pieslice([(cx - r - 6) * S, (cy - r - 6) * S, (cx + r + 6) * S, (cy + r + 6) * S],
                                   180, 360, fill=(18, 17, 15, 255))
        glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([(cx - r * 1.9) * S, (cy - r * 1.9) * S, (cx + r * 1.9) * S, (cy + r * 1.9) * S],
                                      fill=c + (95,))
        L.alpha_composite(glow.filter(ImageFilter.GaussianBlur(r * 0.8 * S)))
        lens = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lens)
        ld.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=c + (255,))
        hr = r * 0.4
        hl = Image.new("RGBA", canvas.size, (0, 0, 0, 0))  # reflejo en capa aparte (mezcla, no reemplaza)
        ImageDraw.Draw(hl).ellipse([(cx - hr) * S, (cy - hr - r * 0.2) * S, (cx + hr) * S, (cy + hr - r * 0.2) * S],
                                   fill=(255, 240, 200, 70))
        lens.alpha_composite(hl.filter(ImageFilter.GaussianBlur(r * 0.25 * S)))
        L.alpha_composite(lens.filter(ImageFilter.GaussianBlur(r * 0.12 * S)))

    if not aged:
        canvas.alpha_composite(L)
        return

    # --- envejecido: trabajar solo en la zona del semáforo ---
    m = 30
    box = ((x0 - m) * S, (y0 - m) * S, (x0 + w + m) * S, (y0 + h + 26 + m) * S)
    crop = np.asarray(L.crop(box)).astype(np.float32)
    rgb, a = crop[..., :3], crop[..., 3:] / 255.0
    bg = np.asarray(canvas.crop(box).convert("RGB")).astype(np.float32)

    # 1) desaturar + virar a sepia (tono del papel amarillento)
    gray = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    sepia = np.stack([gray * 1.07 + 18, gray * 0.95 + 10, gray * 0.72], -1)
    rgb = rgb * 0.68 + sepia * 0.32
    # 2) contraste apagado (tinta vieja): levantar negros, bajar blancos
    rgb = 10 + rgb * 0.9
    # 3) textura del cartel por encima: pliegues, grietas y manchas del original
    bgray = bg.mean(-1)
    blur = np.asarray(Image.fromarray(bgray.astype(np.uint8)).filter(ImageFilter.GaussianBlur(6 * S))).astype(np.float32)
    rgb += ((bgray - blur) * 0.9)[..., None]
    rgb *= (0.8 + 0.2 * (bgray / 255.0))[..., None]  # multiplicado suave con el papel
    # 4) grano de impresión
    hh, ww = gray.shape
    grain = rng.normal(0, 10, (hh // S + 1, ww // S + 1)).repeat(S, 0).repeat(S, 1)[:hh, :ww]
    rgb += grain[..., None]
    # 5) desconchones / desgaste: manchas donde la tinta se ha ido
    n = rng.random((hh // (4 * S) + 1, ww // (4 * S) + 1)).astype(np.float32)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((ww, hh), Image.BICUBIC)).astype(np.float32) / 255
    fine = rng.random((hh // S + 1, ww // S + 1)).repeat(S, 0).repeat(S, 1)[:hh, :ww]
    wear = np.clip((n - 0.8) * 6, 0, 1) * 0.8 + (fine > 0.975) * 0.5
    a = a * (1 - np.clip(wear, 0, 1)[..., None]) * 0.97
    # 6) borde ligeramente blando, como impresión offset vieja
    out = np.concatenate([np.clip(rgb, 0, 255), a * 255], -1).astype(np.uint8)
    tile = Image.fromarray(out, "RGBA").filter(ImageFilter.GaussianBlur(0.5 * S))
    full = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    full.paste(tile, box[:2])
    canvas.alpha_composite(full)


# --- composición ---
traffic_light(cx=210, top=300, r=27, gap=12)
spray_text("TRAFFIC LIGHT PARTY", 50, (598, 978), fill=(245, 238, 222), glow=False, shadow=True)

out = canvas.resize((W, H), Image.LANCZOS).convert("RGB")
OUT.parent.mkdir(parents=True, exist_ok=True)
out.save(OUT)
print("ok", OUT)
