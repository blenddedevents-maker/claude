"""Karaoke + cancion de fondo + cartel final. SDR BT.709, 60 fps, 1080x1920.
Uso: python3 render.py salida.mp4"""
import subprocess as sp,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
# ---- estilo (igual que bad-santa v02) ----
LILA="#9978F5"; BLANCO="#FFFFFF"; FUENTE="poppins-black.ttf"; CENTRO_Y=1385; ANCHO_REF=527; BORDE=.122
# ---- texto: (inicio, fin, [(palabra, instante)]) ----
G=[
(0.56,1.80,[("HOY",.60),("PARA",.76),("EL",.90),("CONFESIONARIO",.98)]),
(1.88,2.54,[("TE",1.92),("DEJAMOS",2.04),("AQUÍ",2.38)]),
(2.54,3.12,[("EL",2.56),("LINK",2.68),("DE",2.84),("NUESTRA",2.90)]),
(3.12,3.90,[("PÁGINA",3.14),("WEB",3.44)]),
(3.94,5.14,[("ESCRIBES",3.96),("UN",4.44),("MENSAJE",4.52)]),
(5.24,6.16,[("Y",5.28),("APARECE",5.34),("EN",5.58),("PANTALLA",5.66)]),
(6.28,7.32,[("PUEDE",6.34),("SER",6.56),("ANÓNIMO",6.72)]),
(7.38,8.20,[("O",7.42),("NO",7.54)]),
]
# ---- audio ----
INICIO_CANCION=1.0; FONDO_DB=-15; FINAL_DB=-2; SUBE=(8.5,9.3)
V="../02_assets/entrada/video-confesionario.mp4"; CANCION="../02_assets/entrada/cancion-tiktok.mp4"; CART="../02_assets/generados/cartel-9x16.png"
W,H,FPS=1080,1920,60; T0,TN,HOLD=522,36,264; tot=T0+TN+HOLD; D=tot/FPS
def rgb2yuv(a):
    Y=a@np.array([.2126,.7152,.0722]);return np.stack([16+219*Y,128+224*(a[...,2]-Y)/1.8556,128+224*(a[...,0]-Y)/1.5748],-1).astype(np.float32)
col=lambda s:rgb2yuv(np.array([int(s[i:i+2],16) for i in(1,3,5)])[None]/255.)[0]
cW,cL,cK=col(BLANCO),col(LILA),col("#000000")
half=lambda m:(m[::2,::2]+m[1::2,::2]+m[::2,1::2]+m[1::2,1::2])/4
TAM=100*ANCHO_REF/ImageFont.truetype(FUENTE,100).getlength("VERDE TIENES CITAS")
SS=3; f=ImageFont.truetype(FUENTE,TAM*SS); R0,R1=1280,1480
def mask(items,stroke=0):
    m=Image.new("L",(W*SS,(R1-R0)*SS));d=ImageDraw.Draw(m)
    for x,t in items:d.text((x,(CENTRO_Y-R0)*SS+TAM*SS*.35),t,255,font=f,anchor="ls",stroke_width=stroke)
    return np.asarray(m.resize((W,R1-R0),Image.BOX),np.float32)/255
def layer(L):
    e=f.getlength(" ")+.07*TAM*SS;an=[f.getlength(w) for w,_ in L];x=(W*SS-sum(an)-e*(len(L)-1))/2;out=[];pos=[]
    assert x/SS>90,L
    for (w,s),q in zip(L,an):pos.append((x,w));out.append((s,mask([(x,w)])));x+=q+e
    b=mask(pos,round(TAM*BORDE*SS))
    sh=np.asarray(Image.fromarray((b*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)),np.float32)/255
    return out,np.maximum(b,sh*.5)
LAY=[(a,b,*layer(l)) for a,b,l in G]
def over(p,m,c):
    h=half(m);p[0][R0:R1]+=(c[0]-p[0][R0:R1])*m
    for i in(1,2):p[i][R0//2:R1//2]+=(c[i]-p[i][R0//2:R1//2])*h
def subs(p,t):
    for a,b,ws,sh in LAY:
        if a<=t+1e-6<b:
            over(p,sh,cK);act=max([i for i,(s,_) in enumerate(ws) if s<=t+.5/FPS],default=-1)
            for i,(s,m) in enumerate(ws):over(p,m,cL if i==act else cW)
c=rgb2yuv(np.asarray(Image.open(CART).convert("RGB"))/255.); poster=[c[...,0],half(c[...,1]),half(c[...,2])]
N=W*H*3//2;q=W*H
def rd(b):
    a=np.frombuffer(b,np.uint8).astype(np.float32)
    return [a[:q].reshape(H,W).copy(),a[q:q+q//4].reshape(H//2,W//2).copy(),a[q+q//4:].reshape(H//2,W//2).copy()]
dec=sp.Popen(["ffmpeg","-v","error","-i",V,"-map","0:v:0","-vf",f"fps={FPS},scale={W}:{H}:flags=lanczos+accurate_rnd","-f","rawvideo","-pix_fmt","yuv420p","-"],stdout=sp.PIPE)
C=["-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv"]
A,B=SUBE; vol=f"volume='pow(10,({FONDO_DB}+({FINAL_DB-FONDO_DB})*clip((t-{A})/{B-A},0,1))/20)':eval=frame"
fc=(f"[1:a:0]aresample=48000,apad,atrim=0:{D}[v];"
    f"[2:a:0]aresample=48000,atrim={INICIO_CANCION}:{INICIO_CANCION+D},asetpts=PTS-STARTPTS,asetnsamples=480,{vol},afade=t=in:d=0.25,afade=t=out:st={D-.5}:d=0.5[m];"
    "[v][m]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=disabled:latency=1[a]")
enc=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","yuv420p","-s",f"{W}x{H}","-r",str(FPS),*C,"-i","-","-i",V,"-i",CANCION,
 "-filter_complex",fc,"-map","0:v","-map","[a]","-t",f"{D:.4f}","-c:v","libx264","-preset","medium","-crf","15","-profile:v","high",*C,
 "-c:a","aac","-b:a","256k","-movflags","+faststart",sys.argv[1]],stdin=sp.PIPE)
def wr(p):enc.stdin.write(b"".join(np.clip(x+.5,0,255).astype(np.uint8).tobytes() for x in p))
def ease(x):x=min(max(x,0),1);return 4*x**3 if x<.5 else 1-(2-2*x)**3/2
fr=None
for n in range(tot):
    b=dec.stdout.read(N)
    if len(b)==N: fr=rd(b);subs(fr,n/FPS)        # al acabar el video se mantiene el ultimo frame
    if n<T0: wr(fr);continue
    if n>=T0+TN: wr(poster);continue
    st=[np.concatenate([a,b]) for a,b in zip(fr,poster)];acc=[0,0,0];K=24
    for k in range(K):
        o=int(round(ease((n-T0+k/K*.6)/(TN-1))*H/2))*2
        for i in range(3):
            z=o if i==0 else o//2;acc[i]=acc[i]+st[i][z:z+(H if i==0 else H//2)]/K
    wr(acc)
dec.stdout.close();enc.stdin.close();sys.exit(enc.wait())
