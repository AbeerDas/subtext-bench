import sys, os
REPO = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench"
W = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work"
sys.path.insert(0, REPO)
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from statistics import fmean
import external, grade, study_cases as sc
from forecast_task import plan
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
rows = sc.cases("pairs", TSV)
inputs = plan("pairs", rows, ["answer", "qa", "full"])
units = grade.parts(rows, lambda r: r.unit)
for p in ("openai", "anthropic", "sail", "ollama"):
    raw = external.import_responses(Path(W) / "normalized" / f"{p}-pairs.jsonl", inputs)
    ps = grade.explicit("pairs", rows, raw, ["answer", "qa", "full"])
    # setting effect on top of the question: full minus qa (the 'setting adds' contrast)
    d = {r.key: grade.loss(ps["full"][r.key], r.counts) - grade.loss(ps["qa"][r.key], r.counts) for r in rows if ps["qa"][r.key] is not None}
    pu = {u: fmean(d[r.key] for r in b if r.key in d) for u, b in units.items() if all(r.key in d for r in b)}
    bys = defaultdict(list)
    for u, v in pu.items():
        bys[units[u][0].group].append(v)
    rng = Random(42)
    within = sorted(sum(sum(rng.choices(v, k=len(v))) for v in bys.values()) / len(pu) for _ in range(4000))
    sets = list(bys)
    twoway = []
    for _ in range(4000):
        pick = rng.choices(sets, k=len(sets))
        vals = [x for s in pick for x in rng.choices(bys[s], k=len(bys[s]))]
        twoway.append(fmean(vals))
    twoway.sort()
    print(f"{p}: setting-on-top-of-question change {fmean(pu.values()):+.3f}; within-setting 95% [{within[100]:+.3f},{within[3899]:+.3f}]; "
          f"settings also resampled [{twoway[100]:+.3f},{twoway[3899]:+.3f}]")
