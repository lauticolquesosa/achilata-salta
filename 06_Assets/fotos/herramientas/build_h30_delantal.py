# H30 Estamos recibiendo pedidos · v7 11/12/2026
# Pedido de Lauti: usar la foto 36, la mano con el pote frente al delantal rojo, y que Estamos recibiendo pedidos.
# esté estampado en el delantal, en blanco y con muy buena calidad.
# La letra se trata como serigrafía de verdad:
#  - sigue los pliegues: se desplaza apenas con el relieve de la tela;
#  - toma la luz de la tela: donde el delantal se hunde en sombra, la tinta también se oscurece;
#  - deja ver la trama: la tinta es un poco más fina en los valles del tejido;
#  - el borde se asienta en la tela, sin filo digital.
# Uso: python build_h30_delantal.py [carpeta para la hoja de control]
from feed_comun import *
OH=C+r'\Historias'
W,H=S
F36=RAIZ+r'\06_Assets\fotos\originales 11-12\36 Mano con pote frente al delantal rojo.jpeg'

I=np.asarray(Image.open(F36).convert('RGB')).astype(np.float32)
# a 1080 x 1920, con Lanczos y un realce fino para recuperar la trama
I=cv2.resize(I,(W,H),interpolation=cv2.INTER_LANCZOS4)
bl=cv2.GaussianBlur(I,(0,0),1.2); I=np.clip(I+(I-bl)*0.45,0,255)

# el helado queda con el color real de la foto: el delantal es del mismo rojo y separarlos deja un halo

# ---- texto estampado ----
def mascara(lineas):
    mm=Image.new('L',(W,H),0); d=ImageDraw.Draw(mm)
    for y,t,f,st in lineas:
        w=ancho(t,f); sw=max(1,round(f.size*0.022)) if st else 0
        d.text((W/2-w/2+X_OFF,y),t,font=f,fill=255,anchor='ls',stroke_width=sw,stroke_fill=255)
    return np.asarray(mm).astype(np.float32)/255
X_OFF=0
G=fit('Estamos recibiendo',800,mx=120)
lineas=[(420,'Estamos recibiendo',G,1),(420+round(G.size*1.02),'pedidos.',G,1),
        (420+round(G.size*1.02)+86,'Escribinos por WhatsApp.',RG(36),0),(420+round(G.size*1.02)+134,'387 483 4041     387 468 4498',RG(28),0)]
M=mascara(lineas)

lum=I.mean(-1)
# relieve de la tela: lo grande son los pliegues, lo chico es la trama
plieg=cv2.GaussianBlur(lum,(0,0),18)
gy,gx=np.gradient(plieg)
desp=3.0/ (np.abs(np.stack([gx,gy])).max()+1e-3)
mx,my=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
Md=cv2.remap(M,mx-gx*desp*40,my-gy*desp*40,cv2.INTER_LINEAR)
# luz: la tinta toma la sombra de la tela, relativa al tono medio del pecho
ref=np.median(plieg[300:700,150:930])
luz=np.clip(plieg/ref,0.55,1.15)
trama=lum-cv2.GaussianBlur(lum,(0,0),2.0)
trama=trama/(np.abs(trama).std()+1e-3)
alfa=Md*np.clip(0.93+0.05*trama,0.82,1.0)
alfa=cv2.GaussianBlur(alfa,(0,0),0.55)
tinta=np.array([246,243,240],np.float32)*luz[...,None]**1.1
# la tinta deja ver un poco del rojo en los valles de la trama
tinta=tinta+np.clip(-trama,0,2)[...,None]*np.array([-6,-12,-11],np.float32)
out=I*(1-alfa[...,None])+tinta*alfa[...,None]
g=cv2.GaussianBlur(np.random.default_rng(3001).normal(0,1,(H,W)).astype(np.float32),(0,0),0.6); g/=g.std()
out=np.clip(out+g[...,None]*1.6,0,255)
p=OH+r'\H30 estamos recibiendo pedidos.png'
Image.fromarray(out.astype(np.uint8)).save(p)
if len(sys.argv)>1:
    im=Image.open(p); im.resize((540,960),Image.LANCZOS).save(sys.argv[1]+'/h30_d.jpg',quality=90)
    im.crop((100,250,700,700)).save(sys.argv[1]+'/h30_dz.png')
    im.crop((380,900,880,1300)).save(sys.argv[1]+'/h30_dz2.png')
