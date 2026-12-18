"""Model vs uniform and vs label prior intervals; pool/swap diagnostic intervals; per-subtype CEI MDD."""
from collections import defaultdict
from itertools import combinations
from statistics import NormalDist
import numpy as np
import grade
from sload import load, NAMES
from stats1 import item_losses, boot_draws
from stats2 import prior_lo
d = load()
z = NormalDist().inv_cdf
for task in ('pairs', 'cei', 'csc', 'contrast'):
    rows = d[task]['rows']; K = len(rows[0].options); pri = prior_lo(rows)
    U = np.array([grade.loss([1/K]*K, r.counts) for r in rows])
    P = np.array([grade.loss(pri[r.key], r.counts) for r in rows])
    out = []
    for m, ps in d[task]['preds'].items():
        L = item_losses(rows, ps['full'])
        for ref, R in (('uniform', U), ('prior', P)):
            bd = boot_draws(rows, L - R); lo, hi = np.percentile(bd, [2.5, 97.5])
            tag = 'better' if hi < 0 else 'worse' if lo > 0 else 'tie'
            out.append(f"{NAMES[m]} vs {ref} {(L-R).mean():+.3f} [{lo:+.3f},{hi:+.3f}] {tag}")
    print(f"{task}: uniform {U.mean():.3f} prior {P.mean():.3f}\n   " + "\n   ".join(out))

# pool and swap diagnostics with pair bootstrap
for task, sub in (('pairs', None), ('contrast', 'shift'), ('contrast', 'stable')):
    rows = d[task]['rows']
    if sub: rows = [r for r in rows if r.group == sub]
    units = grade.parts(rows, lambda r: r.unit)
    for m, ps in d[task]['preds'].items():
        f = ps['full']; pool, ident = [], []
        for blk in units.values():
            a, b = blk; p, q = f[a.key], f[b.key]
            if p is None or q is None: continue
            mid = [(x+y)/2 for x, y in zip(p, q)]
            pooled = (grade.loss(mid, a.counts) + grade.loss(mid, b.counts))/2
            matched = (grade.loss(p, a.counts) + grade.loss(q, b.counts))/2
            pool.append(pooled - matched); ident.append(a.counts == b.counts)
        pool = np.array(pool); ident = np.array(ident)
        rng = np.random.default_rng(3)
        bd = np.array([pool[rng.integers(0, len(pool), len(pool))].mean() for _ in range(4000)])
        lo, hi = np.percentile(bd, [2.5, 97.5])
        extra = ''
        if task == 'pairs':
            extra = f" | identical-panel pairs {ident.sum()} contribute {pool[ident].sum()/len(pool):+.3f} (always <=0), others {pool[~ident].sum()/len(pool):+.3f}"
        print(f"pool {task}{'/'+sub if sub else ''} {NAMES[m]}: {pool.mean():+.3f} [{lo:+.3f},{hi:+.3f}] n={len(pool)}{extra}")

# per-subtype CEI paired SE
rows = d['cei']['rows']; ms = list(d['cei']['preds'])
by = defaultdict(list)
for i, r in enumerate(rows): by[r.group].append(i)
ses = []
for a, b in combinations(ms, 2):
    dv = item_losses(rows, d['cei']['preds'][a]['full']) - item_losses(rows, d['cei']['preds'][b]['full'])
    for g, idx in by.items(): ses.append(dv[idx].std(ddof=1)/np.sqrt(len(idx)))
se = float(np.median(ses))
print(f"CEI per-subtype (60 scenarios) paired SE median {se:.4f}; MDD80 one comparison {(z(.975)+z(.8))*se:.3f}; across 15 pairs x 5 subtypes Bonferroni {(z(1-.05/150)+z(.8))*se:.3f}")
