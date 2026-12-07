# Extrae el gorro de Papa Noel del cartel de ejemplo -> PNG con transparencia
import cv2, numpy as np, sys
src = '01_referencias/visual/cartel-ejemplo-bad-santa.jpg'
out = '02_assets/generados/gorro-navidad.png'
img = cv2.imread(src)
x0, y0, x1, y1 = 320, 400, 720, 695
crop = img[y0:y1, x0:x1].copy()
h, w = crop.shape[:2]
b, g, r = [crop[..., i].astype(int) for i in range(3)]
mx = np.maximum(np.maximum(r, g), b); mn = np.minimum(np.minimum(r, g), b)
red = (r > 110) & (r - g > 60) & (r - b > 50)
white = (mn > 165) & (mx - mn < 30) & ~((b - r > 8) & (mn < 225))
mask = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
mask[red | white] = cv2.GC_PR_FGD
mask[red] = cv2.GC_FGD
# fuera: semaforo de la derecha (luz roja / amarilla) y zona de piel del oso
yy, xx = np.mgrid[0:h, 0:w]
gx, gy = xx + x0, yy + y0
mask[(gx > 663) & (gy < 607)] = cv2.GC_BGD
brown = (r - b > 60) & (g - b > 25) & ~red
mask[brown] = cv2.GC_BGD
dark = mx < 70
mask[dark] = cv2.GC_BGD
bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
cv2.grabCut(crop, mask, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
fg = np.isin(mask, [cv2.GC_FGD, cv2.GC_PR_FGD]).astype(np.uint8)
# componente mayor + rellenar huecos
n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); fg = (lab == k).astype(np.uint8)
inv = 1 - fg; n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
for i in range(1, n):
    xs, ys, ww, hh, a = st[i]
    if xs > 0 and ys > 0 and xs + ww < w and ys + hh < h: fg[lab == i] = 1
fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
alpha = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 1.0)
alpha = np.clip((alpha - 0.15) / 0.7, 0, 1)
rgba = np.dstack([crop, (alpha * 255).astype(np.uint8)])
cv2.imwrite(out, rgba)
print('offset', x0, y0, 'size', w, h)
