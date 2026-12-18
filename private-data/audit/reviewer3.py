"""Reviewer audit part 3. Round-two CEI agreement tracking, word baseline CIs, shuffle null. Aggregates only."""
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from statistics import fmean

REPO = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
WORK = REPO.parent.parent / "work"
sys.path.insert(0, str(REPO))

import circa_baseline as cb
import external
import grade
import study_cases as sc
from forecast_task import plan
from public_circa import iter_circa

CEI = WORK / "cei"
CIRCA = Path.home() / "Downloads/circa-data.tsv"
rows = sc.cases("cei", CEI)
jobs = plan("cei", rows, ["full"])
fc = {}
for name in ("astra", "opus"):
    log = [json.loads(l) for l in (WORK / "round2" / f"{name}-cei.jsonl").open()]
    raw = {r["hash"]: r["text"] for r in log if r["status"] == 200}
    fc[name] = grade.explicit("cei", rows, raw, ["full"])["full"]
ej, _ = external.build_plan("cei", CEI)
for p in ("openai", "anthropic", "sail", "ollama"):
    raw = external.import_responses(WORK / "normalized" / f"{p}-cei.jsonl", ej)
    fc[p] = grade.explicit("cei", rows, raw, ["full"])["full"]


def ent(p):
    return -sum(x * math.log(x) for x in p if x > 0)


def kind(r):
    return {3: "unanimous", 2: "two-one", 1: "three-way"}[max(r.counts)]


print("== CEI: does forecast confidence follow reader agreement? ==")
for name, f in fc.items():
    d = defaultdict(list)
    for r in rows:
        if f[r.key] is not None:
            d[kind(r)].append((max(f[r.key]), ent(f[r.key])))
    print(f"{name:9s} " + " ".join(f"{k}: top={fmean(x for x, _ in v):.3f} H={fmean(y for _, y in v):.2f}"
                                   for k, v in sorted(d.items())))

# Alignment: does the model's favorite land on a chosen emotion more on unanimous rows?
print("\n== CEI: favorite matches plurality/any reader by agreement ==")
for name, f in fc.items():
    d = defaultdict(list)
    for r in rows:
        p = f[r.key]
        if p is None:
            continue
        t = grade.top(p)
        if t is None:
            continue
        d[kind(r)].append(r.counts[t] > 0)
    print(f"{name:9s} " + " ".join(f"{k}: favorite chosen by >=1 reader {fmean(v):.2f} (n={len(v)})" for k, v in sorted(d.items())))

# Chance reference for 'favorite chosen by >=1 reader': pick emotion by overall vote frequency
tot = Counter()
for r in rows:
    for i, c in enumerate(r.counts):
        tot[i] += c
best = max(tot, key=tot.get)
d = defaultdict(list)
for r in rows:
    d[kind(r)].append(r.counts[best] > 0)
print("always-most-common-emotion " + " ".join(f"{k}: {fmean(v):.2f}" for k, v in sorted(d.items())))

# Word baseline vs model full on Circa pairs: full minus word-answer CI
pr = sc.cases("pairs", CIRCA)
pj, _ = external.build_plan("pairs", CIRCA)
with CIRCA.open(encoding="utf-8-sig", newline="") as f:
    allrows = list(iter_circa(f))
examples, ids = [], []
for row, labels in allrows:
    votes = Counter(labels)
    examples.append(cb.Example(row["context"].strip(), cb.tokenize(row["question-X"]),
                               cb.tokenize(row["canquestion-X"]), cb.tokenize(row["answer-Y"]),
                               tuple(votes[c] for c in cb.CLASSES)))
    ids.append("circa-" + row["id"].strip())
nb = {}
for train, test in cb.folds(examples):
    for ex, prd in zip(test, cb.predict(train, test)):
        nb[id(ex)] = prd
by = {cid: nb[id(examples[i])] for i, cid in enumerate(ids)}
print("\n== Pairs: model full minus word-answer model [95% pair bootstrap within setting] ==")
for p in ("openai", "anthropic", "sail", "ollama"):
    raw = external.import_responses(WORK / "normalized" / f"{p}-pairs.jsonl", pj)
    full = grade.explicit("pairs", pr, raw, ["full"])["full"]
    delta = {r.key: grade.primary(r, full[r.key]) - grade.loss(by[r.key][2], r.counts) for r in pr}
    lo, hi = grade.bootstrap(pr, delta)
    print(f"{p:9s} {fmean(delta.values()):+.3f} [{lo:+.3f}, {hi:+.3f}]")
# Word-answer model's own swap/pool diagnostic is zero by construction (same reply in both rows)
same = sum(1 for u in grade.parts(pr, lambda r: r.unit).values() if by[u[0].key][2] == by[u[1].key][2])
print(f"pairs where word-answer gives identical forecasts to both rows: {same}/100")
