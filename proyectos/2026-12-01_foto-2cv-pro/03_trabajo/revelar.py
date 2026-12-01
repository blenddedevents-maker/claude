"""Revelado 'cámara profesional' de la foto del 2CV.

Uso: python3 revelar.py <original.jpg> <mascara.png> <carpeta_salida> <version>
Genera 3 looks: editorial, cine, film.
"""
import sys
import numpy as np
import cv2

src, mask_path, outdir, ver = sys.argv[1:5]
img = cv2.imread(src).astype(np.float32) / 255.0  # BGR
H, W = img.shape[:2]

# ---------- 1. Máscara de sujeto (persona + 2CV) ----------
m = cv2.imread(mask_path, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0
# quitar bandera/mástil lejanos (están detrás, deben desenfocarse)
m[: int(0.300 * H), int(0.345 * W):] = 0
m[: int(0.312 * H), int(0.36 * W): int(0.62 * W)] = 0
m = cv2.GaussianBlur(m, (0, 0), 1.2)
m = np.clip((m - 0.15) / 0.7, 0, 1)

# ---------- 2. Mapa de desenfoque (profundidad aproximada por suelo) ----------
y = np.arange(H, dtype=np.float32)[:, None] / H
RMAX = 26.0
horizon, far_end, focus_top, focus_bot = 0.33, 0.45, 0.60, 0.82
b = np.zeros((H, 1), np.float32)
b[y < horizon] = 1.0
r = (y >= horizon) & (y < focus_top)
b[r] = np.interp(y[r], [horizon, far_end, focus_top], [1.0, 0.55, 0.0])
r = y > focus_bot
b[r] = np.interp(y[r], [focus_bot, 1.0], [0.0, 0.22])
blur = np.repeat(b, W, axis=1)
# coche gris de la derecha: misma distancia que su apoyo en el suelo
car = np.zeros((H, W), np.float32)
x0, y0, y1 = int(0.79 * W), int(0.315 * H), int(0.56 * H)
car[y0:y1, x0:] = 1
car = cv2.GaussianBlur(car, (0, 0), 25)
blur = blur * (1 - car) + 0.38 * car
blur = cv2.GaussianBlur(blur, (0, 0), 15) * RMAX
blur *= (1 - m)

# ---------- 3. Bokeh por capas con convolución normalizada (sin halos) ----------
lin = img ** 2.2
hl = np.clip((lin.max(axis=2, keepdims=True) - 0.75) / 0.25, 0, 1)
lin_b = lin * (1 + 2.5 * hl)  # realzar luces para que el bokeh 'brille'
bg_w = (1 - cv2.dilate(m, np.ones((9, 9), np.uint8)))[..., None]

def disk(rad):
    k = np.zeros((2 * rad + 1, 2 * rad + 1), np.float32)
    cv2.circle(k, (rad, rad), rad, 1, -1, cv2.LINE_AA)
    return k / k.sum()

radii = [0, 2, 4, 7, 11, 16, 21, 26]
layers = []
for rad in radii:
    if rad == 0:
        layers.append(lin)
        continue
    k = disk(rad)
    num = cv2.filter2D(lin_b * bg_w, -1, k)
    den = cv2.filter2D(bg_w, -1, k)[..., None]
    layers.append(num / np.maximum(den, 1e-4))
out = np.zeros_like(lin)
rs = np.array(radii, np.float32)
for i in range(len(radii) - 1):
    lo, hi = rs[i], rs[i + 1]
    w = np.clip((blur - lo) / (hi - lo), 0, 1)
    sel = ((blur >= lo) & (blur <= hi))[..., None]
    mix = layers[i] * (1 - w[..., None]) + layers[i + 1] * w[..., None]
    out = np.where(sel, mix, out)
out = np.where((blur > rs[-1])[..., None], layers[-1], out)
mm = m[..., None]
out = out * (1 - mm) + lin * mm
out = np.clip(out, 0, 4) ** (1 / 2.2)
out = np.clip(out, 0, 1)

# ---------- 4. Nitidez de sujeto + microcontraste ----------
def unsharp(x, s, a):
    return np.clip(x + a * (x - cv2.GaussianBlur(x, (0, 0), s)), 0, 1)

sharp = unsharp(unsharp(out, 1.0, 0.45), 12, 0.12)
out = out * (1 - mm) + sharp * mm

base = out.copy()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = ((xx - W * 0.4) / (W * 0.9)) ** 2 + ((yy - H * 0.55) / (H * 0.85)) ** 2
rng = np.random.default_rng(7)


def curve(x, pts):
    xs, ys = zip(*pts)
    return np.interp(x, xs, ys).astype(np.float32)


def sat(x, f):
    g = x.mean(axis=2, keepdims=True)
    return np.clip(g + (x - g) * f, 0, 1)


def save(x, name):
    cv2.imwrite(f"{outdir}/{name}_{ver}.jpg", np.clip(x * 255 + 0.5, 0, 255).astype(np.uint8),
                [cv2.IMWRITE_JPEG_QUALITY, 95])


# A) Editorial: limpio, natural, contraste suave en S
a = curve(base, [(0, 0.015), (0.25, 0.23), (0.5, 0.51), (0.75, 0.78), (1, 0.99)])
a = sat(a, 1.08)
a *= (1 - 0.22 * np.clip(vig, 0, 1))[..., None]
save(np.clip(a, 0, 1), "foto-2cv_editorial")

# B) Cine cálido: luces doradas, sombras teal
c = curve(base, [(0, 0.03), (0.2, 0.17), (0.5, 0.5), (0.8, 0.83), (1, 0.97)])
lum = c.mean(axis=2, keepdims=True)
sh = np.clip(1 - lum * 2, 0, 1)
hi_ = np.clip(lum * 2 - 1, 0, 1)
c = c + sh * np.array([0.035, 0.02, -0.01]) + hi_ * np.array([-0.04, 0.0, 0.035])  # BGR
c = sat(np.clip(c, 0, 1), 1.05)
c *= (1 - 0.32 * np.clip(vig, 0, 1))[..., None]
save(np.clip(c, 0, 1), "foto-2cv_cine")

# C) Film tipo Portra: negros levantados, tonos cremosos, grano
f = curve(base, [(0, 0.06), (0.25, 0.27), (0.5, 0.52), (0.8, 0.8), (1, 0.95)])
f = f * np.array([0.97, 1.0, 1.03])  # BGR: un punto cálido
f = sat(np.clip(f, 0, 1), 0.9)
grain = rng.normal(0, 1, (H, W)).astype(np.float32)
grain = cv2.GaussianBlur(grain, (0, 0), 0.9) * 0.035
f = f + grain[..., None] * (0.6 + 0.4 * (1 - f.mean(axis=2, keepdims=True)))
f *= (1 - 0.25 * np.clip(vig, 0, 1))[..., None]
save(np.clip(f, 0, 1), "foto-2cv_film")

cv2.imwrite(f"{outdir}/../../03_trabajo/mascaras/mapa-desenfoque.png",
            np.clip(blur / RMAX * 255, 0, 255).astype(np.uint8))
print("ok")
