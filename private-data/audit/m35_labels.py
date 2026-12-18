"""Is the adjudicated label on CEI three-way splits arbitrary with respect to label identity? Aggregates only."""
import csv
from math import comb
from pathlib import Path
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work/cei")
EMO = ("anger", "anticipation", "disgust", "fear", "joy", "sadness", "surprise", "trust")
items = []
for f in sorted(W.glob("data_*.csv")):
    with f.open(encoding="utf-8-sig", newline="") as h:
        rd = csv.DictReader(h)
        lab = [c for c in rd.fieldnames if c.startswith("sl_plutchik_primary_")]
        for r in rd:
            v = [r[c].strip().casefold() for c in lab]
            if len(set(v)) == 3:
                items.append((set(v), r["gold_standard"].strip().casefold()))
print("splits", len(items))
for e in EMO:
    n = sum(e in v for v, g in items); k = sum(g == e for v, g in items)
    # two-sided binomial p against 1/3
    p = sum(comb(n, j) * (1/3)**j * (2/3)**(n-j) for j in range(n+1)
            if abs(j - n/3) >= abs(k - n/3) - 1e-9) if n else float('nan')
    print(f"{e:13s} voted in {n:2d} splits, gold in {k:2d} (expected {n/3:4.1f}) p={p:.4f}")
