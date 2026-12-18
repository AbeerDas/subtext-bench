"""N09 skeptic. Aggregates only: each pilot model minus the human line, unblended and half toward
even, with the repo's own block bootstrap."""
import sys
from pathlib import Path
from statistics import fmean

REPO, WORK = sys.argv[1], Path(sys.argv[2])
sys.path.insert(0, REPO)
import grade
import external
from forecast_task import plan
from study_cases import cases

SRC = {"csc": sys.argv[3], "pairs": sys.argv[4], "contrast": sys.argv[4]}


def row_loo(r, w):
    k, n = len(r.counts), sum(r.counts)
    out = []
    for i, c in enumerate(r.counts):
        if c:
            p = [w * (cc - (j == i)) / (n - 1) + (1 - w) / k for j, cc in enumerate(r.counts)]
            out += [grade.loss(p, [int(j == i) for j in range(k)])] * c
    return fmean(out)


for task in ("csc", "pairs", "contrast"):
    rows = cases(task, SRC[task])
    views = list(rows[0].views)
    jobs = plan(task, rows, views)
    print(f"== {task}")
    for prov in ("openai", "anthropic", "sail", "ollama"):
        raw = external.import_responses(WORK / "normalized" / f"{prov}-{task}.jsonl", jobs)
        full = grade.explicit(task, rows, raw, views)["full"]
        model = {r.key: grade.primary(r, full[r.key]) for r in rows}
        line = [f"   {prov:9s} {fmean(model.values()):.3f}"]
        for w in (1.0, .5):
            d = {r.key: model[r.key] - row_loo(r, w) for r in rows}
            lo, hi = grade.bootstrap(rows, d)
            line.append(f"w{w}: {fmean(d.values()):+.3f} [{lo:+.3f}, {hi:+.3f}]")
        print("  ".join(line))
