import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops
SRC='../02_assets/entrada/flyer-original.jpg'
OUT='../04_salidas/borradores/flyer-top-secret-2-0_v04.jpg'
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

# --- "2.0" fundido con el título: tubo de caramelo con sombreado cilíndrico
from scipy import ndimage as ndi
font=ImageFont.truetype('fuentes/Lobster-Regular.ttf',225)
txt='2.0'
L=Image.new('L',(W,H),0); ImageDraw.Draw(L).text((0,0),txt,font=font,fill=255)
bb=L.getbbox(); tw,th=bb[2]-bb[0],bb[3]-bb[1]
X,Y=812,300
mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).text((X-bb[0],Y-bb[1]),txt,font=font,fill=255)
mask=mask.rotate(-8,center=(X+tw/2,Y+th/2),resample=Image.BICUBIC)
mask=mask.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(3))   # tubos gordos y redondeados
mb=np.asarray(mask)>128
mk=np.asarray(mask.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32)/255
# cilindro: radio local = máximo de la distancia en el entorno
d=ndi.distance_transform_edt(mb)
r=ndi.grey_dilation(d,size=(31,31)); r=ndi.gaussian_filter(r,4)+1e-3
t=np.clip(d/r,0,1)
hgt=np.sqrt(np.clip(1-(1-t)**2,0,1))*r
hgt=ndi.gaussian_filter(hgt,1.5)
gy,gx=np.gradient(hgt)
n=np.stack([-gx,-gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
lv=np.array([-0.45,-0.65,0.6]); lv/=np.linalg.norm(lv)
diff=np.clip((n*lv).sum(-1),0,1)
half=lv+np.array([0,0,1]); half/=np.linalg.norm(half)
nh=np.clip((n*half).sum(-1),0,1)
spec=nh**70*0.9+nh**14*0.18
# rayas diagonales que "envuelven" el tubo (se curvan con la altura)
ph=(xx*0.60-yy*0.80)/9.5+hgt*0.06
st=0.5+0.5*np.tanh((np.sin(ph)-0.3)*5)
red_l=np.array([0.90,0.03,0.10]); red_d=np.array([0.42,0.0,0.04])
wh_l=np.array([0.98,0.86,0.86]);  wh_d=np.array([0.70,0.40,0.45])
sh=np.clip(0.15+0.95*diff,0,1)[...,None]
red=red_d+(red_l-red_d)*sh; wh=wh_d+(wh_l-wh_d)*sh
candy=red*(1-st[...,None])+wh*st[...,None]
rim=(np.clip(1-t*2.2,0,1)**1.5)[...,None]               # borde oscuro como las letras
candy=candy*(1-0.7*rim)+spec[...,None]*(1-rim)
candy=np.clip(candy,0,1)
shadow=np.asarray(mask.filter(ImageFilter.GaussianBlur(16))).astype(np.float32)/255
shadow=np.roll(np.roll(shadow,16,0),6,1)
o=np.asarray(base).astype(np.float32)/255
o=o*(1-0.75*shadow[...,None])
o=o*(1-mk[...,None])+candy*mk[...,None]
# la "p" por delante: el 2 sale de detrás de la letra
pm=((tm>0.5)&(xx<842)&(yy<540)).astype(np.uint8)*255
pm=np.asarray(Image.fromarray(pm).filter(ImageFilter.GaussianBlur(1))).astype(np.float32)[...,None]/255
o=o*(1-pm)+title*pm
Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(OUT,quality=95)
print('ok',OUT)
