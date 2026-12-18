"""Aggregates only: published losses for every view, exact CEI sample size, per-pair SE spread."""
import sys
sys.path.insert(0, sys.argv[1])
from itertools import combinations
from statistics import NormalDist
import numpy as np
from sload import load, NAMES
from stats1 import item_losses, boot_draws
d = load()
z = NormalDist().inv_cdf
for task, v in d.items():
    rows = v['rows']
    print(task, {NAMES[m]: {vw: round(float(item_losses(rows, ps[vw]).mean()), 3) for vw in ps} for m, ps in v['preds'].items()})
for task, v in d.items():
    rows = v['rows']; ms = list(v['preds'])
    ses = []
    for a, b in combinations(ms, 2):
        dv = item_losses(rows, v['preds'][a]['full']) - item_losses(rows, v['preds'][b]['full'])
        ses.append(boot_draws(rows, dv).std())
    ses = np.array(ses)
    print(f"{task}: paired SE min {ses.min():.4f} median {np.median(ses):.4f} max {ses.max():.4f}")
    if task == 'cei':
        se = float(np.median(ses))
        for gap in (.020, .0199):
            n = 300 * ((z(.975) + z(.8)) * se / gap) ** 2
            print(f"   CEI n to detect {gap} at 80%: {n:.0f} (se {se:.5f})")
        # Holm vs Bonferroni MDD at 190: first step of Holm uses alpha/190, last uses alpha/1
        print("   one-sided-power MDD at 190 Bonferroni", round((z(1-.05/380)+z(.8))*se, 4))
