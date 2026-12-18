"""Pair swap statistic (grade.pair_check's swap) by screen stratum, pilot models and free forecasts. Aggregates only."""
import os
import random
import statistics as st
from pathlib import Path

import external
import grade
import references as refs
from forecast_task import plan
from study_cases import cases

W = Path(os.environ["W"])
TSV = os.environ["TSV"]
rows = cases("contrast", TSV)
inputs = plan("contrast", rows, ["full"])
models = {}
for p in ("openai", "anthropic", "sail", "ollama"):
    raw = external.import_responses(W / "normalized" / f"{p}-contrast.jsonl", inputs)
    models[p] = grade.explicit("contrast", rows, raw, ["full"])["full"]
wc = refs.word_counter(TSV, rows)
models["wc_reply"] = wc["answer"]
models["wc_q_reply"] = wc["both"]


def swaps(f, group):
    out = []
    for a, b in grade.parts([r for r in rows if r.group == group], lambda r: r.unit).values():
        p, q = f[a.key], f[b.key]
        if p is None or q is None:
            out.append(None)
            continue
        out.append((grade.primary(a, q) + grade.primary(b, p)) / 2 - (grade.primary(a, p) + grade.primary(b, q)) / 2)
    return out


rng = random.Random(3)
for name, f in models.items():
    line = f"{name:10s}"
    for g in ("shift", "stable"):
        v = [x for x in swaps(f, g) if x is not None]
        boots = sorted(st.fmean(rng.choices(v, k=len(v))) for _ in range(4000))
        line += f" | {g} swap {st.fmean(v):+.3f} [{boots[100]:+.3f},{boots[3899]:+.3f}] n={len(v)}"
    print(line)
