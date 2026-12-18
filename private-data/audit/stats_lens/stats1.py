"""Noise floors, paired gap separability, minimum detectable differences. Aggregates only."""
import math
from collections import Counter, defaultdict
from itertools import combinations
from statistics import fmean, pstdev, stdev, NormalDist
from random import Random
import numpy as np
import grade
from sload import load, NAMES

d = load()

def item_losses(rows, ps, invalid=2.0):
    out = []
    for r in rows:
        p = ps[r.key]
        out.append(invalid if p is None else grade.loss(p, r.counts))
    return np.array(out)

def strata_index(rows):
    units = grade.parts(rows, lambda r: r.unit)
    keys = list(units)
    strat = defaultdict(list)
    for u in keys:
        strat[tuple(sorted({r.group for r in units[u]}))].append(u)
    pos = {r.key: i for i, r in enumerate(rows)}
    unit_rows = {u: [pos[r.key] for r in units[u]] for u in keys}
    return strat, unit_rows, len(keys)

def boot_draws(rows, vec, draws=4000, seed=42):
    strat, unit_rows, nunits = strata_index(rows)
    rng = np.random.default_rng(seed)
    out = np.zeros(draws)
    for s, us in strat.items():
        um = np.array([vec[unit_rows[u]].mean() for u in us])
        idx = rng.integers(0, len(um), size=(draws, len(um)))
        out += um[idx].sum(1)
    return out / nunits

def main():
  for task, v in d.items():
      rows = v['rows']; preds = v['preds']
      n = [sum(r.counts) for r in rows]
      insample = fmean(1 - sum((c/sum(r.counts))**2 for c in r.counts) for r in rows)
      unbiased = fmean(1 - sum(c*(c-1) for c in r.counts)/(sum(r.counts)*(sum(r.counts)-1)) for r in rows)
      K = len(rows[0].options)
      uni = 1 - 1/K
      scores = {m: item_losses(rows, ps['full']).mean() for m, ps in preds.items()}
      best = min(scores.values())
      print(f"\n=== {task}: rows={len(rows)} votes/row={dict(Counter(n))} K={K}")
      print(f"uniform={uni:.3f}  oracle floor (unbiased, true item shares)={unbiased:.3f}  in-sample shares={insample:.3f}")
      print("models full:", {NAMES[m]: round(s,3) for m,s in scores.items()})
      print(f"best model captures {(uni-best)/(uni-unbiased):.1%} of uniform-to-floor range")
      # paired gaps
      ms = list(preds)
      sds, ses, sep, res = [], [], 0, []
      strat, unit_rows, nunits = strata_index(rows)
      for a, b in combinations(ms, 2):
          dv = item_losses(rows, preds[a]['full']) - item_losses(rows, preds[b]['full'])
          um = np.array([dv[unit_rows[u]].mean() for us in strat.values() for u in us])
          bd = boot_draws(rows, dv)
          lo, hi = np.percentile(bd, [2.5, 97.5])
          p = 2*min((bd<=0).mean(), (bd>=0).mean())
          sds.append(um.std(ddof=1)); ses.append(bd.std())
          sep += (lo > 0 or hi < 0)
          res.append((abs(dv.mean()), p, f"{NAMES[a]} - {NAMES[b]}", round(dv.mean(),4), round(lo,4), round(hi,4)))
      # Holm over this task's pairs
      res.sort(key=lambda x: x[1])
      m = len(res); holm = 0
      for i, r in enumerate(res):
          if r[1] <= .05/(m-i): holm += 1
          else: break
      print(f"pairs={m} separable(95% CI excl 0)={sep}  Holm-separable={holm}")
      for r in sorted(res, key=lambda x: -x[0]):
          print("   ", r[2], r[3], [r[4], r[5]], 'p~%.4f' % r[1])
      medse = float(np.median(ses)); medsd = float(np.median(sds))
      z = NormalDist().inv_cdf
      for label, k in (("one comparison", 1), ("20 models vs one reference (19)", 19), ("all pairs of 20 (190)", 190), ("all pairs of 15 (105)", 105)):
          mdd = (z(1-.05/(2*k)) + z(.8)) * medse
          print(f"   MDD80 {label}: {mdd:.3f}  (median boot SE {medse:.4f}, unit SD {medsd:.3f}, units {nunits})")

if __name__=='__main__':
    main()
