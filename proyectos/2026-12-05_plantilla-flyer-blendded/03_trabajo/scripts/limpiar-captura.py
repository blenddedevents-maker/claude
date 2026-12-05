"""Quita los botones de la captura del visor de imágenes (inpainting) y recorta los bordes redondeados.
Uso: python3 limpiar-captura.py entrada.jpg salida.jpg"""
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1])
mask = np.zeros(im.shape[:2], np.uint8)
for (x, y) in [(933, 80), (1065, 80), (113, 998)]:   # botones: menú, cerrar, lente
    cv2.circle(mask, (x, y), 62, 255, -1)
out = cv2.inpaint(im, mask, 12, cv2.INPAINT_TELEA)
out = out[8:1075, 30:1150]
# suavizar la zona rellenada para que no se note
blur = cv2.GaussianBlur(out, (0, 0), 6)
m = cv2.GaussianBlur(mask[8:1075, 30:1150], (0, 0), 8)[..., None] / 255.0
out = (out * (1 - m) + blur * m).astype(np.uint8)
cv2.imwrite(sys.argv[2], out, [cv2.IMWRITE_JPEG_QUALITY, 95])
print(out.shape)
