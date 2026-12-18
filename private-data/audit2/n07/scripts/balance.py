import sys, os
from collections import defaultdict, Counter
sys.path.insert(0, sys.argv[1])
import answer_order as ao
from study_cases import cases
for task in ("pairs", "contrast"):
    rows = cases(task, os.environ["TSV"])
    a = ao.assign(task, rows)
    groups = defaultdict(set)
    for r in rows: groups[r.unit].add(r.group)
    per = defaultdict(Counter)
    for r in rows:
        if r.key == sorted(k.key for k in rows if k.unit == r.unit)[0]:
            per[tuple(sorted(groups[r.unit]))][a[r.key]] += 1
    shapes = Counter(tuple(sorted(Counter(c.values()).items())) for c in per.values())
    print(task, "per-stratum (times an order is used -> how many orders) :", dict(shapes))
    # first-position label balance across all units
    first = Counter(a[r.key][0] for r in rows if r.key == min(k.key for k in rows if k.unit == r.unit))
    print(task, "units whose shown list starts with each label", sorted(first.items()))
