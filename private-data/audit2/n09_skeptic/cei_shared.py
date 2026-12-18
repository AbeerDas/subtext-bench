"""N09 skeptic. Aggregates only: unblended and blended reader-from-readers loss on the 290 emotion
rows every model answered, beside each model's loss on those rows."""
import json
import sys
from pathlib import Path
from statistics import fmean

REPO, WORK = sys.argv[1], Path(sys.argv[2])
sys.path.insert(0, REPO)
sys.path.insert(0, str(WORK / "validity"))
import grade
import cei_audit
from forecast_task import plan
from study_cases import cases

rows = cases("cei", WORK / "cei")
jobs = plan("cei", rows, ["full"])
audit_rows = {cei_audit.sha(r.prompt("full")): r for r in cei_audit.read_items(WORK / "cei")}
forecasts = {}
for name in ("astra", "opus"):
    log = [json.loads(line) for line in (WORK / "round2" / f"{name}-cei.jsonl").open()]
    forecasts[name] = {r["hash"]: cei_audit.parse(r["text"])[0] for r in log if r["status"] == 200}
for name in ("openai", "anthropic", "sail", "ollama"):
    lines = (WORK / "normalized" / f"{name}-cei.jsonl").read_text().splitlines()
    forecasts[name] = {d["hash"]: cei_audit.parse(d["text"])[0]
                       for d in map(json.loads, lines) if d["hash"] in jobs}
shared = [h for h in jobs if all(f.get(h) is not None for f in forecasts.values())]
print("shared rows", len(shared))
# Map job hash to study case via the same order plan uses.
key_of = {}
for r in rows:
    for h, job in jobs.items():
        pass
by_prompt = {cei_audit.sha(r.prompt("full")): r for r in cei_audit.read_items(WORK / "cei")}


def loo_votes(votes, w):
    k, n = 8, len(votes)
    out = []
    for j in range(n):
        others = votes[:j] + votes[j + 1:]
        p = [w * others.count(i) / len(others) + (1 - w) / k for i in range(k)]
        out.append(sum((p[i] - (i == votes[j])) ** 2 for i in range(k)))
    return fmean(out)


for w in (1.0, .5):
    print(f"   weight {w}: {fmean(loo_votes(list(by_prompt[h].votes), w) for h in shared):.4f}")
for name, f in forecasts.items():
    print(f"   {name:9s} shared {fmean(cei_audit.brier(f[h], by_prompt[h]) for h in shared):.4f}")
