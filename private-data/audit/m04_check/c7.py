"""CSC: situation-text clustering and what it does to the gain from 10 replies per writer. Aggregates only."""
import sys
sys.path.insert(0, sys.argv[1])
from collections import Counter
from itertools import combinations
from pathlib import Path
import numpy as np
import public_csc as pc
from study_cases import stamp
from sload import load
from stats1 import item_losses
with (Path.home()/'Downloads/data_part2.csv').open(encoding='utf-8-sig', newline='') as f:
    resp, _ = pc.read_groups(f)
txt = {stamp([r.writer, r.context_id]): r.context for r in resp}
d = load(); rows = d['csc']['rows']
t = [txt[r.key] for r in rows]; T = sorted(set(t)); ti = np.array([T.index(x) for x in t])
print('pilot context ids', len({r.context_id for r in resp if stamp([r.writer, r.context_id]) in {x.key for x in rows}}), 'of', len({r.context_id for r in resp}), '| texts', len(T), 'of', len({r.context for r in resp}))
N = len(rows); m_now = sum(c*c for c in Counter(t).values())/N
full = Counter(r.context for r in resp); m_full = sum(c*c for c in full.values())/sum(full.values())*1280/len(resp)
rng = np.random.default_rng(2); tp = {m: ps['full'] for m, ps in d['csc']['preds'].items()}
out = []
for a, b in combinations(tp, 2):
    dv = item_losses(rows, tp[a]) - item_losses(rows, tp[b])
    iid = dv.var(ddof=1)/N
    tb = []
    for _ in range(3000):
        w = np.bincount(rng.integers(0, len(T), len(T)), minlength=len(T))[ti]
        tb.append((w*dv).sum()/w.sum())
    de = np.var(tb)/iid; tau = max((de-1)/(m_now-1), 0)
    de_new = 1 + tau*(m_full-1)
    out.append((de, tau, np.sqrt((de_new/1280)/(de/N)), np.sqrt((1/1280)/(1/N))))
o = np.array(out)
print(f"avg rows per text now {m_now:.1f}, at 10 per writer ~{m_full:.1f}")
print(f"design effect now median {np.median(o[:,0]):.2f}; text ICC median {np.median(o[:,1]):.3f} max {o[:,1].max():.3f}")
print(f"SE ratio at 10 per writer counting text clustering: median {np.median(o[:,2]):.2f} range {o[:,2].min():.2f}-{o[:,2].max():.2f} (ignoring it {o[0,3]:.2f})")
