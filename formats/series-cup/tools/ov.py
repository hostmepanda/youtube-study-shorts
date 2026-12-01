import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
pick={1:'TMA_s82',2:'TMB_s82',3:'TMC_s82',4:'TMD_s82',5:'TME_s82',6:'TB_s101'}
for i,n in pick.items():
    im=Image.open(n+'.png').convert('RGB'); a=np.array(im)
    hsv=cv2.cvtColor(a,cv2.COLOR_RGB2HSV)
    m=((hsv[...,0]>45)&(hsv[...,0]<80)&(hsv[...,1]>120)&(hsv[...,2]>120)).astype(np.uint8)
    m[a.shape[0]//2:]=0
    ys,xs=np.where(m>0)
    x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    d=ImageDraw.Draw(im); col=tuple(int(v) for v in a[(y0+y1)//2, x0+3])
    d.rectangle([x0,y0,x1,y1],fill=col)
    w=x1-x0; h=y1-y0; fs=int(h*0.8)
    while True:
        f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',fs)
        tw=d.textlength('SALIDA',font=f)
        if tw<=w*0.82: break
        fs-=1
    d.text(((x0+x1)/2,(y0+y1)/2),'SALIDA',font=f,fill='white',anchor='mm')
    im.save(f'final/S{i}.png'); print(i,n,im.size,(x0,y0,x1,y1),fs)
