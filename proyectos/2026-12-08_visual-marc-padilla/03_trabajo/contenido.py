# Genera la visual (contenido de pantalla LED) 16:9, 15 s, al beat de 128 BPM.
# 0-10 s: artista delante del logo 3D con cambios de pose; 10-15 s: primeros planos + cierre con logo.
# Uso: python3 contenido.py <assets_generados> <salida_frames>
import sys, os, math, random
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

G, OUT_P = sys.argv[1:3]; OUT_C = OUT_P
FPS, BPM = 30, 128
BEAT = FPS * 60 / BPM              # 14.06 frames
N_ESCENARIO, N_TOTAL = 300, 450    # 0-10 s escenario, 10-15 s primeros planos
os.makedirs(OUT_P, exist_ok=True)
SOLO = set(map(int, os.environ['SOLO'].split(','))) if os.environ.get('SOLO') else None  # prueba: solo estos frames
def toca(f): return SOLO is None or f in SOLO

logo = Image.open(f"{G}/logo3d_v01.png").convert("RGBA")
logo = logo.crop(logo.getbbox())

def grade(im, bright=1.0):
    """Integra la foto en la pantalla roja: contraste + tinte rojo."""
    rgb = ImageEnhance.Brightness(im.convert("RGB")).enhance(bright)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.15)
    a = np.asarray(rgb).astype(np.float32) / 255
    a = a * np.array([1.0, 0.82, 0.78]) + np.array([0.05, 0, 0])
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    out.putalpha(im.getchannel("A"))
    return out

roja = grade(Image.open(f"{G}/recorte-roja-cordones_v01.png").convert("RGBA"))
from PIL import ImageDraw, ImageFont
FUENTE = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
IG = "@marcpadilladj"
def instagram(base, x, y, size, ancla="rb", alpha=235):
    """Usuario de Instagram en blanco con un halo rojo suave."""
    capa = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    fnt = ImageFont.truetype(FUENTE, size)
    d.text((x, y), IG, font=fnt, fill=(255, 60, 30, 255), anchor=ancla)
    base.alpha_composite(capa.filter(ImageFilter.GaussianBlur(size * 0.35)))
    capa = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.text((x, y), IG, font=fnt, fill=(255, 245, 240, alpha), anchor=ancla)
    base.alpha_composite(capa)

def fondo(W, H, t):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W * (0.5 + 0.04 * math.sin(t * 0.7)), H * 0.55
    r = np.sqrt(((x - cx) / W) ** 2 + ((y - cy) / H) ** 2 * 0.8)
    k = np.clip(1 - r * 1.5, 0, 1) ** 1.4
    col = np.stack([0.18 + 0.62 * k, 0.005 + 0.16 * k ** 2, 0.0 + 0.04 * k ** 3], -1)
    return col

def pegar(base, im, cx, by, h):
    """Pega im escalada a altura h, centrada en cx con el borde inferior en by."""
    w = int(im.width * h / im.height)
    im2 = im.resize((max(w, 1), max(int(h), 1)), Image.LANCZOS)
    base.alpha_composite(im2, (int(cx - w / 2), int(by - h)))

# --- chispas: partículas que saltan en algunos beats ---
random.seed(7)
def chispas(W, H, f):
    pts = []
    for b in range(0, 80, 4):                       # cada 4 beats
        f0 = b * BEAT
        if f0 <= f < f0 + 20:
            rnd = random.Random(b)
            ox, oy = W * rnd.uniform(0.25, 0.75), H * rnd.uniform(0.25, 0.5)
            dt = (f - f0) / FPS
            for i in range(60):
                ang = rnd.uniform(0, 2 * math.pi); v = rnd.uniform(0.2, 1.0) * W * 0.9
                x = ox + math.cos(ang) * v * dt
                y = oy + math.sin(ang) * v * dt + 0.5 * H * 2.5 * dt * dt
                life = 1 - (f - f0) / 20
                pts.append((x, y, life * rnd.uniform(0.5, 1)))
    return pts

def efectos(arr, f, W, H, fuerza=1.0):
    """Flash, separación RGB, cortes glitch horizontales y chispas, todo al beat."""
    fb = f / BEAT; ph = fb - math.floor(fb); nb = int(fb)
    env = math.exp(-ph * 5)                          # golpe al inicio de cada beat
    arr = arr * (1 + 0.18 * env * fuerza)
    sh = int((6 + 18 * env * (nb % 2 == 0)) * fuerza * W / 1600)
    if sh:
        arr[:, :, 0] = np.roll(arr[:, :, 0], sh, 1)
        arr[:, :, 2] = np.roll(arr[:, :, 2], -sh, 1)
    rnd = random.Random(f)
    if (nb % 8 == 7 and ph < 0.3) or rnd.random() < 0.015:   # glitch de franjas
        for _ in range(rnd.randint(2, 5)):
            y0 = rnd.randint(0, H - 10); hh = rnd.randint(4, H // 12)
            arr[y0:y0 + hh] = np.roll(arr[y0:y0 + hh], rnd.randint(-W // 10, W // 10), 1)
    for x, y, l in chispas(W, H, f):
        xi, yi = int(x), int(y)
        if 2 <= xi < W - 2 and 2 <= yi < H - 2:
            arr[yi - 1:yi + 2, xi - 1:xi + 2] += np.array([1.0, 0.75, 0.4]) * l * 2
    return arr

def bloom(arr, r):
    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    b = np.asarray(im.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
    return arr + 0.25 * b ** 2

def guardar(arr, path):
    Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(path, compress_level=1)

# --- 1) pantalla LED 16:9 (se proyecta en Blender) ---
# (imagen, altura relativa, desplazamiento x, borde inferior relativo: >1 baja la foto para ver la cara)
POSES = [(roja, 0.78, 0.0, 1.0), (roja, 0.90, 0.0, 0.96), (roja, 0.70, -0.16, 1.0), (roja, 1.30, 0.0, 1.34),
         (roja, 0.70, 0.16, 1.0), (roja, 0.86, 0.0, 0.92), (roja, 1.55, 0.0, 1.59), (roja, 0.78, 0.0, 1.0)]
def pantalla(f, W=1920, H=1080):
    t = f / FPS
    base = Image.fromarray((fondo(W, H, t) * 255).astype(np.uint8)).convert("RGBA")
    nb = int(f / BEAT)
    pulse = 1 + 0.03 * math.exp(-(f / BEAT % 1) * 6)
    lw = int(W * 0.86 * pulse)
    pegar(base, logo, W / 2, H * 0.5 + lw * logo.height / logo.width / 2, lw * logo.height / logo.width)
    img, hrel, dx, byr = POSES[(nb // 2) % len(POSES)]
    if nb % 8 == 7 and (f / BEAT % 1) > 0.5:         # doble corte rápido
        img, hrel, dx, byr = POSES[(nb // 2 + 3) % len(POSES)]
    pegar(base, img, W * (0.5 + dx), H * byr, H * hrel)
    instagram(base, W - 60, H - 50, 46)
    arr = np.asarray(base.convert("RGB")).astype(np.float32) / 255
    return bloom(efectos(arr, f, W, H), 12)

for f in filter(toca, range(N_ESCENARIO)):
    guardar(pantalla(f), f"{OUT_P}/v_{f + 1:04d}.png")
print("pantalla ok")

# --- 2) primeros planos (10-15 s) ---
def rejilla_led(W, H, paso=6):
    y, x = np.mgrid[0:H, 0:W]
    gx = 0.5 + 0.5 * np.cos(2 * np.pi * x / paso); gy = 0.5 + 0.5 * np.cos(2 * np.pi * y / paso)
    return (0.55 + 0.6 * (gx * gy) ** 0.6)[..., None].astype(np.float32)

W, H = 1920, 1080
LED = rejilla_led(W, H, 5) * 0.85 + 0.15
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.25 - 1.1 * np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2), 0, 1)[..., None]
# planos: (desde frame, imagen, altura en px, cx, borde inferior, zoom/seg)
PLANOS = [(300, roja, 1800, 0.5, 1926, 0.06),   # cara + manos con cordones
          (342, roja, 2400, 0.5, 2050, 0.05),   # manos tirando del cordón
          (370, roja, 3200, 0.5, 2950, 0.04),   # mirada (muy cerrado)
          (398, roja, 1150, 0.5, 1150, 0.08),   # plano medio
          (426, None, 0, 0, 0, 0)]              # cierre: solo logo
def plano(f):
    p = max(i for i in range(len(PLANOS)) if PLANOS[i][0] <= f)
    f0, img, h, cx, by, z = PLANOS[p]
    lt = (f - f0) / FPS
    base = Image.fromarray((fondo(W, H, f / FPS) * 255).astype(np.uint8)).convert("RGBA")
    if img is None:
        lw = W * (0.62 + 0.05 * lt)
        lh = lw * logo.height / logo.width
        pegar(base, logo, W / 2, H * 0.44 + lh / 2, lh)
        instagram(base, W / 2, H * 0.86, 64, "mm")
    else:
        lw = W * 1.5
        lh = lw * logo.height / logo.width
        pegar(base, logo, W / 2 + 120 * math.sin(f * 0.05), H * 0.5 + lh / 2, lh)
        s = 1 + z * lt
        sx = 14 * math.exp(-((f / BEAT) % 1) * 6) * math.sin(f * 2.1)
        pegar(base, img, W * cx + sx, H / 2 + (by - H / 2) * s, h * s)
        instagram(base, W - 60, H - 50, 46)
    arr = np.asarray(base.convert("RGB")).astype(np.float32) / 255
    arr = efectos(arr, f, W, H, 1.3)
    if f - f0 < 3:                                   # destello en cada corte
        arr = arr + (0.6 - 0.2 * (f - f0))
    arr = bloom(arr * 0.9, 18) * LED * VIG
    if f >= N_TOTAL - 8:                             # fundido a negro
        arr *= (N_TOTAL - f) / 8
    return arr

for f in filter(toca, range(N_ESCENARIO, N_TOTAL)):
    guardar(plano(f), f"{OUT_C}/v_{f + 1:04d}.png")
print("punchin ok")
