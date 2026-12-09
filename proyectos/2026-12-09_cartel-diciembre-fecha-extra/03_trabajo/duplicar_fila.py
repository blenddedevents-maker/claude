# Duplica la fila "31/12 ¿¿¿¿¿¿...........??????" justo debajo (paso de linea 42 px)
import sys, cv2, numpy as np
src_path, out_path = sys.argv[1], sys.argv[2]
img = cv2.imread(src_path).astype(np.float32)
X0, X1 = 296, 730          # columnas de la fila
Y0, Y1 = 582, 628          # banda de la fila 31/12 (incluye descendentes de ¿)
PITCH = 42                 # separacion entre filas del listado
TEXT = np.array([28, 22, 34], np.float32)  # color del texto (BGR, granate oscuro)

band = img[Y0:Y1, X0:X1]
lum = band.mean(axis=2)
mask = (band.max(axis=2) < 120).astype(np.uint8)  # solo tinta oscura, no el rojo de los labios
mask = cv2.dilate(mask, np.ones((5, 5), np.uint8))
# fondo de la fila original sin texto
bg = cv2.inpaint(band.astype(np.uint8), mask * 255, 9, cv2.INPAINT_TELEA).astype(np.float32)
# alfa del texto (cuanto se oscurece respecto al fondo)
alpha = (bg.max(axis=2) - band.max(axis=2)) / np.maximum(bg.max(axis=2) - TEXT.max(), 1)
alpha = np.clip(alpha, 0, 1) * (mask > 0)
alpha = alpha[..., None]

T0 = Y0 + PITCH
tgt = img[T0:T0 + (Y1 - Y0), X0:X1]
# capa final: texto copiado con su propio grano
comp = tgt * (1 - alpha) + (band - bg * (1 - alpha)) * (alpha > 0)
img[T0:T0 + (Y1 - Y0), X0:X1] = np.clip(comp, 0, 255)
cv2.imwrite(out_path, img.astype(np.uint8))
