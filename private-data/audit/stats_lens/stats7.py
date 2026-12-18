"""Absolute-score SE, winner's curse for a 20-model leaderboard, and other CEI separability bases."""
from itertools import combinations
import numpy as np
import grade
from sload import load, NAMES
from stats1 import item_losses, boot_draws
d = load()
rng = np.random.default_rng(9)
for task in ('pairs', 'cei', 'csc', 'contrast'):
    rows = d[task]['rows']; ms = list(d[task]['preds'])
    Ls = {m: item_losses(rows, d[task]['preds'][m]['full']) for m in ms}
    se_abs = np.median([boot_draws(rows, L, 3000).std() for L in Ls.values()])
    # correlation of item losses across models -> shared item difficulty
    C = np.corrcoef(np.array(list(Ls.values())))
    rho = C[np.triu_indices(len(ms), 1)].mean()
    sd_models = np.std([L.mean() for L in Ls.values()], ddof=1)
    # winner's curse: 20 models, true spread like today, absolute noise with shared item component
    biases, wrong = [], []
    for _ in range(4000):
        true = rng.normal(0, sd_models, 20)
        shared = rng.normal(0, se_abs*np.sqrt(rho))
        noise = rng.normal(0, se_abs*np.sqrt(1-rho), 20)
        obs = true + shared + noise
        k = obs.argmin()
        biases.append(true[k] - obs[k]); wrong.append(k != true.argmin())
    print(f"{task}: absolute SE {se_abs:.4f}, mean cross-model item-loss correlation {rho:.2f}; 20-model leaderboard: "
          f"best observed score optimistic by {np.mean(biases):.3f} on average; observed winner is not the true best {np.mean(wrong):.0%} of the time")
# CEI separability on other bases
rows = d['cei']['rows']; ms = list(d['cei']['preds'])
common = [r for r in rows if all(d['cei']['preds'][m]['full'][r.key] is not None for m in ms)]
for label, rs, inval in (('raw, invalid=2, 300 rows', rows, 2.0), ('raw, invalid=uniform', rows, None), ('raw, 290 common valid rows', common, 2.0)):
    sep = 0
    for a, b in combinations(ms, 2):
        if inval is None:
            La = np.array([grade.loss(d['cei']['preds'][a]['full'][r.key] or [1/8]*8, r.counts) for r in rs])
            Lb = np.array([grade.loss(d['cei']['preds'][b]['full'][r.key] or [1/8]*8, r.counts) for r in rs])
        else:
            La, Lb = item_losses(rs, d['cei']['preds'][a]['full']), item_losses(rs, d['cei']['preds'][b]['full'])
        lo, hi = np.percentile(boot_draws(rs, La - Lb), [2.5, 97.5]); sep += lo > 0 or hi < 0
    print(f"CEI separable pairs of 15, {label}: {sep}")
