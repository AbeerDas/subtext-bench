import os, sys, math
from collections import Counter, defaultdict
from itertools import combinations, permutations
from statistics import fmean
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
from circa_baseline import tokenize
from public_circa import iter_circa
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
with open(TSV, encoding="utf-8-sig", newline="") as f:
    rows, panels = zip(*iter_circa(f))
five = [i for i, p in enumerate(panels) if len(p) == 5]
key = lambda i: (rows[i]["context"], tokenize(rows[i]["question-X"]), tokenize(rows[i]["answer-Y"]))
g = defaultdict(list)
for i in five: g[key(i)].append(i)
tw = {k: v for k, v in g.items() if len(v) > 1}
# non-unanimous pairs with same multiset: identical order observed vs expected under random order
obs = 0; exp = 0.0; n = 0
for v in tw.values():
    for a, b in combinations(v, 2):
        if sorted(panels[a]) != sorted(panels[b]) or len(set(panels[a])) == 1: continue
        n += 1; obs += panels[a] == panels[b]
        c = Counter(panels[a]); arrangements = math.factorial(5) / math.prod(math.factorial(x) for x in c.values())
        exp += 1 / arrangements
print(f"twin pairs, same non-unanimous multiset: identical order {obs}/{n}, expected if order random {exp:.1f}")
# Same check on a control: pairs in the same question family (same context+question), different reply
fam = defaultdict(list)
for i in five: fam[rows[i]["context"], tokenize(rows[i]["question-X"])].append(i)
obs2 = n2 = 0; exp2 = 0.0
for k, v in fam.items():
    for a, b in combinations(v, 2):
        if key(a) == key(b): continue
        if sorted(panels[a]) != sorted(panels[b]) or len(set(panels[a])) == 1: continue
        n2 += 1; obs2 += panels[a] == panels[b]
        c = Counter(panels[a]); exp2 += 1 / (math.factorial(5) / math.prod(math.factorial(x) for x in c.values()))
print(f"control, same question different reply, same non-unanimous multiset: identical order {obs2}/{n2}, expected {exp2:.1f}")
