# H26 Pedidos abiertos y H27 Hasta las 16 hs · 28/11/2026
# Pedido de Lauti: breves, muy estéticas, letra en BLANCO, no crema. En H27 los números chicos abajo, sin pastillas.
# Uso: python build_h26_h27.py [carpeta para la hoja de control]
from feed_comun import *
BLANCO='#FFFFFF'
REC=RAIZ+r'\06_Assets\fotos\editadas\fucsia\recortes'
OH=C+r'\Historias'

def recorte(n):
    im=np.asarray(Image.open(f'{REC}\\{n}.png').convert('RGBA')).astype(np.float32)
    return im[...,:3],im[...,3]/255

def lienzo(seed):
    L=Lienzo(*S,seed=seed); L.suave=1.8; return L

def blanco(d,x,y,t,f,anchor='ls',stroke=True):
    T(d,x,y,t,f,anchor=anchor,stroke=stroke,fill=BLANCO)

hechos=[]

# ---------------- H26 · Pedidos abiertos ----------------
L=lienzo(2601)
G=fit('abiertos.',930,mx=300)
y_nota=330
t1=y_nota+round(G.size*0.86)
t2=t1+round(G.size*0.84)
F,a=recorte('28')            # pote derritiéndose, parado sobre el piso del estudio
sc=0.90; PISO=1600
x0,y0,x1,y1=112,374,882,1280
A=L.poner(F,a,sc,round(540-(x0+x1)/2*sc),round(PISO-y1*sc))
L.sombra_piso(A,PISO)
def at(d,im):
    blanco(d,72,t1,'Pedidos',G)
    blanco(d,72,t2,'abiertos.',G)
def ad(d,im):
    d.text((76,y_nota),'hoy,',font=INK(64),fill=BLANCO,anchor='ls')
    blanco(d,540,1745,'Escribinos y te la llevamos.',RG(46),anchor='ms',stroke=False)
img=L.render(at,ad); p=f'{OH}\\H26 pedidos abiertos hoy.png'; img.save(p); hechos.append(p)

# ---------------- H27 · Recibimos tu pedido hasta las 16 hs ----------------
L=lienzo(2701)
G=fit('16 hs.',930,mx=420)
l1=380
tb=l1+20+round(G.size*0.76)
F,a=recorte('16')            # pote con cuchara: la cuchara toca el borde derecho de la foto, sale por la derecha
sc=0.84; PISO=1575
x0,y0,x1,y1=232,267,1253,1059
A=L.poner(F,a,sc,round(1080-x1*sc),round(PISO-y1*sc))
L.sombra_piso(A,PISO)
def at(d,im):
    blanco(d,80,l1,'Recibimos tu pedido hasta las',RG(58),stroke=False)
    blanco(d,62,tb,'16 hs.',G)
def ad(d,im):
    d.text((540,1690),'escribinos',font=INK(50),fill=BLANCO,anchor='ms')
    blanco(d,540,1752,'387 483 4041    387 468 4498',RG(38),anchor='ms',stroke=False)
img=L.render(at,ad); p=f'{OH}\\H27 pedidos hasta las 16.png'; img.save(p); hechos.append(p)

if len(sys.argv)>1: hoja(hechos,sys.argv[1]+'/h26_h27.jpg',w=540,h=960)
print('ok',G.size)
