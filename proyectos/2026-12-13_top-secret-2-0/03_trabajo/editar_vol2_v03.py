# Vol.2 v03: fondo totalmente negro. Máscara de letras con rembg (isnet-general-use)
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
SRC='../02_assets/entrada/flyer-vol2-original.jpg'
MASK='../02_assets/generados/mascara-vol2-isnet.png'   # generada con rembg isnet-general-use
OUT='../04_salidas/borradores/flyer-top-secret-vol2_v03.jpg'
img=np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)/255
H,W,_=img.shape
yy,xx=np.mgrid[0:H,0:W]
m=np.asarray(Image.open(MASK).convert('L')).astype(np.float32)/255
m=np.clip((m-0.25)/0.5,0,1)
# solo título y textos (fuera bastones de las esquinas)
keep=(yy>200)&(yy<840)&(xx>30)&(xx<800)&~((xx>690)&(yy<330))&~((xx<70)&(yy>780))
m=m*ndi.gaussian_filter(keep.astype(np.float32),3)
# logo, fecha y artistas: blanco puro del original
tz=((yy<185)&(xx>175)&(xx<690))|((yy>850)&(yy<1170)&(xx>160)&(xx<700))
wt=(np.min(img,-1)>0.78)&tz
lb,n=ndi.label(ndi.binary_dilation(wt,iterations=3)); sz=ndi.sum(wt,lb,range(1,n+1))
wt=wt&np.isin(lb,1+np.nonzero(sz>150)[0])
wm=ndi.gaussian_filter(ndi.binary_dilation(wt,iterations=1).astype(np.float32),0.8)
m=np.maximum(m,wm)
# sombra roja muy sutil bajo las letras para que no queden planas
glow=ndi.gaussian_filter(m,18)
out=glow[...,None]*np.array([0.22,0.0,0.02])
out=out*(1-m[...,None])+img*m[...,None]
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save(OUT,quality=95)
print('ok',OUT)
