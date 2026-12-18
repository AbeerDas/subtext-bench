import sys, os
from collections import defaultdict, Counter
sys.path.insert(0, sys.argv[1])
import answer_order as ao
from study_cases import cases
for task in ("pairs", "contrast"):
    rows = cases(task, os.environ["TSV"])
    units, groups = defaultdict(list), defaultdict(set)
    for r in rows:
        units[r.unit].append(r.key); groups[r.unit].add(r.group)
    strata = Counter(tuple(sorted(groups[u])) for u in units)
    a = ao.assign(task, rows)
    print(task, "rows", len(rows), "units", len(units), "strata", len(strata),
          "units per stratum", sorted(Counter(strata.values()).items()),
          "distinct orders used", len(set(a.values())))
