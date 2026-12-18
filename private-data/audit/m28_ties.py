"""M28 skeptic: are tied top choices concentrated in multiple-of-5 forecasts? Aggregates only."""
import load
from collections import Counter
for task in ['contrast','pairs','cei','csc']:
    rows,out=load.load(task)
    for p,ps in out.items():
        f=ps['full']
        vecs=[[round(x*100) for x in f[r.key]] for r in rows if f[r.key]]
        tie=[v for v in vecs if v.count(max(v))>1]
        m5=[v for v in vecs if all(x%5==0 for x in v)]
        tie_m5=sum(all(x%5==0 for x in v) for v in tie)
        nm5=len(vecs)-len(m5)
        tie_nm5=len(tie)-tie_m5
        print(f'{task:8s} {load.NAME[p]:20s} valid {len(vecs)} ties {len(tie)} | tie rate among mult5 {tie_m5}/{len(m5)} among others {tie_nm5}/{nm5}')
