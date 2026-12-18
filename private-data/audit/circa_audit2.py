"""Aggregate-only checks: vote-position structure, shared readers proxy, duplicate-text panel agreement."""
import sys
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
import os
from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from statistics import fmean

import circa_task as ct
from circa_baseline import tokenize
from public_circa import iter_circa

TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
ORDER = ct.ORDER
with open(TSV, encoding="utf-8-sig", newline="") as f:
    rows, panels = zip(*iter_circa(f))
five = [i for i, p in enumerate(panels) if len(p) == 5]

# 1. Chi-square of label by position
tab = [[0] * len(ORDER) for _ in range(5)]
for i in five:
    for k, v in enumerate(panels[i]):
        tab[k][ORDER.index(v)] += 1
col = [sum(tab[k][j] for k in range(5)) for j in range(len(ORDER))]
row = [sum(r) for r in tab]
N = sum(row)
chi = sum((tab[k][j] - row[k] * col[j] / N) ** 2 / (row[k] * col[j] / N)
          for k in range(5) for j in range(len(ORDER)) if col[j])
print(f"Label-by-position chi-square {chi:.1f} on {(5-1)*(len(ORDER)-1)} df, N={N} votes")

# Sorted-order among non-unanimous rows
nonu = [i for i in five if len(set(panels[i])) > 1]
srt = sum(list(panels[i]) == sorted(panels[i]) for i in nonu)
rng = Random(3)
exp = []
for _ in range(20):
    exp.append(sum((lambda p: p == sorted(p))(rng.sample(list(panels[i]), 5)) for i in nonu))
print(f"Non-unanimous five-vote rows already sorted: {srt}/{len(nonu)} ({srt/len(nonu):.1%}); "
      f"if order were random: {fmean(exp):.0f}")

# 2. Shared-reader proxy: same deviant position across rows of the same question family
def deviant(i):
    c = Counter(panels[i]); m, n = c.most_common(1)[0]
    if n < 3:
        return None
    return frozenset(k for k, v in enumerate(panels[i]) if v != m)

fam = defaultdict(list)
for i in five:
    d = deviant(i)
    if d is not None and len(d) == 1:
        fam[rows[i]["context"], rows[i]["question-X"]].append(next(iter(d)))
same = total = 0
for ks in fam.values():
    for a, b in combinations(ks, 2):
        total += 1
        same += a == b
print(f"Within question family, rows with exactly one dissenting vote: dissent at the same position "
      f"{same}/{total} ({same/total:.1%}) vs 20.0% if positions were exchangeable")
# Across families in the same setting (control)
bysetting = defaultdict(list)
for (ctx, q), ks in fam.items():
    bysetting[ctx].extend(ks)
rng = Random(5)
s2 = t2 = 0
for ctx, ks in bysetting.items():
    for _ in range(20000):
        a, b = rng.sample(ks, 2)
        t2 += 1; s2 += a == b
print(f"Random pairs of such rows within the same setting: same position {s2/t2:.1%}")
# Marginal position distribution of single dissent
allk = Counter(k for ks in fam.values() for k in ks)
tk = sum(allk.values())
print("Position of a single dissent across release:", {k: f"{v/tk:.3f}" for k, v in sorted(allk.items())},
      f"-> chance of same position for two independent rows {sum((v/tk)**2 for v in allk.values()):.1%}")

# 3. Exact duplicate texts as an independent-panel retest
key = lambda i: (rows[i]["context"], tokenize(rows[i]["question-X"]), tokenize(rows[i]["answer-Y"]))
groups = defaultdict(list)
for i in five:
    groups[key(i)].append(i)
groups = {k: v for k, v in groups.items() if len(v) > 1}

def brier(p, votes):
    return fmean(sum((p[j] - (ORDER[j] == v)) ** 2 for j in range(len(ORDER))) for v in votes)

def shares(idx, alpha=0.0):
    c = Counter(v for i in idx for v in panels[i])
    n = sum(c.values())
    return [(c[l] + alpha) / (n + alpha * len(ORDER)) for l in ORDER]

for alpha in (0.0, 0.5):
    losses, agree, n = [], 0, 0
    for idx in groups.values():
        for i in idx:
            others = [j for j in idx if j != i]
            p = shares(others, alpha)
            losses.append(brier(p, panels[i]))
            mi = Counter(panels[i]).most_common(1)[0]
            mo = Counter(v for j in others for v in panels[j]).most_common(1)[0]
            n += 1; agree += mi[0] == mo[0]
    print(f"Duplicate-text retest (alpha={alpha}): {len(groups)} groups, {n} rows, "
          f"Brier of other panel's shares {fmean(losses):.3f}, same top label {agree/n:.1%}")
# Same setting+question+answer but within-row leave-one-out human for comparison
from public_circa import peer_loss
print(f"Within-row leave-one-out human on same rows: {fmean(peer_loss(list(panels[i])) for v in groups.values() for i in v):.3f}")
uni = fmean(brier([1/8]*8, panels[i]) for v in groups.values() for i in v)
print(f"Uniform on same rows: {uni:.3f}")
