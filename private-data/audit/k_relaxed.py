import load, grade
from statistics import fmean
from collections import Counter
import public_circa as pc, circa_task as ct
# map 8 strict ORDER indices to Circa's own relaxed classes
order=list(ct.ORDER)
rel=[pc.RELAXED.get(l,l) for l in order]
classes=sorted(set(rel)); idx=[classes.index(x) for x in rel]
print('relaxed classes',classes)
def col(v):
    o=[0]*len(classes)
    for i,x in enumerate(v): o[idx[i]]+=x
    return o
def top(xs):
    m=max(xs); return xs.index(m) if xs.count(m)==1 else None
for task in ['pairs','contrast']:
    rows,out=load.load(task)
    units=grade.parts(rows,lambda r:r.unit)
    for p,ps in out.items():
        line=f'{task:8s} {load.NAME[p]:20s}'
        for v in (['answer','qa','full'] if task=='pairs' else ['full']):
            f=ps[v]
            vals=[(grade.loss(f[r.key],r.counts),grade.loss(col(f[r.key]),col(r.counts))) for r in rows if f[r.key] is not None]
            line+=f' | {v} strict {fmean(a for a,b in vals):.3f} relaxed {fmean(b for a,b in vals):.3f}'
        if task=='contrast':
            f=ps['full']; s=c=n=0
            for u in units.values():
                a,b=u
                truth=[top(r.counts) if max(r.counts)>sum(r.counts)/2 else None for r in u]
                if set(truth)!={0,1}: continue
                n+=1
                if f[a.key] is None or f[b.key] is None: continue
                s+=[top(f[a.key]),top(f[b.key])]==truth
                rt=[classes.index('Yes') if t==0 else classes.index('No') for t in truth]
                c+=[top(col(f[a.key])),top(col(f[b.key]))]==rt
            line+=f' | reversals both right strict {s}/{n} relaxed {c}/{n}'
        print(line)
