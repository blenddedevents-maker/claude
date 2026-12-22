# Extiende SOLO la pared (arriba/abajo) hasta 1080x1920; el cartel queda intacto.
import numpy as np,sys
from PIL import Image,ImageFilter
rng=np.random.default_rng(4)
im=Image.open(sys.argv[1]).convert("RGB");W=1080;H=round(im.height*W/im.width)
im=np.asarray(im.resize((W,H),Image.LANCZOS)).astype(np.float32)
top=(1920-H)//2;bot=1920-H-top
src=im[:,975:1080]                       # franja derecha: hormigón sin pintura
src=src-src.mean(0,keepdims=True)+src.mean((0,1),keepdims=True)  # quita el degradado horizontal
P,O=84,28
def cut(e):                              # corte de error minimo, vertical
    c=e.copy()
    for i in range(1,len(c)):
        l=np.r_[1e18,c[i-1,:-1]];r=np.r_[c[i-1,1:],1e18];c[i]+=np.minimum(np.minimum(l,r),c[i-1])
    m=np.zeros_like(e);j=int(c[-1].argmin())
    for i in range(len(c)-1,-1,-1):
        m[i,j:]=1
        if i:
            a=max(0,j-1);j=a+int(c[i-1,a:j+2].argmin())
    return m
def quilt(h,w):
    st=P-O;out=np.zeros((h+P,w+P,3),np.float32)
    S=[src,src[:,::-1],src[::-1],src[::-1,::-1]]
    for y in range(0,h,st):
        for x in range(0,w,st):
            best=None
            for _ in range(260):
                s=S[rng.integers(4)];a=rng.integers(s.shape[0]-P);b=rng.integers(s.shape[1]-P);q=s[a:a+P,b:b+P]
                e=0
                if x:e+=((q[:,:O]-out[y:y+P,x:x+O])**2).mean()
                if y:e+=((q[:O]-out[y:y+O,x:x+P])**2).mean()
                if best is None or e<best[0]:best=(e,q)
            q=best[1];m=np.ones((P,P),np.float32)
            if x:m[:,:O]*=cut(((q[:,:O]-out[y:y+P,x:x+O])**2).sum(2))
            if y:m[:O]*=cut(((q[:O]-out[y:y+O,x:x+P])**2).sum(2).T).T
            m=m[...,None];out[y:y+P,x:x+P]=out[y:y+P,x:x+P]*(1-m)+q*m
    return out[:h,:w]
o=np.zeros((1920,W,3),np.float32);o[top:top+H]=im
def side(ext,ref):                       # junto a la costura, la pared lateral se refleja
    h=len(ext);y=np.clip(1-np.arange(h)/110,0,1)[:,None];x=np.arange(W)
    s=np.clip(np.maximum((100-x)/30,(x-975)/30),0,1)[None]
    m=(y*s)[...,None];return ext*(1-m)+ref[:h]*m
A=side(quilt(top,W),im[::1]);o[:top]=A[::-1]
o[top+H:]=side(quilt(bot,W),im[::-1])
# sombra suave en el borde central para fundir con la sombra real del cartel
F=6
for k in range(F):
    a=(k+1)/(F+1)
    o[top+k]=o[top+k]*a+o[top-1-k]*(1-a); o[top+H-1-k]=o[top+H-1-k]*a+o[top+H+k]*(1-a)
Image.fromarray(o.clip(0,255).round().astype(np.uint8)).save(sys.argv[2])
