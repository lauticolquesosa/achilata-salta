import sys,glob,numpy as np,cv2
sys.argv=['x','.']  # matte.py reads argv at import; avoid
sys.path.insert(0,r'C:\Users\Lauti\Documents\Proyecto - Achilata\06_Assets\fotos\herramientas')
from PIL import Image
src=open(r'C:\Users\Lauti\Documents\Proyecto - Achilata\06_Assets\fotos\herramientas\matte.py').read().split('V=sys.argv[1]')[0]
exec(src)
from fucsia import al_fucsia,OBJETIVO
f=glob.glob(r'C:\Users\Lauti\Documents\Proyecto - Achilata\06_Assets\fotos\originales 19-11\30 *')[0]
I=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
lab=cv2.cvtColor(I.astype(np.uint8),cv2.COLOR_RGB2LAB).astype(np.float32)
# bg model: border samples except bottom-right where hand exits
h,w=I.shape[:2]
samp=np.concatenate([lab[:40].reshape(-1,3),lab[:, :40].reshape(-1,3),lab[:h//2,-40:].reshape(-1,3)])
mu=samp.mean(0); sd=samp.std(0)+1
d=np.sqrt((((lab-mu)/np.array([max(sd[0],6),6,6]))**2).sum(-1))
p=np.clip((d-4)/6,0,1)
m=(p>0.5).astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
n,lb,st,_=cv2.connectedComponentsWithStats(m,8); k=1+np.argmax(st[1:,4]); m=(lb==k).astype(np.uint8)
cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); fill=np.zeros_like(m); cv2.drawContours(fill,cs,-1,1,-1)
hol=(fill-m).astype(np.uint8)
nh,lh,sh,_=cv2.connectedComponentsWithStats(hol,8)
for i in range(1,nh):
    if sh[i,4]>1500: fill[lh==i]=0
a0=fill.astype(np.float32)
a=np.clip(guided_color(I/255,a0,6,1e-4),0,1)
a=np.where(cv2.erode(fill,np.ones((15,15)))>0,1,a); a=np.where(cv2.dilate(fill,np.ones((15,15)))==0,0,a)
F=blur_fusion(I/255,a,30)*255
F,_=al_fucsia(F,*OBJETIVO,alpha=a)
out=np.dstack([np.clip(F,0,255),a*255]).astype(np.uint8)
Image.fromarray(out).save(r'C:\Users\Lauti\AppData\Local\Temp\claude\748bd8f68e972d45\a3298474-e863-4b21-b03a-af8f0fd6d4fc\scratchpad\r30.png')
bg=np.zeros_like(I)+np.array([231,54,74]);comp=F*a[...,None]+bg*(1-a[...,None])
Image.fromarray(comp.astype(np.uint8)).resize((543,724)).save(r'C:\Users\Lauti\AppData\Local\Temp\claude\748bd8f68e972d45\a3298474-e863-4b21-b03a-af8f0fd6d4fc\scratchpad\r30prev.png')
