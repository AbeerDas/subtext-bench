"""stats4 projection redone with noise per model (so pairs sharing a model share noise), and with true spread net of noise."""
import numpy as np
from itertools import combinations
from math import erfc, sqrt
sf2 = np.vectorize(lambda x: erfc(x/sqrt(2)))
rng = np.random.default_rng(7)
P = dict(pairs=(.0305, .052), cei=(.0155, .042), csc=(.0234, .056), contrast=(.0361, .078))
I, J = np.triu_indices(20, 1)
def holm(p):
    p = np.sort(p); m = len(p); k = 0
    for i, x in enumerate(p):
        if x <= .05/(m-i): k += 1
        else: break
    return k
for task, (se, sd) in P.items():
    sd_true = np.sqrt(max(sd**2 - se**2/2, 0))
    for label, s in (("SD x0.5", sd/2), ("SD x2", sd*2)):
        hk, un = [], []
        for _ in range(1500):
            true = rng.normal(0, s, 20)
            obs = true + rng.normal(0, se/np.sqrt(2), 20)
            est = obs[I] - obs[J]
            p = sf2(np.abs(est)/se)
            hk.append(holm(p)); un.append((p < .05).sum())
        print(f"{task} {label} {s:.3f}: Holm-separable {np.mean(hk):.0f}/190 ({np.mean(hk)/190:.0%}), unadjusted {np.mean(un):.0f}")
