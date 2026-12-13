import numpy as np
from PIL import Image, ImageFilter
im=np.asarray(Image.open('../02_assets/entrada/flyer-original.jpg').convert('RGB')).astype(int)
R,G,B=im[...,0],im[...,1],im[...,2]
H,W=R.shape
yy,xx=np.mgrid[0:H,0:W]
box=(xx>60)&(xx<1040)&(yy>235)&(yy<835)
red=(R>185)&(G<75)
white=(R>215)&(G>140)&(B>140)
m=((red|white)&box).astype(np.uint8)*255
mi=Image.fromarray(m)
# close
mi=mi.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
mi=mi.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))
mi.save('/tmp/claude-0/s/985496801921/scratchpad/mask.png')
