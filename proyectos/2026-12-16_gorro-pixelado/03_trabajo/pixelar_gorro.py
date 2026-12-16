"""Pixela el gorro rojo siguiendolo frame a frame por color.
Se pixela solo la forma del gorro (en bloques), no un rectangulo, para no tapar la cara.
Uso: python pixelar_gorro.py entrada.mp4 salida_sin_audio.mp4 [debug_dir]"""
import sys, os, subprocess, collections
import cv2, numpy as np

src, dst = sys.argv[1], sys.argv[2]
debug = sys.argv[3] if len(sys.argv) > 3 else None
BLOCK = 12          # tamaño del pixel
DILATE = 14         # margen alrededor del gorro (px)
BRIM = 3            # corte respecto al borde inferior del gorro (px); el logo esta en el puño, justo encima

cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS)
ok, frame = cap.read()
H, W = frame.shape[:2]
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
    '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-crf', '16',
    '-preset', 'slow', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)

gw, gh = (W + BLOCK - 1) // BLOCK, (H + BLOCK - 1) // BLOCK
prev = None
cut = None            # fila a partir de la cual nunca se pixela (la cara)
hist = collections.deque(maxlen=3)   # union de las ultimas mascaras para que no parpadee
i = 0
while ok:
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    red = cv2.inRange(hsv, (0, 170, 60), (8, 255, 255)) | cv2.inRange(hsv, (170, 170, 60), (180, 255, 255))
    roi = np.zeros_like(red)
    if prev is None:
        roi[int(H*.3):int(H*.55), int(W*.25):int(W*.75)] = 255
    else:
        cx, cy = prev
        roi[max(0, cy-120):cy+120, max(0, cx-120):cx+120] = 255
    m = cv2.morphologyEx(red & roi, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((17, 17), np.uint8))  # rellena logo blanco
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    hat = np.zeros_like(m)
    if n > 1:
        k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
        if st[k, cv2.CC_STAT_AREA] > 800:
            prev = (int(cen[k][0]), int(cen[k][1]))
            x, y, w, h, _ = st[k]
            # trozos rojos cercanos (pliegue superior del gorro)
            for j in range(1, n):
                xj, yj, wj, hj, aj = st[j]
                if aj > 150 and xj < x + w and xj + wj > x and yj + hj > y - 60 and yj < y + h:
                    hat[lab == j] = 255
            # borde inferior del gorro sobre la frente: rojo mas bajo en las columnas centrales
            c0, c1 = int(x + w*.4), int(x + w*.6)
            cols = [np.nonzero(hat[:, c])[0] for c in range(c0, c1)]
            bot = [cc.max() for cc in cols if len(cc)]
            hat = cv2.dilate(hat, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*DILATE+1,)*2))
            if bot:
                c = int(np.median(bot)) + BRIM
                cut = c
    hist.append(hat)
    mask = np.maximum.reduce(list(hist))
    # mascara en rejilla de bloques
    pad = np.zeros((gh*BLOCK, gw*BLOCK), np.uint8); pad[:H, :W] = mask
    g = pad.reshape(gh, BLOCK, gw, BLOCK).max(axis=(1, 3)) > 0
    if g.any():
        fp = np.zeros((gh*BLOCK, gw*BLOCK, 3), np.uint8); fp[:H, :W] = frame
        small = fp.reshape(gh, BLOCK, gw, BLOCK, 3).mean(axis=(1, 3)).astype(np.uint8)
        big = np.repeat(np.repeat(small, BLOCK, 0), BLOCK, 1)[:H, :W]
        gm = np.repeat(np.repeat(g, BLOCK, 0), BLOCK, 1)[:H, :W]
        if cut is not None:
            gm[cut:] = False   # corte exacto por pixel: la cara nunca se pixela
        frame[gm] = big[gm]
    if debug and i % 30 == 0:
        cv2.imwrite(os.path.join(debug, f'd{i:04d}.jpg'), frame)
    ff.stdin.write(frame.tobytes())
    ok, frame = cap.read(); i += 1
ff.stdin.close(); ff.wait()
print('frames', i, 'size', W, H)
