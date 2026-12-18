from collections import Counter
from pathlib import Path
import numpy as np
import public_csc as pc
from study_cases import stamp
from sload import load
from stats1 import item_losses
from itertools import combinations
d = load(); rows = d['csc']['rows']
with (Path.home()/'Downloads/data_part2.csv').open(encoding='utf-8-sig', newline='') as f:
    resp, _ = pc.read_groups(f)
txt = {stamp([r.writer, r.context_id]): r.context for r in resp}
t = [txt[r.key] for r in rows]
c = Counter(t)
print("distinct situation texts among 256:", len(c), "rows per text median", int(np.median(list(c.values()))), "max", max(c.values()))
T = sorted(c); ti = np.array([T.index(x) for x in t])
rng = np.random.default_rng(1)
tp = {m: ps['full'] for m, ps in d['csc']['preds'].items()}
units = {}
for i, r in enumerate(rows): units.setdefault(r.unit, []).append(i)
U = list(units.values())
rat = []
for a, b in combinations(tp, 2):
    dv = item_losses(rows, tp[a]) - item_losses(rows, tp[b])
    wb = [np.mean([dv[U[k]].mean() for k in rng.integers(0, len(U), len(U))]) for _ in range(2000)]
    tb = []
    for _ in range(2000):
        w = np.bincount(rng.integers(0, len(T), len(T)), minlength=len(T))[ti]
        tb.append((w*dv).sum()/w.sum())
    rat.append(np.std(tb)/np.std(wb))
print("SE ratio text-cluster / writer bootstrap, median", round(float(np.median(rat)), 2), "range", round(min(rat), 2), round(max(rat), 2))
