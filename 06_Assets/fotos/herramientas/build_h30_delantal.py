# H30 Estamos recibiendo pedidos y H31 Preguntá por tu zona · estilo delantal, 11/12/2026
# Foto 36: la mano con el pote frente al delantal rojo. El texto va estampado en blanco en el delantal,
# como serigrafía de verdad:
#  - sigue los pliegues: se desplaza apenas con el relieve de la tela;
#  - toma la luz de la tela: donde el delantal se hunde en sombra, la tinta también se oscurece;
#  - deja ver la trama: la tinta es un poco más fina en los valles del tejido.
# Cambios de Lauti en H30: título más grande y la bajada debajo del brazo. Para eso la foto se recorta arriba
# y el delantal se alarga abajo: cada columna sigue con el tono de su borde y encima va la trama real de la tela,
# sacada del pecho, así la tela nueva no se distingue de la foto.
# H31 usa la misma foto con un encuadre más cerrado, para que las dos historias no se vean iguales.
# Uso: python build_h30_delantal.py [carpeta para la hoja de control]
from feed_comun import *
OH=C+r'\Historias'
W,H=S
F36=RAIZ+r'\06_Assets\fotos\originales 11-12\36 Mano con pote frente al delantal rojo.jpeg'
SRC=np.asarray(Image.open(F36).convert('RGB')).astype(np.float32)

def encuadre(zoom,cx,y_top,ext):
    """foto escalada para que el ancho sea W*zoom, ventana desde y_top, y ext px de delantal nuevo abajo"""
    sw=round(W*zoom); sh=round(SRC.shape[0]*sw/SRC.shape[1])
    I=cv2.resize(SRC,(sw,sh),interpolation=cv2.INTER_LANCZOS4)
    bl=cv2.GaussianBlur(I,(0,0),1.2); I=np.clip(I+(I-bl)*0.45,0,255)
    x0=int(np.clip(cx*sw-W/2,0,sw-W))
    alto=min(H-ext,sh-y_top); ext=H-alto
    V=I[y_top:y_top+alto,x0:x0+W]
    if ext>0:
        # tono: arranca con el color de la última fila de cada columna y en 160 px se asienta en el rojo
        # parejo del delantal, como una sombra que se apaga; sin franjas ni corte recto
        borde=cv2.GaussianBlur(V[-4:].mean(0,keepdims=True),(0,0),sigmaX=8,sigmaY=0.1)[0]
        zona=V[-300:].reshape(-1,3)
        tela=zona[(zona[:,0]>2.4*zona[:,1])&(zona[:,0]>2.4*zona[:,2])]   # solo la tela roja, nada de piel
        lumz=tela.mean(1)
        pleno=np.median(tela[lumz>np.percentile(lumz,55)],axis=0)     # el rojo iluminado, no el de la sombra
        r=np.arange(ext,dtype=np.float32)[:,None,None]
        t=np.clip(r/160,0,1); t=t*t*(3-2*t)
        tono=borde[None]*(1-t)+pleno[None,None]*t
        # trama: el detalle fino de la tela del pecho, sin su luz
        src=I[40:40+ext,x0:x0+W]
        tex=src-cv2.GaussianBlur(src,(0,0),6)
        V=np.concatenate([V,tono+tex],0)
        # la unión se suaviza solo en lo grueso, la trama sigue entera
        a0=alto-12; band=V[a0:a0+24]
        low=cv2.GaussianBlur(band,(0,0),sigmaX=0.1,sigmaY=6); hi=band-cv2.GaussianBlur(band,(0,0),2)
        V[a0:a0+24]=cv2.GaussianBlur(low,(0,0),2)+hi
    return np.clip(V,0,255)

def estampar(I,lineas,seed):
    mm=Image.new('L',(W,H),0); d=ImageDraw.Draw(mm)
    for y,t,f,st in lineas:
        w=ancho(t,f); sw=max(1,round(f.size*0.022)) if st else 0
        d.text((W/2-w/2,y),t,font=f,fill=255,anchor='ls',stroke_width=sw,stroke_fill=255)
    M=np.asarray(mm).astype(np.float32)/255
    lum=I.mean(-1)
    plieg=cv2.GaussianBlur(lum,(0,0),18)
    gy,gx=np.gradient(cv2.GaussianBlur(lum,(0,0),34))
    desp=3.0/(np.abs(np.stack([gx,gy])).max()+1e-3)
    mx,my=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
    Md=cv2.remap(M,mx-gx*desp*18,my-gy*desp*18,cv2.INTER_LINEAR)   # apenas: sigue el pliegue sin deformar la letra
    ref=np.median(plieg[250:700,150:930])
    luz=np.clip(plieg/ref,0.78,1.12)   # en la sombra la tinta baja, pero sin ponerse gris
    trama=lum-cv2.GaussianBlur(lum,(0,0),2.0); trama=trama/(np.abs(trama).std()+1e-3)
    alfa=cv2.GaussianBlur(Md*np.clip(0.93+0.05*trama,0.82,1.0),(0,0),0.55)
    tinta=np.array([246,243,240],np.float32)*luz[...,None]**1.1
    tinta=tinta+np.clip(-trama,0,2)[...,None]*np.array([-6,-12,-11],np.float32)
    out=I*(1-alfa[...,None])+tinta*alfa[...,None]
    g=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,(H,W)).astype(np.float32),(0,0),0.6); g/=g.std()
    return Image.fromarray(np.clip(out+g[...,None]*1.6,0,255).astype(np.uint8))

def titulo(textos,w=900,y=360,mx=200):
    G=fit(max(textos,key=lambda t:ancho(t,XB(100))),w,mx=mx)
    return [(y+i*round(G.size*0.96),t,G,1) for i,t in enumerate(textos)],G

hechos=[]
# ---------------- H30 ----------------
I=encuadre(1.0,0.5,230,230)
L,G=titulo(['Estamos','recibiendo','pedidos.'],w=770,y=400)
L+=[(1735,'Escribinos por WhatsApp.',RG(40),0),(1790,'387 483 4041     387 468 4498',RG(30),0)]
im=estampar(I,L,3001); p=OH+r'\H30 estamos recibiendo pedidos.png'; im.save(p); hechos.append(p)
print('H30 titulo',G.size,'hasta',L[2][0])

# ---------------- H31 ----------------
# más cerca: el pote más grande y un poco a la derecha
I=encuadre(1.22,0.47,560,260)
L,G=titulo(['Preguntá','por tu','zona.'],w=630,y=330)
L+=[(1730,'Hacemos envíos.',RG(40),0),(1782,'Escribinos y te contamos.',RG(40),0)]
im=estampar(I,L,3101); p=OH+r'\H31 pregunta por tu zona.png'; im.save(p); hechos.append(p)
print('H31 titulo',G.size,'hasta',L[2][0])
if len(sys.argv)>1: hoja(hechos,sys.argv[1]+'/h30_h31.jpg',w=540,h=960)
