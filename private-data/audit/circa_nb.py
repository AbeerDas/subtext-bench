"""Score the repo's own word-count baseline on exactly the 200 pair rows and 200 challenge rows.
Leave-one-situation-out training on the rest of Circa, same blocking as circa_baseline.folds.
Prints aggregates only."""
import json, os, sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean

import circa_baseline as cb
import circa_task as ct
import grade, external
from forecast_task import plan
from public_circa import iter_circa
from study_cases import cases

TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
ORDER = ct.ORDER
assert tuple(cb.CLASSES) == tuple(ORDER), (cb.CLASSES, ORDER)

with open(TSV, encoding="utf-8-sig", newline="") as f:
    recs = list(iter_circa(f))
ex = {}
for row, labels in recs:
    v = Counter(labels)
    ex[row["id"].strip()] = cb.Example(row["context"].strip(), cb.tokenize(row["question-X"]),
                                      cb.tokenize(row["canquestion-X"]), cb.tokenize(row["answer-Y"]),
                                      tuple(v[k] for k in cb.CLASSES))
allrows = list(ex.items())

# Build per-situation models once, predicting for requested ids.
def predictions(ids):
    want = defaultdict(list)
    for i in ids:
        want[ex[i].context].append(i)
    out = {}
    for ctx, test_ids in want.items():
        test_all = [e for _, e in allrows if e.context == ctx]
        blocked = {k for e in test_all for k in e.keys}
        train = [e for _, e in allrows if e.context != ctx and blocked.isdisjoint(e.keys)]
        preds = list(cb.predict(train, [ex[i] for i in test_ids]))
        for i, p in zip(test_ids, preds):
            out[i] = dict(zip(cb.METHODS, p))
    return out

def model_full(task, rows, prov, views):
    inputs = plan(task, rows, views)
    raw = external.import_responses(W / "normalized" / f"{prov}-{task}.jsonl", inputs)
    return grade.explicit(task, rows, raw, views)

VIEWS = dict(pairs=["answer", "qa", "full"], contrast=["full"])
for task in ("pairs", "contrast"):
    rows = cases(task, TSV)
    ids = [r.key.removeprefix("circa-") for r in rows]
    nb = predictions(ids)
    print(f"== {task}: {len(rows)} rows")
    res = {}
    for m in cb.METHODS:
        ps = {r.key: nb[r.key.removeprefix('circa-')][m] for r in rows}
        a = grade.analyze(task, rows, {"full": ps})
        res[m] = (a, ps)
        line = f"  word-count {m:9s} loss {a['views']['full']['loss']:.4f}"
        if task == "contrast":
            bs = a["by_screen"]
            line += (f"  both-right flips {bs['shift']['both_reversed']}/{bs['shift']['reversals']}"
                     f"  stable {bs['stable']['both_stable']}/{bs['stable']['same_majority']}")
            line += f"  by group loss " + str({g: round(v['full']['loss'], 4) for g, v in a['groups'].items()})
        if task == "pairs":
            pc = a["paired"]
            line += f"  swap {pc['swap']:.4f} pool {pc['pool']:.4f}"
        print(line)
    # Paired gaps model minus word-count, bootstrap the same way grade does.
    for prov in ("openai", "anthropic", "sail", "ollama"):
        mp = model_full(task, rows, prov, VIEWS[task])
        for view, base in ((("full", "answer"),) if task == "pairs" else (("full", "answer"),)):
            gap = {r.key: grade.primary(r, mp[view][r.key]) - grade.primary(r, res[base][1][r.key]) for r in rows}
            print(f"  {prov:9s} {view:6s} minus word-count {base:6s}: {fmean(gap.values()):+.4f} {[round(x,4) for x in grade.bootstrap(rows, gap)]}")
