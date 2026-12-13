import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops
SRC='../02_assets/entrada/flyer-vol2-original.jpg'
OUT='../04_salidas/borradores/flyer-top-secret-vol2_v02.jpg'
img=Image.open(SRC).convert('RGB'); W,H=img.size
a=np.asarray(img).astype(np.float32)/255
R,G,B=a[...,0],a[...,1],a[...,2]
yy,xx=np.mgrid[0:H,0:W]

# --- máscara título: conserva lo brillante dentro de una elipse suave
E=lambda cx,cy,rx,ry: np.exp(-(((xx-cx)/rx)**4+((yy-cy)/ry)**4))
ell=np.maximum.reduce([E(460,325,240,125),E(415,520,390,115),E(445,720,285,125)])
br=np.clip((R-0.70)/(0.84-0.70),0,1)
tm=np.asarray(Image.fromarray((br*ell*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)/255
# --- máscara textos blancos (fecha, logo, artistas)
txtzone=(yy<185)|((yy>850)&(yy<1165)&(xx>150)&(xx<700))
wt=(np.minimum(np.minimum(R,G),B)>0.82)&txtzone
w=Image.fromarray(wt.astype(np.uint8)*255).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
wm=np.asarray(w).astype(np.float32)/255

# --- fondo oscuro y misterioso
lum=0.3*R+0.59*G+0.11*B
dark=np.stack([R,G,B],-1)
dark=dark*0.75+lum[...,None]*0.25          # algo desaturado
dark=np.power(dark,2.6)*0.32                # curva: hunde medios
tint=np.array([1.0,0.35,0.45])              # granate frío
dark=dark*tint
# viñeta fuerte
cx,cy=W/2,H*0.42
d=np.sqrt(((xx-cx)/(W*0.62))**2+((yy-cy)/(H*0.62))**2)
vig=np.clip(1.05-d*1.1,0.05,1.0)[...,None]
dark=dark*vig
# niebla roja tenue detrás del título
glow=np.exp(-(((xx-W/2)/(W*0.42))**2+((yy-H*0.39)/(H*0.2))**2))[...,None]
dark=dark+glow*np.array([0.22,0.0,0.03])*0.35

# título: un poco más contraste, mantiene brillo
title=np.clip(np.power(np.stack([R,G,B],-1),1.15)*1.03,0,1)
out=dark*(1-tm[...,None])+title*tm[...,None]
orig=np.stack([R,G,B],-1)
out=out*(1-wm[...,None])+orig*wm[...,None]
# grano
rng=np.random.default_rng(7)
out=np.clip(out+rng.normal(0,0.012,(H,W,1)),0,1)
base=Image.fromarray((out*255).astype(np.uint8))


base.save(OUT,quality=95)
print('ok',OUT)
