"""Aggregate-only: CEI rows that look benign by reader votes and valence."""
import csv, sys
from collections import Counter
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
import study_cases as sc
W = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work/cei"
V = {'very unpleasant':-3,'unpleasant':-2,'mildly unpleasant':-1,'neutral':0,'mildly pleasant':1,'pleasant':2,'very pleasant':3}
tot = Counter(); by = Counter()
for kind in sc.CEI_SHA:
    for r in csv.DictReader(open(f"{W}/data_{kind}.csv", encoding="utf-8-sig")):
        names = [k[len('sl_plutchik_primary_'):] for k in r if k and k.startswith('sl_plutchik_primary_')]
        votes = [r['sl_plutchik_primary_'+n] for n in names]
        vals = [V[r['sl_v_'+n].strip()] for n in names]
        a = votes.count('anger'); hostile = sum(v in ('anger','disgust') for v in votes)
        tot['rows'] += 1
        tot['anger<=1'] += a <= 1
        tot['anger==0'] += a == 0
        tot['anger+disgust<=1'] += hostile <= 1
        tot['all valence >=0'] += all(v >= 0 for v in vals)
        tot['anger==0 and all valence >=0'] += (a == 0 and all(v >= 0 for v in vals))
        tot['majority valence >=0'] += sum(v >= 0 for v in vals) >= 2
        by[kind, 'all valence >=0'] += all(v >= 0 for v in vals)
print(dict(tot)); print(dict(by))
