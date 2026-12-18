import csv, load, random
from statistics import fmean
from collections import Counter, defaultdict
import study_cases as sc
V={'very unpleasant':-3,'unpleasant':-2,'mildly unpleasant':-1,'neutral':0,'mildly pleasant':1,'pleasant':2,'very pleasant':3}
E=list(sc.EMOTIONS); AN=E.index('anger'); JO=E.index('joy'); TR=E.index('trust')
val={}; lab={}
for kind in sc.CEI_SHA:
    for r in csv.DictReader(open(load.W/'cei'/f'data_{kind}.csv',encoding='utf-8-sig')):
        names=[k[len('sl_plutchik_primary_'):] for k in r if k and k.startswith('sl_plutchik_primary_')]
        k=sc.stamp([kind,r['id']])
        val[k]=[V[r['sl_v_'+n].strip()] for n in names]; lab[k]=[r['sl_plutchik_primary_'+n].strip() for n in names]
rows,out=load.load('cei')
neg=[r for r in rows if all(v<0 for v in val[r.key])]
noang=[r for r in rows if r.counts[AN]==0]
noang_pos=[r for r in noang if all(v>=0 for v in val[r.key])]
# reference forecasters
tot=[sum(r.counts[i] for r in rows)/900 for i in range(8)]
print('reader overall anger %.3f joy+trust %.3f'%(tot[AN],tot[JO]+tot[TR]))
def loo_sub(r):  # subtype label mix leaving this scenario out
    c=[0]*8
    for s in rows:
        if s.group==r.group and s.key!=r.key:
            for i in range(8): c[i]+=s.counts[i]
    n=sum(c); return [x/n for x in c]
refs={'constant overall mix':{r.key:tot for r in rows},'subtype mix (leave one out)':{r.key:loo_sub(r) for r in rows}}
def auc(pos,negs):
    s=0;n=0
    for a in pos:
        for b in negs: s+= 1 if a>b else (0.5 if a==b else 0); n+=1
    return s/n
def diag(f,name):
    a=[f[r.key] for r in neg if f.get(r.key)]
    b=[f[r.key] for r in noang_pos if f.get(r.key)]
    allp=[f[r.key] for r in rows if f.get(r.key)]
    nonneg=[f[r.key] for r in rows if f.get(r.key) and not all(v<0 for v in val[r.key])]
    angp=[f[r.key] for r in rows if f.get(r.key) and r.counts[AN]>0]
    # vote level AUCs
    ap=[];an=[];vp=[];vn=[]
    for r in rows:
        p=f.get(r.key)
        if not p: continue
        for e,v in zip(lab[r.key],val[r.key]):
            (ap if e=='anger' else an).append(p[AN])
            if v>0: vp.append(p[JO]+p[TR])
            elif v<0: vn.append(p[JO]+p[TR])
    print(f'{name:28s} J+T: all {fmean(x[JO]+x[TR] for x in allp):.3f} all-unpleasant {fmean(x[JO]+x[TR] for x in a):.3f} rest {fmean(x[JO]+x[TR] for x in nonneg):.3f} | anger: all {fmean(x[AN] for x in allp):.3f} anger-chosen {fmean(x[AN] for x in angp):.3f} noanger&pos {fmean(x[AN] for x in b):.3f} | AUC anger-vote {auc(ap,an):.3f} AUC J+T pleasant-vs-unpleasant vote {auc(vp,vn):.3f}')
for n,f in refs.items(): diag(f,n)
for p,ps in out.items(): diag(ps['full'],load.NAME[p])
# DeepSeek joy vs trust split on negative subset
for p,ps in out.items():
    f=ps['full']; a=[f[r.key] for r in neg if f[r.key]]
    print(f'{load.NAME[p]:20s} on all-unpleasant: joy {fmean(x[JO] for x in a):.3f} trust {fmean(x[TR] for x in a):.3f}; overall trust {fmean(f[r.key][TR] for r in rows if f[r.key]):.3f}')
print('reader trust overall %.3f'%tot[TR])
