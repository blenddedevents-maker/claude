"""Gorro de Papá Noel realista: formas a mano + textura de peluche sacada del propio oso.

Devuelve una capa RGBA del tamaño del cartel (coordenadas del cartel original)
y una capa de sombra para oscurecer el pelo del oso debajo del ribete.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage


def _bez(p0, p1, p2, p3, n=120):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3))
    pts = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3
    return [tuple(p) for p in pts]


def _mask(W, H, poly=None, ellipse=None, S=3, blur=0.0):
    m = Image.new('L', (W * S, H * S), 0)
    d = ImageDraw.Draw(m)
    if poly:
        d.polygon([(x * S, y * S) for x, y in poly], fill=255)
    if ellipse:
        x0, y0, x1, y1 = ellipse
        d.ellipse((x0 * S, y0 * S, x1 * S, y1 * S), fill=255)
    m = m.resize((W, H), Image.LANCZOS)
    if blur:
        m = m.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(m).astype(float) / 255


def _tile(patch, W, H):
    """Rellena W x H repitiendo el parche en espejo (sin costuras evidentes)."""
    p = np.asarray(patch).astype(float)
    p2 = np.concatenate([p, p[:, ::-1]], axis=1)
    p4 = np.concatenate([p2, p2[::-1]], axis=0)
    ry, rx = H // p4.shape[0] + 1, W // p4.shape[1] + 1
    return np.tile(p4, (ry, rx, 1))[:H, :W]


def _detalle(rgb, sigma=5):
    L = rgb.mean(axis=2)
    base = ndimage.gaussian_filter(L, sigma)
    return L / np.maximum(base, 1)


def _pelaje(W, H, seed, n_por_px, largo, angulo, disp, grosor=1, grumo=6, c_grumo=0.35):
    """Textura de pelo: miles de hebras cortas + grumos. Devuelve detalle con media ~1."""
    rng = np.random.default_rng(seed)
    S = 2
    im = Image.new('L', (W * S, H * S), 128)
    d = ImageDraw.Draw(im)
    n = int(W * H * n_por_px)
    xs = rng.uniform(0, W * S, n); ys = rng.uniform(0, H * S, n)
    ang = angulo + rng.normal(0, disp, n)
    ln = rng.uniform(largo * 0.5, largo * 1.3, n) * S
    val = rng.integers(40, 236, n)
    for x, y, a, l, v in zip(xs, ys, ang, ln, val):
        d.line((x, y, x + l * np.cos(a), y + l * np.sin(a)), fill=int(v), width=grosor * S)
    im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.4))
    f = np.asarray(im).astype(float) / 128.0
    g = ndimage.gaussian_filter(rng.normal(0, 1, (H, W)), grumo)
    g = g / (g.std() + 1e-6)
    det = (f - f.mean()) * 1.0 + 1 + g * c_grumo * 0.5
    return det


def _ondula(pts, amp, seed, freq=(3, 7, 13)):
    rng = np.random.default_rng(seed)
    out = []
    n = len(pts)
    ph = rng.uniform(0, 6.28, len(freq))
    for i, (x, y) in enumerate(pts):
        t = i / max(1, n - 1)
        dy = sum(amp / (k + 1) * np.sin(2 * np.pi * f * t + ph[k]) for k, f in enumerate(freq))
        out.append((x, y + dy))
    return out


def gorro_realista(oso, W, H):
    # región de trabajo (solo donde va el gorro) para ir rápido
    X0, Y0, X1, Y1 = 340, 320, 860, 620
    rw, rh = X1 - X0, Y1 - Y0
    det_r_l = _pelaje(rw, rh, 11, 0.9, 5, -1.9, 0.5, grumo=5, c_grumo=0.25)
    det_r_l = 1 + (det_r_l - 1) * 0.45                              # terciopelo: pelo corto y suave
    det_b_l = _pelaje(rw, rh, 12, 1.6, 9, -1.6, 0.9, grumo=4, c_grumo=0.6)
    det_r = np.ones((H, W)); det_r[Y0:Y1, X0:X1] = det_r_l
    det_b = np.ones((H, W)); det_b[Y0:Y1, X0:X1] = det_b_l

    yy, xx = np.mgrid[0:H, 0:W].astype(float)

    # ---------- formas ----------
    # línea central del ribete siguiendo la curva de la cabeza
    top = _ondula(_bez((386, 516), (470, 468), (650, 466), (740, 512)), 5, 1)
    bot = _ondula(_bez((744, 568), (650, 530), (470, 528), (382, 574)), 4, 2)
    m_rib = _mask(W, H, poly=top + bot)
    # cono: sale de detrás del ribete, sube y cae hacia la derecha
    cono = _bez((420, 505), (440, 400), (560, 352), (650, 372)) + \
           _bez((650, 372), (720, 388), (770, 440), (782, 492)) + \
           _bez((782, 492), (760, 468), (735, 468), (728, 486))[1:] + \
           [(742, 520), (700, 520)]
    m_cono = _mask(W, H, poly=cono)
    pom_c, pom_r = (786, 500), 34
    m_pom = _mask(W, H, ellipse=(pom_c[0] - pom_r, pom_c[1] - pom_r, pom_c[0] + pom_r, pom_c[1] + pom_r))

    # ---------- cono de terciopelo rojo ----------
    vol = ndimage.gaussian_filter(m_cono, 22)
    luz = 0.42 + 0.75 * vol
    luz *= 1.10 - 0.35 * np.clip((xx - 430) / 380, 0, 1)        # luz desde la izquierda
    luz *= 1.0 - 0.35 * ndimage.gaussian_filter(m_rib, 10)       # oclusión cerca del ribete
    # pliegue diagonal
    pl = _mask(W, H, poly=_bez((600, 372), (590, 420), (560, 470), (540, 505)) +
               _bez((556, 505), (580, 470), (610, 420), (616, 374)), blur=7)
    luz *= 1.0 - 0.30 * pl
    # brillo de terciopelo en el lomo superior
    lomo = _mask(W, H, poly=_bez((470, 440), (520, 392), (600, 372), (660, 384)) +
                 _bez((660, 396), (600, 386), (525, 404), (478, 452)), blur=9)
    luz += 0.22 * lomo
    rojo = np.array([168, 16, 26.])
    rgb_c = rojo[None, None, :] * (luz * det_r)[..., None]
    a_c = np.clip(ndimage.gaussian_filter(m_cono, 0.8), 0, 1)

    # ---------- pelo blanco (ribete y pompón) ----------
    def pelo(m, r_vol, sombra_abajo):
        v = ndimage.gaussian_filter(m, r_vol)
        lum = 0.60 + 0.50 * v
        # más oscuro abajo (la luz viene de arriba)
        ys = np.nonzero(m > 0.5)[0]
        y0, y1 = ys.min(), ys.max()
        lum *= 1.05 - sombra_abajo * np.clip((yy - y0) / max(1, y1 - y0), 0, 1)
        col = np.array([252, 249, 247.])
        rgb = col[None, None, :] * (lum * np.clip(1 + (det_b - 1) * 0.45, 0.6, 1.25))[..., None]
        # borde peludo irregular
        mb = ndimage.gaussian_filter(m, 2.2)
        a = np.clip((mb - 0.5) * 2.6 + (det_b - 1) * 1.2 + 0.5, 0, 1)
        a *= np.clip(ndimage.gaussian_filter(m, 3) * 2.5, 0, 1)   # nada de pelos sueltos lejos del borde
        return rgb, a

    rgb_r, a_r = pelo(m_rib, 14, 0.28)
    rgb_p, a_p = pelo(m_pom, 12, 0.32)

    # sombra del pompón sobre el cono
    sh_p = ndimage.gaussian_filter(np.roll(m_pom, (6, -8), (0, 1)), 8) * 0.5
    rgb_c *= (1 - sh_p * a_c)[..., None]

    # ---------- componer ----------
    out = np.zeros((H, W, 4))
    def over(rgb, a):
        out[..., :3] = rgb * a[..., None] + out[..., :3] * (1 - a[..., None])
        out[..., 3] = a + out[..., 3] * (1 - a)
    over(rgb_c, a_c)
    over(rgb_r, a_r)
    over(rgb_p, a_p)
    capa = Image.fromarray(np.clip(np.dstack([out[..., :3], out[..., 3] * 255]), 0, 255).astype(np.uint8), 'RGBA')
    capa = capa.filter(ImageFilter.GaussianBlur(0.45))  # misma suavidad que la foto

    # sombra de contacto sobre el oso (debajo del ribete y del cono)
    sombra = ndimage.gaussian_filter(np.roll(np.maximum(m_rib, m_cono), 9, 0), 9)
    sombra = np.clip(sombra - np.maximum(a_r, a_c), 0, 1) * 0.55

    # máscara de las orejas (lóbulos fuera de la cabeza) para ponerlas delante del gorro
    cabeza = ((xx - 560) / 268) ** 2 + ((yy - 728) / 272) ** 2 < 1
    o_izq = ((xx - 398) / 82) ** 2 + ((yy - 487) / 72) ** 2 < 1
    o_der = ((xx - 752) / 80) ** 2 + ((yy - 497) / 74) ** 2 < 1
    orejas = o_izq & ~cabeza
    orejas = ndimage.gaussian_filter(orejas.astype(float), 2.5)
    # la punta y el pompón caen POR DELANTE de la oreja derecha
    delante = ndimage.gaussian_filter(np.maximum(m_pom, m_cono), 3)
    orejas = np.clip(orejas - delante * 1.5, 0, 1)
    return capa, sombra, orejas
