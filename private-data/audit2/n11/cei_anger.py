import csv, sys
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
import study_cases as sc
W = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work/cei"
for kind in sc.CEI_SHA:
    v = [r[k] for r in csv.DictReader(open(f"{W}/data_{kind}.csv", encoding="utf-8-sig")) for k in r if k and k.startswith('sl_plutchik_primary_')]
    print(kind, len(v), round(v.count('anger')/len(v), 3))
