# Añade "26/12 PUB GLOPS, ULLDECONA" tras 24/12 y baja las dos filas de 31/12 una línea (42 px).
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC='02_assets/entrada/cartel-diciembre_original.png'; OUT=sys.argv[1]
FONT='03_trabajo/fuentes/Oswald.ttf'; SIZE=float(sys.argv[2]) if len(sys.argv)>2 else 34; W=int(sys.argv[3]) if len(sys.argv)>3 else 560
TXT=np.array([46,17,21],float); STEP=42
im=np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
# 1) máscara del texto de las filas 31/12 (y 584-668) y fondo limpio por inpainting
y0,y1,x0,x1=582,670,295,745
bgblur=cv2.GaussianBlur(im,(0,0),9)
lum=im.mean(2); bl=bgblur.mean(2)
mask=np.zeros(lum.shape,np.uint8); reg=(slice(y0,y1),slice(x0,x1))
mask[reg]=((bl[reg]-lum[reg])>18).astype(np.uint8)*255
mask=cv2.dilate(mask,np.ones((5,5),np.uint8))
clean=cv2.inpaint(im.clip(0,255).astype(np.uint8),mask,6,cv2.INPAINT_TELEA).astype(np.float32)
# 2) alfa del texto original = cuánto se oscurece respecto al fondo limpio
bg=clean.mean(2); alpha=np.clip((bg-lum)/np.maximum(bg-TXT.mean(),1),0,1)*(mask>0)
alpha[:y0]=0; alpha[y1:]=0
out=clean.copy()
sh_alpha=np.zeros_like(alpha); sh_alpha[STEP:]=alpha[:-STEP]
sh_col=np.zeros_like(im); sh_col[STEP:]=im[:-STEP]
# color del texto desplazado: recolorear con TXT para que se funda con el nuevo fondo
out=out*(1-sh_alpha[...,None])+TXT*sh_alpha[...,None]
# 3) nueva fila 26/12 renderizada con Oswald, mismo color, ligera suavidad y grano
H,Wd=lum.shape; layer=Image.new('L',(Wd*2,H*2),0); d=ImageDraw.Draw(layer)
f=ImageFont.truetype(FONT,int(SIZE*2)); f.set_variation_by_axes([W])
cap_top=588; off=f.getbbox('2')[1]
d.text((306*2-f.getbbox('26/12')[0],(cap_top*2)-off),'26/12',font=f,fill=255)
d.text((409*2-f.getbbox('PUB')[0],(cap_top*2)-off),'PUB GLOPS, ULLDECONA',font=f,fill=255)
layer=layer.resize((Wd,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.35))
na=np.asarray(layer).astype(np.float32)/255*0.97
out=out*(1-na[...,None])+TXT*na[...,None]
# grano para igualar la textura del cartel en la zona tocada
rng=np.random.default_rng(1); touched=np.clip(np.maximum(na,sh_alpha)+(mask>0),0,1)
out+= (rng.normal(0,5,out.shape)*touched[...,None])
Image.fromarray(out.clip(0,255).astype(np.uint8)).save(OUT)
