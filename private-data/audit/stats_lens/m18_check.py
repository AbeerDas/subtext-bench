"""M18 skeptic check. Aggregates only: rank agreement against the published loss, and bootstrap stability of CEI taus."""
import math
from collections import defaultdict
from itertools import combinations
import numpy as np
import grade
from sload import load, NAMES
from stats1 import strata_index

d = load()

def kendall(a, b):
    c = dc = 0
    for x, y in combinations(list(a), 2):
        s = (a[x]-a[y])*(b[x]-b[y]); c += s > 0; dc += s < 0
    return (c-dc)/(c+dc) if c+dc else float('nan')

def per_item(p, counts):
    n = sum(counts); q = np.array(counts)/n; p = np.array(p, float)
    pe = np.maximum(p, .01); pe = pe/pe.sum()
    m = (p+q)/2
    kl = lambda a, b: sum(x*math.log(x/y) for x, y in zip(a, b) if x > 0)
    tops = np.flatnonzero(p == p.max())
    return dict(brier=grade.loss(list(p), counts), ll1=-sum(c*math.log(pe[i]) for i, c in enumerate(counts))/n,
                JS=(kl(p, m)+kl(q, m))/2, TV=abs(p-q).sum()/2, top=-q[tops].mean(), peak=p.max())

print("## taus against the PUBLISHED loss (invalid charged 2, all rows) vs against own-valid-rows loss")
for task in ('pairs', 'csc', 'contrast', 'cei'):
    rows = d[task]['rows']; preds = {m: ps['full'] for m, ps in d[task]['preds'].items()}
    pub = {m: np.mean([grade.loss(p[r.key], r.counts) if p[r.key] else 2.0 for r in rows]) for m, p in preds.items()}
    own = {}; alt = defaultdict(dict)
    for m, p in preds.items():
        vals = [per_item(p[r.key], r.counts) for r in rows if p[r.key]]
        for k in vals[0]: alt[k][m] = np.mean([v[k] for v in vals])
    print(f" {task}: " + ', '.join(f"{k} pub {kendall(pub, alt[k]):+.2f} own {kendall(alt['brier'], alt[k]):+.2f}" for k in ('ll1', 'JS', 'TV', 'top')))

print("\n## CEI: softened ranking (run file, one shared weight) vs alternative metrics on own valid rows")
soft = dict(astra=.8624429, opus=.8579226, openai=.8694, anthropic=.8648, sail=.8674, ollama=.8606)
rows = d['cei']['rows']; preds = {m: ps['full'] for m, ps in d['cei']['preds'].items()}
alt = defaultdict(dict)
for m, p in preds.items():
    vals = [per_item(p[r.key], r.counts) for r in rows if p[r.key]]
    for k in vals[0]: alt[k][m] = np.mean([v[k] for v in vals])
for k in ('brier', 'JS', 'TV', 'top', 'peak'):
    print(f"  tau(softened, {k}) {kendall(soft, alt[k]):+.2f}")
print(f"  tau(raw brier, mean peak) {kendall(alt['brier'], {m: -v for m, v in alt['peak'].items()}):+.2f}  (positive = more peaked scores worse)")
print(f"  tau(TV, mean peak) {kendall(alt['TV'], {m: -v for m, v in alt['peak'].items()}):+.2f}")

print("\n## CEI bootstrap over scenarios within subtype, 290 common valid rows, 2000 draws")
common = [r for r in rows if all(p[r.key] for p in preds.values())]
models = list(preds)
mat = {k: np.array([[per_item(preds[m][r.key], r.counts)[k] for m in models] for r in common]) for k in ('brier', 'JS', 'TV', 'top')}
strat, unit_rows, nunits = strata_index(common)
rng = np.random.default_rng(7)
taus = defaultdict(list); wins = defaultdict(int); B = 2000
oi, hi = models.index('opus'), models.index('anthropic')
for _ in range(B):
    idx = []
    for us in strat.values():
        for u in rng.choice(us, size=len(us), replace=True): idx += unit_rows[u]
    means = {k: v[idx].mean(0) for k, v in mat.items()}
    b = dict(zip(models, means['brier']))
    for k in ('JS', 'TV', 'top'):
        taus[k].append(kendall(b, dict(zip(models, means[k]))))
        wins[k] += means[k][oi] < means[k][hi]
    wins['brier'] += means['brier'][oi] < means['brier'][hi]
full = {k: v.mean(0) for k, v in mat.items()}
for k in ('JS', 'TV', 'top'):
    t = np.array(taus[k]); pt = kendall(dict(zip(models, full['brier'])), dict(zip(models, full[k])))
    print(f"  tau(brier,{k}) point {pt:+.2f}  95% [{np.quantile(t,.025):+.2f}, {np.quantile(t,.975):+.2f}]  share of draws <=0 {np.mean(t<=0):.2f}")
for k in ('brier', 'JS', 'TV', 'top'):
    print(f"  Opus better than Haiku on {k}: {wins[k]/B:.3f} of draws")
print(f"  units {nunits}, strata {len(strat)}, rows {len(common)}")
