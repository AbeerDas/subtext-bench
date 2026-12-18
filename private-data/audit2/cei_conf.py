import csv, os
from collections import defaultdict
from statistics import fmean
CEI = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work/cei"
SCALE = {"very unsure": 1, "unsure": 2, "mildly unsure": 3, "neutral": 4, "mildly confident": 5, "confident": 6, "very confident": 7}
by_distinct = defaultdict(list)
missing = 0
for f in sorted(os.listdir(CEI)):
    if not f.endswith(".csv"): continue
    for r in csv.DictReader(open(os.path.join(CEI, f), encoding="utf-8-sig", newline="")):
        votes = [v for k, v in r.items() if k and k.startswith("sl_plutchik_primary_")]
        conf = [SCALE.get((v or "").strip()) for k, v in r.items() if k and k.startswith("sl_confidence_")]
        if None in conf: missing += 1; continue
        by_distinct[len(set(votes))].append(fmean(conf))
for d in sorted(by_distinct):
    print(f"distinct emotions {d}: scenarios {len(by_distinct[d])}, mean reader confidence {fmean(by_distinct[d]):.2f} (1-7)")
print("scenarios with a missing confidence", missing)
