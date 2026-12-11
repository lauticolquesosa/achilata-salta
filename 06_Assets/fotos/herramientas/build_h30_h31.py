# H30 Estamos recibiendo pedidos y H31 Preguntá por tu zona · v5 11/12/2026
# Rechazadas antes: v1 papel rasgado, v2 Kuono, v3 MINIMAL, v4 Rocambolesc.
# Modelo: Pidapipo, @pidapipo_gelateria, Melbourne, mirada en Instagram el 11/12/2026, sobre todo su foto de la
# playa de diciembre: una mano mete el producto en cuadro desde el borde, contra un fondo real de verano todo fuera
# de foco, con colores saturados, luz de sol y poco o nada de texto, blanco y centrado.
# Fondos: calle colonial de Salta y vista del valle desde el cerro, generados con FLUX.1-schnell en Hugging Face y
# desenfocados acá como un lente abierto, así no se lee el detalle generado. El pote y la mano son fotos reales.
# Uso: python build_h30_h31.py [carpeta para la hoja de control]
from feed_comun import *
OH=C+r'\Historias'
W,H=S
FOT=RAIZ+r'\06_Assets\fotos'
GEN=FOT+r'\generadas'
REC=FOT+r'\editadas\fucsia\recortes'
BL=(255,255,255)

def disco(r):
    k=np.zeros((2*r+1,2*r+1),np.float32); cv2.circle(k,(r,r),r,1,-1,cv2.LINE_AA); return k/k.sum()

def fondo(n,r):
    I=np.asarray(Image.open(GEN+rf'\{n}.webp').convert('RGB')).astype(np.float32)[:,4:4+W]
    # desenfoque de lente: disco, con las luces altas que abren en bokeh
    lin=(I/255)**2.2
    lin=cv2.filter2D(lin,-1,disco(r),borderType=cv2.BORDER_REFLECT)
    I=np.clip(lin,0,1)**(1/2.2)*255
    # color de película de verano: saturado y cálido, como Pidapipo
    hsv=cv2.cvtColor(I.astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[...,1]=np.clip(hsv[...,1]*1.12,0,255)
    I=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2RGB).astype(np.float32)
    I=(I-128)*1.05+128; I[...,0]*=1.02; I[...,2]*=0.98
    return np.clip(I,0,255)

def recorte(n):
    im=np.asarray(Image.open(REC+rf'\{n}.png').convert('RGBA')).astype(np.float32)
    return im[...,:3],im[...,3]/255

def componer(bg,F,a,sc,x,y,seed):
    h,w=a.shape; nw,nh=round(w*sc),round(h*sc)
    Fs=cv2.resize(F,(nw,nh),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LANCZOS4)
    As=np.clip(cv2.resize(a,(nw,nh),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LANCZOS4),0,1)
    A=np.zeros((H,W),np.float32); FF=np.zeros((H,W,3),np.float32)
    X0,Y0=max(0,x),max(0,y); X1,Y1=min(W,x+nw),min(H,y+nh)
    A[Y0:Y1,X0:X1]=As[Y0-y:Y1-y,X0-x:X1-x]; FF[Y0:Y1,X0:X1]=Fs[Y0-y:Y1-y,X0-x:X1-x]
    # defringe: el borde toma el color de adentro, sin el fondo oscuro de la foto original
    core=cv2.erode((A>0.97).astype(np.uint8),np.ones((7,7),np.uint8)).astype(np.float32)
    num=cv2.GaussianBlur(FF*core[...,None],(0,0),3); den=cv2.GaussianBlur(core,(0,0),3)[...,None]
    inner=num/np.maximum(den,1e-4)
    band=cv2.GaussianBlur(np.clip((0.985-A)/0.4,0,1)*(A>0.01)*(den[...,0]>0.02),(0,0),1.2)[...,None]
    FF=FF*(1-band)+inner*band
    A=cv2.GaussianBlur(cv2.erode(A,np.ones((3,3),np.uint8)),(0,0),1.0)
    # luz de sol: más exposición y algo de contraste, blancos cálidos
    FF=(FF*1.08-128)*1.04+128; FF[...,0]*=1.02; FF[...,2]*=0.975
    # light wrap: el cielo y la calle desenfocados se meten en el borde
    bgb=cv2.GaussianBlur(bg,(0,0),16)
    wrap=cv2.GaussianBlur(1-A,(0,0),9)*A
    FF=FF*(1-wrap[...,None]*0.6)+bgb*wrap[...,None]*0.6
    out=FF*A[...,None]+bg*(1-A[...,None])
    g=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,(H,W)).astype(np.float32),(0,0),0.65); g/=g.std()
    return Image.fromarray(np.clip(out+g[...,None]*3.2,0,255).astype(np.uint8)).convert('RGBA'),A

def centro(d,y,t,f,stroke=False):
    w=ancho(t,f); T(d,W/2-w/2,y,t,f,anchor='ls',stroke=stroke,fill=BL)

def con_sombra(im,dibujar,fuerza=0.42,blur=14):
    """sombra suave detrás de la letra, para que el blanco se lea sobre nubes y paredes claras"""
    m=Image.new('L',(W,H),0); dibujar(ImageDraw.Draw(m),255)
    sh=cv2.GaussianBlur(np.asarray(m).astype(np.float32)/255,(0,0),blur)*fuerza
    a=np.asarray(im.convert('RGB')).astype(np.float32)
    a=a*(1-sh[...,None])+np.array([40,52,80],np.float32)*sh[...,None]
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA')
    dibujar(ImageDraw.Draw(im),BL); return im

def bloque(lineas):
    def dib(d,col):
        for y,t,f,st in lineas:
            w=ancho(t,f); sw=max(1,round(f.size*0.022)) if st else 0
            d.text((W/2-w/2,y),t,font=f,fill=col,anchor='ls',stroke_width=sw,stroke_fill=col)
    return dib

hechos=[]
# ---------------- H30 · Estamos recibiendo pedidos ----------------
bg=fondo('calle_19',16)
F,a=recorte('30_mano')
im,A=componer(bg,F,a,1.0,W-1086+10,560,3001)   # la mano entra por abajo a la derecha, como la bandeja de Pidapipo
G=XB(104)
im=con_sombra(im,bloque([(330,'Estamos recibiendo',G,1),(444,'pedidos.',G,1)]))
im=con_sombra(im,bloque([(534,'Escribinos por WhatsApp.',RG(42),0),(588,'387 483 4041     387 468 4498',RG(32),0)]),fuerza=0.62,blur=9)
print('H30 producto arriba',bbox(A)[1])
p=OH+r'\H30 estamos recibiendo pedidos.png'; im.convert('RGB').save(p); hechos.append(p)

# ---------------- H31 · Preguntá por tu zona ----------------
bg=fondo('cerro_5',18)
F,a=recorte('05')
sc=1.1
im,A=componer(bg,F,a,sc,round(W-1024*sc)+4,round(1180-433*sc),3101)   # la mano ofrece el pote desde la derecha
G=XB(116)
im=con_sombra(im,bloque([(700,'Hacemos envíos.',RG(40),0),(830,'Preguntá por',G,1),(956,'tu zona.',G,1),(1040,'Escribinos y te contamos.',RG(40),0)]),fuerza=0.30)
print('H31 producto arriba',bbox(A)[1])
p=OH+r'\H31 pregunta por tu zona.png'; im.convert('RGB').save(p); hechos.append(p)
if len(sys.argv)>1: hoja(hechos,sys.argv[1]+'/h30_h31.jpg',w=540,h=960)
