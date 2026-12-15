# v02: añade 17/12 DOWNMONKEY, VALENCIA (tras 12/12) y 26/12 PUB GLOPS, ULLDECONA (tras 24/12),
# partiendo del original. Filas 18/12-24/12 bajan 42 px; filas 31/12 bajan 84 px.
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC='02_assets/entrada/cartel-diciembre_original.png'; OUT=sys.argv[1]
FONT='03_trabajo/fuentes/Oswald.ttf'; SIZE=34; W=560
TXT=np.array([46,17,21],float); STEP=42
NUEVAS=[(421,'17/12','DOWNMONKEY, VALENCIA'),(630,'26/12','PUB GLOPS, ULLDECONA')]
im=np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
y0,y1,x0,x1=409,670,295,745
bgblur=cv2.GaussianBlur(im,(0,0),9); lum=im.mean(2); bl=bgblur.mean(2)
mask=np.zeros(lum.shape,np.uint8); reg=(slice(y0,y1),slice(x0,x1))
mask[reg]=((bl[reg]-lum[reg])>18).astype(np.uint8)*255
mask=cv2.dilate(mask,np.ones((5,5),np.uint8)); mask[:y0]=0
clean=cv2.inpaint(im.clip(0,255).astype(np.uint8),mask,6,cv2.INPAINT_TELEA).astype(np.float32)
bg=clean.mean(2); alpha=np.clip((bg-lum)/np.maximum(bg-TXT.mean(),1),0,1)*(mask>0)
alpha[:y0]=0; alpha[y1:]=0
sh=np.zeros_like(alpha)
a1=alpha.copy(); a1[584:]=0; sh[STEP:]+=a1[:-STEP]          # 18/12 ... 24/12
a2=alpha.copy(); a2[:584]=0; sh[2*STEP:]+=a2[:-2*STEP]      # 31/12 x2
sh=np.clip(sh,0,1)
out=clean*(1-sh[...,None])+TXT*sh[...,None]
H,Wd=lum.shape; layer=Image.new('L',(Wd*2,H*2),0); d=ImageDraw.Draw(layer)
f=ImageFont.truetype(FONT,SIZE*2); f.set_variation_by_axes([W]); off=f.getbbox('2')[1]
for top,fecha,sala in NUEVAS:
    d.text((306*2-f.getbbox(fecha)[0],top*2-off),fecha,font=f,fill=255)
    d.text((409*2-f.getbbox(sala)[0],top*2-off),sala,font=f,fill=255)
layer=layer.resize((Wd,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.35))
na=np.asarray(layer).astype(np.float32)/255*0.97
out=out*(1-na[...,None])+TXT*na[...,None]
rng=np.random.default_rng(1); touched=np.clip(np.maximum(na,sh)+(mask>0),0,1)
out+=rng.normal(0,5,out.shape)*touched[...,None]
Image.fromarray(out.clip(0,255).astype(np.uint8)).save(OUT)
