"""Invalid penalty rules, alternative metrics, softened separability. Aggregates only."""
import math
from collections import Counter, defaultdict
from itertools import combinations
import numpy as np
import grade
from sload import load, NAMES
from stats1 import item_losses, boot_draws, strata_index

d = load()

def kendall(a, b):
    ks = list(a); c = dcount = 0
    for x, y in combinations(ks, 2):
        s = (a[x]-a[y])*(b[x]-b[y])
        c += s > 0; dcount += s < 0
    return (c - dcount) / (c + dcount) if c + dcount else float('nan')

def rank(sc, lower=True):
    return ' < '.join(NAMES[m] for m in sorted(sc, key=lambda m: sc[m] if lower else -sc[m]))

def prior_lo(rows):
    """Leave-one-unit-out label frequencies, as build.summary does."""
    total = np.array([sum(r.counts[i] for r in rows) for i in range(len(rows[0].options))], float)
    units = grade.parts(rows, lambda r: r.unit)
    out = {}
    for block in units.values():
        m = total - np.array([sum(r.counts[i] for r in block) for i in range(len(total))])
        for r in block: out[r.key] = list(m/m.sum())
    return out

print("##### invalid-answer rules")
for task, view in (('cei','full'), ('cei','answer'), ('pairs','answer'), ('pairs','qa'), ('contrast','full')):
    rows = d[task]['rows']; preds = {m: ps[view] for m, ps in d[task]['preds'].items() if view in ps}
    K = len(rows[0].options); pri = prior_lo(rows)
    rules = {}
    rules['invalid=2'] = {m: item_losses(rows, p).mean() for m, p in preds.items()}
    rules['invalid=uniform'] = {m: np.mean([grade.loss(p[r.key] or [1/K]*K, r.counts) for r in rows]) for m, p in preds.items()}
    rules['invalid=label prior'] = {m: np.mean([grade.loss(p[r.key] or pri[r.key], r.counts) for r in rows]) for m, p in preds.items()}
    rules['own valid rows'] = {m: np.mean([grade.loss(p[r.key], r.counts) for r in rows if p[r.key]]) for m, p in preds.items()}
    common = [r for r in rows if all(p[r.key] for p in preds.values())]
    rules[f'common valid ({len(common)})'] = {m: np.mean([grade.loss(p[r.key], r.counts) for r in common]) for m, p in preds.items()}
    inv = {NAMES[m]: sum(p[r.key] is None for r in rows) for m, p in preds.items()}
    print(f"\n{task}/{view} invalid counts {inv}")
    base = rules['invalid=2']
    for k, sc in rules.items():
        print(f"  {k:24s} tau vs invalid=2 {kendall(base, sc):+.2f} | " + rank(sc) + " | " + ', '.join(f"{NAMES[m]} {v:.3f}" for m, v in sc.items()))

print("\n##### alternative metrics (full view, own valid rows; invalid excluded)")
def metrics(p, counts):
    n = sum(counts); q = np.array(counts)/n; p = np.array(p)
    out = {}
    out['brier'] = grade.loss(list(p), counts)
    for eps in (0.001, 0.01):
        pe = np.maximum(p, eps); pe = pe/pe.sum()
        out[f'logloss eps{eps}'] = -sum(c*math.log(pe[i]) for i, c in enumerate(counts))/n
    m = (p+q)/2
    def kl(a, b): return sum(x*math.log(x/y) for x, y in zip(a, b) if x > 0)
    out['JS'] = (kl(p, m)+kl(q, m))/2
    out['TV'] = abs(p-q).sum()/2
    tops = np.flatnonzero(p == p.max())
    out['top vote share'] = q[tops].mean()          # higher better
    maj = np.flatnonzero(q == q.max())
    out['top=strict majority'] = (float(p.argmax() == maj[0] and len(tops) == 1) if (len(maj) == 1 and q.max() > .5) else np.nan)
    out['zero-mass votes'] = sum(c for i, c in enumerate(counts) if p[i] == 0)/n
    return out
HIGHER = {'top vote share', 'top=strict majority'}
for task in ('pairs','cei','csc','contrast'):
    rows = d[task]['rows']; preds = {m: ps['full'] for m, ps in d[task]['preds'].items()}
    res = defaultdict(dict)
    for m, p in preds.items():
        vals = defaultdict(list)
        for r in rows:
            if p[r.key] is None: continue
            for k, v in metrics(p[r.key], r.counts).items(): vals[k].append(v)
        for k, v in vals.items(): res[k][m] = float(np.nanmean(v))
    print(f"\n{task}")
    base = res['brier']
    for k, sc in res.items():
        signed = {m: (-v if k in HIGHER else v) for m, v in sc.items()}
        print(f"  {k:20s} tau vs brier {kendall(base, signed):+.2f} | best→worst: " + rank(signed) + " | " + ', '.join(f"{NAMES[m]} {v:.3f}" for m, v in sc.items()))
