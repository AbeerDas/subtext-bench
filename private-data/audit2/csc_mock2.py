import csv
from collections import Counter, defaultdict
CSC = "/Users/abeerdas/Downloads/data_part2.csv"
def num(v):
    try: return float(v)
    except ValueError: return None
rows = list(csv.DictReader(open(CSC, encoding="utf-8-sig", newline="")))
per = defaultdict(list)
for r in rows:
    per[(r["global_speaker"], r["global_context_name"])].append(r)
rated = {k: rs for k, rs in per.items() if all(num(r["mock_by_evaluator"]) is not None for r in rs)}
split = Counter()
for k, rs in rated.items():
    hi = sum(num(r["mock_by_evaluator"]) >= 4 for r in rs)
    split[hi] += 1
print("observers (of 4) rating mock intent >=4, response counts:", sorted(split.items()))
print("by relationship:", Counter(rs[0]["interlocutor_relationship"] for rs in rated.values()))
print("contexts among rated:", len({k[1] for k in rated}), "per writer:", Counter(Counter(k[0] for k in rated).values()))
