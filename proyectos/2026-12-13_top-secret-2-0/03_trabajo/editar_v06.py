# v06: "2.0" construido como tubo de caramelo (trazo uniforme) con el color REAL de la T del título
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
exec(open('editar_v02.py').read().split('# --- "2.0"')[0].replace("_v02.jpg","_v06.jpg"))
orig=np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)/255

# --- material real: perfiles de color de raya roja / blanca a lo ancho del palo de la T
p0=np.array([510.,335.]); p1=np.array([445.,535.])
u=(p1-p0)/np.linalg.norm(p1-p0); v=np.array([-u[1],u[0]])
CEN,RS=14.0,35.0
c=np.linspace(-0.85,0.85,71); a=np.arange(15,200)
A,Cc=np.meshgrid(a,c,indexing='ij')
Xs=p0[0]+A*u[0]+(CEN+Cc*RS)*v[0]; Ys=p0[1]+A*u[1]+(CEN+Cc*RS)*v[1]
tex=np.stack([ndi.map_coordinates(orig[...,k],[Ys,Xs],order=1) for k in range(3)],-1)
wm=tex[...,1]>0.45
wcore=ndi.binary_erosion(wm,iterations=2); rcore=ndi.binary_erosion(~wm,iterations=2)
def med(m,j):
    q=tex[:,j][m[:,j]]; return np.median(q,0) if len(q) else np.full(3,np.nan)
def fill(pf):
    ok=~np.isnan(pf[:,0]); j=np.arange(len(pf))
    return ndi.gaussian_filter1d(np.stack([np.interp(j,j[ok],pf[ok,ch]) for ch in range(3)],-1),1.5,axis=0)
PW=fill(np.array([med(wcore,j) for j in range(len(c))]))
PR=fill(np.array([med(rcore,j) for j in range(len(c))]))
def prof(pf,acr):
    ci=np.clip((acr*0.85+0.85)/1.7*(len(c)-1),0,len(c)-1)
    return np.stack([np.interp(ci,np.arange(len(c)),pf[:,ch]) for ch in range(3)],-1)

# --- trazos (línea central) del 2, el 0 y el punto
def catmull(pts,n=40,closed=False):
    P=np.array(pts,float)
    if closed: P=np.vstack([P[-1],P,P[0],P[1]])
    else: P=np.vstack([P[0],P,P[-1]])
    out=[]
    for i in range(1,len(P)-2):
        p0_,p1_,p2_,p3_=P[i-1],P[i],P[i+1],P[i+2]
        for t in np.linspace(0,1,n,endpoint=False):
            out.append(0.5*((2*p1_)+(-p0_+p2_)*t+(2*p0_-5*p1_+4*p2_-p3_)*t*t+(-p0_+3*p1_-3*p2_+p3_)*t**3))
    out.append(P[-2]); return np.array(out)
TR=22.0                                   # radio del tubo
two=[(22,62),(30,28),(62,8),(100,12),(120,44),(108,84),(72,122),(36,158),(18,186),(44,178),(74,181),(100,177)]
th=np.linspace(0,2*np.pi,24,endpoint=False)
zero=[(222+42*np.cos(t),102+82*np.sin(t)) for t in th]
SC=0.9
def slant(P,k=0.22): P=np.array(P,float); P[:,0]+=(190-P[:,1])*k; return P*SC
OX,OY=808,300
strokes=[slant(catmull(two,60))+[OX,OY], slant(catmull(zero,30,closed=True))+[OX,OY]]
dot=slant([(140,180)])[0]+[OX,OY]; DR=TR*1.05

yy_,xx_=np.mgrid[0:H,0:W]
cand=np.zeros((H,W,3)); alpha=np.zeros((H,W)); acr_all=np.zeros((H,W))
P_SRC,K,DUTY=110,-1.5,0.45
Pg=P_SRC*TR/RS
for S in strokes:
    seg=np.diff(S,axis=0); sl=np.hypot(*seg.T); s_=np.concatenate([[0],np.cumsum(sl)])
    if np.allclose(S[0],S[-1],atol=1) or len(S)>500 and np.hypot(*(S[0]-S[-1]))<5:
        pass
    tg=np.gradient(S,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True)
    kd=cKDTree(S)
    x0,y0=S.min(0)-TR-4; x1,y1=S.max(0)+TR+4
    ys,xs=np.mgrid[int(y0):int(y1),int(x0):int(x1)]
    q=np.stack([xs.ravel(),ys.ravel()],1).astype(float)
    d,i=kd.query(q)
    vec=q-S[i]; t_=tg[i]
    sd=(t_[:,0]*vec[:,1]-t_[:,1]*vec[:,0])/TR      # distancia con signo, normalizada
    closed=np.hypot(*(S[0]-S[-1]))<5
    if not closed:   # extremos redondeados
        for e in (0,len(S)-1):
            me=i==e
            sg=np.sign(sd[me]); sg[sg==0]=1
            sd[me]=sg*d[me]/TR
    acr=np.clip(sd,-1,1)
    along=s_[i]
    if np.hypot(*(S[0]-S[-1]))<5:                  # anillo: que cierre sin costura
        Lk=s_[-1]; along=along*(round(Lk/Pg)*Pg/Lk)
    stripe=np.cos(2*np.pi*along/Pg+2*np.pi*K*acr*TR/Pg)
    wt=np.clip((stripe-np.cos(np.pi*DUTY))/0.10+0.5,0,1)
    col=prof(PR,acr)*(1-wt[:,None])+prof(PW,acr)*wt[:,None]
    # volumen: normal del cilindro
    nz=np.sqrt(np.clip(1-acr**2,0,1))
    nperp=np.stack([-t_[:,1],t_[:,0]],1)            # normal 2D hacia +sd
    n3=np.concatenate([nperp*acr[:,None],nz[:,None]],1)
    lv=np.array([-0.45,-0.65,0.6]); lv/=np.linalg.norm(lv)
    diff=np.clip(n3@lv,0,1)
    hv=lv+np.array([0,0,1]); hv/=np.linalg.norm(hv)
    nh=np.clip(n3@hv,0,1); spec=nh**80*0.85+nh**16*0.15
    rim=np.clip((np.abs(acr)-0.55)/0.45,0,1)**1.6
    col=col*(0.38+0.8*diff)[:,None]*(1-0.5*rim)[:,None]+(spec*(1-rim))[:,None]
    aa=np.clip((1-np.abs(sd))*TR/1.2,0,1)
    Y_,X_=ys.ravel(),xs.ravel()
    m=(aa>0)&(Y_>=0)&(Y_<H)&(X_>=0)&(X_<W)
    cand[Y_[m],X_[m]]=np.clip(col[m],0,1)*aa[m,None]+cand[Y_[m],X_[m]]*(1-aa[m,None])
    alpha[Y_[m],X_[m]]=np.maximum(alpha[Y_[m],X_[m]],aa[m])
# punto: bola
dd=np.hypot(xx_-dot[0],yy_-dot[1])/DR
m=dd<1.05
nz=np.sqrt(np.clip(1-dd**2,0,1)); nx=(xx_-dot[0])/DR; ny=(yy_-dot[1])/DR
lv=np.array([-0.45,-0.65,0.6]); lv/=np.linalg.norm(lv)
diff=np.clip(nx*lv[0]+ny*lv[1]+nz*lv[2],0,1)
hv=lv+np.array([0,0,1]); hv/=np.linalg.norm(hv)
nh=np.clip(nx*hv[0]+ny*hv[1]+nz*hv[2],0,1)
acr=np.clip((nx*0.6-ny*0.8),-1,1)
stripe=np.cos(2*np.pi*(nx*0.8+ny*0.6)*DR/Pg*1.3)
wt=np.clip((stripe-np.cos(np.pi*DUTY))/0.10+0.5,0,1)
colb=prof(PR,acr)*(1-wt[...,None])+prof(PW,acr)*wt[...,None]
rim=np.clip((dd-0.55)/0.45,0,1)**1.6
colb=colb*(0.38+0.8*diff)[...,None]*(1-0.5*rim)[...,None]+((nh**80*0.85+nh**16*0.15)*(1-rim))[...,None]
ab=np.clip((1-dd)*DR/1.2,0,1)
cand=cand*(1-ab[...,None])+np.clip(colb,0,1)*ab[...,None]
alpha=np.maximum(alpha,ab)

# --- componer con sombra como el título y la "p" por delante
sh=Image.fromarray((alpha*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
sh=np.roll(np.roll(np.asarray(sh).astype(np.float32)/255,16,0),6,1)
o=np.asarray(base).astype(np.float32)/255
o=o*(1-0.75*sh[...,None])
o=o*(1-alpha[...,None])+cand
lb,_=ndi.label((tm>0.5)&(yy<540)&(xx<900))
ids=np.unique(lb[(yy>380)&(yy<460)&(xx>760)&(xx<800)&(lb>0)])
pm=(np.isin(lb,ids)&(lb>0)).astype(np.uint8)*255
pm=np.asarray(Image.fromarray(pm).filter(ImageFilter.GaussianBlur(1))).astype(np.float32)[...,None]/255
o=o*(1-pm)+title*pm
img_o=Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8))
img_o.save(OUT,quality=95)
img_o.crop((500,200,1122,820)).save('/tmp/claude-0/s/985496801921/scratchpad/z6.png')
print('ok',OUT)
