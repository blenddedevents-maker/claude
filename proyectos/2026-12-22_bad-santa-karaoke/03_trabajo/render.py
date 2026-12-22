"""Karaoke + cartel final. Mantiene HLG BT.2020 10-bit; fuera del texto no toca ni un pixel antes de codificar.
Uso: python3 render.py salida.mp4"""
import subprocess as sp,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
# ---- estilo medido del ejemplo (cambiar aqui) ----
LILA="#9978F5"; BLANCO="#FFFFFF"; FUENTE="poppins-black.ttf"; CENTRO_Y=1385
ANCHO_REF=527     # ancho de "VERDE TIENES CITAS" en el ejemplo, llevado a 1080 px
BORDE=.122        # grosor del borde negro respecto al cuerpo de letra
# ---- texto: (inicio, fin, [(palabra, instante)]) ---- solo la palabra que se dice va en lila
G=[
(0.20,1.90,[("¿OS",.24),("ACORDÁIS",.40),("DEL",.78),("SORTEO?",.94)]),
(2.40,3.44,[("ESE",2.44),("DE",2.66),("PAPÁ",2.76),("NOEL",3.02)]),
(3.52,4.12,[("¿NO",3.54),("TE",3.64),("HA",3.70),("TOCADO",3.78)]),
(4.12,5.22,[("LA",4.13),("LOTERÍA",4.23),("DE",4.57),("NAVIDAD?",4.67)]),
(5.62,6.62,[("PUES",5.66),("EN",6.01),("FRENESÍ",6.11)]),
(6.62,7.14,[("HEMOS",6.66),("CAMBIADO",6.90)]),
(7.14,8.24,[("LA",7.15),("FECHA",7.23),("DEL",7.45),("SORTEO",7.57)]),
(8.32,9.44,[("ASÍ",8.38),("QUE...",8.81)]),
(9.48,10.53,[("¡TE",9.53),("ESPERAMOS",9.65),("MAÑANA",10.17)]),
(10.53,99,[("EN",10.54),("BAD",10.66),("SANTA!",10.84)]),
]
V="../02_assets/entrada/video-sorteo.mov"; CART="../02_assets/generados/cartel-9x16.png"
W,H,FPS=1080,1920,30; T0,TN,HOLD=340,18,105     # inicio y duracion de la transicion, cartel fijo
def rgb2yuv(a,nivel=.203):                                  # sRGB 0..1 -> HLG BT.2020 (blanco SDR = 203 nits)
    l=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
    l=l@np.array([[.6274,.3293,.0433],[.0691,.9195,.0114],[.0164,.0880,.8956]]).T*nivel
    y=l@np.array([.2627,.6780,.0593]); l=l*(np.maximum(y,1e-7)**(1/1.2-1))[...,None]
    e=np.where(l<=1/12,np.sqrt(3*np.maximum(l,0)),.17883277*np.log(np.maximum(12*l-.28466892,1e-6))+.55991073)
    Y=e@np.array([.2627,.6780,.0593])
    return np.stack([64+876*Y,512+896*(e[...,2]-Y)/1.8814,512+896*(e[...,0]-Y)/1.4746],-1).astype(np.float32)
hx=lambda s:np.array([int(s[i:i+2],16) for i in (1,3,5)])/255.
col=lambda s,n=.45:rgb2yuv(hx(s)[None],n)[0]   # blanco a 450 nits para que no salga gris en HDR
cW,cL,cK=col(BLANCO),col(LILA,.25),col("#000000")
half=lambda m:(m[::2,::2]+m[1::2,::2]+m[::2,1::2]+m[1::2,1::2])/4
TAM=100*ANCHO_REF/ImageFont.truetype(FUENTE,100).getlength("VERDE TIENES CITAS")
SS=3; f=ImageFont.truetype(FUENTE,TAM*SS)          # dibujo a 3x para bordes limpios
def mask(items,stroke=0):
    m=Image.new("L",(W*SS,(R1-R0)*SS));d=ImageDraw.Draw(m)
    for x,t in items:d.text((x,(CENTRO_Y-R0)*SS+TAM*SS*.35),t,255,font=f,anchor="ls",stroke_width=stroke)
    full=np.zeros((H,W),np.float32);full[R0:R1]=np.asarray(m.resize((W,R1-R0),Image.BOX),np.float32)/255
    return full
def layer(L):
    sp_=f.getlength(" ")+.07*TAM*SS;an=[f.getlength(w) for w,_ in L]   # espacio algo mas ancho
    x=x0=(W*SS-sum(an)-sp_*(len(L)-1))/2;out=[];pos=[]
    assert x0/SS>90,L
    for (w,s),q in zip(L,an):pos.append((x,w));out.append((s,mask([(x,w)])));x+=q+sp_
    b=mask(pos,round(TAM*BORDE*SS))
    sh=np.asarray(Image.fromarray((b*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)),np.float32)/255
    return out,np.maximum(b,sh*.5)
R0,R1=1180,1600
LAY=[(a,b,*layer(l)) for a,b,l in G]
def over(p,m,c):
    m=m[R0:R1];h=half(m);p[0][R0:R1]+=(c[0]-p[0][R0:R1])*m
    for i in(1,2):p[i][R0//2:R1//2]+=(c[i]-p[i][R0//2:R1//2])*h
def subs(p,t):
    for a,b,ws,sh in LAY:
        if a<=t+1e-6<b:
            over(p,sh,cK)
            act=max([i for i,(s,_) in enumerate(ws) if s<=t+.5/FPS],default=-1)
            for i,(s,m) in enumerate(ws):over(p,m,cL if i==act else cW)
c=rgb2yuv(np.asarray(Image.open(CART).convert("RGB"))/255.)
poster=[c[...,0],half(c[...,1]),half(c[...,2])]
N=W*H*3//2
def rd(b):
    a=np.frombuffer(b,"<u2").astype(np.float32);q=W*H
    return [a[:q].reshape(H,W).copy(),a[q:q+q//4].reshape(H//2,W//2).copy(),a[q+q//4:].reshape(H//2,W//2).copy()]
tot=T0+TN+HOLD
dec=sp.Popen(["ffmpeg","-v","error","-i",V,"-map","0:v:0","-f","rawvideo","-pix_fmt","yuv420p10le","-"],stdout=sp.PIPE)
C=["-colorspace","bt2020nc","-color_primaries","bt2020","-color_trc","arib-std-b67","-color_range","tv"]
enc=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","yuv420p10le","-s",f"{W}x{H}","-r","30",*C,"-i","-","-i",V,
 "-map","0:v","-map","1:a:0","-af","apad","-t",f"{tot/FPS:.4f}","-c:v","libx265","-preset","medium","-crf","15","-tag:v","hvc1",*C,
 "-x265-params","log-level=error:repeat-headers=1:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited",
 "-c:a","aac","-b:a","256k","-movflags","+faststart",sys.argv[1]],stdin=sp.PIPE)
def wr(p):enc.stdin.write(b"".join(np.clip(x+.5,4,1019).astype("<u2").tobytes() for x in p))
ease=lambda x:(lambda x:4*x**3 if x<.5 else 1-(2-2*x)**3/2)(min(max(x,0),1))
fr=None
for n in range(tot):
    b=dec.stdout.read(N*2)
    if len(b)==N*2: fr=rd(b);subs(fr,n/FPS)      # al acabar el video se mantiene el ultimo frame
    if n<T0: wr(fr);continue
    if n>=T0+TN: wr(poster);continue
    st=[np.concatenate([a,b]) for a,b in zip(fr,poster)]  # empuje vertical con desenfoque de movimiento
    acc=[0,0,0];K=24
    for k in range(K):
        o=int(round(ease((n-T0+k/K*.6)/(TN-1))*H/2))*2
        for i in range(3):
            q=o if i==0 else o//2;acc[i]=acc[i]+st[i][q:q+(H if i==0 else H//2)]/K
    wr(acc)
dec.stdout.close();enc.stdin.close();sys.exit(enc.wait())
