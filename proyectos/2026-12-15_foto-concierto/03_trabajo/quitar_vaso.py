"""Quita el vaso con relleno clásico (OpenCV Telea) guiado solo por píxeles oscuros + grano. Uso: quitar_vaso.py entrada salida"""
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1])
m = np.zeros(im.shape[:2], np.uint8)
cv2.fillPoly(m, [np.array([(978, 1680), (1290, 1680), (1295, 2070), (1060, 2072), (985, 2010)])], 255)
m = cv2.dilate(m, np.ones((17, 17), np.uint8))
lum = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
ring = cv2.dilate(m, np.ones((61, 61), np.uint8)) & ~m
dark = np.median(im[(ring > 0) & (lum < 28)], axis=0)
guide = im.copy()
bright = (ring > 0) & (lum >= 28)
guide[bright] = dark                       # que el pantalón/vaso no contamine el relleno
fill = cv2.inpaint(guide, m | bright.astype(np.uint8) * 255, 30, cv2.INPAINT_TELEA).astype(np.float32)
fill = cv2.GaussianBlur(fill, (0, 0), 8)
fill += np.random.default_rng(0).normal(0, 3.5, im.shape).astype(np.float32)
soft = (cv2.GaussianBlur(m, (0, 0), 5) / 255.)[..., None]
out = np.clip(im * (1 - soft) + fill * soft, 0, 255).astype(np.uint8)
cv2.imwrite(sys.argv[2], out, [cv2.IMWRITE_JPEG_QUALITY, 96])
