import csv, load, grade
from statistics import fmean
from collections import Counter
import study_cases as sc
E=sc.EMOTIONS
rows,out=load.load('cei')
habit={}  # key -> list of (vote, habit forecast)
for kind in sc.CEI_SHA:
    rs=list(csv.DictReader(open(load.W/'cei'/f'data_{kind}.csv',encoding='utf-8-sig')))
    names=[k for k in rs[0] if k and k.startswith('sl_plutchik_primary_')]
    ann={n:Counter(r[n].strip() for r in rs) for n in names}
    for r in rs:
        lst=[]
        for n in names:
            v=r[n].strip(); a=ann[n].copy(); a[v]-=1; t=sum(a.values())
            lst.append((v,[a[e]/t for e in E]))
        habit[sc.stamp([kind,r['id']])]=lst
common=[r for r in rows if all(ps['full'][r.key] for ps in out.values())]
print('common valid rows',len(common))
def score(w,p):
    L=[]
    for r in common:
        m=out[p]['full'][r.key]
        for v,h in habit[r.key]:
            f=[(1-w)*hh+w*mm for hh,mm in zip(h,m)]
            L.append(grade.loss(f,[int(e==v) for e in E]))
    return fmean(L)
print('reader habits alone %.3f'%score(0,'openai'))
for p in out:
    best=min((score(w/20,p),w/20) for w in range(0,11))
    print(f'{load.NAME[p]:20s} best blend with reader habits {best[0]:.3f} at model weight {best[1]:.2f} | weight .2 {score(.2,p):.3f}')
