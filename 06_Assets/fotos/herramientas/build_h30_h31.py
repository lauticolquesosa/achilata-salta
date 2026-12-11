# H30 Estamos recibiendo pedidos y H31 Preguntanos por tu zona · 11/12/2026
# Pedido de Lauti: un estilo nuevo, más artístico y editorial que H26 a H29.
# Idea: collage de papel rojo achilata rasgado a mano que se abre y deja ver una foto real de Salta a sangre.
# Toma la foto editorial a sangre de Pidapipo y el papel rojo rasgado de las referencias. El texto va siempre sobre el papel, nunca sobre la foto.
# Uso: python build_h30_h31.py [carpeta para la hoja de control]
from feed_comun import *
from fucsia import al_fucsia,OBJETIVO
BLANCO='#FFFFFF'
OH=C+r'\Historias'
W,H=S
FOT=RAIZ+r'\06_Assets\fotos'

def foto(path,ancho,fucsia=False):
    I=np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    if fucsia: I,_=al_fucsia(I,*OBJETIVO)
    h=round(I.shape[0]*ancho/I.shape[1])
    I=cv2.resize(I,(ancho,h),interpolation=cv2.INTER_LANCZOS4)
    # grado editorial parejo: un poco más de contraste, cálido, negros levantados como película
    I=(I-128)*1.07+128; I[...,0]*=1.025; I[...,2]*=0.97
    I=I*0.96+8
    return np.clip(I,0,255)

def ruido1d(n,seed,octavas):
    r=np.random.default_rng(seed); y=np.zeros(n,np.float32); x=np.arange(n)
    for paso,amp in octavas:
        k=max(2,n//paso+2); v=r.normal(0,1,k).astype(np.float32)
        y+=np.interp(x/paso,np.arange(k),v)*amp
    return y

def rasgado(y0,y1,seed,arriba=True,ss=3):
    """papel que va de un borde del lienzo hasta una línea rasgada entre y0 (izquierda) e y1 (derecha).
    Devuelve alfa del papel, alfa de la cara roja y la banda blanca de fibra, a tamaño final."""
    w=W*ss
    base=np.linspace(y0,y1,w)*ss
    borde=base+ruido1d(w,seed,[(260*ss,22*ss),(70*ss,9*ss),(18*ss,3.2*ss),(5*ss,1.1*ss)])
    # la capa roja se corta antes que el alma blanca del papel: ancho irregular de 3 a 16 px
    banda=(9+ruido1d(w,seed+7,[(120*ss,5),(30*ss,2.5),(8*ss,1.2)]))*ss
    banda=np.clip(banda,3*ss,16*ss)
    yy=np.arange(H*ss,dtype=np.float32)[:,None]
    if arriba:
        papel=(yy<borde[None,:]); cara=(yy<(borde-banda)[None,:])
    else:
        papel=(yy>borde[None,:]); cara=(yy>(borde+banda)[None,:])
    papel=cv2.resize(papel.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
    cara=cv2.resize(cara.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
    # pelitos de fibra que salen del borde blanco
    r=np.random.default_rng(seed+3); pel=np.zeros((H,W),np.float32)
    bd=borde/ss
    for _ in range(260):
        x=r.uniform(0,W); y=bd[min(int(x*ss),w-1)]
        L=r.uniform(2,9); ang=r.normal(np.pi/2 if arriba else -np.pi/2,0.6)
        cv2.line(pel,(int(x),int(y)),(int(x+np.cos(ang)*L),int(y+np.sin(ang)*L)),r.uniform(0.35,0.8),1,cv2.LINE_AA)
    papel=np.maximum(papel,cv2.GaussianBlur(pel,(0,0),0.5))
    papel=cv2.GaussianBlur(papel,(0,0),0.45); cara=cv2.GaussianBlur(cara,(0,0),0.6)
    return papel,np.minimum(cara,papel)

def textura_papel(seed):
    r=np.random.default_rng(seed)
    g=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),0.7); g/=g.std()
    fib=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),sigmaX=9,sigmaY=1.4); fib/=fib.std()   # fibra larga del papel, muy suave
    return g*2.2+fib*1.0

def armar(fondo,papeles,seed):
    """fondo: foto ya ubicada HxWx3. papeles: lista de (papel,cara,arriba). Sombra del papel sobre la foto, luz de la izquierda arriba."""
    out=fondo.copy()
    for papel,cara,arriba in papeles:
        dy=9 if arriba else -5
        M=np.float32([[1,0,6],[0,1,dy]])
        sh=cv2.warpAffine(papel,M,(W,H))
        sh=cv2.GaussianBlur(sh,(0,0),11)*0.55+cv2.GaussianBlur(cv2.warpAffine(papel,np.float32([[1,0,1],[0,1,2 if arriba else -1]]),(W,H)),(0,0),2)*0.35
        sh=np.clip(sh,0,1)[...,None]
        out=out*(1-sh)+out*(SOMBRA/255)*sh*0.9+0*sh
    tex=textura_papel(seed)[...,None]
    blanco=np.full((H,W,3),246,np.float32)+tex*1.4
    rojo=RO+tex
    for papel,cara,arriba in papeles:
        p=papel[...,None]; c=cara[...,None]
        capa=blanco*(1-c)+rojo*c
        out=out*(1-p)+capa*p
    return out

def poner_texto(img,fn):
    im=Image.fromarray(np.clip(img,0,255).astype(np.uint8)).convert('RGBA')
    d=ImageDraw.Draw(im); fn(d); return im

def grano(im,seed):
    a=np.asarray(im.convert('RGB')).astype(np.float32)
    g=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,(H,W)).astype(np.float32),(0,0),0.6); g/=g.std()
    return Image.fromarray(np.clip(a+g[...,None]*2.4,0,255).astype(np.uint8))

def blanco(d,x,y,t,f,anchor='ls',stroke=True,track=0):
    T(d,x,y,t,f,anchor=anchor,stroke=stroke,fill=BLANCO,track=track)

hechos=[]
# ---------------- H30 · Estamos recibiendo pedidos ----------------
# foto 33, el pote derritiéndose frente al Cabildo, con el fucsia ya unificado
F=foto(FOT+r'\editadas\fucsia\33.png',W)
OFF=300
fondo=np.zeros((H,W,3),np.float32)+RO
fondo[OFF:OFF+F.shape[0]]=F[:H-OFF]
pA=rasgado(585,548,3001,arriba=True)
pB=rasgado(1652,1676,3002,arriba=False)
img=armar(fondo,[(*pA,True),(*pB,False)],3003)
G=fit('pedidos.',930,mx=330)
def txt(d):
    blanco(d,78,262,'estamos recibiendo',RG(50),stroke=False)
    blanco(d,70,262+round(G.size*0.80),'pedidos.',G)
    d.text((80,1768),'escribinos,',font=INK(50),fill=BLANCO,anchor='ls')
    blanco(d,78,1838,'387 483 4041',XB(54)); blanco(d,1002,1838,'387 468 4498',XB(54),anchor='rs')
im=grano(poner_texto(img,txt),3004)
p=OH+r'\H30 estamos recibiendo pedidos.png'; im.save(p); hechos.append(p)
print('H30',G.size)

# ---------------- H31 · Preguntanos por tu zona ----------------
# foto 34, el pote en el mirador con toda Salta abajo: la ciudad entera es la pregunta por la zona
F=foto(FOT+r'\originales 26-11\34 Pote con vista al cerro.jpeg',W,fucsia=True)
OFF=110
fondo=np.zeros((H,W,3),np.float32)+RO
fondo[OFF:OFF+F.shape[0]]=F[:H-OFF]
pA=rasgado(628,664,3101,arriba=True)
pB=rasgado(1515,1495,3102,arriba=False)
img=armar(fondo,[(*pA,True),(*pB,False)],3103)
G=fit('Preguntanos',930,mx=300)
def txt(d):
    blanco(d,78,262,'hacemos envíos',RG(50),stroke=False)
    blanco(d,70,262+round(G.size*0.86),'Preguntanos',G)
    blanco(d,70,262+round(G.size*0.86)+round(G.size*0.84),'por tu zona.',G)
    blanco(d,78,1640,'Grand Bourg, San Lorenzo Chico, San Lorenzo,',RG(36),stroke=False)
    blanco(d,78,1688,'El Tipal, La Almudena y más.',RG(36),stroke=False)
    d.text((80,1780),'escribinos y te contamos',font=INK(50),fill=BLANCO,anchor='ls')
im=grano(poner_texto(img,txt),3104)
p=OH+r'\H31 preguntanos por tu zona.png'; im.save(p); hechos.append(p)
print('H31',G.size)
if len(sys.argv)>1: hoja(hechos,sys.argv[1]+'/h30_h31.jpg',w=540,h=960)
