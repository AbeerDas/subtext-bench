"""Softened-score jackknife and two-stage; CEI vote-noise share on the four pilot models. Aggregates only."""
import math
from itertools import combinations
import numpy as np
exec(open(__file__.replace('check3.py', 'check2.py')).read().split("L = per_vote_loss(V)")[0])

# softened forecasts exactly as stats3 (one weight per held-out subtype, fitted on the 290 shared rows)
U = np.full(8, 1/8)
shared = np.array([not invalid[:, i].any() for i in range(N)])
Ps = P.copy(); ws = {}
for k in kinds:
    num = den = 0.
    for a in range(M):
        for i in np.where(shared & (G != k))[0]:
            dd = P[a, i] - 1/8; c = np.bincount(V[i], minlength=8)/3
            num += (dd*(c - 1/8)).sum(); den += (dd*dd).sum()
    w = min(1, max(0, num/den)); ws[k] = round(w, 3)
    for a in range(M):
        idx = np.where(G == k)[0]; Ps[a, idx] = U + w*(P[a, idx] - U)
print('softening weights by held-out subtype', ws)
keep_rows = np.where(shared)[0]
P0, inv0 = P, invalid
P, invalid = Ps[:, keep_rows], invalid[:, keep_rows]
V, G, N = V[keep_rows], G[keep_rows], len(keep_rows)
L = per_vote_loss(V)
base = L.mean(2).mean(1)
print('softened base', {m: round(float(v), 4) for m, v in zip(ms, base)}, 'spread', round(float(base.max()-base.min()), 4))
order = lambda s: tuple(np.argsort(s))
chg = top = 0; maxabs = maxgap = 0
for k in kinds:
    for j in range(3):
        keep = np.ones((N, 3), bool); keep[G == k, j] = False
        s = np.array([np.mean([L[a, i][keep[i]].mean() for i in range(N)]) for a in range(M)])
        chg += order(s) != order(base); top += order(s)[0] != order(base)[0]
        maxabs = max(maxabs, np.abs(s-base).max())
        maxgap = max(maxgap, max(abs((s[a]-s[b])-(base[a]-base[b])) for a, b in combinations(range(M), 2)))
print(f'softened jackknife: order changed {chg}/15, top changed {top}/15, max |score shift| {maxabs:.4f}, max pairwise-gap shift {maxgap:.4f}')
B1 = two_stage(L, 2000, 21, False); B2 = two_stage(L, 2000, 22, True)
s1, p1 = gap_stats(B1); s2, p2 = gap_stats(B2)
ar = anova_ratio(L)
print(f'softened: two-stage SD ratio median {np.median(s2/s1):.2f}; separable {p1}/15 -> {p2}/15; variance-components ratio median {np.median(ar):.2f}')
# separability with variance-components SE (normal approx)
sep_vc = 0
for t, (a, b) in enumerate(combinations(range(M), 2)):
    g = base[a]-base[b]; se = s1[t]*ar[t]
    sep_vc += abs(g) > 1.96*se
print(f'softened: separable with variance-components SE {sep_vc}/15')

# vote-noise share on CEI restricted to the four pilot models (as for the other tasks)
P, invalid, V, G, N = P0, inv0, np.array([colvotes[r.key] for r in rows]), np.array([r.group for r in rows]), len(rows)
pilot = [ms.index(m) for m in ('openai', 'anthropic', 'sail', 'ollama')]
for label, models in (('6 models', range(M)), ('4 pilot models', pilot)):
    shares = []
    for a, b in combinations(models, 2):
        dv, nv = [], []
        for i in range(N):
            if invalid[a, i] or invalid[b, i]: continue
            diff = P[a, i] - P[b, i]; vals = diff[V[i]]
            dv.append(((P[a, i]**2).sum() - (P[b, i]**2).sum()) - 2*vals.mean())
            nv.append(4*vals.var(ddof=1)/3)
        shares.append(np.mean(nv)/np.var(dv, ddof=1))
    print(f'CEI vote-noise share, {label}: median {np.median(shares):.0%} range {min(shares):.0%}-{max(shares):.0%}')
