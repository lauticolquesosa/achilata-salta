# H30 Estamos recibiendo pedidos y H31 Preguntá por tu zona · v3 11/12/2026
# Lauti rechazó la v1, el papel rasgado, y la v2, el estilo Kuono: parecían hechas con IA y H30 tenía mucha info.
# Pidió blanco, minimalista, estético y artístico, con una imagen de fondo generada en Hugging Face que no parezca IA.
# Modelo: MINIMAL, @minimal_gelato, heladería con estrella Michelin. Fondos claros con textura y luz natural,
# mucho aire, el producto quieto y la letra chica, espaciada y centrada.
# Fondo: pared blanca a la cal con sombra de hojas al sol, generada con FLUX.1-schnell en el Space de Hugging Face,
# en 06_Assets/fotos/generadas. El pote es foto real recortada; la luz moteada de la pared se le pasa al pote.
# Sobre blanco la letra va en rojo achilata: es la combinación de la foto de perfil, rojo sobre blanco.
# Uso: python build_h30_h31.py [carpeta para la hoja de control]
from feed_comun import *
OH=C+r'\Historias'
W,H=S
FOT=RAIZ+r'\06_Assets\fotos'
GEN=FOT+r'\generadas'
REC=FOT+r'\editadas\fucsia\recortes'
ROJO=(231,54,74)

def fondo(n):
    I=np.asarray(Image.open(GEN+rf'\pared_hojas_{n}.webp').convert('RGB')).astype(np.float32)
    I=I[:,4:4+W] if I.shape[1]>W else cv2.resize(I,(W,H))
    # grado de película: blancos cálidos, negros apenas levantados, sin tocar la luz
    I[...,0]*=1.015; I[...,2]*=0.975
    I=I*0.97+6
    return np.clip(I,0,255)

def recorte(n):
    im=np.asarray(Image.open(REC+rf'\{n}.png').convert('RGBA')).astype(np.float32)
    return im[...,:3],im[...,3]/255

def pegar(bg,F,a,sc,x,y,luz_dy=-380,fuerza_luz=0.48,sombra=(-95,-6),piso=None,expo=1.17):
    """pega el recorte con la luz moteada de la pared encima, sombra proyectada a la izquierda y de contacto"""
    h,w=a.shape; nw,nh=round(w*sc),round(h*sc)
    Fs=cv2.resize(F,(nw,nh),interpolation=cv2.INTER_AREA); As=np.clip(cv2.resize(a,(nw,nh),interpolation=cv2.INTER_AREA),0,1)
    A=np.zeros((H,W),np.float32); FF=np.zeros((H,W,3),np.float32)
    X0,Y0=max(0,x),max(0,y); X1,Y1=min(W,x+nw),min(H,y+nh)
    A[Y0:Y1,X0:X1]=As[Y0-y:Y1-y,X0-x:X1-x]; FF[Y0:Y1,X0:X1]=Fs[Y0-y:Y1-y,X0-x:X1-x]
    A=cv2.GaussianBlur(A,(0,0),1.1)
    # sombra proyectada: la luz viene de arriba a la derecha, como las hojas
    M=np.float32([[1,0,sombra[0]],[0,1,sombra[1]]])
    s=cv2.warpAffine((A>0.5).astype(np.float32),M,(W,H))
    s=cv2.GaussianBlur(s,(0,0),8)*0.46+cv2.GaussianBlur(s,(0,0),26)*0.12
    if piso:
        ys,xs=np.where(A>0.5); x0,x1=xs.min(),xs.max()
        c=np.zeros((H,W),np.float32)
        cv2.ellipse(c,((x0+x1)//2-18,piso),(int((x1-x0)*0.5),12),0,0,360,1,-1)
        s=np.maximum(s,cv2.GaussianBlur(c,(0,0),9)*0.55)
    tono=np.array([0.80,0.77,0.75],np.float32)
    out=bg*(1-s[...,None])+bg*tono*s[...,None]
    # luz moteada: el dibujo de luz y sombra de la pared, corrido, cae sobre el producto
    g=cv2.GaussianBlur(bg.mean(-1),(0,0),2.5)
    g=np.roll(g,luz_dy,axis=0)
    g=(g-np.percentile(g,5))/(np.percentile(g,98)-np.percentile(g,5)+1e-3)
    luz=np.clip(g,0,1)
    FF=FF*expo*((1-fuerza_luz)+fuerza_luz*1.15*luz[...,None])
    # el blanco del pote toma el tono cálido del fondo
    FF=FF*np.array([1.03,1.0,0.96],np.float32)
    out=FF*A[...,None]+out*(1-A[...,None])
    return out,A

def grano(out,seed):
    gg=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,(H,W)).astype(np.float32),(0,0),0.65); gg/=gg.std()
    return Image.fromarray(np.clip(out+gg[...,None]*3.0,0,255).astype(np.uint8)).convert('RGBA')

def centro(d,y,t,f,track=0,stroke=False):
    w=ancho(t,f,track)
    T(d,W/2-w/2,y,t,f,anchor='ls',stroke=stroke,fill=ROJO,track=track)

def logo_rojo(im,cx,y_base,w=150):
    lg=logo(w,'rojo'); im.alpha_composite(lg,(round(cx-lg.width/2),y_base-lg.height))

hechos=[]
# ---------------- H30 · Estamos recibiendo pedidos ----------------
bg=fondo(23)
F,a=recorte('28')
sc=0.62; PISO=1478
out,A=pegar(bg,F,a,sc,round(W/2-(111+884)/2*sc)+20,round(PISO-1282*sc),luz_dy=-420,piso=PISO)
im=grano(out,3001); d=ImageDraw.Draw(im)
G=XB(92)
centro(d,420,'estamos recibiendo',G,stroke=True)
centro(d,420+104,'pedidos.',G,stroke=True)
centro(d,1650,'ESCRIBINOS POR WHATSAPP',RG(34),track=6)
centro(d,1712,'387 483 4041      387 468 4498',RG(28),track=3)
p=OH+r'\H30 estamos recibiendo pedidos.png'; im.convert('RGB').save(p); hechos.append(p)
print('H30 producto arriba',bbox(A)[1])

# ---------------- H31 · Preguntá por tu zona ----------------
bg=fondo(77)
F,a=recorte('30_mano')
sc=0.80
out,A=pegar(bg,F,a,sc,round(W-1086*sc)+12,round(H-1448*sc)+40,luz_dy=-500,sombra=(-90,10))
im=grano(out,3101); d=ImageDraw.Draw(im)
centro(d,330,'HACEMOS ENVÍOS',RG(32),track=8)
G=XB(92)
centro(d,450,'preguntá',G,stroke=True)
centro(d,450+104,'por tu zona.',G,stroke=True)
centro(d,640,'ESCRIBINOS Y TE CONTAMOS',RG(28),track=6)
p=OH+r'\H31 pregunta por tu zona.png'; im.convert('RGB').save(p); hechos.append(p)
print('H31 producto arriba',bbox(A)[1])
if len(sys.argv)>1: hoja(hechos,sys.argv[1]+'/h30_h31.jpg',w=540,h=960)
