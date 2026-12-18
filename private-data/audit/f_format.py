import load
from statistics import fmean
from collections import Counter
for task in ['pairs','contrast','cei','csc']:
    rows,out=load.load(task)
    for p,ps in out.items():
        f=ps['full']
        vecs=[tuple(round(x*100) for x in f[r.key]) for r in rows if f[r.key]]
        c=Counter(vecs)
        top5=sum(v for _,v in c.most_common(5))
        mult5=fmean(all(x%5==0 for x in v) for v in vecs)
        mult10=fmean(all(x%10==0 for x in v) for v in vecs)
        print(f'{task:8s} {load.NAME[p]:20s} valid {len(vecs):3d} distinct {len(c):3d} | five most common vectors cover {top5/len(vecs):.0%} | all entries multiple of 5 {mult5:.0%}, of 10 {mult10:.0%}')
