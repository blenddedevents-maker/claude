# Extrae el logo FRENESI (letras blancas) de la referencia y lo vectoriza a SVG.
# Uso: python3 03_trabajo/vectorizar_logo.py
import numpy as np, potrace
from PIL import Image, ImageFilter
im = Image.open('01_referencias/visual/flyer-anterior-frenesi_21nov.jpg').convert('RGB')
c = im.crop((262, 55, 612, 128)); c = c.resize((c.width*8, c.height*8), Image.LANCZOS)
a = np.asarray(c).astype(int); sat = a.max(-1) - a.min(-1)
m = Image.fromarray((((a[..., 1] > 205) & (sat < 45))*255).astype('uint8'))
m = m.filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(9)).point(lambda v: 255 if v > 128 else 0)
m = m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: 255 if v > 128 else 0)
m = np.asarray(m) > 128
ys, xs = np.where(m); m = m[ys.min():ys.max()+1, xs.min():xs.max()+1]
pad = np.zeros((m.shape[0]+20, m.shape[1]+20), bool); pad[10:-10, 10:-10] = m; H, W = pad.shape
plist = potrace.Bitmap(~pad).trace(turdsize=200, alphamax=1.0, opticurve=True, opttolerance=0.4)
d = []
for cv in plist:
    s = cv.start_point; d.append(f"M{s.x:.1f},{s.y:.1f}")
    for seg in cv.segments:
        if seg.is_corner: d.append(f"L{seg.c.x:.1f},{seg.c.y:.1f}L{seg.end_point.x:.1f},{seg.end_point.y:.1f}")
        else: d.append(f"C{seg.c1.x:.1f},{seg.c1.y:.1f} {seg.c2.x:.1f},{seg.c2.y:.1f} {seg.end_point.x:.1f},{seg.end_point.y:.1f}")
    d.append("Z")
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><path fill="#ffffff" fill-rule="evenodd" d="{"".join(d)}"/></svg>'
open('02_assets/generados/logo-frenesi_vector_v01.svg', 'w').write(svg)
print(W, H, len(plist))
