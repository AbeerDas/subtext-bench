import csv, load, grade
from statistics import fmean
from collections import Counter
import study_cases as sc
E=sc.EMOTIONS
def dist(c,alpha=0.0):
    t=sum(c.values())+alpha*8; return [(c[e]+alpha)/t for e in E]
allv=[];L_glob=[];L_sub=[];L_ann=[];L_ann_s=[]
data={}
for kind in sc.CEI_SHA:
    rs=list(csv.DictReader(open(load.W/'cei'/f'data_{kind}.csv',encoding='utf-8-sig')))
    names=[k for k in rs[0] if k and k.startswith('sl_plutchik_primary_')]
    data[kind]=(rs,names)
glob=Counter(r[n].strip() for rs,ns in data.values() for r in rs for n in ns)
for kind,(rs,names) in data.items():
    sub=Counter(r[n].strip() for r in rs for n in names)
    ann={n:Counter(r[n].strip() for r in rs) for n in names}
    for r in rs:
        votes=[r[n].strip() for n in names]
        oh=lambda v:[int(e==v) for e in E]
        cnt=tuple(votes.count(e) for e in E)
        g=glob.copy(); g.subtract(votes); L_glob.append(grade.loss(dist(g),cnt))
        s=sub.copy(); s.subtract(votes); L_sub.append(grade.loss(dist(s),cnt))
        for n,v in zip(names,votes):
            a=ann[n].copy(); a[v]-=1
            L_ann.append(grade.loss(dist(a),oh(v)))
            L_ann_s.append(grade.loss(dist(a,1.0),oh(v)))
print(f'leave-one-scenario-out label mix, all 300: {fmean(L_glob):.3f}')
print(f'leave-one-scenario-out label mix within the same subtype (same three readers): {fmean(L_sub):.3f}')
print(f'each reader\'s own label habits from their other 59 scenarios: {fmean(L_ann):.3f} (add-one smoothed {fmean(L_ann_s):.3f})')
