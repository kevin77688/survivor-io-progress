import subprocess, time, io, sys, json
import numpy as np
from PIL import Image
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from parts import ORI, classify, norm
def sh(*a): subprocess.run(['adb','shell','input',*map(str,a)],check=True)
def cap():
    b=subprocess.run(['adb','exec-out','screencap','-p'],capture_output=True,check=True).stdout
    return np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(int)
TX=[355,650,947,1243]
def cellpx(r,c): return (230+104*c, 474+104*r)
def colmask(a):
    mx=a.max(axis=2); mn=a.min(axis=2)
    return (mx-mn>70)&(mx>110)
def tier_of(rgb, light):
    r,g,b=rgb
    if r>180 and g<90 and b<140: t='r'
    elif r>190 and g>80 and b<90: t='e'
    elif b>170 and r>110 and g<140: t='p'
    elif b>170 and r<110: t='b'
    elif g>150 and r<160 and b<120: t='g'
    else: t='?'
    if light and t in('e','p'): t+='+'
    return t
def parse_shape(a, x0,y0,x1,y1):
    """parse a piece icon inside region; returns (cells(norm tuple), tier, occupied cell pixel list) or None"""
    sub=a[y0:y1,x0:x1]; m=colmask(sub)
    if m.sum()<400: return None
    ys=np.where(m.sum(axis=1)>3)[0]; xs=np.where(m.sum(axis=0)>3)[0]
    by0,by1,bx0,bx1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    w,h=bx1-bx0,by1-by0; r=w/h
    if r>2.5: nc,nr=4,1
    elif r<0.4: nc,nr=1,4
    elif r>1.25: nc,nr=3,2
    elif r<0.8: nc,nr=2,3
    else: nc,nr=2,2
    cw,ch=w/nc,h/nr; cells=[];px=[];cols=[];light=0
    mp=sub[m]; br=mp.sum(axis=1); fill=mp[br<=np.percentile(br,40)].mean(axis=0)
    for i in range(nr):
        for j in range(nc):
            cy=int(by0+ch*(i+0.5)); cx=int(bx0+cw*(j+0.5))
            # sample off-center to avoid diamond/dot
            sy=int(by0+ch*(i+0.5)-ch*0.28); sx=int(bx0+cw*(j+0.5)-cw*0.28)
            if m[sy-2:sy+3,sx-2:sx+3].mean()>0.6:
                cells.append((i,j)); px.append((x0+cx,y0+cy)); cols.append(sub[sy,sx])
                d=max(2,int(min(cw,ch)*0.10))
                reg=sub[cy-d:cy+d+1,cx-d:cx+d+1].reshape(-1,3)
                if (reg.sum(axis=1)-fill.sum()>45).mean()>0.5: light+=1
    if len(cells)!=4: return None
    rgb=fill
    # O center-dot pieces: cell centres are plain; diamond O has light centres
    return (norm(cells), tier_of(rgb, light>=3), px)
def rows(a):
    strip=a[1500:2335,225:245,:]
    dark=(strip.max(axis=2)<90).mean(axis=1)>0.8
    segs=[];s=None
    for i,v in enumerate(dark):
        if v and s is None: s=i
        if not v and s is not None: segs.append((s+1500,i+1500)); s=None
    if s is not None: segs.append((s+1500,2335))
    return [x for x in segs if x[1]-x[0]>265]
def inventory(a):
    out=[]
    for (y0,y1) in rows(a):
        for x in TX:
            p=parse_shape(a,x-135,y0+5,x+135,y1-5)
            if p: out.append({'cells':p[0],'tier':p[1],'px':p[2],'tile':(x,(y0+y1)//2),'shape':classify(p[0])})
    return out
def board(a):
    occ={}
    for r in range(8):
        for c in range(12):
            x,y=cellpx(r,c); p=a[y-30:y-20,x-30:x-20].reshape(-1,3).mean(axis=0)
            occ[(r,c)]= None if (p.max()<90) else tuple(int(v) for v in p)
    return occ
if __name__=='__main__':
    a=cap(); inv=inventory(a)
    for it in inv: print(it['tier'],it['shape'],it['cells'],it['tile'])
    b=board(a); print('filled',sum(1 for v in b.values() if v))
    for r in range(8): print(''.join('#' if b[(r,c)] else '.' for c in range(12)))
