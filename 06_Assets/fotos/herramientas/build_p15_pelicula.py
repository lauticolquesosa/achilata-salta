# P15 La tarde, reel · 28/11/2026
# Pedido de Lauti: video profesional que no parezca IA. Sin animaciones, sin tipografía, sin textos.
# Edición tipo película con las fotos: cortes secos, cámara en mano casi imperceptible, un empuje lento
# dentro de cada toma, un mismo color para todas y grano de película que se mueve en cada cuadro.
# Al final, corte seco al logo blanco sobre el rojo. Sin audio: el tema se elige en Instagram.
# Uso: python build_p15_pelicula.py <salida.mp4> [portada.png]
import sys,os,glob,subprocess,numpy as np,cv2
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fucsia import al_fucsia,OBJETIVO
RAIZ=r'C:\Users\Lauti\Documents\Proyecto - Achilata'
F=RAIZ+r'\06_Assets\fotos'
W,H,FPS=1080,1920,30
RO=np.array([231,54,74],np.float32)

def foto(n):
    fx=glob.glob(F+rf'\editadas\fucsia\{n}.png')
    if fx: return np.asarray(Image.open(fx[0]).convert('RGB')).astype(np.float32)
    f=(glob.glob(F+rf'\originales 19-11\{n} *')+glob.glob(F+rf'\originales 26-11\{n} *'))[0]
    rgb=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    return al_fucsia(rgb,*OBJETIVO)[0]          # un solo fucsia para todo el helado

# toma: foto, centro del encuadre x y, zoom al empezar y al terminar, duración
TOMAS=[('06',0.50,0.50,1.00,1.05,1.5),   # apertura: la mano con la cuchara al sol, foto sin usar hasta ahora
       ('34',0.50,0.56,1.00,1.05,1.6),   # el pote frente al cerro: Salta
       ('35',0.50,0.52,1.05,1.00,1.1),   # frente a la iglesia
       ('33',0.50,0.56,1.00,1.05,1.2),   # derritiéndose frente al Cabildo: el calor
       ('21',0.45,0.58,1.10,1.16,1.0),   # la cuchara de madera en la bocha, de cerca
       ('13',0.52,0.45,1.00,1.04,1.0),   # la bocha
       ('14',0.50,0.45,1.00,1.05,1.2),   # la cuchara contra el cielo
       ('20',0.50,0.45,1.00,1.04,1.2),   # la cucharada
       ('23',0.50,0.55,1.00,1.04,1.5)]   # en la plaza
LOGO_SEG=1.8

def ruido_suave(n,seed,sigma):
    r=np.random.default_rng(seed).normal(0,1,n+60)
    r=cv2.GaussianBlur(r.reshape(1,-1).astype(np.float32),(0,0),sigma).ravel()[30:30+n]
    return r/(np.abs(r).max()+1e-6)

def grade(im):
    """un mismo look para todas: contraste suave en S, negros apenas levantados, luces un poco cálidas"""
    x=im/255.0
    x=x+(x-0.5)*0.10-0.10*(x-0.5)**3*4
    x=0.025+x*0.965
    x[...,0]*=1.015; x[...,2]*=0.975
    lum=x.mean(-1,keepdims=True)
    x=lum+(x-lum)*0.96
    return np.clip(x*255,0,255)

def grano(i,amp=4.2):
    g=np.random.default_rng(1000+i).normal(0,1,(H//2,W//2)).astype(np.float32)
    g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR); g=cv2.GaussianBlur(g,(0,0),0.6); g/=g.std()
    return g[...,None]*amp

def toma(img,cx,cy,z0,z1,dur,seed,i0):
    h,w=img.shape[:2]
    bw=min(w,h*W/H); bh=bw*H/W           # el encuadre 9:16 más grande que entra
    n=round(dur*FPS)
    jx=ruido_suave(n,seed,6)*3.0; jy=ruido_suave(n,seed+1,6)*3.0; jr=ruido_suave(n,seed+2,8)*0.12
    for k in range(n):
        t=k/max(1,n-1); e=t*t*(3-2*t)*0.35+t*0.65   # empuje casi lineal, como un dolly lento
        z=z0+(z1-z0)*e
        cw,ch=bw/z,bh/z
        x0=np.clip(cx*w-cw/2,0,w-cw); y0=np.clip(cy*h-ch/2,0,h-ch)
        s=W/cw
        M=cv2.getRotationMatrix2D((W/2,H/2),jr[k],1.0)
        A=np.array([[s,0,-x0*s+jx[k]],[0,s,-y0*s+jy[k]],[0,0,1]],np.float32)
        A=(np.vstack([M,[0,0,1]])@A)[:2]
        fr=cv2.warpAffine(img,A,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
        yield grade(fr)+grano(i0+k)

def logo_final(i0):
    lg=Image.open(RAIZ+r'\06_Assets\logo\achilata-sin-bajada-blanco.png').convert('RGBA'); lg=lg.crop(lg.getbbox())
    lw=600; lg=lg.resize((lw,round(lg.height*lw/lg.width)),Image.LANCZOS)
    base=Image.new('RGBA',(W,H),tuple(int(v) for v in RO)+(255,))
    base.alpha_composite(lg,((W-lw)//2,860-lg.height//2))
    b=np.asarray(base.convert('RGB')).astype(np.float32)
    for k in range(round(LOGO_SEG*FPS)): yield b+grano(i0+k,3.0)

def main(out,portada=None):
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
         '-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',out]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    i=0
    for j,(n,cx,cy,z0,z1,d) in enumerate(TOMAS):
        img=foto(n)
        for fr in toma(img,cx,cy,z0,z1,d,50+j*7,i):
            if portada and j==0 and i==10: Image.fromarray(np.clip(fr,0,255).astype(np.uint8)).save(portada)
            p.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes()); i+=1
    for fr in logo_final(i):
        p.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes()); i+=1
    p.stdin.close(); p.wait()
    print('ok',i,'cuadros',i/FPS,'s')

if __name__=='__main__': main(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None)
