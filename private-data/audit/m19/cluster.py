"""Compare stratified, two-stage and cluster-only bootstraps for full minus qa. Aggregates only."""
import sys, math
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
sys.path.insert(0, "/private/tmp/claude-501/-Users-abeerdas-Library-Application-Support-Claude-scratch-workspaces-afa169ef-8d36-4013-8431-09abc8838324-8e28150f-a97d-4e17-bc97-b6796ab50916-scratch-2026-12-18-14eb70/c970d713-2d35-450b-acab-da1d4d13a7af/scratchpad/audit/stats_lens")
from collections import defaultdict
from statistics import fmean, pstdev, variance
from random import Random
import grade
from sload import load, NAMES
d = load(); rows = d['pairs']['rows']; units = grade.parts(rows, lambda r: r.unit)
L = lambda r, p: 2. if p is None else grade.primary(r, p)
def ci(v):
    v = sorted(v); n = len(v); return v[int(n*.025)], v[math.ceil(n*.975)-1]
for view in ('qa', 'answer'):
    print(f"--- full minus {view}")
    for m, ps in d['pairs']['preds'].items():
        delta = {r.key: L(r, ps['full'][r.key]) - L(r, ps[view][r.key]) for r in rows}
        bys = defaultdict(list)
        for u, b in units.items(): bys[b[0].group].append(fmean(delta[r.key] for r in b))
        S = sorted(bys); k = len(S); n = 10
        means = [fmean(bys[s]) for s in S]
        se_fixed = math.sqrt(sum(variance(bys[s])/len(bys[s]) for s in S))/k
        se_clu = math.sqrt(variance(means)/k)
        # method-of-moments between-setting variance
        within = fmean(variance(bys[s]) for s in S)
        tau2 = max(0., variance(means) - within/n)
        rng = Random(11); clu = []
        for _ in range(4000):
            pick = rng.choices(S, k=k); clu.append(fmean(x for s in pick for x in bys[s]))
        lo, hi = ci(clu)
        # t-based cluster interval with 9 df
        t9 = 2.262
        mu = fmean(means)
        print(f"{NAMES[m]}: mean {mu:+.3f}; SE stratified {se_fixed:.4f}, cluster-only {se_clu:.4f} (ratio {se_clu/se_fixed:.2f}); "
              f"tau^2 {tau2:.5f} ICC~{tau2/(tau2+within):.2f}; cluster boot [{lo:+.3f},{hi:+.3f}]; t9 [{mu-t9*se_clu:+.3f},{mu+t9*se_clu:+.3f}]")
from itertools import combinations
print("--- model gaps on full: stratified vs cluster-only SE, and two-stage theory ratio sqrt(2 + n*tau2/w)")
ms = list(d['pairs']['preds'])
for a, b in combinations(ms, 2):
    pa, pb = d['pairs']['preds'][a]['full'], d['pairs']['preds'][b]['full']
    delta = {r.key: L(r, pa[r.key]) - L(r, pb[r.key]) for r in rows}
    bys = defaultdict(list)
    for u, bl in units.items(): bys[bl[0].group].append(fmean(delta[r.key] for r in bl))
    S = sorted(bys); k = len(S); n = 10; means = [fmean(bys[s]) for s in S]
    se_fixed = math.sqrt(sum(variance(bys[s])/len(bys[s]) for s in S))/k
    se_clu = math.sqrt(variance(means)/k)
    within = fmean(variance(bys[s]) for s in S); tau2 = max(0., variance(means) - within/n)
    print(f"{NAMES[a]} - {NAMES[b]}: {fmean(means):+.3f} cluster/stratified SE {se_clu/se_fixed:.2f}; two-stage theory {math.sqrt(2 + n*tau2/within):.2f}")
