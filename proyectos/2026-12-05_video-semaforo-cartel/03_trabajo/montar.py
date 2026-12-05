"""Montaje promo BLENDDED · Semáforo (Traffic Light Party).

Uso: python3 montar.py <video_entrada> <cartel.jpg> <video_salida>

- Mantiene el vídeo como el original: HEVC 10 bits HDR HLG bt2020 (se trabaja en RGB 16 bits).
- Zooms suaves por plano + "punch-in" en palabras clave + transición zoom-blur en los cortes.
- Temblor al caer el chico; luego difuminado, tinte morado y aparece el cartel.
- Subtítulos iguales que el vídeo anterior (Montserrat Black, mayúsculas, palabra clave en morado).
"""
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = Path(__file__).parent
FUENTE = AQUI / "fuentes" / "montserrat-latin-900-normal.ttf"

W, H, FPS = 1080, 1920, 30
DUR_ORIG = 16.8
DUR_CARTEL = 3.7                      # cola con el cartel
DUR_TOTAL = DUR_ORIG + DUR_CARTEL

# ---------- subtítulos (mismo estilo que 2026-12-03_subtitulos-video-risa v06) ----------
TAM, Y_CENTRO = 40, 1310
MORADO = (165, 95, 255)
OSCURO = (14, 4, 26)
BLANCO = (255, 255, 255)

SUBS = [
    (0.00, 1.55, "¿Os acordáis de dónde estábamos?", {"estábamos?"}),
    (1.85, 3.24, "El 23 de diciembre,", {"23", "diciembre,"}),
    (3.26, 4.70, "BLENDDED vuelve a casa", {"BLENDDED"}),
    (6.02, 7.76, "Llega la fiesta más navideña", {"navideña"}),
    (7.78, 9.12, "y más peligrosa del año,", {"peligrosa"}),
    (9.14, 10.70, "la Traffic Light Party", {"Traffic", "Light", "Party"}),
    (10.78, 12.00, "¿Y por qué se llama así?", {"así?"}),
    (12.40, 13.48, "Os lo contamos", {"contamos"}),
    (13.50, 14.50, "en el próximo vídeo", {"próximo", "vídeo"}),
]

# ---------- cámara ----------
CORTES = [2.033, 6.267, 10.933]       # transiciones zoom-blur
PLANOS = [0.0, 2.033, 6.267, 10.933, 14.25, DUR_ORIG]
PUNCHES = [2.36, 3.28, 8.14, 9.46, 13.58]   # "23", "BLENDDED", "peligrosa", "Traffic", "próximo"
IMPACTO = 15.95                        # el chico toca el suelo
BLUR_INI = 16.15                       # empieza el difuminado
CARTEL_INI = 16.55                     # aparece el cartel


def ease_out_back(k, c1=1.7):
    k = min(max(k, 0.0), 1.0)
    return 1 + (c1 + 1) * (k - 1) ** 3 + c1 * (k - 1) ** 2


def ease_out(k):
    k = min(max(k, 0.0), 1.0)
    return 1 - (1 - k) ** 3


def pastilla(texto, destacadas):
    font = ImageFont.truetype(str(FUENTE), TAM)
    palabras = [w.upper() for w in texto.split(" ")]
    destacadas = {d.upper() for d in destacadas}
    esp = font.getlength(" ")
    ancho = sum(font.getlength(p) for p in palabras) + esp * (len(palabras) - 1)
    asc, desc = font.getmetrics()
    m = 40
    cw, ch = int(ancho) + 2 * m, asc + desc + 2 * m

    def capa(color_fn, trazo, trazo_col, dy=0):
        c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        x = m
        for p in palabras:
            d.text((x, m + dy), p, font=font, fill=color_fn(p), stroke_width=trazo, stroke_fill=trazo_col)
            x += font.getlength(p) + esp
        return c

    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    img.alpha_composite(capa(lambda p: OSCURO + (230,), 4, OSCURO + (230,), dy=5))
    img.alpha_composite(capa(lambda p: (MORADO if p in destacadas else BLANCO) + (255,), 4, OSCURO + (255,)))
    return img


def cartel_con_brillo(ruta, ancho=900):
    """Cartel con esquinas redondeadas, halo morado y sombra; RGBA sRGB."""
    c = Image.open(ruta).convert("RGBA")
    alto = round(c.height * ancho / c.width)
    c = c.resize((ancho, alto), Image.LANCZOS)
    mask = Image.new("L", c.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, ancho - 1, alto - 1), 22, fill=255)
    c.putalpha(mask)
    m = 120
    lienzo = Image.new("RGBA", (ancho + 2 * m, alto + 2 * m), (0, 0, 0, 0))
    halo = Image.new("RGBA", lienzo.size, (0, 0, 0, 0))
    ImageDraw.Draw(halo).rounded_rectangle((m - 6, m - 6, m + ancho + 6, m + alto + 6), 30,
                                           fill=(150, 70, 255, 230))
    lienzo.alpha_composite(halo.filter(ImageFilter.GaussianBlur(45)))
    lienzo.alpha_composite(c, (m, m))
    return lienzo


def a_hlg(img_rgba, tmp):
    """sRGB/bt709 RGBA (PIL) -> float32 RGBA en HLG/bt2020 (blanco SDR = 203 nits)."""
    ent, sal = Path(tmp) / "in.png", Path(tmp) / "out.png"
    img_rgba.save(ent)
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(ent), "-vf",
        "format=gbrap,zscale=tin=bt709:pin=bt709:min=gbr:t=arib-std-b67:p=bt2020:m=gbr:npl=203,format=rgba64be",
        "-frames:v", "1", str(sal)], check=True)
    arr = cv2.imread(str(sal), cv2.IMREAD_UNCHANGED)          # BGRA uint16
    arr = cv2.cvtColor(arr, cv2.COLOR_BGRA2RGBA).astype(np.float32) / 65535.0
    # alfa original (sin tocar por la conversión de color)
    arr[..., 3] = np.asarray(img_rgba)[..., 3].astype(np.float32) / 255.0
    return arr


def componer(fondo, capa, cx, cy, escala=1.0, opacidad=1.0):
    if escala != 1.0:
        capa = cv2.resize(capa, None, fx=escala, fy=escala, interpolation=cv2.INTER_LINEAR)
    h, w = capa.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb:
        return
    trozo = capa[ya - y0:yb - y0, xa - x0:xb - x0]
    a = trozo[..., 3:4] * opacidad
    zona = fondo[ya:yb, xa:xb]
    zona[:] = trozo[..., :3] * a + zona * (1 - a)


def zoom(frame, z, dx=0.0, dy=0.0):
    M = np.float32([[z, 0, (1 - z) * W / 2 + dx], [0, z, (1 - z) * H / 2 + dy]])
    return cv2.warpAffine(frame, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def camara(t):
    """Devuelve (zoom, dx, dy, fuerza_zoom_blur)."""
    z = 1.0
    for a, b in zip(PLANOS, PLANOS[1:]):
        if a <= t < b:
            z *= 1.0 + 0.06 * (t - a) / (b - a)          # empuje lento por plano
    for p in PUNCHES:                                    # ampliación en palabra clave
        d = t - p
        if 0 <= d < 1.1:
            z *= 1.0 + 0.10 * (ease_out(d / 0.12) if d < 0.12 else max(0.0, 1 - (d - 0.12) / 0.98) ** 2)
    blur = 0.0
    for c in CORTES:                                     # transición zoom-blur
        d = t - c
        if -0.13 <= d <= 0.13:
            k = 1 - abs(d) / 0.13
            z *= 1.0 + 0.22 * k
            blur = max(blur, k)
    dx = dy = 0.0
    d = t - IMPACTO                                      # temblor al caer
    if 0 <= d < 0.35:
        amp = 26 * (1 - d / 0.35)
        dx = amp * math.sin(d * 95)
        dy = amp * math.cos(d * 70)
        z *= 1.0 + 0.07 * (1 - d / 0.35)
    if t >= BLUR_INI:                                    # empuje lento durante el cartel
        z *= 1.0 + 0.05 * min(1.0, (t - BLUR_INI) / DUR_CARTEL)
    return z, dx, dy, blur


def main(entrada, cartel, salida):
    with tempfile.TemporaryDirectory() as tmp:
        subs = [(a, b, a_hlg(pastilla(txt, d), tmp)) for a, b, txt, d in SUBS]
        poster = a_hlg(cartel_con_brillo(cartel), tmp)
        morado_hlg = a_hlg(Image.new("RGBA", (1, 1), (40, 8, 80, 255)), tmp)[0, 0, :3]

    lector = subprocess.Popen([
        "ffmpeg", "-v", "error", "-i", entrada, "-vf",
        "scale=in_color_matrix=bt2020:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int,format=rgb48le",
        "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    escritor = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}", "-r", str(FPS),
        "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "rgb", "-i", "-",
        "-vf", "scale=in_range=pc:out_color_matrix=bt2020:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p10le",
        "-c:v", "libx265", "-crf", "14", "-preset", "slow",
        "-x265-params", "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:log-level=error",
        "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc",
        "-tag:v", "hvc1", "-an", salida], stdin=subprocess.PIPE)

    tam = W * H * 3 * 2
    ultimo = None
    for i in range(int(round(DUR_TOTAL * FPS))):
        t = i / FPS
        crudo = lector.stdout.read(tam) if t < DUR_ORIG else b""
        if len(crudo) == tam:
            ultimo = np.frombuffer(crudo, np.uint16).reshape(H, W, 3).astype(np.float32) / 65535.0
        f = ultimo

        z, dx, dy, zb = camara(t)
        if zb > 0.02:                                    # zoom blur: media de varias escalas
            n = 7
            f = sum(zoom(f, z * (1 + 0.10 * zb * j / (n - 1)), dx, dy) for j in range(n)) / n
            f = f * (1 + 0.12 * zb)
        else:
            f = zoom(f, z, dx, dy)

        if t >= BLUR_INI:                                # difuminado + tinte morado
            k = ease_out((t - BLUR_INI) / 0.7)
            sigma = 1 + 34 * k
            f = cv2.GaussianBlur(f, (0, 0), sigma)
            f = f * (1 - 0.45 * k) + morado_hlg * (0.30 * k)

        for a, b, img in subs:                           # subtítulos
            if a <= t < b and t < BLUR_INI:
                dt = t - a
                s = 0.8 + 0.2 * ease_out_back(dt / 0.2, 1.9)
                op = min(1.0, dt / 0.08, (b - t) / 0.08)
                componer(f, img, W / 2, Y_CENTRO, s, op)

        if t >= CARTEL_INI:                              # cartel
            d = t - CARTEL_INI
            s = (0.55 + 0.45 * ease_out_back(d / 0.45, 1.4)) * (1 + 0.035 * d / DUR_CARTEL)
            componer(f, poster, W / 2, H / 2 - 20, s, min(1.0, d / 0.2))
            if d < 0.12:                                 # destello al aparecer
                f = f + (1 - d / 0.12) * 0.18

        escritor.stdin.write((np.clip(f, 0, 1) * 65535).astype(np.uint16).tobytes())

    lector.stdout.close()
    lector.wait()
    escritor.stdin.close()
    sys.exit(escritor.wait())


if __name__ == "__main__":
    main(*sys.argv[1:4])
