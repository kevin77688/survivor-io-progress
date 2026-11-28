import sys,time,json
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from bot import *
from PIL import Image, ImageDraw
key=sys.argv[1]; out=sys.argv[2]
L=json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','layout.json')))
b=[(p['tier'],sorted(tuple(c) for c in p['cells'])) for p in L[key]]
b.sort(key=lambda p:p[1][0])
crops=[]
for n,(t,cells) in enumerate(b,1):
    r,c=cells[0]
    sh('tap',800,200); time.sleep(0.45)
    sh('tap',230+104*c,474+104*r); time.sleep(0.95)
    a=cap(); im=Image.fromarray(a.astype('uint8'))
    # tooltip body colour ~ (168,170,214) lavender; header dark (75,78,104)
    lav=(abs(a[:,:,0]-168)<14)&(abs(a[:,:,1]-170)<14)&(abs(a[:,:,2]-214)<16)
    ys=np.where(lav.sum(axis=1)>150)[0]; xs=np.where(lav.sum(axis=0)>60)[0]
    if len(ys)<20: crops.append((n,t,cells,None)); continue
    y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
    crops.append((n,t,cells,im.crop((max(x0-15,0),max(y0-240,0),min(x1+15,1600),y0+110))))
sh('tap',800,200)
W,H=400,300
for part in (0,1):
    M=Image.new('RGB',(W*4,H*3),'white'); d=ImageDraw.Draw(M)
    for k,(n,t,cells,c) in enumerate(crops[part*12:part*12+12]):
        x=(k%4)*W; y=(k//4)*H
        if c is not None:
            c.thumbnail((W-10,H-36)); M.paste(c,(x+5,y+32))
        d.text((x+8,y+6),f'#{n} {t} {cells}',fill='black')
    M.save(f'{out}_{part}.png')
