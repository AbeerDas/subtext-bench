"""Aggregate counts only: published Circa gold label versus held-out scoring votes on the challenge."""
import csv, sys
from collections import Counter
sys.path.insert(0, sys.argv[1])
import circa_task as ct
from public_circa import LABELS
from contrast import contrast_cases
tsv = sys.argv[2]
gold = {}
with open(tsv, encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f, delimiter="\t"):
        g = row["goldstandard1"].strip().casefold().replace("’", "'")
        gold["circa-" + row["id"].strip()] = LABELS.get(g, "NA")
rows = contrast_cases(tsv)
order = ct.ORDER
c = Counter()
for r in rows:
    counts = r.counts
    top = max(counts)
    held = order[counts.index(top)] if counts.count(top) == 1 and top >= 2 else None
    g = gold[r.key]
    c["held_majority" if held else "held_no_majority"] += 1
    if held and g != held:
        c["gold_differs_from_held_majority"] += 1
    if g == "NA":
        c["gold_NA"] += 1
print(dict(c), "rows", len(rows))
