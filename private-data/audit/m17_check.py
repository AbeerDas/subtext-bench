import csv, load, random
from statistics import fmean
from collections import Counter
import study_cases as sc
V={'very unpleasant':-3,'unpleasant':-2,'mildly unpleasant':-1,'neutral':0,'mildly pleasant':1,'pleasant':2,'very pleasant':3}
E=list(sc.EMOTIONS); AN=E.index('anger'); JO=E.index('joy'); TR=E.index('trust')
val={}
for kind in sc.CEI_SHA:
    for r in csv.DictReader(open(load.W/'cei'/f'data_{kind}.csv',encoding='utf-8-sig')):
        names=[k[len('sl_plutchik_primary_'):] for k in r if k and k.startswith('sl_plutchik_primary_')]
        val[sc.stamp([kind,r['id']])]=[V[r['sl_v_'+n].strip()] for n in names]
rows,out=load.load('cei')
print('rows',len(rows),'models',list(out))
neg=[r for r in rows if all(v<0 for v in val[r.key])]
noang=[r for r in rows if r.counts[AN]==0]
noang_pos=[r for r in noang if all(v>=0 for v in val[r.key])]
print('all-unpleasant',len(neg),'reader joy+trust share %.4f'%(sum(r.counts[JO]+r.counts[TR] for r in neg)/(3*len(neg))))
print('no-anger',len(noang),'no-anger & all>=0',len(noang_pos))
# subtype mix
print('all-unpleasant by subtype',Counter(r.group for r in neg))
print('no-anger&>=0 by subtype',Counter(r.group for r in noang_pos))
def top(p,idxs,strict=False):
    m=max(p); w=[i for i,x in enumerate(p) if x==m]
    if strict: return len(w)==1 and w[0] in idxs
    return any(i in idxs for i in w)
def topfrac(p,idxs):
    m=max(p); w=[i for i,x in enumerate(p) if x==m]
    return sum(i in idxs for i in w)/len(w)
for p,ps in out.items():
    f=ps['full']
    a=[f[r.key] for r in neg if f[r.key]]
    jt=fmean(x[JO]+x[TR] for x in a)
    t_any=fmean(top(x,{JO,TR}) for x in a); t_str=fmean(top(x,{JO,TR},True) for x in a); t_frac=fmean(topfrac(x,{JO,TR}) for x in a)
    b=[f[r.key] for r in noang_pos if f[r.key]]
    c=[f[r.key] for r in noang if f[r.key]]
    an_pos=fmean(x[AN] for x in b)
    at_any=fmean(top(x,{AN}) for x in c); at_str=fmean(top(x,{AN},True) for x in c); at_frac=fmean(topfrac(x,{AN}) for x in c)
    print(f'{load.NAME[p]:20s} neg n={len(a)} jt={jt:.3f} top(any/strict/frac)={t_any:.3f}/{t_str:.3f}/{t_frac:.3f} | noang_pos n={len(b)} anger={an_pos:.3f} | noang n={len(c)} angertop={at_any:.3f}/{at_str:.3f}/{at_frac:.3f}')
