import sys, os
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
from collections import Counter
import study_cases as sc
from public_circa import iter_circa
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
HEDGE = {"Probably yes / sometimes yes", "Probably no", "Conditional yes", "In the middle", "Unsure"}
with open(TSV, encoding="utf-8-sig", newline="") as f:
    panels = [p for _, p in iter_circa(f)]
allv = Counter(v for p in panels for v in p)
print(f"Release hedge vote share {sum(allv[h] for h in HEDGE)/sum(allv.values()):.1%}; rows with a hedge majority "
      f"{sum(Counter(p).most_common(1)[0][0] in HEDGE and Counter(p).most_common(1)[0][1]>=3 for p in panels)/len(panels):.1%}")
for task in ("pairs", "contrast"):
    rows = sc.cases(task, TSV)
    tot = Counter()
    for r in rows:
        for lab, n in zip(sc.ct.ORDER, r.counts):
            tot[lab] += n
    print(f"{task}: scored hedge vote share {sum(tot[h] for h in HEDGE)/sum(tot.values()):.1%}")
