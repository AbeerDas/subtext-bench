"""M02: does each model's forecast carry scenario-specific signal on unanimous rows beyond its label habits? Aggregates only."""
import json, sys
from collections import defaultdict
from pathlib import Path
from random import Random
from statistics import fmean
REPO = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
WORK = REPO.parent.parent / "work"
sys.path.insert(0, str(REPO))
import external, grade, study_cases as sc
CEI = WORK / "cei"
rows = sc.cases("cei", CEI)
fc = {}
ej, _ = external.build_plan("cei", CEI)
for p in ("openai", "anthropic", "sail", "ollama"):
    raw = external.import_responses(WORK / "normalized" / f"{p}-cei.jsonl", ej)
    fc[p] = grade.explicit("cei", rows, raw, ["full"])["full"]
for name in ("astra", "opus"):
    log = [json.loads(l) for l in (WORK / "round2" / f"{name}-cei.jsonl").open()]
    raw = {r["hash"]: r["text"] for r in log if r["status"] == 200}
    fc[name] = grade.explicit("cei", rows, raw, ["full"])["full"]
un = [r for r in rows if max(r.counts) == 3]
rng = Random(11)
for m, f in fc.items():
    valid = [r for r in rows if f[r.key] is not None]
    by = defaultdict(list)
    for r in valid: by[r.group].append(r)
    def stats(assign):
        U = [r for r in un if r.key in assign]
        hit = fmean((r.counts.index(3) in [i for i, x in enumerate(assign[r.key]) if x == max(assign[r.key])]) /
                    sum(x == max(assign[r.key]) for x in assign[r.key]) for r in U)
        pm = fmean(assign[r.key][r.counts.index(3)] for r in U)
        L = fmean(grade.loss(assign[r.key], r.counts) for r in valid)
        return hit, pm, L
    real = stats({r.key: f[r.key] for r in valid})
    sh = []
    for _ in range(300):
        assign = {}
        for g, rs in by.items():
            perm = rs[:]; rng.shuffle(perm)
            for a, b in zip(rs, perm): assign[a.key] = f[b.key]
        sh.append(stats(assign))
    hs = sorted(x[0] for x in sh); ps = sorted(x[1] for x in sh); ls = sorted(x[2] for x in sh)
    print(f"{m:9s} unanimous hit real {real[0]:.2f} vs within-subtype shuffle {fmean(hs):.2f} [95% {hs[7]:.2f},{hs[292]:.2f}] | "
          f"prob on agreed label real {real[1]:.3f} vs shuffle {fmean(ps):.3f} [{ps[7]:.3f},{ps[292]:.3f}] | "
          f"loss real {real[2]:.3f} vs shuffle {fmean(ls):.3f} (gain {fmean(ls)-real[2]:.3f})")
