"""Efectos retro para la foto del concierto.
Uso: python3 efecto_retro.py <entrada.jpg> <carpeta_salida> <version>
Genera tres variantes: pelicula-70s, vhs-90s y polaroid.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

rng = np.random.default_rng(42)


def load(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255.0


def save(arr, path, quality=92):
    Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(path, quality=quality)


def curve(x, pts):
    xs, ys = zip(*pts)
    return np.interp(x, xs, ys)


def vignette(h, w, strength=0.55, power=2.2):
    y, x = np.ogrid[-1:1:h * 1j, -1:1:w * 1j]
    d = np.sqrt((x * 0.9) ** 2 + (y * 0.7) ** 2)
    return (1 - strength * np.clip(d, 0, 1.4) ** power)[..., None]


def grain(h, w, amount, size=1.6):
    n = rng.normal(0, 1, (int(h / size), int(w / size))).astype(np.float32)
    n = np.asarray(Image.fromarray(n, mode="F").resize((w, h), Image.BILINEAR))
    return n[..., None] * amount


def pelicula_70s(img, claridad=0.0, vig=0.5):
    h, w, _ = img.shape
    # claridad > 0 levanta sombras y medios tonos (gamma) antes de las curvas
    if claridad:
        img = img ** (1 / (1 + claridad))
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    # Curvas: negros lavados, tonos calidos, sombras algo verdosas
    r = curve(r, [(0, 0.10), (0.5, 0.56), (1, 0.97)])
    g = curve(g, [(0, 0.09), (0.5, 0.50), (1, 0.92)])
    b = curve(b, [(0, 0.12), (0.5, 0.40), (1, 0.78)])
    out = np.stack([r, g, b], -1)
    # Desaturar un poco
    lum = out.mean(-1, keepdims=True)
    out = lum + (out - lum) * 0.78
    # Halation: brillo suave anaranjado alrededor de las luces
    hi = np.clip((img.mean(-1) - 0.6) / 0.4, 0, 1)
    glow = np.asarray(Image.fromarray((hi * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w / 60))) / 255.0
    out += glow[..., None] * np.array([0.35, 0.15, 0.03]) * 0.6
    # Fuga de luz en la esquina superior derecha
    y, x = np.ogrid[0:h, 0:w]
    leak = np.exp(-(((x - w * 1.05) / (w * 0.45)) ** 2 + ((y - h * 0.08) / (h * 0.3)) ** 2))
    out = 1 - (1 - out) * (1 - leak[..., None] * np.array([0.85, 0.35, 0.10]) * 0.55)
    out *= vignette(h, w, vig)
    out += grain(h, w, 0.045)
    return out


def vhs_90s(img):
    h, w, _ = img.shape
    # Baja resolucion horizontal (suavizado tipo cinta)
    small = Image.fromarray((img * 255).astype(np.uint8)).resize((w // 3, h // 2), Image.BILINEAR)
    img = np.asarray(small.resize((w, h), Image.BILINEAR)).astype(np.float32) / 255.0
    # Aberracion cromatica
    s = max(4, w // 220)
    out = img.copy()
    out[..., 0] = np.roll(img[..., 0], s, axis=1)
    out[..., 2] = np.roll(img[..., 2], -s, axis=1)
    # Color: contraste suave, tinte magenta/cian, saturacion alta
    lum = out.mean(-1, keepdims=True)
    out = lum + (out - lum) * 1.25
    out = curve(out, [(0, 0.06), (0.5, 0.5), (1, 0.95)])
    out *= np.array([1.04, 0.96, 1.06])
    # Lineas de escaneo
    lines = (np.arange(h) % 4 < 2).astype(np.float32) * 0.10
    out *= (1 - lines)[:, None, None]
    # Bandas de ruido horizontal (tracking)
    for _ in range(5):
        y0 = rng.integers(0, h - 20)
        hh = rng.integers(3, 14)
        out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], rng.integers(-25, 25), axis=1) + 0.08
    out *= vignette(h, w, 0.4)
    out += grain(h, w, 0.035, size=1.0)
    # Texto OSD
    pil = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(pil)
    font = load_font(int(w / 16))
    for txt, pos in [("PLAY ▶", (w * 0.06, h * 0.04)), ("SP", (w * 0.84, h * 0.04)),
                     ("12:47 AM", (w * 0.06, h * 0.90)), ("DIC.15 1996", (w * 0.50, h * 0.90))]:
        d.text((pos[0] + 3, pos[1] + 3), txt, font=font, fill=(20, 20, 20))
        d.text(pos, txt, font=font, fill=(240, 240, 235))
    return np.asarray(pil).astype(np.float32) / 255.0


def polaroid(img):
    h, w, _ = img.shape
    out = pelicula_70s(img)
    # Tonos mas palidos y frios en sombras, tipico de instantanea
    out = curve(out, [(0, 0.14), (0.5, 0.55), (1, 0.95)])
    out[..., 2] = out[..., 2] * 0.92 + 0.05
    photo = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
    side = int(w * 0.06)
    bottom = int(h * 0.16)
    frame = Image.new("RGB", (w + 2 * side, h + side + bottom), (244, 240, 230))
    # Papel con textura leve
    paper = np.asarray(frame).astype(np.float32) + rng.normal(0, 3, (frame.height, frame.width, 1))
    frame = Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8))
    frame.paste(photo, (side, side))
    return np.asarray(frame).astype(np.float32) / 255.0


def load_font(size):
    for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"]:
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default(size)


if __name__ == "__main__":
    src, dst, ver = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
    img = load(src)
    for name, fn in [("pelicula-70s", pelicula_70s), ("vhs-90s", vhs_90s), ("polaroid", polaroid)]:
        save(fn(img), dst / f"foto-retro_{name}_{ver}.jpg")
        print("ok", name)
