import load, grade
from collections import Counter
rows,out=load.load('contrast')
units=grade.parts(rows,lambda r:r.unit)
POL={0:'Y',2:'Y',4:'Y',1:'N',3:'N',5:'M',6:'M',7:'M'}
def top(xs):
    m=max(xs); return xs.index(m) if xs.count(m)==1 else None
def coll(p):
    s=Counter()
    for i,x in enumerate(p): s[POL[i]]+=x
    m=max(s.values()); ks=[k for k,v in s.items() if v==m]
    return ks[0] if len(ks)==1 else None
for p,ps in out.items():
    f=ps['full']
    res=Counter()
    labs=Counter()
    for u in units.values():
        a,b=u
        truth=[top(r.counts) if max(r.counts)>sum(r.counts)/2 else None for r in u]
        flip=set(truth)=={0,1}; stable=truth[0] is not None and truth[0]==truth[1]
        pa,pb=f[a.key],f[b.key]
        if pa is None or pb is None:
            res['missing']+=1; continue
        strict=[top(pa),top(pb)]==truth
        pt=[ {0:'Y',1:'N'}.get(t) for t in truth]
        col=[coll(pa),coll(pb)]==pt
        # top label is in the right polarity family
        fam=[POL.get(top(pa)) if top(pa) is not None else None, POL.get(top(pb)) if top(pb) is not None else None]==pt
        if flip:
            res['flip']+=1; res['flip_strict']+=strict; res['flip_coll']+=col; res['flip_fam']+=fam
            for q,t in ((pa,truth[0]),(pb,truth[1])):
                labs[('top', top(q))]+=1
        if stable and truth[0] in (0,1):
            res['stab']+=1; res['stab_strict']+=strict; res['stab_coll']+=col; res['stab_fam']+=fam
    tops=Counter()
    for r in rows:
        q=f[r.key]
        if q: tops[top(q)]+=1
    print(load.NAME[p], dict(res), 'top labels on flip rows:',{k[1]:v for k,v in labs.items()})
