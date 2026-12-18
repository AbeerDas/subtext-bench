"""How much of the Circa context gain is the 'unsure' hedge? Aggregates only."""
import sys
from pathlib import Path
from statistics import fmean
REPO = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
WORK = REPO.parent.parent / "work"
sys.path.insert(0, str(REPO))
import external, grade, study_cases as sc
CIRCA = Path.home() / "Downloads/circa-data.tsv"
rows = sc.cases("pairs", CIRCA)
jobs, _ = external.build_plan("pairs", CIRCA)
def drop(p):
    keep = [x if i < 5 else 0 for i, x in enumerate(p)]
    s = sum(keep)
    return [x / s for x in keep] if s > 0 else p
for p in ("openai", "anthropic", "sail", "ollama"):
    raw = external.import_responses(WORK / "normalized" / f"{p}-pairs.jsonl", jobs)
    ps = grade.explicit("pairs", rows, raw, rows[0].views)
    out = []
    for v in ("answer", "full"):
        valid = [r for r in rows if ps["answer"][r.key] is not None]
        a = fmean(grade.primary(r, ps[v][r.key]) for r in valid)
        b = fmean(grade.primary(r, drop(ps[v][r.key])) for r in valid)
        out.append((v, a, b))
    (va, a1, b1), (vf, a2, b2) = out
    print(f"{p:9s} n={len(valid)} reply {a1:.3f}->{b1:.3f}  full {a2:.3f}->{b2:.3f}  gain as reported {a2-a1:+.3f}, after removing hedge labels {b2-b1:+.3f}")
