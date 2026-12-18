import sys, os
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
from collections import Counter
from itertools import combinations
import circa_pairs as cp, circa_task as ct, contrast as cx
from circa_baseline import tokenize
from public_circa import iter_circa
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
HEDGE = {"Probably yes / sometimes yes", "Probably no", "Conditional yes", "In the middle", "Unsure"}
with open(TSV, encoding="utf-8-sig", newline="") as f:
    rows, panels = zip(*iter_circa(f))
ids = [r["id"].strip() for r in rows]; comp = cp.components(rows); ans = [tokenize(r["answer-Y"]) for r in rows]
dev = {x.case_id.removeprefix("circa-") for s in ("smoke", "pairs") for x in ct.load_items(TSV, s)}
sel = cx.select(rows, panels, dev)
used = dev | {ids[k] for _, i, j in sel for k in (i, j)}
uq = {comp[k] for k, c in enumerate(ids) if c in used}; ua = {ans[k] for k, c in enumerate(ids) if c in used}
def scr(i):
    p = panels[i]
    if len(p) != 5: return None
    a, b = cx.vote_order(ids[i])[:2]
    if p[a] != p[b]: return None
    return "hedge" if p[a] in HEDGE else ("clear" if p[a] in ("Yes", "No") else None)
cand = []
for (s, _), idx in cp.pool(rows).items():
    for i, j in combinations(sorted(idx, key=ids.__getitem__), 2):
        if comp[i] == comp[j] or not ans[i] or comp[i] in uq or comp[j] in uq or ans[i] in ua:
            continue
        a, b = scr(i), scr(j)
        if a and b and a != b:
            cand.append((cp.digest(["hedge", ids[i], ids[j]]), i, j))
taken = 0; q = set(); an = set()
for _, i, j in sorted(cand):
    if comp[i] in q or comp[j] in q or ans[i] in an: continue
    q |= {comp[i], comp[j]}; an.add(ans[i]); taken += 1
print(f"Unused same-reply pairs where one row screens hedged and the other clear: {len(cand)} candidates, {taken} non-overlapping")
