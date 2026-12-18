import numpy as np, grade, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import stats3 as s3
rows = s3.shared
tot = np.array([sum(r.counts[i] for r in s3.rows) for i in range(8)], float)
P = np.array([grade.loss(list((tot-np.array(r.counts))/(tot-np.array(r.counts)).sum()), r.counts) for r in rows])
print("prior (leave-one-scenario-out) on 290:", round(P.mean(), 4))
for m in s3.ms:
    L = np.array([grade.loss(s3.soft[m][r.key], r.counts) for r in rows])
    bd = s3.strat_boot(rows, L - P); lo, hi = np.percentile(bd, [2.5, 97.5])
    print(f"{s3.NAMES[m]} softened minus prior {(L-P).mean():+.4f} [{lo:+.4f},{hi:+.4f}]")
# like-for-like prior: label shares from the other four subtypes only
from collections import defaultdict
byk = defaultdict(lambda: np.zeros(8))
for r in s3.rows: byk[r.group] += np.array(r.counts)
allc = sum(byk.values())
Q = np.array([grade.loss(list((allc-byk[r.group])/(allc-byk[r.group]).sum()), r.counts) for r in rows])
# within-subtype leave-one-scenario-out prior: same panel's other 59 scenarios
Sw = np.array([grade.loss(list((byk[r.group]-np.array(r.counts))/(byk[r.group]-np.array(r.counts)).sum()), r.counts) for r in rows])
print("prior from other four subtypes on 290:", round(Q.mean(), 4), "| same-subtype other scenarios:", round(Sw.mean(), 4))
for m in s3.ms:
    L = np.array([grade.loss(s3.soft[m][r.key], r.counts) for r in rows])
    bd = s3.strat_boot(rows, L - Q); lo, hi = np.percentile(bd, [2.5, 97.5])
    print(f"{s3.NAMES[m]} softened minus other-subtype prior {(L-Q).mean():+.4f} [{lo:+.4f},{hi:+.4f}]")
