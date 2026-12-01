import sys, numpy as np
from PIL import Image
from rembg import remove, new_session
src = sys.argv[1]; out = sys.argv[2]
im = Image.open(src).convert("RGB")
for model in ["u2net_human_seg", "isnet-general-use"]:
    s = new_session(model)
    m = remove(im, session=s, only_mask=True)
    m.save(f"{out}/mask_{model}.png")
    print(model, np.array(m).mean())
