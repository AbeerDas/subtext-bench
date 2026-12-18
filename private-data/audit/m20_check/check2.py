"""Skeptic checks for the reader-noise finding on CEI. Aggregates only."""
import csv, pickle
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import numpy as np
from study_cases import EMOTIONS, stamp

d = pickle.loads(Path(__file__).with_name('fresh_cache.pkl').read_bytes())
W = Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
rows = d['cei']['rows']; preds = {m: ps['full'] for m, ps in d['cei']['preds'].items()}
ms = list(preds); M = len(ms); N = len(rows)
colvotes = {}
for kind in sorted({r.group for r in rows}):
    with (W/'cei'/f'data_{kind}.csv').open(encoding='utf-8-sig', newline='') as f:
        rd = list(csv.DictReader(f, strict=True))
    cols = [k for k in rd[0] if k and k.startswith('sl_plutchik_primary_')]
    for row in rd:
        colvotes[stamp([kind, row['id']])] = [EMOTIONS.index(row[c]) for c in cols]
V = np.array([colvotes[r.key] for r in rows])            # (N,3) vote label per reader column
G = np.array([r.group for r in rows]); kinds = sorted(set(G))
P = np.zeros((M, N, 8)); invalid = np.zeros((M, N), bool)
for a, m in enumerate(ms):
    for i, r in enumerate(rows):
        if preds[m][r.key] is None: invalid[a, i] = True
        else: P[a, i] = preds[m][r.key]
print('invalid rows per model', dict(zip(ms, invalid.sum(1).tolist())))
print('items per subtype', {k: int((G == k).sum()) for k in kinds})

def per_vote_loss(Vm):
    sq = (P**2).sum(2)                                      # (M,N)
    pv = np.take_along_axis(P, np.broadcast_to(Vm[None], (M,) + Vm.shape), 2)  # (M,N,3)
    L = 1 + sq[..., None] - 2*pv
    L[invalid] = 2.0
    return L

def two_stage(L, draws, seed, two):
    rng = np.random.default_rng(seed); out = np.zeros((draws, M))
    idxk = {k: np.where(G == k)[0] for k in kinds}
    for t in range(draws):
        tot = np.zeros(M)
        for k in kinds:
            ii = idxk[k][rng.integers(0, len(idxk[k]), len(idxk[k]))]
            cc = rng.integers(0, 3, 3) if two else np.arange(3)
            tot += L[:, ii][:, :, cc].mean(2).sum(1)
        out[t] = tot/N
    return out

def gap_stats(B):
    sds, sep = [], 0
    for a, b in combinations(range(M), 2):
        g = B[:, a] - B[:, b]; lo, hi = np.percentile(g, [2.5, 97.5])
        sds.append(g.std()); sep += (lo > 0) or (hi < 0)
    return np.array(sds), sep

def anova_ratio(L):
    """Crossed items x readers within subtype: correct var of mean gap vs items-only var."""
    ratios = []
    for a, b in combinations(range(M), 2):
        Dm = L[a] - L[b]; vc = vi = 0.
        for k in kinds:
            X = Dm[G == k]; I, J = X.shape
            rm, cm, gm = X.mean(1), X.mean(0), X.mean()
            msr = J*((rm-gm)**2).sum()/(I-1); msc = I*((cm-gm)**2).sum()/(J-1)
            mse = ((X - rm[:, None] - cm[None] + gm)**2).sum()/((I-1)*(J-1))
            sb = max(0., (msc - mse)/I)
            w = (I/N)**2
            vi += w*msr/(I*J)                       # items-only (readers fixed)
            vc += w*(msr/(I*J) + sb/J)              # plus reader-population variance
        ratios.append(np.sqrt(vc/vi))
    return np.array(ratios)

L = per_vote_loss(V)
B1 = two_stage(L, 3000, 11, False); B2 = two_stage(L, 3000, 12, True)
s1, p1 = gap_stats(B1); s2, p2 = gap_stats(B2)
print(f'real readers: two-stage/items-only SD ratio median {np.median(s2/s1):.2f}, separable {p1}/15 -> {p2}/15')
print(f'real readers: variance-components SD ratio median {np.median(anova_ratio(L)):.2f} (range {anova_ratio(L).min():.2f}-{anova_ratio(L).max():.2f})')

# placebo: shuffle the three votes within every scenario, so no column is a consistent person
rng = np.random.default_rng(5); pr, pa = [], []
for rep in range(8):
    Vp = np.array([rng.permutation(v) for v in V])
    Lp = per_vote_loss(Vp)
    b1 = two_stage(Lp, 800, 100+rep, False); b2 = two_stage(Lp, 800, 200+rep, True)
    pr.append(np.median(gap_stats(b2)[0]/gap_stats(b1)[0])); pa.append(np.median(anova_ratio(Lp)))
print(f'placebo (votes shuffled across columns, 8 shuffles): two-stage SD ratio median {np.median(pr):.2f} (range {min(pr):.2f}-{max(pr):.2f}); variance-components ratio median {np.median(pa):.2f}')

# jackknife detail on raw scores
base = L.mean(2).mean(1)
order = lambda s: tuple(np.argsort(s))
chg = 0; maxabs = 0; maxgap = 0; swaps = []
for k in kinds:
    for j in range(3):
        keep = np.ones((N, 3), bool); keep[G == k, j] = False
        s = np.array([np.mean([L[a, i][keep[i]].mean() for i in range(N)]) for a in range(M)])
        maxabs = max(maxabs, np.abs(s - base).max())
        maxgap = max(maxgap, max(abs((s[a]-s[b]) - (base[a]-base[b])) for a, b in combinations(range(M), 2)))
        if order(s) != order(base):
            chg += 1
            ob, os_ = list(order(base)), list(order(s))
            moved = [(ms[ob[t]], ms[os_[t]]) for t in range(M) if ob[t] != os_[t]]
            swaps.append((k[:12], j, moved))
print('raw base scores', {m: round(float(v), 4) for m, v in zip(ms, base)})
print(f'jackknife: order changed {chg}/15, max |score shift| {maxabs:.4f}, max shift in any pairwise gap {maxgap:.4f}')
for s in swaps: print('  changed:', s)
sb = np.sort(base); print('raw adjacent gaps', np.round(np.diff(sb), 4).tolist(), 'raw spread', round(float(sb[-1]-sb[0]), 4))

# placebo jackknife: drop a random vote per scenario in one subtype
rng = np.random.default_rng(9); pc = []
for rep in range(40):
    c = 0
    for k in kinds:
        for j in range(3):
            keep = np.ones((N, 3), bool)
            idx = np.where(G == k)[0]; keep[idx, rng.integers(0, 3, len(idx))] = False
            s = np.array([np.mean([L[a, i][keep[i]].mean() for i in range(N)]) for a in range(M)])
            c += order(s) != order(base)
    pc.append(c)
print(f'placebo jackknife (random vote dropped per scenario, 40 reps): order changes mean {np.mean(pc):.1f}/15, range {min(pc)}-{max(pc)}')
