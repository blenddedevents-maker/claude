import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops
SRC='../02_assets/entrada/flyer-original.jpg'
OUT='../04_salidas/borradores/flyer-top-secret-2-0_v03.jpg'
img=Image.open(SRC).convert('RGB'); W,H=img.size
a=np.asarray(img).astype(np.float32)/255
R,G,B=a[...,0],a[...,1],a[...,2]
yy,xx=np.mgrid[0:H,0:W]

# --- máscara título: conserva lo brillante dentro de una elipse suave
ell=np.exp(-(((xx-545)/470)**6+((yy-540)/300)**6))
br=np.clip((R-0.70)/(0.84-0.70),0,1)
tm=np.asarray(Image.fromarray((br*ell*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)/255
# --- máscara textos blancos (fecha, logo, artistas)
txtzone=(yy<210)|((yy>855)&(yy<1215)&(xx>220)&(xx<900))
wt=(np.minimum(np.minimum(R,G),B)>0.82)&txtzone
w=Image.fromarray(wt.astype(np.uint8)*255).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
wm=np.asarray(w).astype(np.float32)/255

# --- fondo oscuro y misterioso
lum=0.3*R+0.59*G+0.11*B
dark=np.stack([R,G,B],-1)
dark=dark*0.75+lum[...,None]*0.25          # algo desaturado
dark=np.power(dark,2.2)*0.55                # curva: hunde medios
tint=np.array([1.0,0.35,0.45])              # granate frío
dark=dark*tint
# viñeta fuerte
cx,cy=W/2,H*0.42
d=np.sqrt(((xx-cx)/(W*0.62))**2+((yy-cy)/(H*0.62))**2)
vig=np.clip(1.15-d,0.12,1.0)[...,None]
dark=dark*vig
# niebla roja tenue detrás del título
glow=np.exp(-(((xx-W/2)/(W*0.42))**2+((yy-H*0.39)/(H*0.2))**2))[...,None]
dark=dark+glow*np.array([0.22,0.0,0.03])*0.8

# título: un poco más contraste, mantiene brillo
title=np.clip(np.power(np.stack([R,G,B],-1),1.15)*1.03,0,1)
out=dark*(1-tm[...,None])+title*tm[...,None]
orig=np.stack([R,G,B],-1)
out=out*(1-wm[...,None])+orig*wm[...,None]
# grano
rng=np.random.default_rng(7)
out=np.clip(out+rng.normal(0,0.012,(H,W,1)),0,1)
base=Image.fromarray((out*255).astype(np.uint8))

# --- "2.0" integrado: mismo caramelo 3D, metido detrás de la "p"
font=ImageFont.truetype('fuentes/Lobster-Regular.ttf',200)
txt='2.0'
L=Image.new('L',(W,H),0); ImageDraw.Draw(L).text((0,0),txt,font=font,fill=255)
bb=L.getbbox(); tw,th=bb[2]-bb[0],bb[3]-bb[1]
X,Y=838,305
mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).text((X-bb[0],Y-bb[1]),txt,font=font,fill=255)
mask=mask.filter(ImageFilter.MaxFilter(9))                       # más gordo, como los tubos
mask=mask.rotate(-10,center=(X+tw/2,Y+th/2),resample=Image.BICUBIC)
mask=mask.filter(ImageFilter.GaussianBlur(1.2))
mk=np.asarray(mask).astype(np.float32)/255
# relieve: altura = máscara muy difuminada -> normales -> luz arriba-izquierda
h=np.asarray(mask.filter(ImageFilter.GaussianBlur(10))).astype(np.float32)/255
gy,gx=np.gradient(h*40)
n=np.stack([-gx,-gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
lv=np.array([-0.5,-0.6,0.62]); lv/=np.linalg.norm(lv)
diff=np.clip((n*lv).sum(-1),0,1)
half=lv+np.array([0,0,1]); half/=np.linalg.norm(half)
spec=np.clip((n*half).sum(-1),0,1)**40
# rayas como el título (diagonales, mismos colores)
s_=np.sin((xx*0.62-yy*0.78)/10.5+np.sin(yy/60)*0.6)>0
col=np.where(s_[...,None],[0.93,0.74,0.74],[0.86,0.02,0.08])
candy=np.clip(col*(0.30+0.85*diff[...,None])+spec[...,None]*0.95,0,1)
# sombra de contacto como la del título
shadow=np.asarray(mask.filter(ImageFilter.GaussianBlur(14))).astype(np.float32)/255
shadow=np.roll(np.roll(shadow,14,0),6,1)
o=np.asarray(base).astype(np.float32)/255
o=o*(1-0.7*shadow[...,None])
o=o*(1-mk[...,None])+candy*mk[...,None]
# la "p" de Top queda por delante -> parece una sola pieza
pz=(np.clip((835-xx)/45,0,1)*(yy<520)).astype(np.float32)[...,None]
front=np.clip(tm*1.4,0,1)[...,None]*pz
#o=o*(1-front)+title*front
Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(OUT,quality=95)
print('ok',OUT)
