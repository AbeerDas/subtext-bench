"""Softened separable pairs: z under scenarios-only vs readers-too; vote concentration by task. Aggregates only."""
import numpy as np
from itertools import combinations
__file__ = __file__.replace('check5.py', 'check3.py')
exec(open(__file__).read().split("print(f'softened jackknife")[0].replace("print('softened base'", "_=('softened base'"))
for seed in (31, 41):
    B1 = two_stage(L, 2000, seed, False); B2 = two_stage(L, 2000, seed+1, True)
    s1, _ = gap_stats(B1); s2, _ = gap_stats(B2); ar = anova_ratio(L)
    rows_out = []
    for t, (a, b) in enumerate(combinations(range(M), 2)):
        g = base[a]-base[b]
        if abs(g)/s1[t] > 1.96: rows_out.append((ms[a], ms[b], round(abs(g)/s1[t], 2), round(abs(g)/s2[t], 2), round(abs(g)/(s1[t]*ar[t]), 2)))
    print('seed', seed, 'softened pairs separable on scenarios only (z items-only, z two-stage, z variance-components):', rows_out)
for t in ('pairs', 'cei', 'csc', 'contrast'):
    rr = d[t]['rows']
    print(t, 'mean share of votes on the most chosen label', round(float(np.mean([max(r.counts)/sum(r.counts) for r in rr])), 3),
          'unanimous share', round(float(np.mean([max(r.counts) == sum(r.counts) for r in rr])), 3))
