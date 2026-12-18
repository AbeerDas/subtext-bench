import csv, glob, load, grade
from statistics import fmean
from collections import Counter, defaultdict
import study_cases as sc
V={'very unpleasant':-3,'unpleasant':-2,'mildly unpleasant':-1,'neutral':0,'mildly pleasant':1,'pleasant':2,'very pleasant':3}
C={'very unsure':-3,'unsure':-2,'mildly unsure':-1,'neutral':0,'mildly confident':1,'confident':2,'very confident':3}
E=sc.EMOTIONS
recs={}
for kind in sc.CEI_SHA:
    for r in csv.DictReader(open(load.W/'cei'/f'data_{kind}.csv',encoding='utf-8-sig')):
        names=[k[len('sl_plutchik_primary_'):] for k in r if k and k.startswith('sl_plutchik_primary_')]
        votes=[(r['sl_plutchik_primary_'+n].strip(), V[r['sl_v_'+n].strip()], C[r['sl_confidence_'+n].strip()]) for n in names]
        recs[sc.stamp([kind,r['id']])]=(kind,votes)
# 1 valence sign agreement vs emotion agreement
def sign(x): return (x>0)-(x<0)
def fleiss(items,cats):
    N=len(items); n=3
    P=[ (sum(c*c for c in Counter(it).values())-n)/(n*(n-1)) for it in items]
    pj=Counter(x for it in items for x in it); tot=N*n
    Pe=sum((v/tot)**2 for v in pj.values())
    return (fmean(P)-Pe)/(1-Pe)
emo=[[v[0] for v in vs] for _,vs in recs.values()]
val=[[sign(v[1]) for v in vs] for _,vs in recs.values()]
print('Fleiss kappa: 8-way emotion %.3f | valence sign (neg/neutral/pos) %.3f'%(fleiss(emo,E),fleiss(val,[-1,0,1])))
allv=[v[1] for _,vs in recs.values() for v in vs]
print('share of reader valence ratings unpleasant %.3f neutral %.3f pleasant %.3f'%(fmean(x<0 for x in allv),fmean(x==0 for x in allv),fmean(x>0 for x in allv)))
# 2 emotion label vs that reader's own valence
by=defaultdict(list)
for _,vs in recs.values():
    for e,v,c in vs: by[e].append(v)
for e in E: print(f'  {e:12s} votes {len(by[e]):3d} share rated unpleasant by same reader {fmean(x<0 for x in by[e]):.2f}')
# 3 confidence vs agreement
conf_by_split=defaultdict(list)
for _,vs in recs.values():
    k=len(set(v[0] for v in vs)); conf_by_split[k].append(fmean(v[2] for v in vs))
print('mean reader confidence (-3..3) by distinct labels in trio:',{k:round(fmean(v),2) for k,v in sorted(conf_by_split.items())})
# 4 anger overreading
rows,out=load.load('cei')
noanger=[r for r in rows if r.counts[0]==0]
noanger_pos=[r for r in noanger if all(v[1]>=0 for v in recs[r.key][1])]
print('scenarios with no anger vote',len(noanger),'of which all three rated valence neutral or pleasant',len(noanger_pos))
print('reader anger share overall %.3f'%(sum(r.counts[0] for r in rows)/900))
for p,ps in out.items():
    f=ps['full']
    a_all=fmean(f[r.key][0] for r in rows if f[r.key])
    a_no=fmean(f[r.key][0] for r in noanger if f[r.key])
    a_pos=fmean(f[r.key][0] for r in noanger_pos if f[r.key]) if noanger_pos else float('nan')
    neg=[0,2,3,5]  # anger disgust fear sadness
    n_pos=fmean(sum(f[r.key][i] for i in neg) for r in noanger_pos if f[r.key]) if noanger_pos else float('nan')
    print(f'  {load.NAME[p]:20s} mean anger prob all {a_all:.3f} | where no reader chose anger {a_no:.3f} | where no anger and all valence >=0 {a_pos:.3f} (neg-emotion mass there {n_pos:.3f})')
