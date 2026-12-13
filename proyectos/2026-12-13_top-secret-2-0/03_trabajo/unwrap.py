import numpy as np
from PIL import Image
from scipy import ndimage as ndi
im=np.asarray(Image.open('../02_assets/entrada/flyer-original.jpg').convert('RGB')).astype(np.float32)
p0=np.array([510.,335.]); p1=np.array([445.,535.])
u=(p1-p0)/np.linalg.norm(p1-p0); v=np.array([-u[1],u[0]])
Lt=np.linalg.norm(p1-p0); R=62
a=np.arange(0,Lt); c=np.arange(-R,R+1)
A,C=np.meshgrid(a,c,indexing='ij')
X=p0[0]+A*u[0]+C*v[0]; Y=p0[1]+A*u[1]+C*v[1]
tex=np.stack([ndi.map_coordinates(im[...,k],[Y,X],order=1) for k in range(3)],-1)
Image.fromarray(tex.clip(0,255).astype(np.uint8)).resize((tex.shape[1]*2,tex.shape[0]*2)).save('/tmp/claude-0/s/985496801921/scratchpad/tex.png')
print(tex.shape)
