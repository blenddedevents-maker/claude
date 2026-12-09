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


FONT_MARKER = BASE / "02_assets/generados/fuentes/permanent-marker.ttf"
DJ_RED = (168, 16, 14)  # rojo medido en los nombres de los DJs


def graffiti_text(lines, size, center, line_h, fill=DJ_RED, seed=3, tracking=0.04):
    """Texto en spray rojo con goteos, imitando la rotulación de los nombres de los DJs."""
    import numpy as np
    rng = np.random.default_rng(seed)
    font = ImageFont.truetype(str(FONT_MARKER), size * S)
    mask = Image.new("L", canvas.size, 0)
    d = ImageDraw.Draw(mask)
    total_h = line_h * (len(lines) - 1)
    for li, text in enumerate(lines):
        widths = [d.textlength(ch, font=font) for ch in text]
        tw = sum(widths) + tracking * size * S * (len(text) - 1)
        x = center[0] * S - tw / 2
        cy = (center[1] - total_h / 2 + li * line_h) * S
        for ch, cw in zip(text, widths):
            ang = rng.uniform(-4, 4)  # cada letra algo torcida, a mano
            g = Image.new("L", (int(cw + size * S), int(size * S * 2)), 0)
            ImageDraw.Draw(g).text((size * S * 0.5, size * S * 0.5), ch, font=font, fill=255, anchor="lm")
            g = g.rotate(ang, resample=Image.BICUBIC)
            mask.paste(255, (int(x - size * S * 0.5), int(cy - size * S * 0.5 - size * S * 0.5 + rng.uniform(-2, 2) * S)), g)
            x += cw + tracking * size * S
    # engordar un poco el trazo (los nombres son más gruesos que el rotulador)
    mask = mask.filter(ImageFilter.MaxFilter(5))  # trazo grueso como los nombres
    # goteos: 1-2 por letra, desde la parte baja de cada trazo (como en los nombres)
    m = np.asarray(mask) > 128
    H_, W_ = m.shape
    dd = ImageDraw.Draw(mask)
    has = m.any(0)
    xs_on = np.nonzero(has)[0]
    # columnas candidatas: el punto más bajo de tinta de cada columna, por línea de texto
    for li in range(len(lines)):
        cy = int((center[1] - total_h / 2 + li * line_h) * S)
        band = m[cy - int(size * S * 0.8): cy + int(size * S * 0.8)]
        cols = np.nonzero(band.any(0))[0]
        if not len(cols):
            continue
        k = int(len(lines[li]) * 1.4)
        for x0 in rng.choice(cols, size=k, replace=False):
            ys = np.nonzero(band[:, x0])[0]
            y0 = ys.max() + cy - int(size * S * 0.8)
            ln = rng.gamma(2.2, size * 0.11) * S
            wd = rng.uniform(1.8, 3.0) * S
            dd.rounded_rectangle([x0 - wd / 2, y0 - wd * 2, x0 + wd / 2, y0 + ln], radius=wd / 2, fill=255)
            dd.ellipse([x0 - wd * 0.75, y0 + ln - wd * 0.75, x0 + wd * 0.75, y0 + ln + wd * 0.75], fill=255)
    # bordes de spray: suavizar + ruido
    soft = mask.filter(ImageFilter.GaussianBlur(1.2 * S))
    arr = np.asarray(soft).astype(np.float32)
    noise = rng.normal(0, 30, arr.shape)
    edge = np.clip((arr + noise - 110) * 3, 0, 255)
    core = Image.fromarray(edge.astype(np.uint8))
    # halo de pulverizado alrededor
    haze = mask.filter(ImageFilter.GaussianBlur(6 * S)).point(lambda v: v * 0.6)
    hl = Image.new("RGBA", canvas.size, fill + (0,)); hl.putalpha(haze)
    canvas.alpha_composite(hl)
    # tinta incrustada en la pared (como BAD SANTA):
    bg0 = np.asarray(img.resize(canvas.size, Image.LANCZOS)).astype(np.float32)  # foto original sin añadidos
    bgray = bg0.mean(-1)
    bblur = np.asarray(Image.fromarray(bgray.astype(np.uint8)).filter(ImageFilter.GaussianBlur(5 * S))).astype(np.float32)
    detail = bgray - bblur  # juntas de azulejo, grietas, pliegues del papel
    tex = np.clip(detail, -6, 60)  # lo muy oscuro (otros grafitis) queda tapado por la pintura
    wide = np.asarray(Image.fromarray(bgray.astype(np.uint8)).filter(ImageFilter.GaussianBlur(25 * S))).astype(np.float32)
    shade = (wide / max(wide.max(), 1))[..., None]  # luz/sombra general de la pared (sin grafitis pequeños)
    # núcleo más oscuro y bordes más claros, como el spray de BAD SANTA
    dens = np.asarray(mask.filter(ImageFilter.GaussianBlur(2.5 * S))).astype(np.float32)[..., None] / 255
    base = np.array(fill, np.float32)
    col = base * (1.12 - 0.3 * dens)
    col = col * (0.62 + 0.5 * shade)  # la sombra de la pared tiñe la pintura
    col += tex[..., None] * np.array([1.0, 0.55, 0.45])  # la textura atraviesa la pintura
    col += rng.normal(0, 7, bgray.shape)[..., None]  # grano de la foto
    alpha = np.asarray(core.filter(ImageFilter.GaussianBlur(0.9 * S))).astype(np.float32) * 0.99
    # pliegues blancos del papel pasan por encima de la pintura
    alpha *= np.clip(1 - np.maximum(detail - 18, 0) / 40, 0.35, 1)
    ink = np.concatenate([np.clip(col, 0, 255), alpha[..., None]], -1)
    layer = Image.fromarray(ink.astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(0.4 * S))  # misma blandura que la foto
    canvas.alpha_composite(layer)

# --- composición ---
traffic_light(cx=210, top=300, r=27, gap=12)
graffiti_text(["TRAFFIC", "LIGHT", "PARTY"], 43, (352, 400), 62, tracking=0.03)

out = canvas.resize((W, H), Image.LANCZOS).convert("RGB")
OUT.parent.mkdir(parents=True, exist_ok=True)
out.save(OUT)
print("ok", OUT)
