"""Winner simulation as in stats7, plus how far a wrong winner sits from the true best, and sensitivity to spread."""
import numpy as np
from itertools import combinations
from statistics import NormalDist
rng = np.random.default_rng(11)
# absolute SE, cross-model item-loss correlation, today's model SD (from stats7 / stats4 output)
P = dict(pairs=(.0305, .60, .052), cei=(.0156, .51, .042), csc=(.0253, .56, .056), contrast=(.0337, .59, .078))
bars = dict(pairs=.063, cei=.020, csc=.016, contrast=.074)
for task, (se, rho, sd) in P.items():
    for scale in (1.0, 0.5):
        wrong, reg, bias, within_bar = [], [], [], []
        for _ in range(20000):
            true = rng.normal(0, sd*scale, 20)
            obs = true + rng.normal(0, se*np.sqrt(rho)) + rng.normal(0, se*np.sqrt(1-rho), 20)
            k = obs.argmin(); w = k != true.argmin()
            wrong.append(w); bias.append(true[k]-obs[k])
            if w: reg.append(true[k]-true.min())
        reg = np.array(reg)
        print(f"{task} spread x{scale}: wrong winner {np.mean(wrong):.0%}, optimism {np.mean(bias):.3f}; when wrong, true gap to best median {np.median(reg):.3f}, 90th pct {np.percentile(reg,90):.3f}, share of wrong winners beyond the 10% bar {np.mean(reg>bars[task]):.0%}")
