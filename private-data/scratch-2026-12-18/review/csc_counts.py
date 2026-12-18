import sys
from collections import Counter
sys.path.insert(0, sys.argv[1])
from study_cases import cases
rows = cases("csc", sys.argv[2])
sit = lambda r: r.views["full"]["situation"]
others = []
for r in rows:
    others.append(sum(1 for x in rows if sit(x) == sit(r) and x.unit != r.unit))
print("situations", len({sit(r) for r in rows}), "other replies min/max", min(others), max(others))
same_unit_same_sit = sum(1 for u in {r.unit for r in rows} if len({sit(r) for r in rows if r.unit == u}) == 1)
print("writers with both replies in one situation", same_unit_same_sit)
