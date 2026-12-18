"""SE of model-minus-reference gaps, and the detectable gap for the proposed plan of 3 tests per model."""
import sys
sys.path.insert(0, sys.argv[1])
from statistics import NormalDist
import numpy as np
import grade
from sload import load
from stats1 import item_losses, boot_draws
from stats2 import prior_lo
d = load(); z = NormalDist().inv_cdf
for task, v in d.items():
    rows = v['rows']; K = len(rows[0].options); pri = prior_lo(rows)
    U = np.array([grade.loss([1/K]*K, r.counts) for r in rows]); P = np.array([grade.loss(pri[r.key], r.counts) for r in rows])
    su, sp = [], []
    for m, ps in v['preds'].items():
        L = item_losses(rows, ps['full'])
        su.append(boot_draws(rows, L-U).std()); sp.append(boot_draws(rows, L-P).std())
    for k, lab in ((1, 'one test'), (60, '60 tests (20 models x 3)'), (190, '190 pairs')):
        f = z(1-.05/(2*k)) + z(.8)
        print(f"{task} {lab}: vs uniform {f*np.median(su):.3f}  vs prior {f*np.median(sp):.3f}")
