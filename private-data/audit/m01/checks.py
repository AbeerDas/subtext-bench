"""M01 skeptic checks. Aggregates only."""
import csv, random
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work/cei')
E=['anger','anticipation','disgust','fear','joy','sadness','surprise','trust']; K=8; U=[1/K]*K
def brier1(p,v): return sum((p[i]-(E[i]==v))**2 for i in range(K))
data={}
for f in sorted(W.glob('data_*.csv')):
    rs=list(csv.DictReader(open(f,encoding='utf-8-sig')))
    names=[k for k in rs[0] if k and k.startswith('sl_plutchik_primary_')]
    data[f.stem[5:]]=[[r[n].strip() for n in names] for r in rs]   # items x 3 readers
def habit_loss(data, smooth=0.0):
    L=[]
    for kind,items in data.items():
        for j in range(3):
            c=Counter(it[j] for it in items)
            for it in items:
                v=it[j]; a=c.copy(); a[v]-=1; t=sum(a.values())+smooth*K
                L.append(brier1([(a[e]+smooth)/t for e in E],v))
    return fmean(L)
def item_level_avg_habit(data):
    # one forecast per item: mean of the three readers' leave-one-out habits, scored vs all 3 votes
    L=[]
    for kind,items in data.items():
        cs=[Counter(it[j] for it in items) for j in range(3)]
        for it in items:
            ps=[]
            for j in range(3):
                a=cs[j].copy(); a[it[j]]-=1; t=sum(a.values()); ps.append([a[e]/t for e in E])
            p=[fmean(x) for x in zip(*ps)]
            L.append(fmean(brier1(p,v) for v in it))
    return fmean(L)
print('per-reader habit forecast (per vote) %.4f'%habit_loss(data))
print('one forecast per item = mean of the three habits %.4f'%item_level_avg_habit(data))
# permutation null: shuffle which reader cast which vote within each item
rng=random.Random(7); null=[]
for _ in range(200):
    d2={k:[rng.sample(it,3) for it in items] for k,items in data.items()}
    null.append(habit_loss(d2))
null.sort(); print('null with reader identity shuffled within item: mean %.4f, 2.5-97.5%% %.4f-%.4f, min %.4f'%(fmean(null),null[5],null[194],null[0]))
# human two-vote line decomposition: predict reader j's vote from the other two readers, 50/50 with even split
def two_vote(src_fn):
    L=[]
    for kind,items in data.items():
        for i,it in enumerate(items):
            for j in range(3):
                others=src_fn(kind,i,j)
                p=[.5*others.count(e)/2+.5/K for e in E]
                L.append(brier1(p,it[j]))
    return fmean(L)
print('human two votes, same item (dashboard line) %.4f'%two_vote(lambda k,i,j:[v for t,v in enumerate(data[k][i]) if t!=j]))
for name,pick in (('same subtype, random other item',lambda k: k),):
    vals=[]
    for s in range(50):
        r=random.Random(s)
        def f(k,i,j):
            items=data[k]; i2=r.choice([x for x in range(len(items)) if x!=i])
            return [v for t,v in enumerate(items[i2]) if t!=j]
        vals.append(two_vote(f))
    print('human two votes, %s (panel only, no reading of this item) %.4f'%(name,fmean(vals)))
kinds=list(data)
vals=[]
for s in range(50):
    r=random.Random(100+s)
    def f(k,i,j):
        k2=r.choice([x for x in kinds if x!=k]); it=r.choice(data[k2]); return [v for t,v in enumerate(it) if t!=j]
    vals.append(two_vote(f))
print('human two votes, random item from another subtype %.4f'%fmean(vals))
# unanimous / 2 / 3 label counts
print('items by distinct labels', Counter(len(set(it)) for items in data.values() for it in items))
