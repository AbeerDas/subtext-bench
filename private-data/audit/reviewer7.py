"""Alignment check: would the CEI arrays fit readers better read in another label order? Aggregates only."""
import json, sys
from pathlib import Path
from statistics import fmean
REPO = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
WORK = REPO.parent.parent / "work"
sys.path.insert(0, str(REPO))
import external, grade, study_cases as sc
from forecast_task import plan
CEI = WORK / "cei"
rows = sc.cases("cei", CEI)
E = sc.EMOTIONS
PLUTCHIK = ("joy", "trust", "fear", "surprise", "sadness", "disgust", "anger", "anticipation")
orders = {"alphabetical(as asked)": E, "plutchik wheel": PLUTCHIK, "reversed": tuple(reversed(E))}
fc = {}
ej, _ = external.build_plan("cei", CEI)
for p in ("openai", "anthropic", "sail", "ollama"):
    raw = external.import_responses(WORK / "normalized" / f"{p}-cei.jsonl", ej)
    fc[p] = grade.explicit("cei", rows, raw, ["full"])["full"]
for name in ("astra", "opus"):
    log = [json.loads(l) for l in (WORK / "round2" / f"{name}-cei.jsonl").open()]
    raw = {r["hash"]: r["text"] for r in log if r["status"] == 200}
    fc[name] = grade.explicit("cei", rows, raw, ["full"])["full"]
for m, f in fc.items():
    out = []
    for oname, order in orders.items():
        # model's position k is read as emotion order[k]; map to alphabetical index
        idx = [E.index(e) for e in order]
        def remap(p):
            q = [0.0] * 8
            for k, x in enumerate(p):
                q[idx[k]] = x
            return q
        valid = [r for r in rows if f[r.key] is not None]
        L = fmean(grade.loss(remap(f[r.key]), r.counts) for r in valid)
        un = [r for r in valid if max(r.counts) == 3 and grade.top(f[r.key]) is not None]
        hit = fmean(r.counts[grade.top(remap(f[r.key]))] == 3 for r in un)
        out.append(f"{oname}: valid-only {L:.3f}, unanimous hit {hit:.2f}")
    print(f"{m:9s} | " + " | ".join(out))
