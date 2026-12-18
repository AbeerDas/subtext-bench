"""M09 skeptic check. Aggregates only."""
import os
from collections import Counter
from statistics import fmean
import grade
from study_cases import cases

TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
rows = cases("contrast", TSV)
K = len(rows[0].options)
print("options", rows[0].options, "K", K, "rows", len(rows), "groups", Counter(r.group for r in rows))
print("votes per row", Counter(sum(r.counts) for r in rows))

def norm(c):
    t = sum(c); return [x / t for x in c]
tot = [sum(c) for c in zip(*(r.counts for r in rows))]
mix = {}
for block in grade.parts(rows, lambda r: r.unit).values():
    m = [a - sum(r.counts[i] for r in block) for i, a in enumerate(tot)]
    for r in block:
        mix[r.key] = norm(m)
print("usual mix loss", round(fmean(grade.primary(r, mix[r.key]) for r in rows), 4))
print("usual mix top labels", Counter(grade.top(mix[r.key]) for r in rows))
print("overall vote share", [round(x / sum(tot), 3) for x in tot])
a = grade.analyze("contrast", rows, {"full": mix}, draws=200)
for g, v in a["by_screen"].items():
    print("usual mix", g, {k: v[k] for k in ("reversals", "both_reversed", "same_majority", "both_stable")})
# majority label distribution on stable pairs and shift pairs
for g in ("shift", "stable"):
    maj = Counter()
    for unit in grade.parts([r for r in rows if r.group == g], lambda r: r.unit).values():
        t = [grade.top(list(r.counts)) if max(r.counts) > sum(r.counts) / 2 else None for r in unit]
        if g == "stable" and t[0] is not None and t[0] == t[1]:
            maj[rows[0].options[t[0]]] += 1
        if g == "shift":
            maj[tuple(sorted(str(x) for x in t))] += 1
    print(g, "majority pattern", dict(maj))
# every constant one-hot-ish forecast: stable count by chosen top
for j in range(K):
    p = [0.05 / (K - 1)] * K; p[j] = 0.95
    c = grade.analyze("contrast", rows, {"full": {r.key: p for r in rows}}, draws=50)
    print("constant top", rows[0].options[j], "flips", c["by_screen"]["shift"]["both_reversed"], "stable", c["by_screen"]["stable"]["both_stable"])
# Uniform forecast: tied top -> counts nothing
u = grade.analyze("contrast", rows, {"full": {r.key: [1 / K] * K for r in rows}}, draws=50)
print("uniform", u["by_screen"]["shift"]["both_reversed"], u["by_screen"]["stable"]["both_stable"], round(u["views"]["full"]["loss"], 4))
# Oracle per-pair never-change: best possible stable for a never-changing forecaster
