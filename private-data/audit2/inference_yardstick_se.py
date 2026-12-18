"""Aggregate-only noise for the frontier decision rule, from pilot records. Never reads round4.
Prints each pilot model minus each yardstick with the pilot bootstrap interval, the plug-in SE that
the stratified bootstrap implies and the unbiased SE, and the model-versus-model SE range."""
import math
import os
import statistics as st
from collections import defaultdict
from pathlib import Path

import external
import grade
import references as refs
from forecast_task import plan
from study_cases import cases

W = Path(os.environ["W"])
TSV = os.environ["TSV"]
PROVIDERS = ["openai", "anthropic", "sail", "ollama"]


def pilot_full(task, rows, views):
    inputs = plan(task, rows, views)
    return {p: grade.explicit(task, rows, external.import_responses(W / "normalized" / f"{p}-{task}.jsonl", inputs),
                              views)["full"] for p in PROVIDERS}


def strata_means(rows, delta):
    strata = defaultdict(list)
    units = grade.parts(rows, lambda r: r.unit)
    for block in units.values():
        strata[tuple(sorted({r.group for r in block}))].append(st.fmean(delta[r.key] for r in block))
    return strata, len(units)


def se(strata, n_units, unbiased):
    return math.sqrt(sum(len(v) * st.variance(v) * (1 if unbiased else (len(v) - 1) / len(v))
                         for v in strata.values())) / n_units


def lossx(r, p):
    return grade.primary(r, p) if p is not None else 2.


def report(task, rows, models, sticks):
    for sname, ref in sticks.items():
        for m, f in models.items():
            d = {r.key: lossx(r, f[r.key]) - grade.primary(r, ref[r.key]) for r in rows}
            strata, n = strata_means(rows, d)
            ci = grade.bootstrap(rows, d)
            print(f"{task:8s} {m:9s} - {sname:20s} {st.fmean(d.values()):+.3f} [{ci[0]:+.3f},{ci[1]:+.3f}] "
                  f"SE plug-in {se(strata, n, False):.4f} unbiased {se(strata, n, True):.4f}")


pairs, contrast = cases("pairs", TSV), cases("contrast", TSV)
pm, cm = pilot_full("pairs", pairs, ["answer", "qa", "full"]), pilot_full("contrast", contrast, ["full"])
report("pairs", pairs, pm, {"word_counter_reply": refs.word_counter(TSV, pairs)["answer"]})
report("contrast", contrast, cm, {"half_yes_no": refs.half_yes_no(contrast), "usual_mix": refs.held_out_mix(contrast)})
for task, rows, models in (("pairs", pairs, pm), ("contrast", contrast, cm)):
    ses = []
    for i, a in enumerate(PROVIDERS):
        for b in PROVIDERS[i + 1:]:
            d = {r.key: lossx(r, models[a][r.key]) - lossx(r, models[b][r.key]) for r in rows}
            ses.append(se(*strata_means(rows, d), True))
    print(f"{task} model-vs-model SE {min(ses):.4f}..{max(ses):.4f}")
