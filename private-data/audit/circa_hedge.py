"""Where reply-only forecasts put their mass versus readers. Aggregates only."""
import os, re
from pathlib import Path
from statistics import fmean
import grade, external
from forecast_task import plan
from study_cases import cases
import circa_task as ct
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
rows = cases("pairs", TSV)
print("order", ct.ORDER)
noncommit = [5, 6, 7]  # In the middle, Unsure, Other
print("readers' share on middle+unsure+other %.1f%%, on yes+no %.1f%%" % (
    100 * fmean(sum(r.counts[i] for i in noncommit) / sum(r.counts) for r in rows),
    100 * fmean((r.counts[0] + r.counts[1]) / sum(r.counts) for r in rows)))
for prov in ("openai", "anthropic", "sail", "ollama"):
    inputs = plan("pairs", rows, ["answer", "qa", "full"])
    raw = external.import_responses(W / "normalized" / f"{prov}-pairs.jsonl", inputs)
    ps = grade.explicit("pairs", rows, raw, ["answer", "qa", "full"])
    out = []
    for v in ("answer", "full"):
        valid = [ps[v][r.key] for r in rows if ps[v][r.key] is not None]
        out.append(f"{v}: middle+unsure+other {100*fmean(sum(p[i] for i in noncommit) for p in valid):.1f}%")
    print(prov, " | ".join(out))
for task in ("pairs", "contrast"):
    rs = cases(task, TSV)
    print(task, "replies containing 'guess' or 'whatever':",
          sum(bool(re.search(r"\b(guess|whatever)\b", r.views['full']['Y'], re.I)) for r in rs))
