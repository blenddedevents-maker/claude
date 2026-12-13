import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops
SRC='../02_assets/entrada/flyer-original.jpg'
OUT='../04_salidas/borradores/flyer-top-secret-2-0_v01.jpg'
img=Image.open(SRC).convert('RGB'); W,H=img.size
a=np.asarray(img).astype(np.float32)/255
R,G,B=a[...,0],a[...,1],a[...,2]
yy,xx=np.mgrid[0:H,0:W]

# --- máscara título (letras de caramelo)
box=(xx>60)&(xx<1040)&(yy>235)&(yy<835)
red=(R>185/255)&(G<75/255); white=(R>215/255)&(G>140/255)&(B>140/255)
t=Image.fromarray(((red|white)&box).astype(np.uint8)*255)
t=t.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.MinFilter(7))
t=t.filter(ImageFilter.GaussianBlur(6))
tm=np.asarray(t).astype(np.float32)/255
# --- máscara textos blancos (fecha, logo, artistas)
txtzone=(yy<210)|((yy>870)&(yy<1215)&(xx>220)&(xx<900))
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

# --- "2.0" estilo caramelo
font=ImageFont.truetype('fuentes/Lobster-Regular.ttf',230)
txt='2.0'
L=Image.new('L',(W,H),0); ImageDraw.Draw(L).text((0,0),txt,font=font,fill=255)
bb=L.getbbox(); tw,th=bb[2]-bb[0],bb[3]-bb[1]
X,Y=1060-tw,250   # a la derecha de "Top"
mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).text((X-bb[0],Y-bb[1]),txt,font=font,fill=255)
mask=mask.rotate(-8,center=(X+tw/2,Y+th/2),resample=Image.BICUBIC)
# rayas diagonales
s=((xx*0.7+yy*0.7)//26)%2==0
stripes=np.where(s[...,None],[0.97,0.93,0.92],[0.82,0.03,0.09])
# volumen: sombreado por distancia al borde
mk=np.asarray(mask).astype(np.float32)/255
inner=np.asarray(mask.filter(ImageFilter.GaussianBlur(9))).astype(np.float32)/255
hl=np.asarray(mask.filter(ImageFilter.GaussianBlur(5))).astype(np.float32)/255
shift=np.roll(np.roll(hl,6,0),6,1)
shade=(0.55+0.55*inner)[...,None]
spec=np.clip((hl-shift)*3,0,1)[...,None]
candy=np.clip(stripes*shade+spec*0.7,0,1)
# contorno blanco fino + sombra + resplandor rojo
outline=np.asarray(mask.filter(ImageFilter.MaxFilter(7))).astype(np.float32)/255
shadow=np.asarray(mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(12))).astype(np.float32)/255
shadow=np.roll(np.roll(shadow,10,0),8,1)
glow2=np.asarray(mask.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(30))).astype(np.float32)/255
o=np.asarray(base).astype(np.float32)/255
o=o+glow2[...,None]*np.array([0.45,0.02,0.06])*0.7
o=o*(1-0.75*shadow[...,None])
o=o*(1-outline[...,None])+np.array([0.45,0.0,0.05])*outline[...,None]
o=o*(1-mk[...,None])+candy*mk[...,None]
o=np.clip(o,0,1)
Image.fromarray((o*255).astype(np.uint8)).save(OUT,quality=95)
print('ok',OUT)
