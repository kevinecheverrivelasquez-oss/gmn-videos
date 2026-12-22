import numpy as np, math, glob
from PIL import Image, ImageFilter
W,H=1080,1920; FW=1500; NF=18
A=sorted(glob.glob('ia/*.png')); B=sorted(glob.glob('tb/*.png'))
Y=np.array([252,209,22]); BL=np.array([0,56,147]); R=np.array([206,17,38])
ys=np.arange(H)[:,None]; xs=np.arange(FW)[None,:]
for f in range(NF):
    bg=Image.open(A[f] if f<9 else B[f-9]).convert('RGB')
    t=f/30
    L=W-(W+FW)*(f+0.5)/NF
    # ondas: desplaza las franjas y sombrea
    wave=28*np.sin(xs/FW*6.5-t*14)
    yy=ys+wave
    col=np.where(yy<H*0.5,1,np.where(yy<H*0.75,2,3))
    img=np.zeros((H,FW,3))
    for k,c in ((1,Y),(2,BL),(3,R)): img[col==k]=c
    shade=1+0.18*np.cos(xs/FW*6.5-t*14)
    img=np.clip(img*shade[...,None] if shade.ndim==3 else img*shade[:,:,None],0,255)
    # bordes ondulados izquierdo/derecho
    alpha=np.ones((H,FW))
    edge=40+30*np.sin(ys[:,0]/H*9+t*10)
    for side in (0,1):
        for x in range(120):
            xx=x if side==0 else FW-1-x
            alpha[:,xx]=np.clip((x-edge+60)/30,0,1)
    fl=Image.fromarray(img.astype(np.uint8)); al=Image.fromarray((alpha*255).astype(np.uint8))
    # sombra suave delante de la bandera
    sh=Image.new('L',(FW+200,H),0); sh.paste(al,(100,0)); sh=sh.filter(ImageFilter.GaussianBlur(40)).point(lambda v:int(v*0.55))
    out=bg.copy(); out.paste((0,0,0),(int(L)-100,0),sh) if False else out.paste(Image.new('RGB',sh.size,(0,0,0)),(int(L)-100,0),sh)
    out.paste(fl,(int(L),0),al)
    out.save(f'tr_{f:02d}.png')
print('ok')
