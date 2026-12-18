"""Situation clustering on CSC, settings as random on Circa, rank probabilities, 20-model projection."""
import csv, math
from collections import defaultdict, Counter
from itertools import combinations
from pathlib import Path
from statistics import NormalDist
import numpy as np
import grade, public_csc as pc
from study_cases import stamp
from sload import load, NAMES
from stats1 import item_losses

d = load()
rng = np.random.default_rng(5)

# ---- CSC: writers crossed with situations ----
rows = d['csc']['rows']; tp = {m: ps['full'] for m, ps in d['csc']['preds'].items()}
with (Path.home()/'Downloads/data_part2.csv').open(encoding='utf-8-sig', newline='') as f:
    resp, nev = pc.read_groups(f)
ctx = {stamp([r.writer, r.context_id]): r.context_id for r in resp}
wri = {stamp([r.writer, r.context_id]): r.writer for r in resp}
cid = [ctx[r.key] for r in rows]; wid = [wri[r.key] for r in rows]
cs = Counter(cid)
print(f"CSC: {len(set(wid))} writers, {len(cs)} situations, rows per situation min {min(cs.values())} median {int(np.median(list(cs.values())))} max {max(cs.values())}; evaluators {nev} (separate 4 per writer)")
W_ = sorted(set(wid)); C_ = sorted(set(cid))
wi = np.array([W_.index(w) for w in wid]); ci = np.array([C_.index(c) for c in cid])
def se_three(dv, draws=3000):
    out = {'writer': [], 'situation': [], 'both': []}
    for _ in range(draws):
        ww = np.bincount(rng.integers(0, len(W_), len(W_)), minlength=len(W_))
        cc = np.bincount(rng.integers(0, len(C_), len(C_)), minlength=len(C_))
        for k, wt in (('writer', ww[wi]), ('situation', cc[ci]), ('both', ww[wi]*cc[ci])):
            out[k].append((wt*dv).sum()/wt.sum() if wt.sum() else np.nan)
    return {k: np.nanstd(v) for k, v in out.items()}, {k: (np.nanpercentile(v,2.5), np.nanpercentile(v,97.5)) for k, v in out.items()}
rat_s, rat_b = [], []; sep = Counter()
for a, b in combinations(tp, 2):
    dv = item_losses(rows, tp[a]) - item_losses(rows, tp[b])
    se, ci_ = se_three(dv)
    rat_s.append(se['situation']/se['writer']); rat_b.append(se['both']/se['writer'])
    for k, (lo, hi) in ci_.items(): sep[k] += lo > 0 or hi < 0
print(f"CSC paired-gap SE ratio vs writer-only bootstrap: situation-cluster median {np.median(rat_s):.2f}, two-way median {np.median(rat_b):.2f}; separable of 6: {dict(sep)}")
# full-minus-reply delta too
for m in tp:
    dv = item_losses(rows, d['csc']['preds'][m]['full']) - item_losses(rows, d['csc']['preds'][m]['answer'])
    se, ci_ = se_three(dv, 2000)
    print(f"   CSC full-minus-reply {NAMES[m]}: mean {dv.mean():+.3f} writer CI [{ci_['writer'][0]:+.3f},{ci_['writer'][1]:+.3f}] two-way CI [{ci_['both'][0]:+.3f},{ci_['both'][1]:+.3f}]")

# ---- Circa pairs: settings as fixed strata vs random ----
rows = d['pairs']['rows']
units = grade.parts(rows, lambda r: r.unit)
pos = {r.key: i for i, r in enumerate(rows)}
setting_units = defaultdict(list)
for u, blk in units.items(): setting_units[blk[0].group].append([pos[r.key] for r in blk])
S_ = sorted(setting_units)
def two(dv, random_settings, draws=3000):
    vals = []
    for _ in range(draws):
        picks = rng.integers(0, len(S_), len(S_)) if random_settings else np.arange(len(S_))
        tot = 0; n = 0
        for s in picks:
            us = setting_units[S_[s]]
            for k in rng.integers(0, len(us), len(us)):
                tot += dv[us[k]].mean(); n += 1
        vals.append(tot/n)
    return np.array(vals)
for m, ps in d['pairs']['preds'].items():
    dv = item_losses(rows, ps['full']) - item_losses(rows, ps['answer'])
    a, b = two(dv, False), two(dv, True)
    print(f"Circa full-minus-reply {NAMES[m]}: strata CI [{np.percentile(a,2.5):+.3f},{np.percentile(a,97.5):+.3f}] random-settings CI [{np.percentile(b,2.5):+.3f},{np.percentile(b,97.5):+.3f}] SE ratio {b.std()/a.std():.2f}")
ratios = []
for x, y in combinations(d['pairs']['preds'], 2):
    dv = item_losses(rows, d['pairs']['preds'][x]['full']) - item_losses(rows, d['pairs']['preds'][y]['full'])
    a, b = two(dv, False, 1500), two(dv, True, 1500); ratios.append(b.std()/a.std())
print(f"Circa model-gap SE ratio random/fixed settings: median {np.median(ratios):.2f} range {min(ratios):.2f}-{max(ratios):.2f}")
# question-plus-reply vs full ("adding the setting helped only two")
for m, ps in d['pairs']['preds'].items():
    dv = item_losses(rows, ps['full']) - item_losses(rows, ps['qa'])
    a = two(dv, False)
    print(f"   Circa full-minus-question+reply {NAMES[m]}: {dv.mean():+.3f} CI [{np.percentile(a,2.5):+.3f},{np.percentile(a,97.5):+.3f}]")

# ---- rank probabilities ----
def strat_units(task):
    rows = d[task]['rows']; units = grade.parts(rows, lambda r: r.unit); pos = {r.key: i for i, r in enumerate(rows)}
    strat = defaultdict(list)
    for u, blk in units.items(): strat[tuple(sorted({r.group for r in blk}))].append([pos[r.key] for r in blk])
    return rows, strat
for task in ('pairs', 'cei', 'csc', 'contrast'):
    rows, strat = strat_units(task); ms = list(d[task]['preds'])
    L = np.array([item_losses(rows, d[task]['preds'][m]['full']) for m in ms])
    U = [(s, np.array([L[:, idx].mean(1) for idx in us])) for s, us in strat.items()]  # units x models
    nunits = sum(len(us) for _, us in strat.items())
    firsts = Counter(); ranks = defaultdict(list)
    for _ in range(4000):
        tot = sum(arr[rng.integers(0, len(arr), len(arr))].sum(0) for _, arr in U) / nunits
        o = np.argsort(tot); firsts[ms[o[0]]] += 1
        for r_, mi in enumerate(o): ranks[ms[mi]].append(r_+1)
    print(f"{task}: P(best) " + ', '.join(f"{NAMES[m]} {firsts[m]/4000:.0%}" for m in ms) +
          " | 95% rank ranges " + ', '.join(f"{NAMES[m]} {int(np.percentile(ranks[m],2.5))}-{int(np.percentile(ranks[m],97.5))}" for m in ms))

# ---- projection: 20 models with today's spread and today's paired SE ----
z = NormalDist().inv_cdf
for task, spread_models in (('pairs', None), ('cei', None), ('csc', None), ('contrast', None)):
    rows = d[task]['rows']; ms = list(d[task]['preds'])
    sc = np.array([item_losses(rows, d[task]['preds'][m]['full']).mean() for m in ms])
    sd_models = sc.std(ddof=1)
    se = {'pairs': .0305, 'cei': .0155, 'csc': .0234, 'contrast': .0361}[task]
    sims = []
    for _ in range(2000):
        true = rng.normal(0, sd_models, 20)
        obs_p = []
        for a, b in combinations(range(20), 2):
            est = true[a]-true[b] + rng.normal(0, se)
            obs_p.append(2*(1-NormalDist().cdf(abs(est)/se)))
        obs_p.sort(); k = 0
        for i, p in enumerate(obs_p):
            if p <= .05/(190-i): k += 1
            else: break
        unadj = sum(p < .05 for p in obs_p)
        sims.append((k, unadj))
    sims = np.array(sims)
    print(f"{task}: today's model SD {sd_models:.3f}, paired SE {se}; with 20 such models, Holm-separable pairs ~{sims[:,0].mean():.0f}/190 ({sims[:,0].mean()/190:.0%}), unadjusted ~{sims[:,1].mean():.0f}/190")
