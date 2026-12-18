import load, grade
from statistics import fmean
from collections import Counter
FAM=[0,1,0,1,0,2,2,2]  # Y,N,PY,PN,CondY,Mid,Unsure,Other
def col(v): 
    o=[0,0,0]
    for i,x in enumerate(v): o[FAM[i]]+=x
    return o
for task in ['pairs','contrast']:
    rows,out=load.load(task)
    tot=Counter()
    for r in rows:
        for i,c in enumerate(r.counts): tot[i]+=c
    n=sum(tot.values())
    print(task,'vote shares Y,N,PY,PN,CondY,Mid,Unsure,Other:',[round(tot[i]/n,3) for i in range(8)])
    # leave-one-unit-out prior
    units=grade.parts(rows,lambda r:r.unit)
    allc=[tot[i] for i in range(8)]
    def prior(r):
        blk=units[r.unit]; m=[a-sum(x.counts[i] for x in blk) for i,a in enumerate(allc)]; s=sum(m); return [x/s for x in m]
    pr_s=fmean(grade.loss(prior(r),r.counts) for r in rows)
    pr_c=fmean(grade.loss([x for x in col(prior(r))],col(r.counts)) for r in rows)
    uni_s=7/8; uni_c=fmean(grade.loss([1/3]*3,col(r.counts)) for r in rows)
    print(f'  prior strict {pr_s:.3f} collapsed {pr_c:.3f} | uniform strict {uni_s:.3f} collapsed {uni_c:.3f}')
    for p,ps in out.items():
        for v,f in ps.items():
            if task=='contrast' and v!='full': continue
            vals=[(grade.loss(f[r.key],r.counts),grade.loss(col(f[r.key]),col(r.counts))) for r in rows if f[r.key] is not None]
            s=fmean(a for a,b in vals); c=fmean(b for a,b in vals)
            print(f'  {load.NAME[p]:20s} {v:6s} valid {len(vals)} strict {s:.3f} collapsed {c:.3f} within-side share {(s-c)/s:.0%}')
