"""M19 skeptic: full minus question+reply on Circa pairs, aggregates only. Pure Python."""
import sys, json, math
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
sys.path.insert(0, "/private/tmp/claude-501/-Users-abeerdas-Library-Application-Support-Claude-scratch-workspaces-afa169ef-8d36-4013-8431-09abc8838324-8e28150f-a97d-4e17-bc97-b6796ab50916-scratch-2026-12-18-14eb70/c970d713-2d35-450b-acab-da1d4d13a7af/scratchpad/audit/stats_lens")
from collections import defaultdict, Counter
from statistics import fmean, pstdev
from random import Random
from itertools import combinations
import grade
from sload import load, NAMES

d = load()
rows = d['pairs']['rows']
units = grade.parts(rows, lambda r: r.unit)
print("rows", len(rows), "settings", len({r.group for r in rows}), "units", len(units))
print("units spanning >1 setting:", sum(len({r.group for r in b})>1 for b in units.values()))
print("units per setting:", sorted(Counter(b[0].group for b in units.values()).values()))
pj = json.load(open("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench/results/pilot.json"))
print("pilot.json top keys:", list(pj)[:10])

def L(r, p):
    return 2. if p is None else grade.primary(r, p)

def unit_means(delta, keep=lambda u: True):
    bys = defaultdict(list)
    for u, b in units.items():
        if keep(u):
            bys[b[0].group].append(fmean(delta[r.key] for r in b))
    return bys

def boot(bys, random_settings, draws, seed):
    rng = Random(seed); sets = sorted(bys); n = sum(len(v) for v in bys.values()); out = []
    for _ in range(draws):
        pick = rng.choices(sets, k=len(sets)) if random_settings else sets
        vals = [x for s in pick for x in rng.choices(bys[s], k=len(bys[s]))]
        out.append(fmean(vals))
    out.sort()
    return out

def ci(v):
    n = len(v); return v[int(n*.025)], v[math.ceil(n*.975)-1]

res = {}
for m, ps in d['pairs']['preds'].items():
    sv = {v: grade.score_view(rows, ps[v]) for v in ('answer','qa','full')}
    delta = {r.key: L(r, ps['full'][r.key]) - L(r, ps['qa'][r.key]) for r in rows}
    iv = grade.bootstrap(rows, delta, 10000)
    inv = (sum(ps['qa'][r.key] is None for r in rows), sum(ps['full'][r.key] is None for r in rows))
    bys = unit_means(delta)
    fx = boot(bys, False, 4000, 1); rn = boot(bys, True, 4000, 2)
    # Bonferroni over 4 models: 98.75% interval from the fixed bootstrap with more draws
    fx2 = boot(bys, False, 20000, 3)
    bon = fx2[int(20000*.00625)], fx2[math.ceil(20000*.99375)-1]
    print(f"{NAMES[m]}: answer {sv['answer']['loss']:.4f} qa {sv['qa']['loss']:.4f} full {sv['full']['loss']:.4f} | full-qa {fmean(delta.values()):+.4f}"
          f" repo grade.bootstrap [{iv[0]:+.3f},{iv[1]:+.3f}] invalid qa/full {inv}")
    print(f"    fixed-settings [{ci(fx)[0]:+.3f},{ci(fx)[1]:+.3f}] sd {pstdev(fx):.4f}; settings resampled [{ci(rn)[0]:+.3f},{ci(rn)[1]:+.3f}] sd {pstdev(rn):.4f}; SE ratio {pstdev(rn)/pstdev(fx):.2f}; Bonferroni-4 98.75% fixed [{bon[0]:+.3f},{bon[1]:+.3f}]")
    # per-setting means
    sm = {s: fmean(v) for s, v in bys.items()}
    print(f"    settings with positive mean (worse with setting): {sum(x>0 for x in sm.values())}/10; per-setting means sorted {[round(x,3) for x in sorted(sm.values())]}")
    bad_units = {r.unit for r in rows if ps['qa'][r.key] is None or ps['full'][r.key] is None}
    if bad_units:
        b2 = unit_means(delta, keep=lambda u: u not in bad_units)
        f2 = boot(b2, False, 4000, 1)
        print(f"    dropping {len(bad_units)} pair(s) with an invalid row: {fmean(x for v in b2.values() for x in v):+.4f} [{ci(f2)[0]:+.3f},{ci(f2)[1]:+.3f}]")
        r2 = boot(b2, True, 4000, 2)
        print(f"        settings resampled [{ci(r2)[0]:+.3f},{ci(r2)[1]:+.3f}]")
    res[m] = delta

# SE ratios for full minus reply (context effect) and model gaps
ratios = []
for m, ps in d['pairs']['preds'].items():
    delta = {r.key: L(r, ps['full'][r.key]) - L(r, ps['answer'][r.key]) for r in rows}
    bys = unit_means(delta)
    fx = boot(bys, False, 3000, 4); rn = boot(bys, True, 3000, 5)
    print(f"full-minus-reply {NAMES[m]}: {fmean(delta.values()):+.3f} fixed [{ci(fx)[0]:+.3f},{ci(fx)[1]:+.3f}] random [{ci(rn)[0]:+.3f},{ci(rn)[1]:+.3f}] SE ratio {pstdev(rn)/pstdev(fx):.2f}")
    # full minus qa SE ratio collected as well
gr = []
ms = list(d['pairs']['preds'])
for a, b in combinations(ms, 2):
    pa, pb = d['pairs']['preds'][a]['full'], d['pairs']['preds'][b]['full']
    delta = {r.key: L(r, pa[r.key]) - L(r, pb[r.key]) for r in rows}
    bys = unit_means(delta)
    fx = boot(bys, False, 2000, 6); rn = boot(bys, True, 2000, 7)
    gr.append(pstdev(rn)/pstdev(fx))
gr.sort()
print("model-gap (full) SE ratios:", [round(x,2) for x in gr], "median", round((gr[2]+gr[3])/2,2))
# full-minus-qa SE ratios
q = []
for m, delta in res.items():
    bys = unit_means(delta)
    fx = boot(bys, False, 3000, 8); rn = boot(bys, True, 3000, 9)
    q.append((NAMES[m], round(pstdev(rn)/pstdev(fx),2)))
print("full-minus-qa SE ratios:", q)
