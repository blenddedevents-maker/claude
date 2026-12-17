"""Pixela el gorro rojo trabajando directamente en YUV 4:2:0 (sin pasar el vídeo a RGB),
para que todo lo que no es el gorro quede con los mismos píxeles que el original.
La deteccion (seguimiento por color) es la misma que en pixelar_gorro.py.
Uso: python pixelar_gorro_yuv.py entrada.mp4 salida.mp4 [crf]"""
import sys, subprocess, collections, json
import cv2, numpy as np

src, dst = sys.argv[1], sys.argv[2]
BLOCK = 12          # tamaño del pixel (luma); en croma = 6
DILATE = 14         # margen alrededor del gorro (px)
BRIM = 3            # corte bajo el borde inferior del gorro: la cara nunca se pixela
CRF = sys.argv[3] if len(sys.argv) > 3 else '12'   # 12 = casi sin perdida; 1-2 = practicamente identico (no usar 0: perfil 4:4:4 que el iPhone no reproduce)

info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
    '-show_entries', 'stream=width,height,avg_frame_rate:stream_side_data=rotation', '-of', 'json', src]))['streams'][0]
w0, h0 = info['width'], info['height']
rot = abs(int(info.get('side_data_list', [{}])[0].get('rotation', 0)))
W, H = (h0, w0) if rot in (90, 270) else (w0, h0)
fps = info['avg_frame_rate']

dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'],
                       stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y',
    '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{W}x{H}', '-r', fps, '-i', '-',
    '-i', src, '-map', '0:v', '-map', '1:a?', '-map_metadata', '1',
    '-c:v', 'libx264', '-preset', 'slower', '-crf', CRF, '-tune', 'film', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
    '-c:a', 'copy', '-movflags', '+faststart', dst], stdin=subprocess.PIPE)

fsz = W*H*3//2
gw, gh = (W + BLOCK - 1)//BLOCK, (H + BLOCK - 1)//BLOCK

def pixelate(plane, g, b, cut):
    h, w = plane.shape
    gh_, gw_ = g.shape
    pad = np.zeros((gh_*b, gw_*b), np.float32); pad[:h, :w] = plane
    pad[h:, :] = pad[h-1:h, :] if h < gh_*b else pad[h:, :]
    small = pad.reshape(gh_, b, gw_, b).mean(axis=(1, 3))
    big = np.repeat(np.repeat(np.round(small).astype(np.uint8), b, 0), b, 1)[:h, :w]
    m = np.repeat(np.repeat(g, b, 0), b, 1)[:h, :w].copy()
    if cut is not None:
        m[cut:] = False
    plane[m] = big[m]

prev, cut = None, None
hist = collections.deque(maxlen=3)
n = 0
while True:
    buf = dec.stdout.read(fsz)
    if len(buf) < fsz: break
    yuv = np.frombuffer(buf, np.uint8).copy()
    Y = yuv[:W*H].reshape(H, W)
    U = yuv[W*H:W*H*5//4].reshape(H//2, W//2)
    V = yuv[W*H*5//4:].reshape(H//2, W//2)

    bgr = cv2.cvtColor(yuv.reshape(H*3//2, W), cv2.COLOR_YUV2BGR_I420)   # solo para detectar
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    red = cv2.inRange(hsv, (0, 170, 60), (8, 255, 255)) | cv2.inRange(hsv, (170, 170, 60), (180, 255, 255))
    roi = np.zeros_like(red)
    if prev is None:
        roi[int(H*.3):int(H*.55), int(W*.25):int(W*.75)] = 255
    else:
        cx, cy = prev
        roi[max(0, cy-120):cy+120, max(0, cx-120):cx+120] = 255
    m = cv2.morphologyEx(red & roi, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((17, 17), np.uint8))
    k_n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    hat = np.zeros_like(m)
    if k_n > 1:
        k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
        if st[k, cv2.CC_STAT_AREA] > 800:
            prev = (int(cen[k][0]), int(cen[k][1]))
            x, y, w, h, _ = st[k]
            for j in range(1, k_n):
                xj, yj, wj, hj, aj = st[j]
                if aj > 150 and xj < x + w and xj + wj > x and yj + hj > y - 60 and yj < y + h:
                    hat[lab == j] = 255
            c0, c1 = int(x + w*.4), int(x + w*.6)
            bot = [c.max() for c in (np.nonzero(hat[:, cc])[0] for cc in range(c0, c1)) if len(c)]
            hat = cv2.dilate(hat, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*DILATE+1,)*2))
            if bot:
                cut = int(np.median(bot)) + BRIM
    hist.append(hat)
    mask = np.maximum.reduce(list(hist))
    pad = np.zeros((gh*BLOCK, gw*BLOCK), np.uint8); pad[:H, :W] = mask
    g = pad.reshape(gh, BLOCK, gw, BLOCK).max(axis=(1, 3)) > 0
    if g.any():
        pixelate(Y, g, BLOCK, cut)
        pixelate(U, g, BLOCK//2, None if cut is None else cut//2)
        pixelate(V, g, BLOCK//2, None if cut is None else cut//2)
    enc.stdin.write(yuv.tobytes())
    n += 1
enc.stdin.close(); enc.wait(); dec.wait()
print('frames', n, f'{W}x{H}', fps)
