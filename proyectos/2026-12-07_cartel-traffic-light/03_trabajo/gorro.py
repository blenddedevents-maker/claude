"""Dibuja un gorro de Papá Noel (RGBA) con Pillow, sin imágenes externas."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def _bezier(p0, p1, p2, p3, n=80):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3))
    pts = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3
    return [tuple(p) for p in pts]


def _pelo_mask(forma, seed, r_min, r_max, n):
    """Convierte una forma en una nube esponjosa estampando círculos por dentro y por el borde."""
    w, h = forma.size
    rng = np.random.default_rng(seed)
    a = np.asarray(forma) > 128
    ys, xs = np.nonzero(a)
    m = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(m)
    idx = rng.integers(0, len(xs), n)
    for i in idx:
        r = rng.integers(r_min, r_max)
        d.ellipse((xs[i] - r, ys[i] - r, xs[i] + r, ys[i] + r), fill=255)
    return m


def _pelo(forma, seed, r_min=18, r_max=34, n=900):
    m = _pelo_mask(forma, seed, r_min, r_max, n)
    w, h = m.size
    rng = np.random.default_rng(seed + 10)
    # volumen: más claro en el centro de la nube, gris lila en los bordes y abajo
    vol = np.asarray(m.filter(ImageFilter.GaussianBlur(r_max))).astype(float) / 255
    yy = np.linspace(0, 1, h)[:, None]
    lum = 0.80 + 0.22 * vol - 0.10 * yy
    # grumos de pelo
    gr = Image.new('L', (w, h), 128)
    dg = ImageDraw.Draw(gr)
    for _ in range(int(w * h / 900)):
        x, y = rng.integers(0, w), rng.integers(0, h)
        r = rng.integers(4, 12)
        dg.ellipse((x - r, y - r, x + r, y + r), fill=int(rng.integers(90, 170)))
    gr = np.asarray(gr.filter(ImageFilter.GaussianBlur(3))).astype(float) / 255 - 0.5
    lum = lum + gr * 0.10
    base = np.array([252, 250, 255.])
    rgb = base[None, None, :] * lum[..., None]
    out = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert('RGBA')
    out.putalpha(m.filter(ImageFilter.GaussianBlur(1.5)))
    return out


def gorro(ancho=480, angulo=-8, seed=3):
    S = 3
    W, H = 580 * S, 470 * S
    s = lambda p: (p[0] * S, p[1] * S)
    # ---- cono rojo ----
    contorno = _bezier(s((80, 380)), s((100, 110)), s((330, -10)), s((500, 255))) + \
               _bezier(s((500, 255)), s((455, 150)), s((390, 200)), s((470, 380)))
    m_cono = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m_cono).polygon(contorno, fill=255)
    luz = np.asarray(m_cono.filter(ImageFilter.GaussianBlur(40 * S))).astype(float) / 255
    xx = np.linspace(0, 1, W)[None, :]
    yy = np.linspace(0, 1, H)[:, None]
    lum = 0.55 + 0.55 * luz + 0.15 * (0.5 - xx) - 0.10 * yy
    rojo = np.array([196, 22, 34.])
    rgb = rojo[None, None, :] * lum[..., None]
    rng = np.random.default_rng(seed)
    rgb += rng.normal(0, 4, rgb.shape)  # textura tela
    # pliegue suave
    pl = Image.new('L', (W, H), 0)
    ImageDraw.Draw(pl).line(_bezier(s((330, 90)), s((310, 190)), s((260, 290)), s((240, 370))), fill=255, width=18 * S)
    pl = np.asarray(pl.filter(ImageFilter.GaussianBlur(14 * S))).astype(float)[..., None] / 255
    rgb = rgb * (1 - 0.35 * pl)
    cono = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert('RGBA')
    cono.putalpha(m_cono.filter(ImageFilter.GaussianBlur(1)))

    lienzo = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lienzo.alpha_composite(cono)

    # ---- pompón ----
    m_pom = Image.new('L', (W, H), 0)
    cx, cy, r = 500 * S, 268 * S, 40 * S
    ImageDraw.Draw(m_pom).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    sombra = Image.new('RGBA', (W, H), (60, 0, 10, 0))
    sm = m_pom.filter(ImageFilter.GaussianBlur(14 * S)).point(lambda v: int(v * 0.5))
    sombra.putalpha(ImageChopsMul(sm, m_cono))
    lienzo.alpha_composite(sombra, (-10 * S, 8 * S))
    lienzo.alpha_composite(_pelo(m_pom, seed + 1, 14 * S // 3 * 2, 26 * S // 3 * 2, 260))

    # ---- ribete blanco ----
    m_rib = Image.new('L', (W, H), 0)
    banda = _bezier(s((45, 365)), s((180, 335)), s((360, 335)), s((515, 368))) + \
            _bezier(s((515, 368)), s((525, 420)), s((520, 425)), s((505, 428)))[1:] + \
            _bezier(s((505, 428)), s((360, 405)), s((180, 405)), s((52, 430))) + \
            _bezier(s((52, 430)), s((35, 425)), s((35, 380)), s((45, 365)))[1:]
    ImageDraw.Draw(m_rib).polygon(banda, fill=255)
    # sombra del ribete sobre el cono
    sh = Image.new('RGBA', (W, H), (70, 0, 10, 0))
    sh.putalpha(ImageChopsMul(m_rib.filter(ImageFilter.GaussianBlur(10 * S)).point(lambda v: int(v * 0.55)), m_cono))
    lienzo.alpha_composite(sh, (0, -10 * S))
    lienzo.alpha_composite(_pelo(m_rib, seed + 2, 14 * S // 3 * 2, 24 * S // 3 * 2, 1400))

    out = lienzo.resize((W // S * ancho // 580, H // S * ancho // 580), Image.LANCZOS)
    return out.rotate(angulo, resample=Image.BICUBIC, expand=True)


def ImageChopsMul(a, b):
    from PIL import ImageChops
    return ImageChops.multiply(a, b)


if __name__ == '__main__':
    g = gorro()
    fondo = Image.new('RGBA', g.size, (232, 220, 250, 255))
    fondo.alpha_composite(g)
    fondo.save('/tmp/claude-0/s/739933403442/scratchpad/gorro.png')
