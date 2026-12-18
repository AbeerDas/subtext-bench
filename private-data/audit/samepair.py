import sys, os
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
from collections import Counter, defaultdict
from itertools import combinations
import circa_pairs as cp
from circa_baseline import tokenize
from public_circa import iter_circa
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
with open(TSV, encoding="utf-8-sig", newline="") as f:
    rows, panels = zip(*iter_circa(f))
comp = cp.components(rows)
def dev(i):
    p = panels[i]
    if len(p) != 5: return None
    m, n = Counter(p).most_common(1)[0]
    d = [k for k, v in enumerate(p) if v != m]
    return d[0] if n == 4 else None
# Same setting + same reply, different question families (the population pairs are drawn from)
same = tot = 0
for (s, a), idx in cp.pool(rows).items():
    for i, j in combinations(idx, 2):
        if comp[i] == comp[j]: continue
        a1, b1 = dev(i), dev(j)
        if a1 is None or b1 is None: continue
        tot += 1; same += a1 == b1
print(f"Same-reply pairs across question families, both with one dissent: same position {same}/{tot} ({same/max(tot,1):.1%}); chance about 20.3%")
