"""Recorta la mano real de ella (de la foto original) y la coloca en la cintura de él sobre la versión sin vaso.
Uso: mover_mano.py original.jpg sin_vaso.jpg salida.jpg dx dy"""
import sys, cv2, numpy as np
orig, base = cv2.imread(sys.argv[1]), cv2.imread(sys.argv[2])
dx, dy = int(sys.argv[4]), int(sys.argv[5])
X0, Y0, X1, Y1 = 1040, 1760, 1300, 2060
c = orig[Y0:Y1, X0:X1].astype(np.float32)
b, g, r = c[..., 0], c[..., 1], c[..., 2]
skin = ((r - g > 12) & (r > 70)).astype(np.uint8)
skin[:60, :] = 0                                   # fuera reflejos del vaso
skin = cv2.morphologyEx(skin, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(skin)
skin = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
cnt, _ = cv2.findContours(skin, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
full = np.zeros_like(skin); cv2.drawContours(full, cnt, -1, 1, -1)   # rellenar huecos
# huecos entre dedos (vaso gris) -> oscurecer al tono de la chaqueta
gap = (full > 0) & ~((r - g > 6) & (r > 55))
patch = c.copy(); patch[gap] = patch[gap] * 0.25
alpha = cv2.GaussianBlur(full.astype(np.float32), (0, 0), 2.0)
# la muñeca (lado derecho/arriba) se funde con la manga negra
h, w = full.shape
ramp = np.clip((w - 40 - np.arange(w)) / 50.0, 0, 1)[None, :]
alpha = (alpha * ramp)[..., None]
out = base.astype(np.float32)
ty, tx = Y0 + dy, X0 + dx
reg = out[ty:ty + h, tx:tx + w]
out[ty:ty + h, tx:tx + w] = reg * (1 - alpha) + patch * alpha
cv2.imwrite(sys.argv[3], np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])
