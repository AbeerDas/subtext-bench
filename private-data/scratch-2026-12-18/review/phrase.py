import sys
sys.path.insert(0, sys.argv[1])
from study_cases import cases
for task in ("smoke", "pairs", "contrast"):
    rows = cases(task, sys.argv[2])
    print(task, sum("i have to work late" in r.views["full"]["Y"].casefold() for r in rows))
