"""Compone el cartel. Uso: node textos.js && python3 cartel.py v01
La foto solo recibe luz y color globales: no se altera cara, cuerpo ni ropa."""
import sys, numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter as G, gaussian_filter1d as G1, zoom, grey_erosion, shift
H0=Path(__file__).parent; P=H0.parent; ver=sys.argv[1]
W,H=2160,3840; rng=np.random.default_rng(7)
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
screen=lambda a,b:1-(1-np.clip(a,0,1))*(1-np.clip(b,0,1))
hexc=lambda h:np.array([int(h[i:i+2],16) for i in (0,2,4)],np.float32)/255
# --- foto ---
FW=2200; FH=round(FW*1080/1620); fx=(W-FW)//2; fy=905
im=np.asarray(Image.open(P/'02_assets/entrada/foto-artista.png').convert('RGBA')).astype(np.float32)/255
pre=np.dstack([im[...,:3]*im[...,3:],im[...,3]])
rs=np.dstack([np.asarray(Image.fromarray(pre[...,i]).resize((FW,FH),Image.LANCZOS)) for i in range(4)])
L=np.zeros((H,W,4),np.float32); sx=-fx
L[fy:fy+FH]=rs[:,sx:sx+W]
A0=np.clip(L[...,3],0,1); rgb=np.clip(L[...,:3]/np.maximum(A0,1e-3)[...,None],0,1)
A=np.clip((G(grey_erosion(A0,size=(5,5)),1.0)-.12)/.8,0,1)
# --- fondo: luces en movimiento (a 1/4) ---
h,w=H//4,W//4; y,x=np.mgrid[0:h,0:w].astype(np.float32); bg=np.zeros((h,w,3),np.float32)
bg+=np.exp(-((y-h*.40)/(h*.21))**2)[...,None]*hexc('8c0806')*.75
pal=[hexc(c) for c in('ff2a08','e01004','ff7a14','ffb43c','b00a0a','ff4a0c')]
for i in range(34):
    side=rng.choice([-1,1]); cx=w*.5+side*w*rng.uniform(.2,.6); cy=h*rng.uniform(.25,.62)
    rx,ry=w*rng.uniform(.10,.26),h*rng.uniform(.012,.042)
    th=rng.uniform(-.22,.22); yy=(y-cy)-(x-cx)*th+16*np.sin(x/w*6+i)
    bg+=(np.exp(-(((x-cx)/rx)**2+(yy/ry)**2)**1.3)*rng.uniform(.25,.8))[...,None]*pal[rng.integers(6)]
for i in range(9):
    cx,cy=w*rng.uniform(0,1),h*rng.uniform(.62,.86)
    bg+=(np.exp(-((x-cx)/(w*.25))**2-((y-cy)/(h*.03))**2)*rng.uniform(.1,.3))[...,None]*hexc('b01418')
# sombras oscuras que rompen las luces
for i in range(16):
    cx=w*rng.choice([rng.uniform(-.05,.3),rng.uniform(.7,1.05)]); cy=h*rng.uniform(.27,.62)
    bg*=(1-.75*np.exp(-((x-cx)/(w*.2))**2-((y-cy-10*np.sin(x/w*7+i))/(h*.022))**2))[...,None]
bg=np.dstack([G1(G(bg[...,c],3),11,axis=1) for c in range(3)])
stre=G1(G1(rng.normal(size=(h,w)),70,axis=1),1.6,axis=0); stre/=stre.std()
bg*=(1+.07*stre)[...,None]
bg=np.dstack([zoom(bg[...,c],4,order=1) for c in range(3)]).astype(np.float32)
bg*=(sm(0,1150,Y)*.88+.12)[...,None]*(1-.62*sm(2150,3300,Y))[...,None]
bg=1-np.exp(-1.5*np.clip(bg,0,None)); bg=screen(bg,0)
# halo tras la persona
bg*=(1-.45*G(A,45))[...,None]
C=bg
# --- título con trama ---
def dots(cell,ang):
    a=np.deg2rad(ang);u=(X*np.cos(a)+Y*np.sin(a))*np.pi/cell;v=(-X*np.sin(a)+Y*np.cos(a))*np.pi/cell
    return (np.cos(u)*np.cos(v)+1)/2
M=np.asarray(Image.open(H0/'capas/titulo.png'))[...,3].astype(np.float32)/255
D=dots(11,45); peach=hexc('ffb872'); brown=hexc('8f4a08')
ext=np.zeros_like(M)
for k in range(0,17,2): ext=np.maximum(ext,shift(M,(k,k*.6),order=0))
ext=np.clip(G(ext,3)*1.6,0,1)
xs=np.where(M.max(0)>.5)[0]; l,r=xs[0],xs[-1]
spray=G1(G(M,16),75,axis=1)*np.maximum(1-sm(l-30,l+330,X),sm(r-330,r+30,X))*1.5
spray=np.clip((np.clip(spray,0,.85)-D)*7,0,1)*(1-ext)
inner=np.clip(G(M,26)*2-1,0,1)                       # 1 centro, 0 borde
tone=(1-inner)*.62
hd=np.clip((tone-D)*6+.0,0,1)
face=peach*(1-hd[...,None])+(peach*.45+brown*.62)*hd[...,None]
C=screen(C,G(M,70)[...,None]*hexc('7a1c04')*.55)
C=C*(1-spray[...,None])+hexc('d98a3c')*spray[...,None]
C=C*(1-ext[...,None])+brown*ext[...,None]
C=C*(1-M[...,None])+face*M[...,None]
# --- persona: luz y color ---
C*=(1-.55*np.clip(shift(G(A,22),(6,0),order=0),0,1)*(1-A)*(1-sm(fy+850,fy+FH-60,Y)))[...,None]
p=rgb**1.18
lum=(p@np.array([.3,.59,.11],np.float32))[...,None]
p=p*.86+lum*np.array([1.12,.80,.58],np.float32)*.16
p*=np.array([1.12,.91,.74],np.float32)
form=.42+.70*np.exp(-((X-W/2)/900)**2-((Y-fy-520)/620)**2)
p*=form[...,None]
def rim(dx,dy,s): return np.clip(A-np.clip(shift(G(A,s,mode='nearest'),(dy,dx),order=0,mode='nearest'),0,1),0,1)
nz=zoom(G(rng.normal(size=(H//40,W//40)),2.2),40,order=1); nz=np.clip(.55+nz/nz.std()*.42,.08,1)
grueso=sm(.80,.98,G(np.minimum(1,G(A,20,mode='nearest')*2),6,mode='nearest'))
edge=np.clip(rim(9,8,7)+rim(-9,8,7),0,1)**1.7*nz*grueso*(1-.6*sm(fy+500,fy+900,Y))
wide=np.clip(rim(26,20,26)+rim(-26,20,26),0,1)**1.5*nz*grueso
p=screen(p,edge[...,None]*hexc('ffa04a')*.95+wide[...,None]*hexc('ff3a08')*.28)
fade=1-sm(fy+930,fy+FH-15,Y)
a=(A*fade)[...,None]; C=C*(1-a)+p*a
# estelas de luz por delante, solo en los bordes
fr=np.zeros((H,W,3),np.float32)
for cx,cy,rx,ry,c,k in[(0,1990,430,42,'ff6a10',.55),(W,1900,420,55,'ff8a1c',.5),(W,2120,520,40,'d01008',.6),(60,2150,560,50,'c00c08',.6)]:
    fr+=(np.exp(-((X-cx)/rx)**2-((Y-cy-(X-cx)*.05)/ry)**2)*k)[...,None]*hexc(c)
C=screen(C,fr)
C*=(1-.55*sm(2130,2420,Y)*np.exp(-((X-W/2)/900)**4))[...,None]
# resplandor
g=np.clip(C-.62,0,1); C=screen(C,np.dstack([G(g[...,c],34) for c in range(3)])*.55)
# --- textos ---
B=np.asarray(Image.open(H0/'capas/textos.png'))[...,3].astype(np.float32)/255
C*=(1-.5*np.clip(G(B,16)*1.4,0,1))[...,None]
col=hexc('ffa95e')*(1-.13*(dots(9,45)>.62))[...,None]
C=C*(1-B[...,None])+col*B[...,None]
# --- acabado: viñeta, trama y grano (menos en la cara) ---
C*=(1-.5*sm(.62,1.15,np.hypot((X-W/2)/W*1.1,(Y-H*.47)/H*1.25)*1.35))[...,None]
C*=(1-.07*dots(9,45)*(1-B))[...,None]
C+=(G(rng.normal(size=(H,W)),.8)*.030).astype(np.float32)[...,None]
out=Image.fromarray((np.clip(C,0,1)*255).astype(np.uint8))
o=P/'04_salidas/borradores'
out.resize((1080,1920),Image.LANCZOS).save(o/f'cartel-tour_{ver}.png')
out.save(o/f'cartel-tour_{ver}_2160x3840.jpg',quality=93)
