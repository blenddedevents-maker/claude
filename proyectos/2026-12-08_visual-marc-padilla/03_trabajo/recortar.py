# Recorta al artista de las fotos con rembg -> PNG con alpha
import sys
from rembg import remove, new_session
from PIL import Image
ses = new_session("isnet-general-use")
for src, dst in zip(sys.argv[1::2], sys.argv[2::2]):
    im = Image.open(src).convert("RGB")
    out = remove(im, session=ses, post_process_mask=True)
    bb = out.getbbox(); out.crop(bb).save(dst); print(dst, out.crop(bb).size)
