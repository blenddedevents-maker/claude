# v05: el "2.0" se reviste con la textura REAL del palo de la "T" del título
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
from skimage.graph import MCP_Geometric
exec(open('editar_v02.py').read().split('# --- "2.0"')[0].replace("_v02.jpg","_v05.jpg"))  # fondo oscuro + máscaras (base, tm, title, OUT)
orig=np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)/255

# 1) desenrollar el tubo real de la T (eje a lo largo, sección a lo ancho)
p0=np.array([510.,335.]); p1=np.array([445.,535.])
u=(p1-p0)/np.linalg.norm(p1-p0); v=np.array([-u[1],u[0]])
CEN,RS=14.0,35.0
a=np.arange(20,200); c=np.linspace(-1,1,71)
A,Cc=np.meshgrid(a,c,indexing='ij')
Xs=p0[0]+A*u[0]+(CEN+Cc*RS)*v[0]; Ys=p0[1]+A*u[1]+(CEN+Cc*RS)*v[1]
tex=np.stack([ndi.map_coordinates(orig[...,k],[Ys,Xs],order=1) for k in range(3)],-1)
# perfiles REALES de color/brillo a lo ancho del tubo, para la raya roja y la blanca
c=np.linspace(-0.85,0.85,71); a=np.arange(15,200)
A,Cc=np.meshgrid(a,c,indexing='ij')
Xs=p0[0]+A*u[0]+(CEN+Cc*RS)*v[0]; Ys=p0[1]+A*u[1]+(CEN+Cc*RS)*v[1]
tex=np.stack([ndi.map_coordinates(orig[...,k],[Ys,Xs],order=1) for k in range(3)],-1)
P_SRC,K,DUTY=110,-1.5,0.45          # medido sobre la T: periodo, inclinación y grosor de raya blanca
wm=tex[...,1]>0.45
wcore=ndi.binary_erosion(wm,iterations=2); rcore=ndi.binary_erosion(~wm,iterations=2)
prof_w=np.array([np.median(tex[:,j][wcore[:,j]],0) for j in range(len(c))])
prof_r=np.array([np.median(tex[:,j][rcore[:,j]],0) for j in range(len(c))])
def fillnan(pf):
    ok=~np.isnan(pf[:,0]); j=np.arange(len(pf))
    return np.stack([np.interp(j,j[ok],pf[ok,ch]) for ch in range(3)],-1)
prof_w=fillnan(prof_w); prof_r=fillnan(prof_r)
print('blanco',prof_w[::10].round(2).tolist()); print('rojo',prof_r[::10].round(2).tolist())
prof_w=ndi.gaussian_filter1d(prof_w,1.5,axis=0); prof_r=ndi.gaussian_filter1d(prof_r,1.5,axis=0)
# 2) forma del 2.0
font=ImageFont.truetype('fuentes/Lobster-Regular.ttf',225)
txt='2.0'
Lm=Image.new('L',(W,H),0); ImageDraw.Draw(Lm).text((0,0),txt,font=font,fill=255)
bb=Lm.getbbox(); tw,th=bb[2]-bb[0],bb[3]-bb[1]
X0,Y0=812,300
mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).text((X0-bb[0],Y0-bb[1]),txt,font=font,fill=255)
mask=mask.rotate(-8,center=(X0+tw/2,Y0+th/2),resample=Image.BICUBIC)
mask=mask.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(3))
mb=np.asarray(mask)>128
lab,nl=ndi.label(mb)
mk=np.asarray(mask.filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32)/255

# 3) coordenadas de tubo: a lo largo (geodésica por el esqueleto) y a lo ancho
mbs=ndi.gaussian_filter(mb.astype(float),5)>0.5
skel=skeletonize(mbs)
for _ in range(12):   # podar ramitas
    nb=ndi.convolve(skel.astype(int),np.ones((3,3)),mode='constant')-1
    skel=skel&~(nb<=1)
skel=skeletonize(skel)
dist_in=ndi.distance_transform_edt(mb)
_,(iy,ix)=ndi.distance_transform_edt(~skel,return_indices=True)
along=np.zeros((H,W))
for k in range(1,nl+1):
    comp=lab==k; sk=skel&comp
    ys,xs=np.nonzero(sk)
    if comp.sum()<4000:           # el punto: bola, se trata aparte
        continue
    cost=np.where(sk,1.0,np.inf)
    # cortar el anillo del 0 para que recorra en un solo sentido
    hole=ndi.binary_fill_holes(comp)&~comp
    if hole.any():
        cy,cx=[int(m) for m in ndi.center_of_mass(hole)]
        cost[cy:,cx-1:cx+2]=np.inf
    # empezar en un extremo (punto del esqueleto con 1 vecino) o el de más arriba
    nb=ndi.convolve(sk.astype(int),np.ones((3,3)),mode='constant')-1
    ends=np.argwhere(sk&(nb==1)&(cost<np.inf))
    start=tuple(ends[np.argmin(ends[:,1])]) if len(ends) else (ys[0],xs[0])
    m=MCP_Geometric(cost); cum,_=m.find_costs([start])
    cum[~np.isfinite(cum)]=0
    along[sk]=cum[sk]
r_loc=ndi.grey_dilation(dist_in*skel,size=(5,5))
r_sk=r_loc[iy,ix]+1e-3
vy=np.mgrid[0:H,0:W][0]-iy; vx=np.mgrid[0:H,0:W][1]-ix
# tangente del esqueleto por PCA local, orientada según "along"
ty=np.zeros((H,W)); tx=np.zeros((H,W))
pts=np.argwhere(skel)
from scipy.spatial import cKDTree
kd=cKDTree(pts)
for (py,px) in pts:
    idx=kd.query_ball_point((py,px),7)
    q=pts[idx].astype(float)
    if len(q)<3: continue
    qc=q-q.mean(0); _,_,vt=np.linalg.svd(qc,full_matrices=False); d=vt[0]
    al_q=along[q[:,0].astype(int),q[:,1].astype(int)]
    if np.dot(qc.T@ (al_q-al_q.mean()),d)<0: d=-d
    ty[py,px],tx[py,px]=d
ty,tx=ty[iy,ix],tx[iy,ix]
side=np.sign(tx*vy-ty*vx); side[side==0]=1
across=np.clip(np.hypot(vx,vy)/r_sk,0,1)*side
al=along[iy,ix]
rmean=np.median(dist_in[skel])
scale=RS/rmean
P=P_SRC*rmean/RS
alg=np.zeros((H,W))
for k in range(1,nl+1):
    comp=lab==k; sk=skel&comp
    if not sk.any(): continue
    sc=1.0
    hole=ndi.binary_fill_holes(comp)&~comp
    if hole.any():
        Lk=along[sk].max(); n=max(1,round(Lk/P)); sc=n*P/Lk
    alg[comp]=(al*sc)[comp]
w=mb.astype(float); sg=3
def nsm(f): return ndi.gaussian_filter(f*w,sg)/(ndi.gaussian_filter(w,sg)+1e-6)
ph=2*np.pi*alg/P
ph=np.arctan2(nsm(np.sin(ph)),nsm(np.cos(ph)))
across=np.clip(nsm(across),-1,1)
stripe=np.cos(ph+2*np.pi*K*across*rmean/P)
wt=np.clip((stripe-np.cos(np.pi*DUTY))/0.12+0.5,0,1)      # 1 = raya blanca
ci=np.clip((across*0.85/0.85+0.85)/1.7*(len(c)-1),0,len(c)-1)
def prof(pf): return np.stack([np.interp(ci,np.arange(len(c)),pf[:,ch]) for ch in range(3)],-1)
candy=prof(prof_r)*(1-wt[...,None])+prof(prof_w)*wt[...,None]
# volumen igual que las letras: cilindro iluminado arriba-izquierda, brillo húmedo y borde oscuro
t_=np.clip(1-np.abs(across),0,1)
r_=r_sk
hgt=ndi.gaussian_filter(np.sqrt(np.clip(1-(1-t_)**2,0,1))*r_*mb,1.5)
gy_,gx_=np.gradient(hgt)
n=np.stack([-gx_,-gy_,np.ones_like(gx_)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
lv=np.array([-0.45,-0.65,0.6]); lv/=np.linalg.norm(lv)
diff=np.clip((n*lv).sum(-1),0,1)
half=lv+np.array([0,0,1]); half/=np.linalg.norm(half)
nh=np.clip((n*half).sum(-1),0,1)
spec=nh**80*0.85+nh**16*0.15
shade=(0.35+0.85*diff)[...,None]
rim=(np.clip(1-t_*2.5,0,1)**1.4)[...,None]
candy=candy*shade*(1-0.55*rim)+spec[...,None]*(1-rim)
candy=np.clip(candy,0,1)
# bola del punto: trozo redondo del tubo real con su brillo
for k in range(1,nl+1):
    comp=lab==k
    if comp.sum()>=4000: continue
    cy,cx=ndi.center_of_mass(comp); rr=np.sqrt(comp.sum()/np.pi)
    sy=p0[1]+110*u[1]+CEN*v[1]; sx=p0[0]+110*u[0]+CEN*v[0]
    yy2,xx2=np.nonzero(comp)
    f=RS/rr*0.95
    for ch in range(3):
        candy[yy2,xx2,ch]=ndi.map_coordinates(orig[...,ch],[sy+(yy2-cy)*f,sx+(xx2-cx)*f],order=1)
    # borde oscuro de esfera
    dd=np.hypot(yy2-cy,xx2-cx)/rr
    candy[yy2,xx2]*= (1-0.45*np.clip(dd-0.6,0,1)/0.4)[:,None]

# 4) componer: sombra igual que el título, 2.0, y la "p" por delante
shadow=np.asarray(mask.filter(ImageFilter.GaussianBlur(16))).astype(np.float32)/255
shadow=np.roll(np.roll(shadow,16,0),6,1)
o=np.asarray(base).astype(np.float32)/255
o=o*(1-0.75*shadow[...,None])
o=o*(1-mk[...,None])+candy*mk[...,None]
pm=((tm>0.5)&(xx<842)&(yy<540)).astype(np.uint8)*255
pm=np.asarray(Image.fromarray(pm).filter(ImageFilter.GaussianBlur(1))).astype(np.float32)[...,None]/255
o=o*(1-pm)+title*pm
Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(OUT,quality=95)
Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).crop((500,200,1122,820)).save('/tmp/claude-0/s/985496801921/scratchpad/z5.png')
print('ok',OUT)
