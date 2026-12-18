import sys, os, random
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
from collections import Counter
from itertools import combinations
import circa_pairs as cp, circa_task as ct, contrast as cx
from circa_baseline import tokenize
from public_circa import iter_circa
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
with open(TSV, encoding="utf-8-sig", newline="") as f:
    rows, panels = zip(*iter_circa(f))
ids = [r["id"].strip() for r in rows]
comp = cp.components(rows); ans = [tokenize(r["answer-Y"]) for r in rows]
dev = {x.case_id.removeprefix("circa-") for s in ("smoke", "pairs") for x in ct.load_items(TSV, s)}
dq = {comp[k] for k, c in enumerate(ids) if c in dev}; da = {ans[k] for k, c in enumerate(ids) if c in dev}

def order(ver, cid):
    return sorted(range(5), key=lambda j: cp.digest([ver, cid.strip(), j]))
def screen(ver, i):
    v = panels[i]
    if len(v) != 5: return None
    a, b = order(ver, ids[i])[:2]
    return v[a] if v[a] == v[b] and v[a] in ("Yes", "No") else None
def hm(ver, i):
    held = [panels[i][k] for k in order(ver, ids[i])[2:]]
    l, n = Counter(held).most_common(1)[0]
    return l if n >= 2 else None

def candidates(sver):
    out = []
    for (s, _), idx in cp.pool(rows).items():
        for i, j in combinations(sorted(idx, key=ids.__getitem__), 2):
            if comp[i] == comp[j] or not ans[i] or comp[i] in dq or comp[j] in dq or ans[i] in da:
                continue
            a, b = screen(sver, i), screen(sver, j)
            if a and b and a != b:
                out.append((i, j))
    return out

def greedy(cands, keyfn):
    uq, ua = set(dq), set(da); picked = []
    for i, j in sorted(cands, key=keyfn):
        if comp[i] in uq or comp[j] in uq or ans[i] in ua: continue
        uq.update((comp[i], comp[j])); ua.add(ans[i]); picked.append((i, j))
    return picked

off = candidates("contrast-v1")
base = greedy(off, lambda p: cp.digest(["contrast-v1", ids[p[0]], ids[p[1]]]))
bset = {frozenset(p) for p in base}
print("official screens: candidates", len(off), "greedy picks", len(base))
# Tie order only, screens fixed
sizes, ov = [], []
for k in range(1000):
    pk = greedy(off, lambda p, k=k: cp.digest([f"tie{k}", ids[p[0]], ids[p[1]]]))
    sizes.append(len(pk)); ov.append(len({frozenset(p) for p in pk} & bset))
c = Counter(sizes)
print("tie order only, 1000 orders: sizes", dict(sorted(c.items())), "overlap min/median/max", min(ov), sorted(ov)[500], max(ov))
# Screen and tie both vary (as in seeds.py) but over 200 versions, how often exactly 50 shifts
sz = []
for k in range(200):
    ver = f"contrast-alt{k}"
    cand = candidates(ver)
    pk = greedy(cand, lambda p, ver=ver: cp.digest([ver, ids[p[0]], ids[p[1]]]))
    sz.append(len(pk))
c2 = Counter(sz)
print("screen+tie vary, 200 versions: sizes", dict(sorted(c2.items())), "share exactly 50", c2[50]/200)
# Replies and families in pool vs picks
print("distinct tokenized replies among official picks", len({ans[i] for i, _ in base}))
print("distinct replies in pool", len({ans[i] for i, _ in off}))
