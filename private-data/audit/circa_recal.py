"""Context gain against reply-only forecasts recalibrated toward the usual mix, crossfit by setting."""
import os
from pathlib import Path
from statistics import fmean
import grade, external
from forecast_task import plan
from study_cases import cases
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
K = 8
rows = cases("pairs", TSV)
tot = [sum(c) for c in zip(*(r.counts for r in rows))]
mix = {}
for block in grade.parts(rows, lambda r: r.unit).values():
    m = [a - sum(r.counts[i] for r in block) for i, a in enumerate(tot)]
    for r in block: mix[r.key] = [x / sum(m) for x in m]
def soften(f):
    out = {}
    for g in {r.group for r in rows}:
        num = den = 0.
        for r in rows:
            if r.group == g or f[r.key] is None: continue
            n = sum(r.counts)
            for j in range(K):
                d = f[r.key][j] - mix[r.key][j]; num += d * (r.counts[j] / n - mix[r.key][j]); den += d * d
        w = min(1., max(0., num / den))
        for r in rows:
            if r.group == g: out[r.key] = None if f[r.key] is None else [mix[r.key][j] + w * (f[r.key][j] - mix[r.key][j]) for j in range(K)]
    return out
for prov in ("openai", "anthropic", "sail", "ollama"):
    raw = external.import_responses(W / "normalized" / f"{prov}-pairs.jsonl", plan("pairs", rows, ["answer", "qa", "full"]))
    ps = grade.explicit("pairs", rows, raw, ["answer", "qa", "full"])
    sa = soften(ps["answer"])
    d = {r.key: grade.primary(r, ps["full"][r.key]) - grade.primary(r, sa[r.key]) for r in rows}
    print(f"{prov:9s} reply-only raw {fmean(grade.primary(r, ps['answer'][r.key]) for r in rows):.4f} recalibrated {fmean(grade.primary(r, sa[r.key]) for r in rows):.4f}  full minus recalibrated reply-only {fmean(d.values()):+.4f} {[round(x,4) for x in grade.bootstrap(rows, d)]}")
