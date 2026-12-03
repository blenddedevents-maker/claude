"""Subtítulos estilo BLENDDED: serif blanca en contorno y brillo morado (solo letras).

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
TAM = 38                      # tamaño de letra (pequeño, discreto)
Y_CENTRO = 1310               # ~68 % de alto, fuera de la UI de TikTok/Reels
MORADO_FONDO = (26, 6, 52, 225)
MORADO_BORDE = (138, 70, 255)
LAVANDA = (205, 175, 255)
BLANCO = (255, 255, 255)

# (inicio, fin, texto, palabras destacadas en lavanda)
SUBS = [
    (0.05, 1.35, "Hola buenas, ¿tenéis cubatas?", {"cubatas?"}),
    (3.40, 4.90, "Sí, perdona, ¿qué decías?", {"¿qué", "decías?"}),
    (5.30, 6.40, "Me pones un Jäger Red Bull, porfa", {"Jäger", "Red", "Bull,"}),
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
    """Solo letras: blanco con contorno morado oscuro, sombra y brillo morado."""
    palabras = texto.split(" ")
    esp = font.getlength(" ")
    ancho_txt = sum(font.getlength(p) for p in palabras) + esp * (len(palabras) - 1)
    asc, desc = font.getmetrics()
    margen = 40
    cw, ch = int(ancho_txt) + 2 * margen, asc + desc + 2 * margen

    def capa_texto(color_fn, trazo=0, trazo_col=None, dy=0):
        c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        x = margen
        for p in palabras:
            d.text((x, margen + dy), p, font=font, fill=color_fn(p),
                   stroke_width=trazo, stroke_fill=trazo_col)
            x += font.getlength(p) + esp
        return c

    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    # brillo morado amplio (como el logo)
    halo = capa_texto(lambda p: MORADO_BORDE + (255,), 6, MORADO_BORDE + (255,))
    halo = halo.filter(ImageFilter.GaussianBlur(10))
    halo.putalpha(halo.getchannel("A").point(lambda a: int(a * 0.8)))
    img.alpha_composite(halo)
    # sombra dura para leer sobre la barra blanca
    img.alpha_composite(capa_texto(lambda p: MORADO_FONDO[:3] + (255,), 4, MORADO_FONDO[:3] + (255,), dy=3)
                        .filter(ImageFilter.GaussianBlur(1.5)))
    # contorno morado oscuro + relleno
    img.alpha_composite(capa_texto(
        lambda p: (LAVANDA if p in destacadas else BLANCO) + (255,), 3, MORADO_FONDO[:3] + (255,)))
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

    # Se respeta el vídeo original tal cual (HEVC 10 bits, HDR HLG, bt2020): sin tonemap.
    # Solo los subtítulos se convierten de sRGB a HLG (blanco = 203 nits, el blanco de referencia).
    subs_hlg = ("format=gbrap,zscale=tin=bt709:pin=bt709:min=gbr:t=arib-std-b67:p=bt2020:m=gbr:npl=203,"
                "format=gbrap10le,scale=out_color_matrix=bt2020:out_range=tv,format=yuva444p10le")
    cmd = [
        "ffmpeg", "-v", "error", "-y", "-i", entrada,
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-filter_complex",
        f"[1:v]{subs_hlg}[s];[0:v][s]overlay=0:0:format=yuv420p10,format=yuv420p10le[out]",
        "-map", "[out]", "-map", "0:a", "-c:v", "libx265", "-crf", "14", "-preset", "slow",
        "-x265-params", "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:log-level=error",
        "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc",
        "-tag:v", "hvc1", "-c:a", "copy", "-movflags", "+faststart", salida,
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
