# H28 Hacé tu pedido y H29 Preguntá por tu zona · 07/12/2026
# Pedido de Lauti: minimalistas, muy estéticas, pocas cosas en pantalla. Letra blanca. Sin zonas específicas ni horario.
# Uso: python build_h28_h29.py [carpeta para la hoja de control]
from feed_comun import *
BLANCO='#FFFFFF'
REC=RAIZ+r'\06_Assets\fotos\editadas\fucsia\recortes'
OH=C+r'\Historias'

def recorte(n):
    im=np.asarray(Image.open(os.path.join(REC,n+'.png')).convert('RGBA')).astype(np.float32)
    return im[...,:3],im[...,3]/255
def lienzo(seed):
    L=Lienzo(*S,seed=seed); L.suave=1.8; return L
def blanco(d,x,y,t,f,anchor='ls',stroke=True):
    T(d,x,y,t,f,anchor=anchor,stroke=stroke,fill=BLANCO)

hechos=[]
# ---------------- H28 · Hacé tu pedido ----------------
# la mano ofrece el pote desde la derecha: la mano toca el borde derecho de la foto, sale por la derecha
L=lienzo(2801)
G=fit('pedido.',640,mx=300)
y_nota=330
t1=y_nota+round(G.size*0.86); t2=t1+round(G.size*0.84)
F,a=recorte('05')
sc=0.86; x0,y0,x1,y1=162,434,1023,1222
A=L.poner(F,a,sc,round(1080-x1*sc),round(1500-y1*sc))
L.sombra_aire(A,dx=30,dy=40,blur=34,fuerza=0.30)
def at(d,im):
    blanco(d,80,t1,'Hacé tu',G); blanco(d,80,t2,'pedido.',G)
def ad(d,im):
    d.text((84,y_nota),'estamos recibiendo,',font=INK(58),fill=BLANCO,anchor='ls')
    blanco(d,80,1760,'Escribinos por WhatsApp.',RG(42),stroke=False)
img=L.render(at,ad); p=OH+r'\H28 hace tu pedido.png'; img.save(p); hechos.append(p)
print('H28 titulo',G.size,'fin texto',t2,'producto top',round(1500-y1*sc)+round(y0*sc))

# ---------------- H29 · Preguntá por tu zona ----------------
L=lienzo(2901)
G=fit('Preguntá',700,mx=300)
y_nota=330
t1=y_nota+round(G.size*0.86); t2=t1+round(G.size*0.84); t3=t2+round(G.size*0.84)
F,a=recorte('08')
sc=0.62; PISO=1590; x0,y0,x1,y1=109,372,883,1283
A=L.poner(F,a,sc,round(540-(x0+x1)/2*sc),round(PISO-y1*sc))
L.sombra_piso(A,PISO)
def at(d,im):
    blanco(d,80,t1,'Preguntá',G); blanco(d,80,t2,'por tu',G); blanco(d,80,t3,'zona.',G)
def ad(d,im):
    d.text((84,y_nota),'hacemos envíos,',font=INK(58),fill=BLANCO,anchor='ls')
    blanco(d,80,1760,'Escribinos y te contamos.',RG(42),stroke=False)
img=L.render(at,ad); p=OH+r'\H29 pregunta por tu zona.png'; img.save(p); hechos.append(p)
print('H29 titulo',G.size,'fin texto',t3,'producto top',round(PISO-y1*sc)+round(y0*sc))
if len(sys.argv)>1: hoja(hechos,sys.argv[1]+'/h28_h29.jpg',w=540,h=960)
