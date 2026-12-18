"""Word-count baseline with exact-reply blocking too, and split by whether the reply recurs elsewhere."""
import os
from collections import Counter, defaultdict
from statistics import fmean
import circa_baseline as cb, grade
from public_circa import iter_circa
from study_cases import cases
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
with open(TSV, encoding="utf-8-sig", newline="") as f:
    recs = list(iter_circa(f))
ex = {}
for row, labels in recs:
    v = Counter(labels)
    ex[row["id"].strip()] = cb.Example(row["context"].strip(), cb.tokenize(row["question-X"]),
        cb.tokenize(row["canquestion-X"]), cb.tokenize(row["answer-Y"]), tuple(v[k] for k in cb.CLASSES))
allrows = list(ex.values())
ctx_of_answer = defaultdict(set)
for e in allrows: ctx_of_answer[e.answer].add(e.context)
def preds(ids, block_answers):
    want = defaultdict(list)
    for i in ids: want[ex[i].context].append(i)
    out = {}
    for ctx, tids in want.items():
        blocked = {k for e in allrows if e.context == ctx for k in e.keys}
        bad_a = {ex[i].answer for i in tids} if block_answers else set()
        train = [e for e in allrows if e.context != ctx and blocked.isdisjoint(e.keys) and e.answer not in bad_a]
        for i, p in zip(tids, cb.predict(train, [ex[i] for i in tids])):
            out[i] = dict(zip(cb.METHODS, p))
    return out
for task in ("pairs", "contrast"):
    rows = cases(task, TSV)
    ids = [r.key.removeprefix("circa-") for r in rows]
    for block in (False, True):
        nb = preds(ids, block)
        for m in ("answer", "both"):
            L = {r.key: grade.primary(r, nb[r.key.removeprefix('circa-')][m]) for r in rows}
            dup = [r for r in rows if len(ctx_of_answer[ex[r.key.removeprefix('circa-')].answer]) > 1]
            nod = [r for r in rows if r not in dup]
            print(task, "block exact reply" if block else "repo blocking   ", m, "all", round(fmean(L.values()), 4),
                  "| reply recurs elsewhere", len(dup), round(fmean(L[r.key] for r in dup), 4),
                  "| unique reply", len(nod), round(fmean(L[r.key] for r in nod), 4))
        if task == "contrast":
            for m in ("answer", "both"):
                a = grade.analyze(task, rows, {"full": {r.key: nb[r.key.removeprefix('circa-')][m] for r in rows}})
                print("   ", m, "flips", a['by_screen']['shift']['both_reversed'], "stable", a['by_screen']['stable']['both_stable'])
