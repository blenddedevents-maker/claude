"""Inpainting local (SD 1.5 inpainting, CPU). Solo se reemplaza la zona enmascarada; el resto queda idéntico.
Uso: python inpaint.py entrada.jpg salida_SEED.jpg seeds paso   (paso = quitar-vaso | mano)"""
import sys, torch, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from diffusers import StableDiffusionInpaintPipeline

SRC, OUT, SEEDS, STEP = sys.argv[1], sys.argv[2], [int(s) for s in sys.argv[3].split(',')], sys.argv[4]
CFG = {
    'quitar-vaso': dict(
        box=(700, 1450, 1450, 2200),
        polys=[[(975, 1680), (1285, 1680), (1290, 2060), (1060, 2065), (975, 2000)]],
        prompt="black cotton long-sleeve top, dark crowd in a concert arena at night, low light, photo",
        neg="cup, glass, drink, hand, fingers, object, bright, white, text"),
    'mano': dict(
        box=(430, 1660, 850, 2080),
        polys=[[(555, 1820), (700, 1815), (800, 1840), (810, 1925), (700, 1945), (555, 1945)]],
        prompt="photo, close-up of a woman's hand with long glossy light pink manicured nails gently resting on the side "
               "of a man's black jacket at his waist, her black sleeve, very dark concert, dim light, realistic skin, sharp fingers",
        neg="cup, glass, drink, extra fingers, fused fingers, deformed hand, bracelet, watch, white sleeve, cartoon, overexposed"),
}[STEP]

orig = Image.open(SRC).convert('RGB')
mask = Image.new('L', orig.size, 0)
for p in CFG['polys']: ImageDraw.Draw(mask).polygon(p, fill=255)
box = CFG['box']; crop, mcrop = orig.crop(box), mask.crop(box)
S = 512
pipe = StableDiffusionInpaintPipeline.from_pretrained(
    'stable-diffusion-v1-5/stable-diffusion-inpainting', variant='fp16', torch_dtype=torch.float32, safety_checker=None)
torch.set_num_threads(4)
for seed in SEEDS:
    r = pipe(prompt=CFG['prompt'], negative_prompt=CFG['neg'], image=crop.resize((S, S), Image.LANCZOS),
             mask_image=mcrop.resize((S, S)), num_inference_steps=30, guidance_scale=7.5,
             generator=torch.Generator().manual_seed(seed)).images[0].resize(crop.size, Image.LANCZOS)
    soft = mcrop.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(6))
    out = orig.copy(); out.paste(Image.composite(r, crop, soft), box[:2])
    out.save(OUT.replace('SEED', str(seed)), quality=95); print('ok', seed, flush=True)
