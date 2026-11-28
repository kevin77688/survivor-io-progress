import sys, itertools, json
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from parts import *
from collections import Counter
R,C=8,12
SH='OITLJ'
def solve(free,counts,limit=200000):
    free=set(free); counts=dict(counts); res=[]; nodes=[0]
    def rec():
        if not free: return True
        nodes[0]+=1
        if nodes[0]>limit: return False
        cell=min(free)
        for s in SH:
            if counts.get(s,0)<=0: continue
            for o in ORI[s]:
                # anchor: first cell of orientation in row-major order must map to `cell`
                a=min(o)
                pl=[(cell[0]+r-a[0],cell[1]+c-a[1]) for r,c in o]
                if all(p in free for p in pl):
                    for p in pl: free.discard(p)
                    counts[s]-=1; res.append((s,pl))
                    if rec(): return True
                    res.pop(); counts[s]+=1
                    for p in pl: free.add(p)
        return False
    return res if rec() else None
ALL=[(r,c) for r in range(R) for c in range(C)]
if __name__=='__main__':
    keep=[p for p in D if p[1] in('e','p+')]
    fixed=set(x for p in keep for x in p[2])
    free=[x for x in ALL if x not in fixed]
    print('D free',len(free))
    purple=Counter({'O':1,'I':2,'J':2,'L':1})
    invE=Counter({'O':2,'I':1,'T':2,'L':3,'J':1})
    fixedT=sum(1 for p in keep if classify(p[2])=='T')
    sols=[]
    for combo in itertools.combinations_with_replacement(SH,5):
        e=Counter(combo)
        w=sum(max(0,e[s]-invE[s]) for s in SH)
        if w>4: continue
        if (fixedT+e['T'])%2: continue
        cnt=purple+e
        r=solve(free,cnt)
        if r: sols.append((w,combo,r))
    sols.sort(key=lambda x:(x[0],x[1]))
    for w,combo,r in sols: print(w,''.join(combo))
    json.dump([(w,combo,r) for w,combo,r in sols],open(sys.path[0]+'/dsols.json','w'))
