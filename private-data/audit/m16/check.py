"""M16 skeptic check. Aggregates only."""
import sys, math
from collections import Counter
from statistics import fmean
sys.path.insert(0, '/private/tmp/claude-501/-Users-abeerdas-Library-Application-Support-Claude-scratch-workspaces-afa169ef-8d36-4013-8431-09abc8838324-8e28150f-a97d-4e17-bc97-b6796ab50916-scratch-2026-12-18-14eb70/c970d713-2d35-450b-acab-da1d4d13a7af/scratchpad/audit')
import load, grade
import public_csc as csc
import study_cases as sc

rows, out = load.load('csc')
with open(load.CSC, encoding='utf-8-sig', newline='') as f:
    resp, _ = csc.read_groups(f)
lookup = {sc.stamp([r.writer, r.context_id]): r for r in resp}
assert len(rows) == 256 and all(r.key in lookup for r in rows)
R = [lookup[r.key] for r in rows]
# consistency: counts == high
assert all(row.counts[0] == lookup[row.key].high for row in rows)

lo = [r for r in R if r.high <= 1]
hi = [r for r in R if r.high >= 3]
hi4 = [r for r in R if r.high == 4]
tie = [r for r in R if r.high == 2]
print('n low(<=1)', len(lo), 'writer>=4 in low', sum(r.score >= 4 for r in lo), f'{sum(r.score>=4 for r in lo)/len(lo):.3f}')
print('n high(>=3)', len(hi), 'writer<4 in high', sum(r.score < 4 for r in hi), f'{sum(r.score<4 for r in hi)/len(hi):.3f}')
print('n all4', len(hi4), 'writer<4 in all4', sum(r.score < 4 for r in hi4))
print('ties', len(tie), 'writer>=4 overall', sum(r.score >= 4 for r in R), f'{sum(r.score>=4 for r in R)/256:.3f}')
print('cross (writer>=4, high):', sorted(Counter((r.score >= 4, r.high) for r in R).items()))
# low split: high==0 vs 1
for h in (0, 1):
    g = [r for r in R if r.high == h]
    print(f' high=={h}: n {len(g)} writer>=4 {sum(r.score>=4 for r in g)}')
# writer rating distribution
print('writer score dist 1..6:', [sum(r.score == i for r in R) for i in range(1, 7)])

def pearson(a, b):
    ma, mb = fmean(a), fmean(b)
    num = sum((x-ma)*(y-mb) for x, y in zip(a, b))
    return num / math.sqrt(sum((x-ma)**2 for x in a) * sum((y-mb)**2 for y in b))
def rank(v):
    order = sorted(range(len(v)), key=v.__getitem__)
    r = [0.0]*len(v); i = 0
    while i < len(v):
        j = i
        while j+1 < len(v) and v[order[j+1]] == v[order[i]]: j += 1
        for k in range(i, j+1): r[order[k]] = (i+j)/2
        i = j+1
    return r
def spearman(a, b): return pearson(rank(a), rank(b))

obs_mean = [fmean(r.observers) for r in R]
writer = [r.score for r in R]
obs_high = [r.high for r in R]
print(f'writer vs observer mean: pearson {pearson(writer, obs_mean):.3f} spearman {spearman(writer, obs_mean):.3f}')
print(f'writer vs observer high count: spearman {spearman(writer, obs_high):.3f}')
# single observer vs writer, and observer vs other-observer mean (fair comparison)
obs_single_w = []; obs_loo = []
for r in R:
    pass
# pearson per-observer slot vs writer, averaged across 4 slots
for slot in range(4):
    o = [r.observers[slot] for r in R]
    others = [fmean([x for i, x in enumerate(r.observers) if i != slot]) for r in R]
    obs_single_w.append(pearson(o, writer)); obs_loo.append(pearson(o, others))
print(f'single observer vs writer pearson mean {fmean(obs_single_w):.3f}; single observer vs mean of other three {fmean(obs_loo):.3f}')
# mean of 3 observers vs writer vs mean of 3 observers vs the 4th
three_w = []
for slot in range(4):
    others = [fmean([x for i, x in enumerate(r.observers) if i != slot]) for r in R]
    three_w.append(pearson(others, writer))
print(f'mean of three observers vs writer pearson {fmean(three_w):.3f} (compare single obs vs other three {fmean(obs_loo):.3f})')

for p, ps in out.items():
    full = ps['full']
    py = [full[r.key][0] if full[r.key] is not None else None for r in rows]
    ok = [i for i, v in enumerate(py) if v is not None]
    a = [py[i] for i in ok]
    print(f"{load.NAME[p]:20s} valid {len(ok)} spearman obs_mean {spearman(a,[obs_mean[i] for i in ok]):+.3f} writer {spearman(a,[writer[i] for i in ok]):+.3f} | pearson obs_mean {pearson(a,[obs_mean[i] for i in ok]):+.3f} writer {pearson(a,[writer[i] for i in ok]):+.3f}")
    # overcall on low split by writer intent
    lo_w = [full[row.key][0] for row in rows if lookup[row.key].high <= 1 and lookup[row.key].score >= 4 and full[row.key] is not None]
    lo_n = [full[row.key][0] for row in rows if lookup[row.key].high <= 1 and lookup[row.key].score < 4 and full[row.key] is not None]
    hi_w = [full[row.key][1] for row in rows if lookup[row.key].high >= 3 and lookup[row.key].score >= 4 and full[row.key] is not None]
    hi_n = [full[row.key][1] for row in rows if lookup[row.key].high >= 3 and lookup[row.key].score < 4 and full[row.key] is not None]
    print(f"   overcall: writer-meant {fmean(lo_w):.3f} (n{len(lo_w)}) writer-not {fmean(lo_n):.3f} (n{len(lo_n)}) | miss: writer-meant {fmean(hi_w):.3f} (n{len(hi_w)}) writer-not {fmean(hi_n):.3f} (n{len(hi_n)})")
    # Brier vs writer binary target (1 vote) vs observer target
    Lw = fmean(grade.loss(full[row.key], (1, 0) if lookup[row.key].score >= 4 else (0, 1)) for row in rows)
    Lo = fmean(grade.loss(full[row.key], row.counts) for row in rows)
    print(f"   loss vs observers {Lo:.3f}  loss vs writer binary {Lw:.3f}")
base_w = sum(r.score >= 4 for r in R) / 256
print('constant writer-rate forecast vs writer', round(fmean(grade.loss([base_w, 1-base_w], (1,0) if r.score>=4 else (0,1)) for r in R), 3))
