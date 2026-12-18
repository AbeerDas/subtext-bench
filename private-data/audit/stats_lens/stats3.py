"""Softened CEI separability; annotator clustering on CEI; vote-noise share. Aggregates only."""
import math
from collections import defaultdict
from itertools import combinations
import numpy as np
import grade
from sload import load, NAMES

d = load()
rows = d['cei']['rows']; preds = {m: ps['full'] for m, ps in d['cei']['preds'].items()}
ms = list(preds)
U = np.full(8, 1/8)

def brier_votes(p, votes):   # votes: list of label indices
    p = np.asarray(p)
    return float(np.mean([1 + (p**2).sum() - 2*p[v] for v in votes]))

# ---------- vote lists per row by annotator position (column order within subtype) ----------
import csv, hashlib, json
from pathlib import Path
from study_cases import EMOTIONS, stamp
W = Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
colvotes = {}
for kind in sorted({r.group for r in rows}):
    with (W/'cei'/f'data_{kind}.csv').open(encoding='utf-8-sig', newline='') as f:
        rd = list(csv.DictReader(f, strict=True))
    cols = [k for k in rd[0] if k and k.startswith('sl_plutchik_primary_')]
    assert len(cols) == 3
    for row in rd:
        colvotes[stamp([kind, row['id']])] = [EMOTIONS.index(row[c]) for c in cols]
assert all(tuple(colvotes[r.key].count(i) for i in range(8)) == r.counts for r in rows)

# ---------- softened (one shared weight, fitted on other four subtypes) ----------
shared = [r for r in rows if all(preds[m][r.key] is not None for m in ms)]
soft = {m: {} for m in ms}
for kind in sorted({r.group for r in shared}):
    train = [(r, preds[m][r.key]) for m in ms for r in shared if r.group != kind]
    num = den = 0.
    for r, p in train:
        for j, c in enumerate(r.counts):
            dd = p[j] - 1/8; num += dd*(c/3 - 1/8); den += dd*dd
    w = min(1, max(0, num/den))
    for m in ms:
        for r in shared:
            if r.group == kind:
                soft[m][r.key] = list(U + w*(np.array(preds[m][r.key]) - U))
def strat_boot(rowsub, vec, draws=4000, seed=7):
    groups = defaultdict(list)
    for i, r in enumerate(rowsub): groups[r.group].append(i)
    rng = np.random.default_rng(seed); out = np.zeros(draws)
    for g, idx in groups.items():
        v = vec[idx]; out += v[rng.integers(0, len(v), (draws, len(v)))].sum(1)
    return out/len(rowsub)
sc = {m: np.mean([grade.loss(soft[m][r.key], r.counts) for r in shared]) for m in ms}
print("softened one-weight scores (290 shared):", {NAMES[m]: round(v,4) for m, v in sc.items()})
sep = 0; widths = []
for a, b in combinations(ms, 2):
    dv = np.array([grade.loss(soft[a][r.key], r.counts) - grade.loss(soft[b][r.key], r.counts) for r in shared])
    bd = strat_boot(shared, dv); lo, hi = np.percentile(bd, [2.5, 97.5]); widths.append(hi-lo)
    sep += lo > 0 or hi < 0
print(f"softened: separable {sep}/15, median CI half-width {np.median(widths)/2:.4f}, smallest |gap| {min(abs(sc[a]-sc[b]) for a,b in combinations(ms,2)):.4f}")

# ---------- annotator jackknife: drop one reader column in one subtype ----------
def scores_with(dropspec=None, resample=None):
    out = {}
    for m in ms:
        vals = []
        for r in rows:
            votes = colvotes[r.key]
            if dropspec and r.group == dropspec[0]:
                votes = [v for j, v in enumerate(votes) if j != dropspec[1]]
            if resample:
                votes = [votes[j] for j in resample[r.group]]
            p = preds[m][r.key]
            vals.append(2.0 if p is None else brier_votes(p, votes))
        out[m] = np.mean(vals)
    return out
base = scores_with()
def order(s): return tuple(sorted(s, key=s.get))
changes = 0; topchanges = 0; maxshift = 0
for kind in sorted({r.group for r in rows}):
    for j in range(3):
        s = scores_with((kind, j))
        changes += order(s) != order(base); topchanges += order(s)[0] != order(base)[0]
        maxshift = max(maxshift, max(abs(s[m]-base[m]) for m in ms))
print(f"annotator jackknife (15 drops): ranking changed in {changes}/15, top model changed in {topchanges}/15, max score shift {maxshift:.4f}")

# ---------- two-stage bootstrap: scenarios within subtype AND the 3 reader columns within subtype ----------
rng = np.random.default_rng(11)
kinds = sorted({r.group for r in rows})
byk = defaultdict(list)
for r in rows: byk[r.group].append(r)
# per-row per-column loss arrays
L = {m: {r.key: np.array([2.0]*3 if preds[m][r.key] is None else [brier_votes(preds[m][r.key], [v]) for v in colvotes[r.key]]) for r in rows} for m in ms}
def boot(two_stage, draws=3000):
    res = {pair: [] for pair in combinations(ms, 2)}
    for _ in range(draws):
        tot = {m: 0. for m in ms}
        for k in kinds:
            rs = byk[k]; pick = rng.integers(0, len(rs), len(rs))
            cols = rng.integers(0, 3, 3) if two_stage else np.arange(3)
            for m in ms:
                tot[m] += sum(L[m][rs[i].key][cols].mean() for i in pick)
        for a, b in res: res[(a, b)].append((tot[a]-tot[b])/len(rows))
    return {k: np.array(v) for k, v in res.items()}
b1 = boot(False); b2 = boot(True)
ratio = np.median([b2[k].std()/b1[k].std() for k in b1])
s1 = sum((np.percentile(v, 2.5) > 0) or (np.percentile(v, 97.5) < 0) for v in b1.values())
s2 = sum((np.percentile(v, 2.5) > 0) or (np.percentile(v, 97.5) < 0) for v in b2.values())
print(f"paired-gap SE, readers resampled too / scenarios only: median ratio {ratio:.2f}; separable {s1}/15 -> {s2}/15")

# ---------- vote-sampling share of paired-difference variance (all tasks) ----------
for task in ('pairs', 'cei', 'csc', 'contrast'):
    trows = d[task]['rows']; tp = {m: ps['full'] for m, ps in d[task]['preds'].items()}
    shares, tots, noises = [], [], []
    for a, b in combinations(tp, 2):
        dv, nv = [], []
        for r in trows:
            p, q = tp[a][r.key], tp[b][r.key]
            if p is None or q is None: continue
            n = sum(r.counts); diff = np.array(p) - np.array(q)
            dv.append(grade.loss(p, r.counts) - grade.loss(q, r.counts))
            # per-vote values of (p-q)[v]; unbiased variance of its mean is s^2/n
            vals = np.repeat(diff, r.counts)
            nv.append(4*vals.var(ddof=1)/n)
        tot = np.var(dv, ddof=1); noise = np.mean(nv)
        shares.append(noise/tot); tots.append(tot); noises.append(noise)
    med = float(np.median(shares))
    n0 = sum(trows[0].counts)
    # projected SE multiplier if each item had 10 votes, or twice the items
    def se_mult(votes=n0, items=1.0):
        return math.sqrt((1-med) + med*n0/votes)/math.sqrt(items)
    print(f"{task}: votes/item {n0}; vote-sampling share of item-level paired-difference variance median {med:.0%} "
          f"(range {min(shares):.0%}-{max(shares):.0%}); SE x{se_mult(10):.2f} with 10 votes/item, x{se_mult(items=2):.2f} with 2x items, x{se_mult(votes=2*n0):.2f} with 2x votes")
