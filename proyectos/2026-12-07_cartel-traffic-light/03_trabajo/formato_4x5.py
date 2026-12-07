"""v10: cartel del usuario (FRENESÍ corregido) a 4:5 (1080x1350) + logo de Frenesí."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = 'proyectos/2026-12-07_cartel-traffic-light/'
src = Image.open(BASE + '04_salidas/borradores/cartel-bad-santa_v09.png').convert('RGB')
W, H = 1080, 1350
HC = 1312                                    # alto del cartel dentro del 4:5 (deja aire abajo para el logo)
s = HC / src.height
sw = round(src.width * s)
esc = src.resize((sw, HC), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.0, 50, 2))
ox = (W - sw) // 2

# ampliar a lo ancho: laterales con fondo lila limpio + nieve + copos del propio cartel
from scipy import ndimage
ea = np.asarray(esc).astype(float)
# color de fondo por fila (mediana de los bordes, suavizada) -> sin copos ni texto
borde = np.concatenate([ea[:, 1:8], ea[:, -8:-1]], axis=1)
fila = np.median(borde, axis=1)
fila = ndimage.median_filter(fila, size=(61, 1))
fila = ndimage.gaussian_filter1d(fila, 20, axis=0)
fila = np.concatenate([fila, np.repeat(fila[-1:], H - HC, axis=0)], axis=0)
fondo = np.repeat(fila[:, None, :], W, axis=1)
rng = np.random.default_rng(5)
fondo += rng.normal(0, 2.2, fondo.shape)
lienzo = Image.fromarray(np.clip(fondo, 0, 255).astype(np.uint8)).convert('RGBA')

def copo_de(caja):
    c = src.crop(caja)
    ca = np.asarray(c).astype(float)
    Lc = ca.mean(axis=2)
    bg = np.median(Lc)
    al = np.clip((Lc - bg - 6) / (255 - bg - 6), 0, 1)
    im = Image.new('RGBA', c.size, (255, 255, 255, 0))
    im.putalpha(Image.fromarray((al * 255).astype(np.uint8)))
    return im

copos = [copo_de((22, 662, 146, 806)), copo_de((18, 360, 100, 442)), copo_de((718, 414, 818, 522)),
         copo_de((40, 965, 116, 1045)), copo_de((28, 513, 82, 570))]
# sitios en los laterales (x, y, copo, escala)
sitios = [(8, 150, 1, 0.9), (30, 560, 4, 1.0), (14, 1010, 2, 0.75), (-20, 780, 0, 0.7),
          (1000, 70, 1, 0.8), (1010, 640, 2, 0.75), (990, 980, 4, 1.1), (1020, 1200, 3, 0.8), (1005, 330, 3, 0.7)]
for x, y, i, e in sitios:
    c = copos[i].resize((int(copos[i].width * e), int(copos[i].height * e)), Image.LANCZOS)
    lienzo.alpha_composite(c, (x, y))
# puntitos de nieve
nv = Image.new('RGBA', (W, H), (0, 0, 0, 0))
dn = ImageDraw.Draw(nv)
for _ in range(220):
    x = rng.uniform(0, ox + 10) if rng.random() < 0.5 else rng.uniform(ox + sw - 10, W)
    y = rng.uniform(0, H)
    r = rng.choice([1.0, 1.5, 2.0, 2.6])
    dn.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(rng.uniform(90, 200))))
lienzo.alpha_composite(nv.filter(ImageFilter.GaussianBlur(0.5)))
# pegar el cartel con los bordes fundidos (16 px)
mm = Image.new('L', (sw, HC), 0)
ImageDraw.Draw(mm).rectangle((10, 0, sw - 11, HC - 11), fill=255)
mm = mm.filter(ImageFilter.GaussianBlur(5))
lienzo.paste(esc, (ox, 0), mm)

# logo Frenesí amarillo (PNG del usuario) dentro de una pastilla morada oscura para que lea sobre el lila
lg = Image.open(BASE + '02_assets/entrada/logo-frenesi_amarillo.png').convert('RGBA')
# añadir la tilde a la última letra (FRENESÍ): trazo inclinado del mismo amarillo y grosor
la = np.asarray(lg)
amarillo = tuple(int(v) for v in np.median(la[la[..., 3] > 250][:, :3], axis=0)) + (255,)
S4 = 4
til = Image.new('RGBA', (lg.width * S4, lg.height * S4), (0, 0, 0, 0))
ImageDraw.Draw(til).polygon([(x * S4, y * S4) for x, y in [(1300, 106), (1342, 106), (1382, 50), (1340, 50)]], fill=amarillo)
lg.alpha_composite(til.resize(lg.size, Image.LANCZOS))
lg = lg.crop(lg.split()[3].point(lambda v: 255 if v > 20 else 0).getbbox())
# sin pastilla: solo letras amarillas, más grandes, con sombra morada suave para que lean sobre el lila
lh = 68   # 50 px de letra + la tilde
logo = lg.resize((round(lg.width * lh / lg.height), lh), Image.LANCZOS)
dj_fin = ox + round(808 * s)
lx, ly = (W - logo.width) // 2, 1268   # centrado abajo
sh = Image.new('RGBA', (logo.width + 40, logo.height + 40), (0, 0, 0, 0))
sa = Image.new('RGBA', logo.size, (40, 20, 80, 255)); sa.putalpha(logo.split()[3].point(lambda v: int(v * 0.85)))
sh.alpha_composite(sa, (22, 23))
sh = sh.filter(ImageFilter.GaussianBlur(3))
lienzo.alpha_composite(sh, (lx - 20, ly - 20))
contorno = Image.new('RGBA', logo.size, (40, 20, 80, 255))
contorno.putalpha(logo.split()[3].filter(ImageFilter.MaxFilter(3)))
lienzo.alpha_composite(contorno, (lx, ly))
lienzo.alpha_composite(logo, (lx, ly))

out = BASE + '04_salidas/borradores/cartel-bad-santa_v13_4x5.png'
lienzo.convert('RGB').save(out)
print(out, lienzo.size, (lx, ly, logo.size))
