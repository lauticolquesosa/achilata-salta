# H30 Estamos recibiendo pedidos y H31 Preguntá por tu zona · v6 11/12/2026
# Pedido de Lauti: fondo blanco, las letras en el fucsia del helado y chorreando, interactuando con el fondo.
# Muy estético, que no parezca IA. Las letras se derriten con goteo_letras.py: la letra queda nítida y legible,
# de los bordes de abajo bajan chorreaduras con su gota, con brillo de helado y sombra sobre el blanco.
#  H30: el título se derrite hacia los tres potes reales de la foto 32, apoyados sobre blanco y sin recorte.
#  H31: solo tipografía; las chorreaduras bajan largas por el fondo blanco.
# Uso: python build_h30_h31.py [carpeta para la hoja de control]
from feed_comun import *
from fucsia import al_fucsia,OBJETIVO
from goteo_letras import mascara_texto,gotas,derretir,aplicar
OH=C+r'\Historias'
W,H=S
FUC=np.array([226,28,104],np.float32)      # el fucsia del helado, un poco más rosado que el rojo achilata
FUC_T=tuple(int(v) for v in FUC)

def blanco_liso(seed,tono=(247,246,245)):
    g=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,(H,W)).astype(np.float32),(0,0),0.7); g/=g.std()
    return np.zeros((H,W,3),np.float32)+np.array(tono,np.float32)+g[...,None]*1.6

def centro(d,y,t,f):
    w=ancho(t,f); d.text((W/2-w/2,y),t,font=f,fill=FUC_T,anchor='ls')

def grano(out,seed):
    g=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,(H,W)).astype(np.float32),(0,0),0.6); g/=g.std()
    return np.clip(out+g[...,None]*2.0,0,255)

hechos=[]
# ---------------- H30 · Estamos recibiendo pedidos ----------------
I=np.asarray(Image.open(glob.glob(ORIG+'/32 *')[0]).convert('RGB')).astype(np.float32)
I,_=al_fucsia(I,*OBJETIVO)
I=np.clip(I*1.06+4,0,255)                     # la pared de la foto, más blanca
ph=round(I.shape[0]*W/I.shape[1]); P_=cv2.resize(I,(W,ph),interpolation=cv2.INTER_AREA)
Y0=H-ph
top=cv2.GaussianBlur(P_[:12].mean(0,keepdims=True),(0,0),sigmaX=3,sigmaY=0.1)
fondo=np.concatenate([np.repeat(top,Y0,axis=0),P_],0)
k=np.linspace(0,1,40)[:,None,None]; fondo[Y0:Y0+40]=top*(1-k)+P_[:40]*k
G=XB(150)
M=mascara_texto([(540,400,'Estamos',G,'ms'),(540,580,'recibiendo',G,'ms'),(540,760,'pedidos.',G,'ms')],W,H)
D=gotas(M,31,dens=0.05,largo=(70,330),ancho=(15,30),evitar=1000)
A=derretir(M,D)
out=grano(aplicar(fondo,A,FUC),3001)
im=Image.fromarray(out.astype(np.uint8)).convert('RGBA'); d=ImageDraw.Draw(im)
centro(d,1090,'Escribinos por WhatsApp.',RG(40))
centro(d,1142,'387 483 4041     387 468 4498',RG(30))
p=OH+r'\H30 estamos recibiendo pedidos.png'; im.convert('RGB').save(p); hechos.append(p)
print('H30 foto desde',Y0)

# ---------------- H31 · Preguntá por tu zona ----------------
fondo=blanco_liso(3101)
G=XB(170)
M=mascara_texto([(540,470,'Preguntá',G,'ms'),(540,670,'por tu',G,'ms'),(540,870,'zona.',G,'ms')],W,H)
D=gotas(M,47,dens=0.06,largo=(120,720),ancho=(16,32),evitar=1560)
A=derretir(M,D)
out=grano(aplicar(fondo,A,FUC),3102)
im=Image.fromarray(out.astype(np.uint8)).convert('RGBA'); d=ImageDraw.Draw(im)
centro(d,1680,'Hacemos envíos.',RG(40))
centro(d,1732,'Escribinos y te contamos.',RG(40))
p=OH+r'\H31 pregunta por tu zona.png'; im.convert('RGB').save(p); hechos.append(p)
if len(sys.argv)>1: hoja(hechos,sys.argv[1]+'/h30_h31.jpg',w=540,h=960)
