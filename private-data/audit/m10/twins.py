"""M10 skeptic: shared-reader proxy on the actual twin pairs, twin group sizes, reply length. Aggregates only."""
import os, sys
from collections import Counter, defaultdict
from itertools import combinations
from statistics import fmean, median
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
from circa_baseline import tokenize
from public_circa import iter_circa
import study_cases as sc
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
with open(TSV, encoding="utf-8-sig", newline="") as f:
    rows, panels = zip(*iter_circa(f))
five = [i for i, p in enumerate(panels) if len(p) == 5]
key = lambda i: (rows[i]["context"], tokenize(rows[i]["question-X"]), tokenize(rows[i]["answer-Y"]))
g = defaultdict(list)
for i in five:
    g[key(i)].append(i)
tw = {k: v for k, v in g.items() if len(v) > 1}
print("twin groups", len(tw), "rows", sum(map(len, tw.values())), "group sizes", Counter(len(v) for v in tw.values()))
def dev(i):
    m, n = Counter(panels[i]).most_common(1)[0]
    return [k for k, v in enumerate(panels[i]) if v != m][0] if n == 4 else None
alld = Counter(d for i in five if (d := dev(i)) is not None); T = sum(alld.values())
chance = sum((v / T) ** 2 for v in alld.values())
same = tot = 0
for v in tw.values():
    for a, b in combinations(v, 2):
        da, db = dev(a), dev(b)
        if da is None or db is None: continue
        tot += 1; same += da == db
print(f"twin pairs both with one dissent: same position {same}/{tot}; chance {chance:.1%}")
# exact same vote sequence (identical ordered panel) among twins vs same multiset
seq = ms = tot2 = 0
for v in tw.values():
    for a, b in combinations(v, 2):
        tot2 += 1; seq += panels[a] == panels[b]; ms += sorted(panels[a]) == sorted(panels[b])
print(f"twin pairs: identical ordered panel {seq}/{tot2}, identical multiset {ms}/{tot2}")
unan = fmean(len(set(panels[i])) == 1 for v in tw.values() for i in v)
print(f"unanimous share: twins {unan:.1%}, all five-vote rows {fmean(len(set(panels[i])) == 1 for i in five):.1%}")
tl = [len(tokenize(rows[i]["answer-Y"])) for v in tw.values() for i in v]
al = [len(tokenize(rows[i]["answer-Y"])) for i in five]
print(f"reply tokens median twins {median(tl)} all {median(al)}; mean twins {fmean(tl):.1f} all {fmean(al):.1f}")
# scored rows: share of scored pairs rows with twins, and their reply length vs scored rows
idx = {rows[i]["id"].strip(): i for i in range(len(rows))}
for task in ("pairs", "contrast"):
    cs = sc.cases(task, TSV)
    ids = [idx[c.key.removeprefix("circa-")] for c in cs]
    tws = [i for i in ids if len(g.get(key(i), [])) > 1 or (len(panels[i]) != 5 and False)]
    print(task, "scored rows", len(ids), "with twin (id-based key)", len(tws),
          "median reply tokens twin-rows", median(len(tokenize(rows[i]["answer-Y"])) for i in tws) if tws else None,
          "all scored", median(len(tokenize(rows[i]["answer-Y"])) for i in ids),
          "other-panel votes per twin-row median", median(5 * (len(g[key(i)]) - 1) for i in tws) if tws else None)
