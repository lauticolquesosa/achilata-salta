# P14 Calor y achilata, reel · 28/11/2026
# Prepara los recursos del video en HyperFrames: fondo rojo con grano, placas del producto integradas
# con el método del estudio rojo (bordes suaves 1.8, sombra de piso, light wrap) exportadas con alfa,
# y fotos a sangre en 9:16 con grano. La zona útil del reel va de y 168 a 1330: abajo tapa Instagram.
# Uso: python build_p14_assets.py <carpeta assets del proyecto>
from feed_comun import *
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
REC=RAIZ+r'\06_Assets\fotos\editadas\fucsia\recortes'
W,H=S

def recorte(n):
    im=np.asarray(Image.open(f'{REC}\\{n}.png').convert('RGBA')).astype(np.float32)
    return im[...,:3],im[...,3]/255

def placa(nombre,poner):
    """renderiza el lienzo y exporta producto más sombra con alfa, para animarlo sobre el fondo liso"""
    L=Lienzo(W,H,seed=7); L.suave=1.8
    poner(L)
    rgb=np.asarray(L.render()).astype(np.float32)
    a=np.maximum(cv2.GaussianBlur(cv2.dilate(L.A,np.ones((9,9),np.uint8)),(0,0),3),np.clip(L.sh*2.2,0,1))
    a=np.clip(a,0,1)
    out=np.dstack([rgb,a*255]).astype(np.uint8)
    Image.fromarray(out,'RGBA').save(f'{OUT}\\{nombre}.png')

# fondo liso con grano, el mismo de las placas
L=Lienzo(W,H,seed=7); Image.fromarray(np.clip(L.bg,0,255).astype(np.uint8)).save(f'{OUT}\\fondo.png')

def pote28(L,sc,cx,piso):
    F,a=recorte('28'); x0,y0,x1,y1=112,374,882,1280
    A=L.poner(F,a,sc,round(cx-(x0+x1)/2*sc),round(piso-y1*sc)); L.sombra_piso(A,piso)

placa('pote',lambda L:pote28(L,0.80,540,1300))
placa('pote_grande',lambda L:pote28(L,0.50,300,1060))
placa('pote_chico',lambda L:pote28(L,0.40,790,1060))

# fotos a sangre: recorte 9:16 centrado en cx,cy con zoom, un poco más de contraste y grano parejo
def sangre(nombre,n,cx,cy,zoom):
    im=macro(n,W,H,cx,cy,zoom,seed=11).convert('RGB'); im.save(f'{OUT}\\{nombre}.jpg',quality=93)
sangre('foto_cabildo','33',0.55,0.40,1.0)
sangre('foto_cuchara','21',0.45,0.55,1.0)
sangre('foto_edificio','09',0.55,0.45,1.0)

# logo blanco sin bajada
lg=Image.open(RAIZ+r'\06_Assets\logo\achilata-sin-bajada-blanco.png').convert('RGBA'); lg=lg.crop(lg.getbbox()); lg.save(f'{OUT}\\logo_blanco.png')
print('ok')
