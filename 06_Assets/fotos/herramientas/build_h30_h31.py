# H30 Estamos recibiendo pedidos y H31 Preguntá por tu zona · v4 11/12/2026
# Rechazadas antes: v1 papel rasgado, v2 Kuono, v3 MINIMAL con fondo generado, que tenía el recorte mal
# sobre la pared blanca y el pote flotando.
# Modelo: las historias de Rocambolesc, @rrrocambolesc, de su destacada Helados, miradas el 11/12/2026.
#  H30 copia su ficha de pote, Sorbete de fresa: fondo blanco, título entre dos filetes finos, un texto corto
#      centrado y el pote real apoyado abajo con producto cortado en los bordes.
#      Se usa la foto 32 entera, sin recorte: tres potes apoyados de verdad sobre blanco. Arriba la pared de la
#      foto se continúa columna por columna, así no hay corte ni degradé.
#  H31 copia su placa de producto gigante, Sorbete de fresa y sandía: fondo pleno, el producto enorme,
#      el título en minúscula con mayúscula inicial, grande, pisando el helado.
# Uso: python build_h30_h31.py [carpeta para la hoja de control]
from feed_comun import *
from fucsia import al_fucsia,OBJETIVO
OH=C+r'\Historias'
W,H=S
REC=RAIZ+r'\06_Assets\fotos\editadas\fucsia\recortes'
ROJO=(231,54,74); BLANCO=(255,255,255)

def centro(d,y,t,f,col,stroke=False):
    w=ancho(t,f); T(d,W/2-w/2,y,t,f,anchor='ls',stroke=stroke,fill=col)

hechos=[]
# ---------------- H30 · Estamos recibiendo pedidos · ficha Sorbete de fresa ----------------
I=np.asarray(Image.open(glob.glob(ORIG+'/32 *')[0]).convert('RGB')).astype(np.float32)
I,_=al_fucsia(I,*OBJETIVO)
ph=round(I.shape[0]*W/I.shape[1])
P_=cv2.resize(I,(W,ph),interpolation=cv2.INTER_AREA)
Y0=H-ph
# la pared de la foto sigue hacia arriba: cada columna repite el tono de su borde de arriba, con grano
top=cv2.GaussianBlur(P_[:12].mean(0,keepdims=True),(0,0),sigmaX=3,sigmaY=0.1)
fondo=np.repeat(top,Y0,axis=0)
out=np.concatenate([fondo,P_],0)
# la unión se funde en 40 px, donde los dos tonos ya son iguales
k=np.linspace(0,1,40)[:,None,None]
out[Y0:Y0+40]=fondo[-1:]*(1-k)+P_[:40]*k
out=(out-128)*1.03+128
g=cv2.GaussianBlur(np.random.default_rng(3001).normal(0,1,(H,W)).astype(np.float32),(0,0),0.6); g/=g.std()
out=np.clip(out+g[...,None]*2.2,0,255)
im=Image.fromarray(out.astype(np.uint8)).convert('RGBA'); d=ImageDraw.Draw(im)
G=XB(96)
# filetes finos arriba y abajo del título, como Rocambolesc
y_f1=360; y_t1=y_f1+130; y_t2=y_t1+108; y_f2=y_t2+52
d.line([(110,y_f1),(970,y_f1)],fill=ROJO,width=3); d.line([(110,y_f2),(970,y_f2)],fill=ROJO,width=3)
centro(d,y_t1,'Estamos recibiendo',G,ROJO,stroke=True)
centro(d,y_t2,'pedidos.',G,ROJO,stroke=True)
centro(d,y_f2+92,'Escribinos por WhatsApp.',RG(40),ROJO)
centro(d,y_f2+146,'387 483 4041     387 468 4498',RG(30),ROJO)
print('H30 foto desde',Y0,'texto hasta',y_f2+146)
p=OH+r'\H30 estamos recibiendo pedidos.png'; im.convert('RGB').save(p); hechos.append(p)

# ---------------- H31 · Preguntá por tu zona · placa Sorbete de fresa y sandía ----------------
L=Lienzo(W,H,seed=3111); L.suave=1.8
im08=np.asarray(Image.open(REC+r'\08.png').convert('RGBA')).astype(np.float32)
F,a=im08[...,:3],im08[...,3]/255
sc=1.45; x0,y0,x1,y1=109,372,884,1285
X=round(W/2-(x0+x1)/2*sc); Y=round(620-y0*sc)
A=L.poner(F,a,sc,X,Y)
L.sombra_aire(A,dx=24,dy=30,blur=34,fuerza=0.22)
def adelante(d,im):
    lg=logo(250,'blanco'); im.alpha_composite(lg,(round(W/2-lg.width/2),250-lg.height))
    G=XB(150)
    centro(d,1060,'Preguntá por',G,BLANCO,stroke=True)
    centro(d,1060+150,'tu zona.',G,BLANCO,stroke=True)
    centro(d,400,'Hacemos envíos. Escribinos y te contamos.',RG(36),BLANCO)
img=L.render(None,adelante)
print('H31 producto arriba',bbox(A)[1])
p=OH+r'\H31 pregunta por tu zona.png'; img.save(p); hechos.append(p)
if len(sys.argv)>1: hoja(hechos,sys.argv[1]+'/h30_h31.jpg',w=540,h=960)
