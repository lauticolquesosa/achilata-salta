# Letras de helado que se derriten · 11/12/2026
# El título se escribe en Bricolage ExtraBold y se vuelve helado fucsia derretido: de los bordes de abajo de las
# letras bajan chorreaduras con su gota al final, todo se funde como un líquido espeso y se ilumina como algo
# brillante con volumen, con su sombra sobre el fondo blanco.
import numpy as np,cv2
from PIL import Image,ImageDraw

def mascara_texto(lineas,W,H):
    """lineas: lista de (x,y,texto,font,anchor). Devuelve máscara 0..1"""
    m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
    for x,y,t,f,anc in lineas:
        sw=max(1,round(f.size*0.022))
        d.text((x,y),t,font=f,fill=255,anchor=anc,stroke_width=sw,stroke_fill=255)
    return np.asarray(m).astype(np.float32)/255

def gotas(M,seed,dens=0.035,largo=(40,260),ancho=(9,22),evitar=None):
    """chorreaduras desde los bordes de abajo de la máscara"""
    r=np.random.default_rng(seed); H,W=M.shape
    b=(M>0.5).astype(np.uint8)
    # borde inferior: pixel lleno con vacío debajo
    abajo=np.zeros_like(b); abajo[:-1]=(b[:-1]==1)&(b[1:]==0)
    ys,xs=np.where(abajo)
    G=np.zeros((H,W),np.float32)
    if len(xs)==0: return G
    # se elige por columnas, para que no se amontonen
    orden=r.permutation(len(xs)); usadas=[]
    n=int(len(xs)*dens)
    for i in orden:
        x,y=xs[i],ys[i]
        if any(abs(x-u)<58 for u in usadas): continue
        # solo bordes horizontales de verdad: ancho de pared suficiente arriba
        if b[max(0,y-8):y+1,max(0,x-6):x+7].mean()<0.85: continue
        usadas.append(x)
        L=r.uniform(*largo)*(r.random()**0.6)
        w=r.uniform(*ancho)
        if evitar is not None and y+L>evitar: L=max(20,evitar-y)
        # nunca pisa el renglón de abajo: se corta antes de la próxima letra en esa columna
        col=b[y+1:,max(0,x-int(w)):x+int(w)+1].max(1) if y+1<H else np.zeros(0)
        prox=np.argmax(col>0) if col.any() else H
        if prox<H: L=min(L,prox-w*0.62-26)
        if L<70: usadas.pop(); continue   # una gota cortita debajo de la letra parece una cedilla
        # el chorro se afina un poco hacia abajo y termina en una gota más gorda
        pts=int(L)
        for k in range(0,pts,2):
            t=k/max(1,pts)
            ww=w*(1-0.35*t)*0.5
            xx=x+np.sin(t*3+i)*1.2
            cv2.circle(G,(int(xx),int(y+k)),max(2,int(ww)),1,-1,cv2.LINE_AA)
        cv2.circle(G,(int(x),int(y+pts)),int(w*0.62),1,-1,cv2.LINE_AA)
        if len(usadas)>=n: break
    return G

def derretir(M,G,suave=5):
    """une texto y chorros como un líquido espeso, pero solo donde nace cada chorro:
    la letra queda nítida y con sus huecos abiertos"""
    cerca=cv2.dilate((G>0.3).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31))).astype(np.float32)
    U=np.maximum(M*cerca,G)
    B=cv2.GaussianBlur(U,(0,0),suave)
    Gm=np.clip((B-0.40)/0.12,0,1)*cerca
    return np.maximum(cv2.GaussianBlur(M,(0,0),0.7),Gm)

def sombrear(A,color,luz=(-0.5,-0.7,0.6)):
    """relieve de líquido: altura por distancia al borde, normales, difusa y brillo especular"""
    a8=(A>0.5).astype(np.uint8)
    dist=cv2.distanceTransform(a8,cv2.DIST_L2,5).astype(np.float32)
    h=np.sqrt(np.clip(dist,0,7)/7)*5      # borde apenas redondeado, panza plana: brillo de helado, no de plástico
    h=cv2.GaussianBlur(h,(0,0),1.6)
    gy,gx=np.gradient(h)
    n=np.dstack([-gx,-gy,np.ones_like(h)*1.0]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    L=np.array(luz,np.float32); L/=np.linalg.norm(L)
    dif=np.clip((n*L).sum(-1),0,1)
    V=np.array([0,0,1],np.float32); Hh=(L+V)/np.linalg.norm(L+V)
    spec=np.clip((n*Hh).sum(-1),0,1)**90
    spec=cv2.GaussianBlur(spec,(0,0),0.8)
    col=np.array(color,np.float32)
    base=col*(0.86+0.20*dif[...,None])
    # el borde se oscurece apenas, como un líquido con espesor
    borde=np.clip(1-dist/5,0,1)[...,None]*a8[...,None]
    base=base*(1-0.18*borde)
    out=base+spec[...,None]*np.array([255,236,242],np.float32)*0.55
    return np.clip(out,0,255)

def sombra(A,dx=10,dy=16,blur=12,fuerza=0.22):
    M=np.float32([[1,0,dx],[0,1,dy]])
    s=cv2.warpAffine(A,M,(A.shape[1],A.shape[0]))
    return cv2.GaussianBlur(s,(0,0),blur)*fuerza+cv2.GaussianBlur(cv2.warpAffine(A,np.float32([[1,0,2],[0,1,3]]),(A.shape[1],A.shape[0])),(0,0),2.5)*0.10

def aplicar(fondo,A,color,seed=1):
    """fondo HxWx3 float. Sombra rosada sobre el blanco, después el helado."""
    s=sombra(A)[...,None]
    tono=np.array([0.86,0.74,0.79],np.float32)    # la sombra de algo fucsia sobre blanco toma color
    out=fondo*(1-s)+fondo*tono*s
    F=sombrear(A,color)
    a=cv2.GaussianBlur(A,(0,0),0.6)[...,None]
    return out*(1-a)+F*a
