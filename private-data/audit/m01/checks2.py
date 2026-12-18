"""M01: genre vs panel, and human line blended toward subtype mix. Aggregates only."""
import csv, itertools
from collections import Counter
from pathlib import Path
from statistics import fmean
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work/cei')
E=['anger','anticipation','disgust','fear','joy','sadness','surprise','trust']; K=8
def brier1(p,v): return sum((p[i]-(E[i]==v))**2 for i in range(K))
data={}
for f in sorted(W.glob('data_*.csv')):
    rs=list(csv.DictReader(open(f,encoding='utf-8-sig')))
    names=[k for k in rs[0] if k and k.startswith('sl_plutchik_primary_')]
    data[f.stem[5:]]=[[r[n].strip() for n in names] for r in rs]
def dist(c): t=sum(c.values()); return [c[e]/t for e in E]
def tv(p,q): return sum(abs(a-b) for a,b in zip(p,q))/2
readers={(k,j):dist(Counter(it[j] for it in items)) for k,items in data.items() for j in range(3)}
within=[tv(readers[a],readers[b]) for a,b in itertools.combinations(readers,2) if a[0]==b[0]]
across=[tv(readers[a],readers[b]) for a,b in itertools.combinations(readers,2) if a[0]!=b[0]]
print('label-mix distance between two readers: same subtype %.3f (n=%d) | different subtypes %.3f (n=%d)'%(fmean(within),len(within),fmean(across),len(across)))
sub={k:dist(Counter(v for it in items for v in it)) for k,items in data.items()}
print('label-mix distance between subtype mixes %.3f'%fmean(tv(sub[a],sub[b]) for a,b in itertools.combinations(sub,2)))
# split-half null for reader-to-reader distance: two random halves of one reader's 60 items
import random
rng=random.Random(1); sh=[]
for (k,j) in readers:
    vs=[it[j] for it in data[k]]
    for _ in range(50):
        idx=list(range(60)); rng.shuffle(idx)
        sh.append(tv(dist(Counter(vs[i] for i in idx[:30])),dist(Counter(vs[i] for i in idx[30:]))))
print('same reader, two random halves of 30 items %.3f (sampling noise floor at n=30; at n=60 roughly x0.71 = %.3f)'%(fmean(sh),fmean(sh)*0.707))
# human two votes blended with subtype leave-one-out mix instead of even split, weight grid (in-sample)
def hum(w, base):
    L=[]
    for k,items in data.items():
        tot=Counter(v for it in items for v in it)
        for it in items:
            c=tot.copy(); c.subtract(it); mix=dist(c)
            for j in range(3):
                o=[v for t,v in enumerate(it) if t!=j]
                b=mix if base=='mix' else [1/K]*K
                L.append(brier1([w*o.count(e)/2+(1-w)*b[i] for i,e in enumerate(E)],it[j]))
    return fmean(L)
for base in ('even','mix'):
    best=min((hum(w/20,base),w/20) for w in range(0,21))
    print(f'human two votes blended toward {base}: w=.5 {hum(.5,base):.4f}; best {best[0]:.4f} at w={best[1]:.2f}')
