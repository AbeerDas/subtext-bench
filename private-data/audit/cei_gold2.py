import csv
from pathlib import Path
from collections import Counter
CEI = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work/cei")
SCALE = {"very unpleasant": 1, "unpleasant": 2, "mildly unpleasant": 3, "neutral": 4, "mildly pleasant": 5, "pleasant": 6, "very pleasant": 7}
tot = Counter()
for f in sorted(CEI.glob("data_*.csv")):
    with f.open(encoding="utf-8-sig", newline="") as h:
        rd = csv.DictReader(h)
        lab = [c for c in rd.fieldnames if c.startswith("sl_plutchik_primary_")]
        val = [c for c in rd.fieldnames if c.startswith("sl_v_")]
        c = Counter()
        for r in rd:
            votes = [r[x].strip().casefold() for x in lab]
            if len(set(votes)) != 3: continue
            g = r["gold_standard"].strip().casefold()
            try:
                v = [SCALE[r[x].strip()] for x in val]
            except KeyError:
                c["valence_unparsed"] += 1; continue
            lowest = votes[min(range(3), key=v.__getitem__)]
            c["n"] += 1; c["gold_is_col0"] += votes[0] == g; c["gold_is_lowest_valence"] += lowest == g
            c["valence_ties"] += sorted(v)[0] == sorted(v)[1]
        print(f.stem, dict(c)); tot.update(c)
print("all", dict(tot))
