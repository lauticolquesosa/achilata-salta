# H30 Estamos recibiendo pedidos y H31 Preguntá por tu zona · v2 11/12/2026
# Lauti rechazó la v1, el collage de papel rasgado, y pidió copiar tal cual el estilo de una heladería real.
# Modelo: Kuono, @kuono.arg, heladería artesanal de Buenos Aires, mirada en Instagram el 11/12/2026.
#  H30 copia su afiche Cumplimos 2 años: fondo pleno, título en mayúsculas arriba a la izquierda que pisa
#      el borde de una foto enmarcada, texto chico alineado a la derecha dentro de la foto, el dato grande
#      abajo dentro de la foto y un renglón debajo de la foto.
#  H31 copia su placa Antes de que se derrita: fondo pleno, una línea fina curva que cruza la pieza por detrás,
#      la mano con el producto entrando desde abajo a la derecha y el título en bloque con palabras
#      chiquitas apiladas al lado de la palabra grande.
# Pasado a Achilata: rojo achilata en lugar del lila y el verde, letra blanca, Bricolage ExtraBold en mayúsculas.
# Uso: python build_h30_h31.py [carpeta para la hoja de control]
from feed_comun import *
from fucsia import al_fucsia,OBJETIVO
BLANCO='#FFFFFF'
OH=C+r'\Historias'
W,H=S
FOT=RAIZ+r'\06_Assets\fotos'

def T_(d,x,y,t,f,anchor='ls',track=0):
    T(d,x,y,t,f,anchor=anchor,stroke=True,fill=BLANCO,track=track)

def foto_marco(n,w,h,cy=0.5,cx=0.5):
    """foto con su fondo real, fucsia unificado, recortada a w x h, grado parejo con algo de flash como Kuono"""
    I=np.asarray(Image.open(glob.glob(ORIG+f'/{n} *')[0]).convert('RGB')).astype(np.float32)
    I,_=al_fucsia(I,*OBJETIVO)
    ih,iw=I.shape[:2]; sc=max(w/iw,h/ih)
    I=cv2.resize(I,(round(iw*sc),round(ih*sc)),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LANCZOS4)
    ih,iw=I.shape[:2]
    x0=int(np.clip(cx*iw-w/2,0,iw-w)); y0=int(np.clip(cy*ih-h/2,0,ih-h))
    I=I[y0:y0+h,x0:x0+w]
    I=(I-128)*1.08+128; I[...,0]*=1.02
    g=cv2.GaussianBlur(np.random.default_rng(7).normal(0,1,(h,w)).astype(np.float32),(0,0),0.6); g/=g.std()
    return np.clip(I+g[...,None]*2.6,0,255)

def cr(P,n=80):
    """Catmull-Rom por los puntos: una curva suave a mano alzada"""
    Q=[P[0]]+list(P)+[P[-1]]; out=[]
    for i in range(1,len(Q)-2):
        p0,p1,p2,p3=map(np.array,(Q[i-1],Q[i],Q[i+1],Q[i+2]))
        for u in np.linspace(0,1,n,endpoint=False):
            out.append(0.5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u*u+(-p0+3*p1-3*p2+p3)*u**3))
    out.append(np.array(P[-1])); return np.array(out,np.float32)

def linea(im,pts,ancho=4,ss=3):
    """línea fina curva como la de Kuono, con antialias por sobremuestreo"""
    C_=cr([np.array(p,np.float32) for p in pts])*ss
    big=Image.new('L',(W*ss,H*ss),0); d=ImageDraw.Draw(big)
    d.line([tuple(p) for p in C_],fill=255,width=ancho*ss,joint='curve')
    m=big.resize((W,H),Image.LANCZOS)
    im.paste(Image.new('RGBA',(W,H),BLANCO),(0,0),m)

hechos=[]
# ---------------- H30 · Estamos recibiendo pedidos · afiche Cumplimos 2 años ----------------
L=Lienzo(W,H,seed=3011)
FX,FY,FW,FH=90,600,900,960
M=foto_marco('30',FW,FH,cy=0.40)
b=L.bg.copy()
# sombra mínima del marco, como una foto apoyada, hacia el rojo profundo
sh=np.zeros((H,W),np.float32); sh[FY+6:FY+FH+10,FX+6:FX+FW+8]=1; sh=cv2.GaussianBlur(sh,(0,0),12)*0.22
b=b*(1-sh[...,None])+b*(SOMBRA/255)*1.9*sh[...,None]
b[FY:FY+FH,FX:FX+FW]=M
im=Image.fromarray(np.clip(b,0,255).astype(np.uint8)).convert('RGBA'); d=ImageDraw.Draw(im)
G=fit('RECIBIENDO',820,mx=200)
T_(d,FX,370,'ESTAMOS',G); T_(d,FX,370+round(G.size*0.98),'RECIBIENDO',G); T_(d,FX,370+round(G.size*1.96),'PEDIDOS.',G)
s=XB(40)
T_(d,FX+FW-34,FY+round(G.size*0.98)+40,'ESCRIBINOS',s,anchor='rs')
T_(d,FX+FW-34,FY+round(G.size*0.98)+88,'POR WHATSAPP',s,anchor='rs')
T_(d,FX+34,FY+FH-138,'HASTA LAS',s)
T_(d,FX+30,FY+FH-40,'16 HS',XB(104))
n=XB(50)
T_(d,FX,FY+FH+82,'387 483 4041',n); T_(d,FX+FW,FY+FH+82,'387 468 4498',n,anchor='rs')
print('H30 titulo',G.size,'fin titulo',370+round(G.size*1.96))
p=OH+r'\H30 estamos recibiendo pedidos.png'; im.convert('RGB').save(p); hechos.append(p)

# ---------------- H31 · Preguntá por tu zona · placa Antes de que se derrita ----------------
L=Lienzo(W,H,seed=3111); L.suave=1.8
im30=np.asarray(Image.open(FOT+r'\editadas\fucsia\recortes\30_mano.png').convert('RGBA')).astype(np.float32)
F,a=im30[...,:3],im30[...,3]/255
sc=0.98
A=L.poner(F,a,sc,round(W-1086*sc)+20,round(H-1448*sc)+40)   # el brazo sale por abajo a la derecha, como en la foto
L.sombra_aire(A,dx=26,dy=34,blur=30,fuerza=0.26)
G=fit('PREGUNTÁ',700,mx=220)
y1=330; y2=y1+round(G.size*0.92)
cap=round(G.size*0.72)
def atras(d,im):
    # dos trazos finos que cruzan por detrás del pote, como el recorrido de un envío
    linea(im,[(-60,1250),(240,1080),(560,930),(860,760),(1140,560)],ancho=4)
    linea(im,[(-60,1650),(150,1380),(380,1000),(640,780),(900,700),(1140,700)],ancho=4)
def adelante(d,im):
    T_(d,80,y1,'PREGUNTÁ',G)
    x=80+ancho('PREGUNTÁ',G)+22; ch=XB(round(cap*0.5))
    T_(d,x,y1-cap+round(cap*0.47),'POR',ch); T_(d,x,y1,'TU',ch)
    T_(d,80,y2,'ZONA.',G)
    s=XB(40)
    T_(d,80,1640,'HACEMOS ENVÍOS.',s); T_(d,80,1690,'ESCRIBINOS',s); T_(d,80,1740,'Y TE CONTAMOS.',s)
img=L.render(atras,adelante)
print('H31 titulo',G.size,'fin titulo',y2,'producto arriba',bbox(A)[1])
p=OH+r'\H31 pregunta por tu zona.png'; img.save(p); hechos.append(p)
if len(sys.argv)>1: hoja(hechos,sys.argv[1]+'/h30_h31.jpg',w=540,h=960)
