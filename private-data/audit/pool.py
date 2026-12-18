import sys, os
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
from collections import Counter
from itertools import combinations
import circa_pairs as cp, circa_task as ct, contrast as cx
from circa_baseline import tokenize
from public_circa import iter_circa
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
with open(TSV, encoding="utf-8-sig", newline="") as f:
    rows, panels = zip(*iter_circa(f))
ids = [r["id"].strip() for r in rows]; comp = cp.components(rows); ans = [tokenize(r["answer-Y"]) for r in rows]
dev = {x.case_id.removeprefix("circa-") for s in ("smoke", "pairs") for x in ct.load_items(TSV, s)}
dq = {comp[k] for k, c in enumerate(ids) if c in dev}; da = {ans[k] for k, c in enumerate(ids) if c in dev}
cand = []
for (s, _), idx in cp.pool(rows).items():
    for i, j in combinations(sorted(idx, key=ids.__getitem__), 2):
        if comp[i] == comp[j] or not ans[i] or comp[i] in dq or comp[j] in dq or ans[i] in da:
            continue
        a, b = cx.screen(ids[i], panels[i]), cx.screen(ids[j], panels[j])
        if a and b and a != b:
            cand.append((i, j))
def hm(i):
    held = [panels[i][k] for k in cx.vote_order(ids[i])[2:]]
    l, n = Counter(held).most_common(1)[0]
    return l if n >= 2 else None
conf = [(i, j) for i, j in cand if {hm(i), hm(j)} == {"Yes", "No"}]
rws = {k for p in cand for k in p}
print(f"Shift candidates fully independent of development and primary rows: {len(cand)}; confirmed {len(conf)}; "
      f"distinct rows {len(rws)}; distinct replies {len({ans[i] for i, _ in cand})}; distinct question families {len({comp[k] for k in rws})}")
