"""Compone el cartel del oso con título TRAFFIC LIGHT PARTY y detalles del cartel lila."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

sys.path.insert(0, 'proyectos/2026-12-07_cartel-traffic-light/03_trabajo')
from gorro_real import gorro_realista
BASE = 'proyectos/2026-12-07_cartel-traffic-light/'
OUT = sys.argv[1]
ANTON = BASE + '03_trabajo/fuentes/anton.ttf'
BEBAS = BASE + '03_trabajo/fuentes/bebas-neue.ttf'
INTER_BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'

# parámetros de maquetación
GORRO_ANCHO, GORRO_ANG, GORRO_X, GORRO_Y, GORRO_ALTO = 400, -8, 352, 318, 0.68
ESCALA, ESC_DEST_BOT = 0.88, 1182

oso = Image.open(BASE + '02_assets/entrada/cartel-oso_original.png').convert('RGB')
lila = Image.open(BASE + '02_assets/entrada/cartel-lila_referencia.png').convert('RGB')
W, H = oso.size

# ---------- 1. fondo crema limpio (degradado radial como el original) ----------
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.45) / (H / 2)) ** 2)
c_in, c_out = np.array([249, 244, 243.]), np.array([240, 235, 232.])
t = np.clip(r / 1.4, 0, 1)[..., None]
fondo = Image.fromarray((c_in * (1 - t) + c_out * t).astype(np.uint8))
noise = Image.effect_noise((W, H), 6).convert('RGB')
fondo = ImageChops.add(fondo, noise, scale=1.0, offset=-128) if False else fondo

lienzo = oso.copy()
# borrar cabecera (logo, SEMÁFORO, fecha) y pie (DJs, Frenesí)
mask = Image.new('L', (W, H), 0)
md = ImageDraw.Draw(mask)
md.rectangle((0, 0, W, 326), fill=255)
md.rectangle((0, 1182, W, H), fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(3))
# proteger el semáforo central que asoma desde y~333
lienzo = Image.composite(fondo, lienzo, mask)

# ---------- 1b. teñir el fondo de lila (solo el fondo conectado con los bordes) ----------
from scipy import ndimage
arr = np.asarray(lienzo).astype(float)
crema = np.array([246, 241, 239.])
dist = np.abs(arr - crema).max(axis=2)
sat = arr.max(axis=2) - arr.min(axis=2)
cand = (dist < 40) & (sat < 22)
lab, _ = ndimage.label(cand)
borde_ids = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
borde_ids = borde_ids[borde_ids > 0]
mfondo = np.isin(lab, borde_ids).astype(float)
mfondo = ndimage.gaussian_filter(mfondo, 1.2)[..., None]
LILA_FONDO = np.array([232, 220, 250.])
teñido = arr * (LILA_FONDO / crema)
arr = arr * (1 - mfondo) + teñido * mfondo
lienzo = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

# ---------- 1c. gorro de Navidad realista sobre la cabeza del oso ----------
capa_gorro, sombra_gorro, m_orejas = gorro_realista(oso, W, H)
arr = np.asarray(lienzo.convert('RGB')).astype(float)
arr *= (1 - sombra_gorro * np.array([1.0, 1.05, 1.1]))[..., None].squeeze()[..., None] if False else (1 - sombra_gorro)[..., None]
original = arr.copy()
lienzo = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
lienzo.alpha_composite(capa_gorro)
# orejas por delante del gorro
o = np.asarray(lienzo.convert('RGB')).astype(float)
orig_rgb = np.asarray(oso).astype(float)
o = orig_rgb * m_orejas[..., None] + o * (1 - m_orejas[..., None])
lienzo = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).convert('RGBA')

# ---------- 1d. reducir la escena (oso+semáforos+portátil) para dejar sitio a BAD SANTA ----------
fondo_lila = Image.fromarray(np.clip(np.asarray(fondo).astype(float) * (LILA_FONDO / crema), 0, 255).astype(np.uint8)).convert('RGBA')
ESC_TOP, ESC_BOT = 326, 1182
escena = lienzo.crop((0, ESC_TOP, W, ESC_BOT))
ew, eh = int(W * ESCALA), int((ESC_BOT - ESC_TOP) * ESCALA)
escena = escena.resize((ew, eh), Image.LANCZOS)
m_esc = Image.new('L', (ew, eh), 0)
ImageDraw.Draw(m_esc).rectangle((14, 6, ew - 15, eh - 7), fill=255)
m_esc = m_esc.filter(ImageFilter.GaussianBlur(5))
lienzo = fondo_lila.copy()
lienzo.paste(escena, ((W - ew) // 2, ESC_DEST_BOT - eh), m_esc)

# ---------- 1e. copos de nieve: puntitos blancos redondos, medio opacos ----------
rng_n = np.random.default_rng(23)
nieve = Image.new('RGBA', (W, H), (0, 0, 0, 0))
dn = ImageDraw.Draw(nieve)
for _ in range(260):
    x, y = rng_n.uniform(0, W), rng_n.uniform(0, H)
    r = rng_n.choice([2.2, 2.8, 3.4, 4.2, 5.2], p=[0.25, 0.3, 0.22, 0.15, 0.08])
    a_ = int(rng_n.uniform(70, 160))
    dn.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, a_))
nieve = nieve.filter(ImageFilter.GaussianBlur(0.9))
lienzo.alpha_composite(nieve)

# ---------- 2. logo cromado BLENDDED extraído del cartel lila ----------
crop = lila.crop((0, 300, 1080, 640))
a = np.asarray(crop).astype(float)
R, G, B = a[..., 0], a[..., 1], a[..., 2]
L = 0.3 * R + 0.59 * G + 0.11 * B
alpha_letras = np.clip((L - 135) / 55, 0, 1)
magenta = np.clip(((R + B) / 2 - 150) / 50, 0, 1) * (B > 150) * (G < R)
alpha = np.maximum(alpha_letras, magenta * 0.95)
# quitar los LEDs del semáforo de fondo (debajo de las letras, salvo el destello de la N)
yy2, xx2 = np.mgrid[0:alpha.shape[0], 0:alpha.shape[1]]
alpha[(yy2 > 252) & ~((xx2 > 530) & (xx2 < 620))] = 0
alpha[(yy2 < 60) & ~((xx2 > 530) & (xx2 < 620)) & ~((xx2 > 60) & (xx2 < 130))] = 0
alpha[(R > B + 15) & (R > 120)] = 0  # restos rojos del semáforo de fondo
# incluir el biselado oscuro del contorno: dilatar la máscara de letras unos píxeles
nucleo = Image.fromarray((alpha * 255).astype(np.uint8))
borde_raw = nucleo.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1))
rojo = Image.fromarray(((R > B + 15) & (R > 120)).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5))
borde = ImageChops.subtract(borde_raw, rojo)
alpha_img = ImageChops.lighter(nucleo, borde)
logo = crop.convert('RGBA')
logo.putalpha(alpha_img)
logo = logo.crop(logo.getbbox())

# sin fondo: solo letras + destellos, con halo lila suave para que lean sobre el crema
lw = 430
logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
# matizar: plateado con un toque lavanda, un pelín menos brillante y menos contraste
la = logo.split()[3]
rgb = np.asarray(logo.convert('RGB')).astype(float)
lav = np.array([214, 200, 240.])
rgb = rgb * 0.80 + lav * 0.20          # tinte lavanda
rgb = (rgb - 128) * 0.92 + 128 - 6     # algo menos de contraste y brillo
logo = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert('RGBA')
logo.putalpha(la)
halo = Image.new('RGBA', logo.size, (120, 80, 190, 255))
halo.putalpha(logo.split()[3].point(lambda v: int(v * 0.40)))
pad = 30
capa_halo = Image.new('RGBA', (logo.width + pad * 2, logo.height + pad * 2), (0, 0, 0, 0))
capa_halo.alpha_composite(halo, (pad, pad + 3))
capa_halo = capa_halo.filter(ImageFilter.GaussianBlur(6))
lienzo = lienzo.convert('RGBA')
px, py = (W - logo.width) // 2, 22
lienzo.alpha_composite(capa_halo, (px - pad, py - pad))
lienzo.alpha_composite(logo, (px, py))

# ---------- utilidades de texto estilo cartel lila ----------
LILA = (196, 176, 235)
LILA_OSC = (110, 70, 200)
VERDE = (28, 52, 40)
VERDE_SOMBRA = (166, 203, 170)

def motas(img, densidad=0.010, color=(40, 30, 60)):
    """Motas de tinta tipo serigrafía (como el texto del cartel lila)."""
    rng = np.random.default_rng(7)
    d = ImageDraw.Draw(img)
    w, h = img.size
    for _ in range(int(w * h * densidad / 10)):
        x, y = rng.integers(0, w), rng.integers(0, h)
        rr = rng.choice([0.6, 0.9, 1.3])
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=color + (255,))
    return img

def texto_capa(txt, font, fill, size_box=None, track=0):
    bb = font.getbbox(txt)
    w = bb[2] - bb[0] + track * (len(txt) - 1) + 4
    h = bb[3] + 6
    capa = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    x = -bb[0] + 2
    for ch in txt:
        d.text((x, 0), ch, font=font, fill=fill)
        x += font.getlength(ch) + track
    return capa.crop(capa.getbbox())

def texto_motas(txt, font, fill, track=0, densidad=0.010, color_mota=(40, 30, 60)):
    capa = texto_capa(txt, font, fill, track=track)
    m = capa.split()[3]
    textura = motas(Image.new('RGBA', capa.size, fill + (255,)), densidad, color_mota)
    textura.putalpha(m)
    return textura

def etiqueta(txt, font, bg, fg, pad=(14, 6), angulo=0):
    capa = texto_capa(txt, font, fg)
    w, h = capa.width + pad[0] * 2, capa.height + pad[1] * 2
    e = Image.new('RGBA', (w, h), bg + (255,))
    e.alpha_composite(capa, (pad[0], pad[1]))
    return e.rotate(angulo, resample=Image.BICUBIC, expand=True)

def pegar_centro(img, capa, cx, y):
    img.alpha_composite(capa, (int(cx - capa.width / 2), int(y)))

# ---------- 3a. BAD SANTA grande (como el ejemplo) ----------
f_bad = ImageFont.truetype(INTER_BLACK, 160)
bad = texto_capa('BAD SANTA', f_bad, (34, 20, 62), track=2)
bad_w = 800
bad = bad.resize((bad_w, int(bad.height * bad_w / bad.width)), Image.LANCZOS)
lienzo.alpha_composite(bad, ((W - bad_w) // 2, 142))
bad_bottom = 142 + bad.height

# ---------- 3. título TRAFFIC LIGHT PARTY ----------
f_tit = ImageFont.truetype(ANTON, 150)
COLORES_TIT = [('TRAFFIC', (34, 168, 84)), ('LIGHT', (247, 150, 20)), ('PARTY', (228, 40, 58))]
SOMBRA_TIT = (58, 30, 92)
palabras = [texto_motas(w, f_tit, c, track=2, densidad=0.006, color_mota=(240, 236, 245)) for w, c in COLORES_TIT]
esp = 34
ancho = sum(p.width for p in palabras) + esp * (len(palabras) - 1)
alto = max(p.height for p in palabras)
tit = Image.new('RGBA', (ancho, alto), (0, 0, 0, 0))
x = 0
for p in palabras:
    tit.alpha_composite(p, (x, alto - p.height))
    x += p.width + esp
tw = 780
tit = tit.resize((tw, int(tit.height * tw / tit.width)), Image.LANCZOS)
sh = Image.new('RGBA', tit.size, SOMBRA_TIT + (255,))
sh.putalpha(tit.split()[3])
ty = bad_bottom + 20
lienzo.alpha_composite(sh, ((W - tw) // 2 + 6, ty + 6))
lienzo.alpha_composite(tit, ((W - tw) // 2, ty))
tit_bottom = ty + tit.height

# ---------- 4. etiquetas tipo cartel lila ----------
f_tag = ImageFont.truetype(ANTON, 30)
tags = [
    etiqueta('MIÉRCOLES 00:00H', f_tag, (255, 255, 255), (20, 16, 28), angulo=-1.5),
    etiqueta('FRENESÍ CLUB', f_tag, (122, 63, 242), (255, 255, 255), angulo=1),
    etiqueta('VINARÒS', f_tag, (240, 50, 80), (255, 255, 255), angulo=-1),
    etiqueta('+16', f_tag, (20, 16, 28), (255, 255, 255), angulo=1.5),
]
gap = 14
total = sum(t.width for t in tags) + gap * (len(tags) - 1)
x = (W - total) // 2
for t in tags:
    lienzo.alpha_composite(t, (x, tit_bottom + 22))
    x += t.width + gap

# ---------- 5. pie: fecha grande + DJs + entradas ----------
f_fecha = ImageFont.truetype(ANTON, 140)
fecha = texto_motas('23.12', f_fecha, LILA_OSC, track=0, densidad=0.014, color_mota=(240, 236, 245))
fh = 118
fecha = fecha.resize((int(fecha.width * fh / fecha.height), fh), Image.LANCZOS)
fx, fy = 70, 1200
lienzo.alpha_composite(fecha, (fx, fy))

f_dj = ImageFont.truetype(ANTON, 34)
dj = texto_capa('MARC PADILLA / SERGI MORA / ALEX GIMÉNEZ', f_dj, (20, 16, 28))
dx = fx + fecha.width + 34
lienzo.alpha_composite(dj, (dx, fy + 6))

f_ent = ImageFont.truetype(ANTON, 26)
ent = etiqueta('ENTRADAS EN BLENDDED.ES', f_ent, (252, 214, 0), (20, 16, 28), pad=(14, 5), angulo=1.5)
lienzo.alpha_composite(ent, (dx, fy + 62))

# bolitas semáforo (detalle del cartel lila)
def bola(color, d=44):
    s = 4
    b = Image.new('RGBA', (d * s, d * s), (0, 0, 0, 0))
    bd = ImageDraw.Draw(b)
    bd.ellipse((0, 0, d * s - 1, d * s - 1), fill=(245, 240, 232, 255))
    m = 6 * s
    bd.ellipse((m, m, d * s - m, d * s - m), fill=color + (255,))
    bd.ellipse((m + 6 * s, m + 4 * s, m + 14 * s, m + 10 * s), fill=(255, 255, 255, 140))
    return b.resize((d, d), Image.LANCZOS)

bx = dx + ent.width + 26
by = fy + 64
for i, c in enumerate([(240, 50, 80), (252, 200, 0), (40, 200, 110)]):
    lienzo.alpha_composite(bola(c), (bx + i * 40, by + (14 if i == 1 else 0)))

lienzo.convert('RGB').save(OUT, quality=95)
print('ok', OUT)
