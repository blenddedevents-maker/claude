# Compone el cartel: titulo BAD SANTA, gorro de navidad y copos de nieve
import cv2, numpy as np, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

VER = sys.argv[1] if len(sys.argv) > 1 else 'v01'
orig = np.array(Image.open('02_assets/entrada/cartel-original.png').convert('RGB')).astype(np.float32)
H, W = orig.shape[:2]

# --- fondo limpio: interpolacion fila a fila entre los bordes izquierdo y derecho
L = orig[:, 2:16].mean(1); R = orig[:, W-16:W-2].mean(1)
L = cv2.GaussianBlur(L[None], (1, 0), sigmaX=0.1, sigmaY=0)[0] if False else L
t = np.linspace(0, 1, W)[None, :, None]
bg = L[:, None, :] * (1 - t) + R[:, None, :] * t
bg = cv2.GaussianBlur(bg, (0, 0), 6)

# --- quitar "BAD SANTA" de la pantalla
src8 = orig.astype(np.uint8).copy()
x0, y0, x1, y1 = 385, 940, 700, 1022
reg = src8[y0:y1, x0:x1].astype(int)
mx, mn = reg.max(2), reg.min(2)
tm = ((mx - mn > 22) | (mx < 120)).astype(np.uint8)
tm = cv2.dilate(tm, np.ones((5, 5), np.uint8))
full = np.zeros((H, W), np.uint8); full[y0:y1, x0:x1] = tm
src8 = cv2.inpaint(src8, full, 9, cv2.INPAINT_TELEA)
src = src8.astype(np.float32)

diff = np.abs(src - bg).max(2)
elem_alpha = np.clip((diff - 5) / 14, 0, 1)
elem_alpha = cv2.GaussianBlur(cv2.dilate(elem_alpha, np.ones((5, 5), np.uint8)), (0, 0), 1.2)

canvas = bg.copy()
def paste(box, scale, cx, top, alpha=None):
    bx0, by0, bx1, by1 = box
    blk = src[by0:by1, bx0:bx1]; a = (elem_alpha if alpha is None else alpha)[by0:by1, bx0:bx1]
    nw, nh = int(round((bx1 - bx0) * scale)), int(round((by1 - by0) * scale))
    blk = cv2.resize(blk, (nw, nh), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC)
    a = cv2.resize(a, (nw, nh), interpolation=cv2.INTER_LINEAR)[..., None]
    dx = int(round(cx - nw / 2)); dy = int(top)
    reg = canvas[dy:dy+nh, dx:dx+nw]
    canvas[dy:dy+nh, dx:dx+nw] = reg * (1 - a) + blk * a
    return dx, dy

def mapper(box, scale, dx, dy):
    return lambda x, y: (dx + (x - box[0]) * scale, dy + (y - box[1]) * scale)

LOGO = (300, 12, 780, 147); TITLE = (50, 146, 1030, 272); TAGS = (200, 272, 880, 334)
SCENE = (150, 334, 930, 1188)
S_LOGO, S_TITLE, S_TAGS, S_SCENE = 0.70, 0.74, 0.86, 0.92
paste(LOGO, S_LOGO, 540, 14)
paste(TITLE, S_TITLE, 540, 210)
paste(TAGS, S_TAGS, 540, 312)
sdx, sdy = paste(SCENE, S_SCENE, 540, 405)
paste((0, 1190, W, H), 1.0, W / 2, 1190)  # fecha, DJs, entradas
m = mapper(SCENE, S_SCENE, sdx, sdy)

img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8)).convert('RGBA')

# --- titulo BAD SANTA (estilo cartel de ejemplo)
font = ImageFont.truetype('/usr/share/fonts/opentype/montserrat/Montserrat-Black.otf', 112)
d = ImageDraw.Draw(img)
txt = 'BAD SANTA'
bb = d.textbbox((0, 0), txt, font=font)
tw = bb[2] - bb[0]
d.text(((W - tw) / 2 - bb[0], 112 - bb[1]), txt, font=font, fill=(33, 22, 70, 255))

# --- gorro: alinear con los ojos (ejemplo -> cartel)
hat = Image.open('02_assets/generados/gorro-navidad.png')
HAT_OFF = (320, 400)
ex_l, ex_r = (356.6, 656.3), (490.2, 656.5)          # ojos en el ejemplo
oe_l, oe_r = m(448.3, 632.4), m(627.7, 630.3)       # ojos en el cartel (tras escalar)
k = (oe_r[0] - oe_l[0]) / (ex_r[0] - ex_l[0])
hx = oe_l[0] + (HAT_OFF[0] - ex_l[0]) * k
hy = (oe_l[1] + oe_r[1]) / 2 + (HAT_OFF[1] - ex_l[1]) * k
hat = hat.resize((int(hat.width * k), int(hat.height * k)), Image.LANCZOS)
# sombra suave del gorro
sh_a = hat.split()[3].filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.35))
shadow = Image.new('RGBA', hat.size, (40, 20, 30, 0)); shadow.putalpha(sh_a)
img.alpha_composite(shadow, (int(hx), int(hy) + 8))
img.alpha_composite(hat, (int(hx), int(hy)))

# --- copos: puntitos blancos semiopacos (alfa aparte para evitar halos)
random.seed(23)
A1 = Image.new('L', (W, H), 0); d1 = ImageDraw.Draw(A1)
A2 = Image.new('L', (W, H), 0); d2 = ImageDraw.Draw(A2)
eyes = [(oe_l[0] - 30, oe_l[1] - 25, oe_l[0] + 30, oe_l[1] + 25), (oe_r[0] - 30, oe_r[1] - 25, oe_r[0] + 30, oe_r[1] + 25)]
def free(x, y): return not any(a <= x <= c and b <= y <= e for a, b, c, e in eyes)
def dots(dr, count, rr, aa):
    n = 0
    while n < count:
        x, y = random.uniform(0, W), random.uniform(0, H)
        if not free(x, y): continue
        r = random.uniform(*rr); a = int(255 * random.uniform(*aa))
        dr.ellipse((x - r, y - r, x + r, y + r), fill=a); n += 1
dots(d1, 240, (1.5, 4.5), (0.4, 0.75))
dots(d2, 50, (4.5, 8), (0.35, 0.55))
A = Image.fromarray(np.maximum(np.array(A1.filter(ImageFilter.GaussianBlur(0.7))),
                               np.array(A2.filter(ImageFilter.GaussianBlur(2.2)))))
snow = Image.new('RGBA', (W, H), (255, 255, 255, 255)); snow.putalpha(A)
img.alpha_composite(snow)

out = f'04_salidas/borradores/cartel-bad-santa_{VER}.png'
img.convert('RGB').save(out)
print(out, 'hat scale', round(k, 3))
