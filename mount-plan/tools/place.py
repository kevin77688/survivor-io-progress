import sys,time,json
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from bot import *
from PIL import Image
def show(b):
    for r in range(8): print(''.join('#' if b[(r,c)] else '.' for c in range(12)))
def grid_shape(m):
    ys=np.where(m.sum(axis=1)>1)[0]; xs=np.where(m.sum(axis=0)>1)[0]
    by0,by1,bx0,bx1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    w,h=bx1-bx0,by1-by0; r=w/h
    if r>2.5: nc,nr=4,1
    elif r<0.4: nc,nr=1,4
    elif r>1.25: nc,nr=3,2
    elif r<0.8: nc,nr=2,3
    else: nc,nr=2,2
    cw,ch=w/nc,h/nr; cells=[]
    for i in range(nr):
        for j in range(nc):
            sub=m[int(by0+ch*i):int(by0+ch*(i+1)),int(bx0+cw*j):int(bx0+cw*(j+1))]
            if sub.mean()>0.5: cells.append((i,j))
    return norm(cells) if len(cells)==4 else None, ((bx0+bx1)//2,(by0+by1)//2)
def rotate_to(item,want):
    """tap piece, choose rotation icon matching want"""
    px=item['px']; bot=max(y for x,y in px)+45
    sh('tap',*px[0]); time.sleep(1.1)
    a=cap()
    y0,y1=bot,min(bot+260,2340)
    reg=a[y0:y1]; mx=reg.max(axis=2); mn=reg.min(axis=2)
    m=(mx-mn>90)&(mx>190)
    cols=m.sum(axis=0)>1
    segs=[];s=None
    for i,v in enumerate(cols):
        if v and s is None: s=i
        if not v and s is not None:
            segs.append([s,i]); s=None
    if s is not None: segs.append([s,len(cols)])
    # merge close segments (gap<12)
    merged=[]
    for sg in segs:
        if merged and sg[0]-merged[-1][1]<12: merged[-1][1]=sg[1]
        else: merged.append(sg)
    found=[]
    for x0,x1 in merged:
        if x1-x0<20: continue
        sub=m[:,x0:x1]
        try: cells,(cx,cy)=grid_shape(sub)
        except Exception: continue
        found.append((cells,(x0+cx,y0+cy)))
        if cells==want:
            sh('tap',x0+cx,y0+cy); time.sleep(1.0); return True
    print('rotation icons not matched; found',[f[0] for f in found],'want',want)
    Image.fromarray(a.astype('uint8')).save('screenshots/rot_fail.png')
    sh('tap',800,200); time.sleep(0.6)
    return False
def drop(item,cells):
    px=item['px']
    icx=(min(x for x,y in px)+max(x for x,y in px))/2; icy=(min(y for x,y in px)+max(y for x,y in px))/2
    g=min(px,key=lambda p:(p[0]-icx)**2+(p[1]-icy)**2)
    rs=[r for r,c in cells]; cs=[c for r,c in cells]
    tx=230+104*(min(cs)+max(cs))/2; ty=474+104*(min(rs)+max(rs))/2
    dx=int(round(tx+(g[0]-icx))); dy=int(round(ty+(g[1]-icy)))
    sh('draganddrop',g[0],g[1],dx,dy,1300); time.sleep(1.1)
def run(key,only_new):
    L=json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','layout.json')))[key]
    todo=[(p['tier'],[tuple(c) for c in p['cells']]) for p in L]  # already-filled pieces are skipped below
    scrolls=0; fails=0
    for step in range(80):
        a=cap(); b=board(a)
        pend=[p for p in todo if not all(b[c] for c in p[1])]
        partial=[p for p in pend if any(b[c] for c in p[1])]
        if partial: print('PARTIAL overlap!',partial); show(b); return False
        if not pend: print('ALL PLACED'); show(b); return True
        inv=inventory(a)
        if any(i['tier']=='?' for i in inv): print('unknown tier',[(i['tier'],i['shape']) for i in inv])
        pick=None
        for it in inv:
            c=[p for p in pend if p[0]==it['tier'] and classify(p[1])==it['shape']]
            if not c: continue
            same=[p for p in c if norm(p[1])==it['cells']]
            pick=(it,(same or c)[0]); break
        if not pick:
            if scrolls>=6: print('no matching piece visible; pending',[(p[0],classify(p[1])) for p in pend]); return False
            sh('swipe',800,2200,800,1886,2000); time.sleep(1.0); scrolls+=1; continue
        it,p=pick; want=norm(p[1])
        if it['cells']!=want:
            if not rotate_to(it,want):
                fails+=1
                if fails>3: return False
                continue
            a=cap(); inv2=inventory(a)
            it2=[i for i in inv2 if i['tile']==it['tile']]
            if not it2 or it2[0]['cells']!=want or it2[0]['tier']!=it['tier']:
                print('after rotation mismatch',it2 and (it2[0]['tier'],it2[0]['cells']),want); fails+=1
                if fails>3: return False
                continue
            it=it2[0]
        drop(it,p[1])
        b2=board(cap())
        if not all(b2[c] for c in p[1]):
            print('drop failed for',p,'item',it['tier'],it['shape'],it['tile']); show(b2); fails+=1
            if fails>3: return False
            continue
        print('placed',p[0],classify(p[1]),sorted(p[1])[0],'remaining',len(pend)-1)
    return False
if __name__=='__main__':
    ok=run(sys.argv[1],sys.argv[2]=='new')
    print('RESULT',ok)
