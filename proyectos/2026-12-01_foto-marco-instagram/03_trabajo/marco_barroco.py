"""v02: marco barroco tallado (dorado viejo, tono naranja/marrón).
Se genera un mapa de alturas (perfil de moldura + ornamentos de volutas,
hojas y rosetas) y se ilumina como pan de oro gastado.
Uso: python3 marco_barroco.py <entrada.jpg> <salida.jpg>
"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter

SRC, DST = sys.argv[1], sys.argv[2]
S = 2160
F = 250                       # grosor del marco
rng = np.random.default_rng(3)

# ---------------- foto recortada ----------------
img = Image.open(SRC).convert("RGB")
w, h = img.size
side = min(w, h)
y0 = max(0, min(h - side, int(h * 0.57) - side // 2))
x0 = (w - side) // 2
photo = img.crop((x0, y0, x0 + side, y0 + side)).resize((S - 2 * F, S - 2 * F), Image.LANCZOS)

# ---------------- perfil base de la moldura ----------------
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
d_out = np.minimum(np.minimum(xx, yy), np.minimum(S - 1 - xx, S - 1 - yy))  # distancia al borde exterior
t = np.clip(d_out / F, 0, 1)            # 0 = exterior, 1 = borde de la foto

def bump(t, c, wdt, amp):
    return amp * np.exp(-((t - c) / wdt) ** 2)

base = (
    0.55 * np.maximum(np.sin(np.clip(t, 0, 1) * math.pi), 0) ** 0.6     # cuerpo abombado
    + bump(t, 0.04, 0.035, 0.35)                          # labio exterior
    - bump(t, 0.20, 0.06, 0.25)                           # cavidad (gola)
    + bump(t, 0.80, 0.035, 0.30)                          # junquillo interior
    + bump(t, 0.90, 0.020, 0.20)                          # filete
    - bump(t, 0.96, 0.020, 0.25)                          # rebaje antes de la foto
)
# cuentas (perlas) sobre el junquillo interior
pos = np.where(np.abs(xx - S / 2) > np.abs(yy - S / 2), yy, xx)   # coordenada a lo largo del lado
bead = (np.cos(pos / 9.0 * math.pi) * 0.5 + 0.5) ** 2
base += bead * bump(t, 0.865, 0.016, 0.22)
# estrías finas en el labio exterior
base += (np.sin(pos / 3.2) * 0.5 + 0.5) * bump(t, 0.11, 0.02, 0.05)

# ---------------- ornamentos tallados ----------------
def stroke(draw, pts, w0, w1, val=255):
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        r = w0 + (w1 - w0) * i / max(1, n - 1)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=val)

def spiral(cx, cy, r0, turns, start, direction=1, n=220):
    pts = []
    for i in range(n):
        k = i / (n - 1)
        a = start + direction * k * turns * 2 * math.pi
        r = r0 * (1 - 0.85 * k)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def leaf(draw, x, y, ang, L, W, val=255):
    pts = []
    for i in range(40):
        k = i / 39
        rr = W * math.sin(k * math.pi) * (1 - 0.3 * k)
        pts.append((k * L, rr))
    pts += [(k, -r) for k, r in reversed(pts)]
    ca, sa = math.cos(ang), math.sin(ang)
    draw.polygon([(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts], fill=val)

def rosette(draw, cx, cy, R, petals=8, val=255):
    for i in range(petals):
        a = i * 2 * math.pi / petals
        leaf(draw, cx, cy, a, R, R * 0.32, val)
    draw.ellipse([cx - R * 0.28, cy - R * 0.28, cx + R * 0.28, cy + R * 0.28], fill=val)

def corner_motif():
    """Ornamento de la esquina superior izquierda (simétrico en la diagonal)."""
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    c = 120
    rosette(d, c, c, 62, 10)
    for flip in (False, True):
        def P(x, y):
            return (y, x) if flip else (x, y)
        # voluta grande que sale de la esquina hacia el lado
        pts = spiral(300, 95, 70, 1.25, math.pi, 1)
        stroke(d, [P(*p) for p in pts], 22, 6)
        stroke(d, [P(150 + i * 1.5, 70 + 25 * math.sin(i / 25)) for i in range(100)], 18, 14)
        # voluta en C hacia dentro
        pts = spiral(215, 190, 45, 1.1, -math.pi / 2, -1)
        stroke(d, [P(*p) for p in pts], 16, 5)
        # hojas de acanto
        for i, (lx, ly, a, L) in enumerate([(380, 90, 0.15, 110), (420, 120, 0.5, 80),
                                             (380, 80, -0.35, 85), (180, 200, 1.0, 70)]):
            px, py = P(lx, ly)
            aa = (math.pi / 2 - a) if flip else a
            leaf(d, px, py, aa, L, 18)
        # pequeña roseta
        px, py = P(470, 80)
        rosette(d, px, py, 22, 6)
    return m

def middle_motif():
    """Cartela central del lado superior."""
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    cx, cy = S / 2, 120
    # concha / abanico central
    for i in range(11):
        a = math.pi * (0.1 + 0.8 * i / 10)
        leaf(d, cx, cy + 40, -a, 95, 13)
    d.ellipse([cx - 32, cy + 8, cx + 32, cy + 72], fill=255)
    for s in (-1, 1):
        pts = spiral(cx + s * 120, cy + 40, 58, 1.2, math.pi if s > 0 else 0, s)
        stroke(d, pts, 20, 5)
        stroke(d, [(cx + s * (60 + i * 1.6), cy + 95 - 10 * math.sin(i / 18)) for i in range(120)], 14, 6)
        for k in range(4):
            leaf(d, cx + s * (190 + k * 55), cy + 60 - k * 6, (0 if s > 0 else math.pi) - s * 0.35, 70, 16)
        rosette(d, cx + s * 420, cy + 50, 20, 6)
        stroke(d, [(cx + s * (440 + i * 2), cy + 50 + 12 * math.sin(i / 10)) for i in range(70)], 9, 2)
    return m

orn = Image.new("L", (S, S), 0)
cm, mm = corner_motif(), middle_motif()
for im in (cm, cm.transpose(Image.FLIP_LEFT_RIGHT), cm.transpose(Image.FLIP_TOP_BOTTOM),
           cm.transpose(Image.ROTATE_180),
           mm, mm.transpose(Image.ROTATE_90), mm.transpose(Image.ROTATE_180), mm.transpose(Image.ROTATE_270)):
    orn = Image.fromarray(np.maximum(np.array(orn), np.array(im)))

# limitar ornamentos al marco (sin invadir la foto)
frame_mask = (d_out < F - 28).astype(np.float32)
o = np.array(orn).astype(np.float32) / 255
o_soft = np.array(Image.fromarray((o * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7))) / 255
o_round = np.sqrt(np.clip(o_soft, 0, 1))                 # bordes redondeados (talla)
height = base + o_round * 0.75 * frame_mask
height += rng.normal(0, 0.012, (S, S)).astype(np.float32)   # porosidad del yeso
height = gaussian_filter(height.astype(np.float32), 1.2)

# ---------------- iluminación tipo pan de oro ----------------
k = 55.0
gy, gx = np.gradient(height)
nx, ny, nz = -gx * k, -gy * k, np.ones_like(height)
nl = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
nx, ny, nz = nx / nl, ny / nl, nz / nl
L = np.array([-0.55, -0.65, 0.9]); L /= np.linalg.norm(L)
diff = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
H = L + np.array([0, 0, 1.0]); H /= np.linalg.norm(H)
spec = np.clip(nx * H[0] + ny * H[1] + nz * H[2], 0, 1) ** 28

# oclusión: rincones hundidos más oscuros (suciedad / patina)
blur = gaussian_filter(height, 10)
ao = np.clip(1 + (height - blur) * 3.2, 0.35, 1.15)

shade = np.clip(diff * 0.85 * ao + 0.08, 0, 1)
stops = np.array([0.0, 0.3, 0.55, 0.78, 1.0])
cols = np.array([[34, 16, 6], [96, 50, 18], [160, 96, 38], [204, 140, 66], [238, 200, 135]], np.float32)  # oro viejo
rgb = np.stack([np.interp(shade, stops, cols[:, c]) for c in range(3)], -1)
rgb += spec[..., None] * np.array([255, 225, 160]) * 0.4
# desgaste del dorado: manchas marrones
wear = np.array(Image.fromarray((rng.random((S // 8, S // 8)) * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC)) / 255
rgb *= (0.82 + 0.18 * wear)[..., None]
rgb = np.clip(rgb, 0, 255).astype(np.uint8)
frame = Image.fromarray(rgb)

# ---------------- montaje ----------------
canvas = frame.copy()
canvas.paste(photo, (F, F))
sh = Image.new("L", (S, S), 0)
ImageDraw.Draw(sh).rectangle([F, F, S - F, S - F], outline=255, width=16)
sh = np.array(sh.filter(ImageFilter.GaussianBlur(16))).astype(np.float32)
inside = np.zeros((S, S), np.float32); inside[F:S - F, F:S - F] = 1
sh = Image.fromarray((sh * inside * 0.8).astype(np.uint8))
canvas.paste(Image.new("RGB", (S, S), (20, 8, 2)), (0, 0), sh)
canvas.save(DST, quality=95, subsampling=0)
print("ok", DST)
