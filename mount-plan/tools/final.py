import sys, json
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from parts import *
from solve import *
from PIL import Image, ImageDraw, ImageFont
# ---------- D board ----------
keep=[p for p in D if p[1] in('e','p+') and p[0]!=17]
fixed=set(x for p in keep for x in p[2]); free=[x for x in ALL if x not in fixed]
# fill pieces pool for D: (shape,tier,attr)
dpool=[('O','p+','中毒23'),('I','p+','衰弱23'),('J','p+','裂傷5'),('I','p','護盾9'),('L','p','BOSS2.5'),('J','p','冰緩19'),
       ('T','p+','暴擊18(原盤面)'),
       ('O','e','護盾14'),('I','e','中毒27'),('T','e','裂傷6'),('L','e','護盾14'),('J','e','BOSS3.5')]
dfill=solve(free,Counter(s for s,t,a in dpool))
assert dfill
pool=list(dpool); Dnew=[]
for s,pl in dfill:
    k=next(i for i,p in enumerate(pool) if p[0]==s); sh,t,a=pool.pop(k); Dnew.append((t,pl,a,True))
Dfinal=[(t,c,a,False) for i,t,c,a in keep]+Dnew
# ---------- N board ----------
npool=[('O','r','暴擊33(原盤面)'),('O','r','自選箱·傳奇'),
 # e+ from D board
 ('J','e+','護盾18'),('L','e+','技能35'),('L','e+','技能35'),('J','e+','冰緩35'),('I','e+','中毒35'),('L','e+','中毒35'),('T','e+','裂傷7'),('T','e+','BOSS4'),('I','e+','技能35'),
 # e+ from inventory
 ('O','e+','裂傷7'),('I','e+','中毒35'),('T','e+','衰弱35'),('L','e+','暴擊28'),('J','e+','暴擊28'),
 # epics from inventory
 ('O','e','衰弱27'),('T','e','裂傷6'),('L','e','冰緩27'),('L','e','暴擊22'),
 # new epics
 ('I','e','自選箱·史詩'),('I','e','自選箱·史詩'),('J','e','自選箱·史詩'),('J','e','自選箱·史詩')]
assert len(npool)==24
nsol=solve(ALL,Counter(s for s,t,a in npool),limit=10**7)
assert nsol
pool=list(npool); Nfinal=[]
for s,pl in nsol:
    k=next(i for i,p in enumerate(pool) if p[0]==s); sh,t,a=pool.pop(k); Nfinal.append((t,pl,a,True))
# ---------- checks ----------
def check(name,board,expect):
    cells=[x for t,c,a,n in board for x in c]
    assert len(cells)==96 and set(cells)==set(ALL), name
    got=Counter((classify(c),t) for t,c,a,n in board)
    assert got==expect,(name,got-expect,expect-got)
    T=sum(1 for t,c,a,n in board if classify(c)=='T'); assert T%2==0
    atk=sum({'r':1500,'e+':1200,'e':1000,'p+':800,'p':600}[t] for t,c,a,n in board)
    print(name,'OK pieces',len(board),'T',T,'ATK',atk)
    return atk
expN=Counter((s,t) for s,t,a in npool)
expD=Counter((classify(c),t) for i,t,c,a in D if t in('e','p+'))+Counter((s,t) for s,t,a in dpool if '原盤面' not in a)
aN=check('N',Nfinal,expN); aD=check('D',Dfinal,expD)
# global multiset check: all used = board(23) + inv non-blue/green (20) + 5 new
used=expN+expD
have=Counter((classify(c),t) for i,t,c,a in D)+Counter((s,t) for s,t,a in INV if t not in('b','g'))+Counter({('O','r'):1,('I','e'):2,('J','e'):2})
assert used==have,(used-have,have-used)
print('multiset OK; effective ATK (N deployed)=',aN+0.92*aD)
json.dump({'N':Nfinal,'D':Dfinal},open(sys.path[0]+'/layout.json','w'),ensure_ascii=False)
# ---------- render ----------
COL={'r':((214,52,92),(255,110,130)),'e+':((232,116,26),(255,160,45)),'e':((232,116,26),(255,160,45)),'p+':((150,84,222),(200,125,255)),'p':((150,84,222),(200,125,255))}
font=ImageFont.truetype('/Library/Fonts/Arial Unicode.ttf',30) if True else None
small=ImageFont.truetype('/Library/Fonts/Arial Unicode.ttf',24)
def render(board,title,fn,mark_new):
    S=100; W=C*S+40; H=R*S+110
    im=Image.new('RGB',(W,H),(30,32,48)); d=ImageDraw.Draw(im)
    d.text((20,12),title,fill='white',font=font)
    ox,oy=20,70
    order=sorted(range(len(board)),key=lambda i:min(board[i][1]))
    legend=[]
    for num,i in enumerate(order,1):
        t,cells,a,new=board[i]; fill,edge=COL[t]
        if mark_new and not new: fill=tuple(int(v*0.45) for v in fill); edge=tuple(int(v*0.45) for v in edge)
        cs=set(cells)
        for r,c in cells:
            x,y=ox+c*S,oy+r*S
            d.rectangle([x,y,x+S,y+S],fill=fill)
            if t in('e+','p+'):
                d.polygon([(x+50,y+34),(x+66,y+50),(x+50,y+66),(x+34,y+50)],fill=edge)
        for r,c in cells:
            x,y=ox+c*S,oy+r*S
            if (r-1,c) not in cs: d.line([x,y,x+S,y],fill=(20,20,30),width=6)
            if (r+1,c) not in cs: d.line([x,y+S,x+S,y+S],fill=(20,20,30),width=6)
            if (r,c-1) not in cs: d.line([x,y,x,y+S],fill=(20,20,30),width=6)
            if (r,c+1) not in cs: d.line([x+S,y,x+S,y+S],fill=(20,20,30),width=6)
        r,c=min(cells); x,y=ox+c*S,oy+r*S
        d.text((x+8,y+2),str(num),fill='white',font=small,stroke_width=3,stroke_fill='black')
        legend.append((num,classify(cells),t,a,new,min(cells)))
    im.save(fn); return legend
tn={'r':'傳奇(紅)','e+':'史詩+1(金◆)','e':'史詩(金)','p+':'精良+1(紫◆)','p':'精良(紫)'}
for name,board,title,fn,mk in [('N',Nfinal,'幽焰逐影（出戰）— 24 個全新擺放','screenshots/plan_netherflame.png',False),('D',Dfinal,'末世戰馬 — 亮色＝要新放的 12 個，暗色＝原地不動','screenshots/plan_doomsteed.png',True)]:
    lg=render(board,title,fn,mk)
    print('==',name)
    for num,s,t,a,new,pos in lg: print(num,s,tn[t],a,'NEW' if new else 'stay',f'起點(列{pos[0]+1},行{pos[1]+1})')
