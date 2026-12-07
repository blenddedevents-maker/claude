"""Capa de copos de nieve (RGBA) para poner por encima de todo el cartel: copos nítidos pequeños,
medianos con borde suave y unos pocos grandes desenfocados (primer plano). Uso: python3 nieve_v09.py SALIDA.png"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
W, H = 1080, 1350
rng = np.random.default_rng(2312)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def capa(n, rmin, rmax, op, blur):
    a = np.zeros((H, W), np.float32)
    for _ in range(n):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(rmin, rmax)
        m = int(r + 4); y0, y1, x0, x1 = int(max(0, y-m)), int(min(H, y+m)), int(max(0, x-m)), int(min(W, x+m))
        d = np.sqrt((xx[y0:y1, x0:x1]-x)**2 + (yy[y0:y1, x0:x1]-y)**2)
        a[y0:y1, x0:x1] = np.maximum(a[y0:y1, x0:x1], np.clip(r - d + 0.5, 0, 1) * rng.uniform(*op))
    return gaussian_filter(a, blur)
a = capa(320, 1.2, 2.6, (0.7, 1.0), 0.5)           # lejanos, nítidos
a = np.maximum(a, capa(90, 2.8, 5.0, (0.6, 0.9), 1.2))   # medios
a = np.maximum(a, capa(14, 8, 14, (0.35, 0.55), 4.5))    # primer plano, desenfocados
rgba = np.dstack([np.ones((H, W, 3)), np.clip(a, 0, 1)])
Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), "RGBA").save(sys.argv[1]); print("OK")
