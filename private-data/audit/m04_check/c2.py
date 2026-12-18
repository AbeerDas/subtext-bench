"""Aggregates only: CSC Part 2 size and within-writer correlation of paired gaps."""
import sys
sys.path.insert(0, sys.argv[1])
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import numpy as np
import public_csc as pc
from sload import load
from stats1 import item_losses, boot_draws
with (Path.home()/'Downloads/data_part2.csv').open(encoding='utf-8-sig', newline='') as f:
    resp, nev = pc.read_groups(f)
w = Counter(r.writer for r in resp); wr = Counter((r.writer, r.role) for r in resp)
print(f"Part 2 replies {len(resp)} writers {len(w)} contexts {len({r.context_id for r in resp})} distinct context texts {len({r.context for r in resp})}")
print(f"replies per writer min {min(w.values())} median {int(np.median(list(w.values())))} max {max(w.values())}; per writer-role min {min(wr.values())} median {int(np.median(list(wr.values())))}")
print(f"writers with >=10 replies {sum(v>=10 for v in w.values())}, >=5 per role {sum(1 for wtr in w if wr[wtr,'best_friend']>=5 and wr[wtr,'colleague']>=5)}")
d = load(); rows = d['csc']['rows']; tp = {m: ps['full'] for m, ps in d['csc']['preds'].items()}
units = defaultdict(list)
for i, r in enumerate(rows): units[r.unit].append(i)
U = list(units.values())
cors = []
for a, b in combinations(tp, 2):
    dv = item_losses(rows, tp[a]) - item_losses(rows, tp[b])
    x = np.array([dv[u[0]] for u in U]); y = np.array([dv[u[1]] for u in U])
    cors.append(np.corrcoef(x, y)[0, 1])
cors = np.array(cors)
print(f"within-writer corr of paired gap: median {np.median(cors):+.3f} min {cors.min():+.3f} max {cors.max():+.3f}")
for rho in (0, np.median(cors), cors.max()):
    r_ = max(rho, 0)
    print(f"  rho {rho:+.2f}: SE ratio at 10 per writer {np.sqrt(2*(1+9*r_)/(10*(1+r_))):.2f}")
