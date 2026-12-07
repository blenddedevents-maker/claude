# Mejora de nitidez con Real-ESRGAN x4plus (CPU) y reducción a 1080x1920
import sys, glob, os, time, torch, numpy as np
from PIL import Image
from spandrel import ModelLoader
torch.set_num_threads(os.cpu_count())
model_path, src, dst = sys.argv[1:4]
limit = int(sys.argv[4]) if len(sys.argv) > 4 else None
m = ModelLoader().load_from_file(model_path).eval()
TILE, PAD = 320, 16
def run(x):
    _, _, h, w = x.shape; s = 4
    out = torch.zeros(1, 3, h*s, w*s)
    for y0 in range(0, h, TILE):
        for x0 in range(0, w, TILE):
            y1, x1 = min(y0+TILE, h), min(x0+TILE, w)
            ya, xa = max(y0-PAD, 0), max(x0-PAD, 0)
            yb, xb = min(y1+PAD, h), min(x1+PAD, w)
            with torch.inference_mode():
                o = m(x[:, :, ya:yb, xa:xb])
            out[:, :, y0*s:y1*s, x0*s:x1*s] = o[:, :, (y0-ya)*s:(y0-ya+y1-y0)*s, (x0-xa)*s:(x0-xa+x1-x0)*s]
    return out
files = sorted(glob.glob(f"{src}/*.png"))[:limit]
for f in files:
    t = time.time()
    a = np.asarray(Image.open(f).convert("RGB"), dtype=np.float32) / 255
    y = run(torch.from_numpy(a).permute(2, 0, 1)[None]).clamp(0, 1)[0].permute(1, 2, 0).numpy()
    img = Image.fromarray((y * 255).round().astype(np.uint8)).resize((1080, 1920), Image.LANCZOS)
    img.save(f"{dst}/{os.path.basename(f)}"); print(f, round(time.time()-t, 1), flush=True)
