"""Subtítulos estilo BLENDDED: serif blanca en píldora morada oscura con brillo.

Uso: python3 subtitular.py <video_entrada> <video_salida>
Genera los subtítulos fotograma a fotograma (PIL) y los compone con ffmpeg.
"""
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = Path(__file__).parent
FUENTE = AQUI / "fuentes" / "playfair-display-latin-900-normal.ttf"

W, H, FPS = 1080, 1920, 30
TAM = 50                      # tamaño de letra (pequeño, discreto)
Y_CENTRO = 1310               # ~68 % de alto, fuera de la UI de TikTok/Reels
MORADO_FONDO = (26, 6, 52, 225)
MORADO_BORDE = (138, 70, 255)
LAVANDA = (205, 175, 255)
BLANCO = (255, 255, 255)

# (inicio, fin, texto, palabras destacadas en lavanda)
SUBS = [
    (0.05, 1.35, "Hola buenas, ¿tenéis cubatas?", {"cubatas?"}),
    (3.40, 4.90, "Sí, perdona, ¿qué decías?", {"¿qué", "decías?"}),
    (5.40, 6.40, "Me pones dos, porfa", {"porfa"}),
    (6.40, 7.10, "Voy.", {"Voy."}),
]

font = ImageFont.truetype(str(FUENTE), TAM)


def estrella(draw, cx, cy, largo, grosor, color):
    """Destello de 4 puntas como los del logo."""
    for dx, dy in ((1, 0), (0, 1)):
        pts = [
            (cx - dx * largo, cy - dy * largo),
            (cx + dy * grosor, cy + dx * grosor),
            (cx + dx * largo, cy + dy * largo),
            (cx - dy * grosor, cy - dx * grosor),
        ]
        draw.polygon(pts, fill=color)


def pastilla(texto, destacadas):
    """Dibuja un subtítulo completo en un RGBA ajustado a su tamaño."""
    palabras = texto.split(" ")
    esp = font.getlength(" ")
    ancho_txt = sum(font.getlength(p) for p in palabras) + esp * (len(palabras) - 1)
    asc, desc = font.getmetrics()
    pad_x, pad_y, margen = 34, 18, 60
    bw, bh = int(ancho_txt + 2 * pad_x), int(asc + desc + 2 * pad_y - 8)
    cw, ch = bw + 2 * margen, bh + 2 * margen
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    caja = (margen, margen, margen + bw, margen + bh)
    r = bh // 2

    # halo morado exterior
    halo = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(halo).rounded_rectangle(caja, r, fill=MORADO_BORDE + (150,))
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(18)))

    d = ImageDraw.Draw(img)
    d.rounded_rectangle(caja, r, fill=MORADO_FONDO, outline=MORADO_BORDE + (200,), width=2)

    # texto con ligero brillo
    capa = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa)
    x, y = margen + pad_x, margen + pad_y - 6
    for p in palabras:
        col = LAVANDA if p in destacadas else BLANCO
        dc.text((x, y), p, font=font, fill=col + (255,))
        x += font.getlength(p) + esp
    brillo = capa.filter(ImageFilter.GaussianBlur(6))
    brillo.putalpha(brillo.getchannel("A").point(lambda a: a * 0.55))
    img.alpha_composite(brillo)
    img.alpha_composite(capa)

    # destello en la esquina superior derecha
    dest = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dest)
    sx, sy = margen + bw - r * 0.55, margen + 4
    estrella(dd, sx, sy, 26, 3, (150, 190, 255, 255))
    img.alpha_composite(dest.filter(ImageFilter.GaussianBlur(5)))
    estrella(ImageDraw.Draw(img), sx, sy, 20, 2, (255, 255, 255, 255))
    return img


def escala_pop(t):
    """Aparición con rebote (easeOutBack) de 0.8 a 1.0 en 0.2 s."""
    k = min(1.0, t / 0.2)
    c1 = 1.9
    e = 1 + (c1 + 1) * (k - 1) ** 3 + c1 * (k - 1) ** 2
    return 0.8 + 0.2 * e


def main(entrada, salida):
    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", entrada]).decode())
    n = int(round(dur * FPS))
    pastillas = [pastilla(t, d) for _, _, t, d in SUBS]

    tonemap = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
               "tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
    cmd = [
        "ffmpeg", "-v", "error", "-y", "-i", entrada,
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-filter_complex", f"[0:v]{tonemap}[v];[v][1:v]overlay=0:0:format=auto,format=yuv420p[out]",
        "-map", "[out]", "-map", "0:a", "-c:v", "libx264", "-crf", "17", "-preset", "slow",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", salida,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    vacio = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i in range(n):
        t = i / FPS
        lienzo = vacio
        for (ini, fin, _, _), base in zip(SUBS, pastillas):
            if ini <= t < fin:
                dt = t - ini
                s = escala_pop(dt)
                alfa = min(1.0, dt / 0.08, (fin - t) / 0.08)
                img = base.resize((int(base.width * s), int(base.height * s)), Image.LANCZOS)
                if alfa < 1:
                    img.putalpha(img.getchannel("A").point(lambda a: int(a * alfa)))
                lienzo = vacio.copy()
                lienzo.alpha_composite(img, ((W - img.width) // 2, Y_CENTRO - img.height // 2))
        proc.stdin.write(lienzo.tobytes())
    proc.stdin.close()
    sys.exit(proc.wait())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
