"""Exact expected loss when each model's forecasts are swapped among other rows of the same stratum.
Same model, same overall habits, wrong scenario. Aggregates only."""
import json, os, sys
from collections import defaultdict
from pathlib import Path
from statistics import fmean
import grade, external
from forecast_task import plan
from study_cases import cases
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
SRC = dict(pairs=os.path.expanduser("~/Downloads/circa-data.tsv"), contrast=os.path.expanduser("~/Downloads/circa-data.tsv"),
           csc=os.path.expanduser("~/Downloads/data_part2.csv"), cei=W / "cei")
VIEWS = dict(pairs=["answer", "qa", "full"], contrast=["full"], csc=["answer", "full"], cei=["answer", "full"])
for task in ("pairs", "contrast", "csc", "cei"):
    rows = cases(task, SRC[task])
    strata = defaultdict(list)
    for r in rows:
        strata[r.group].append(r)
    provs = ["openai", "anthropic", "sail", "ollama"] + (["astra", "opus"] if task == "cei" else [])
    for prov in provs:
        inputs = plan(task, rows, ["full"] if prov in ("astra", "opus") else VIEWS[task])
        if prov in ("astra", "opus"):
            log = [json.loads(l) for l in (W / "round2" / f"{prov}-cei.jsonl").open()]
            raw = {d["hash"]: d["text"] for d in log if d["status"] == 200}
        else:
            raw = external.import_responses(W / "normalized" / f"{prov}-{task}.jsonl", plan(task, rows, VIEWS[task]))
        f = grade.explicit(task, rows, raw, ["full"])["full"]
        ok = [r for r in rows if f[r.key] is not None]
        own = fmean(grade.primary(r, f[r.key]) for r in ok)
        shuf = []
        for r in ok:
            others = [x for x in strata[r.group] if x.key != r.key and f[x.key] is not None]
            shuf.append(fmean(grade.primary(r, f[x.key]) for x in others))
        print(f"{task:8s} {prov:9s} valid {len(ok)}  own rows {own:.4f}  shuffled within {'setting' if task in ('pairs','contrast') else 'subtype' if task=='cei' else 'relationship'} {fmean(shuf):.4f}  gain from reading the row {fmean(shuf)-own:+.4f}")
