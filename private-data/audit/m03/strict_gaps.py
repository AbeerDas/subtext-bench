"""Paired gaps under exact-reply blocking, and on the unique-reply pairs. Aggregates only."""
import os
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean
import circa_baseline as cb, grade, external
from forecast_task import plan
from public_circa import iter_circa
from study_cases import cases
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
with open(TSV, encoding="utf-8-sig", newline="") as f:
    recs = list(iter_circa(f))
ex = {}
for row, labels in recs:
    v = Counter(labels)
    ex[row["id"].strip()] = cb.Example(row["context"].strip(), cb.tokenize(row["question-X"]),
        cb.tokenize(row["canquestion-X"]), cb.tokenize(row["answer-Y"]), tuple(v[k] for k in cb.CLASSES))
allrows = list(ex.values())
ctxs = defaultdict(set)
for e in allrows: ctxs[e.answer].add(e.context)
def preds(ids, block):
    want = defaultdict(list)
    for i in ids: want[ex[i].context].append(i)
    out = {}
    for ctx, tids in want.items():
        blocked = {k for e in allrows if e.context == ctx for k in e.keys}
        bad = {ex[i].answer for i in tids} if block else set()
        train = [e for e in allrows if e.context != ctx and blocked.isdisjoint(e.keys) and e.answer not in bad]
        for i, p in zip(tids, cb.predict(train, [ex[i] for i in tids])):
            out[i] = dict(zip(cb.METHODS, p))
    return out
rows = cases("pairs", TSV)
ids = [r.key.removeprefix("circa-") for r in rows]
nb0, nb1 = preds(ids, False), preds(ids, True)
uniq = [r for r in rows if len(ctxs[ex[r.key.removeprefix('circa-')].answer]) == 1]
print("unique-reply rows", len(uniq), "pairs", len({r.unit for r in uniq}))
NAMES = dict(openai="GPT-4.1 mini", anthropic="Haiku", sail="DeepSeek", ollama="Gemma")
for prov, name in NAMES.items():
    raw = external.import_responses(W / "normalized" / f"{prov}-pairs.jsonl", plan("pairs", rows, ["answer", "qa", "full"]))
    mp = grade.explicit("pairs", rows, raw, ["answer", "qa", "full"])["full"]
    L = {r.key: grade.primary(r, mp[r.key]) for r in rows}
    for lab, nb in (("repo blocking", nb0), ("exact-reply blocking", nb1)):
        for m in ("answer", "both"):
            g = {r.key: L[r.key] - grade.primary(r, nb[r.key.removeprefix('circa-')][m]) for r in rows}
            print(f"{name:13s} {lab:21s} full minus counter {m:6s} {fmean(g.values()):+.4f} {[round(x,4) for x in grade.bootstrap(rows, g)]}")
    g = {r.key: L[r.key] - grade.primary(r, nb0[r.key.removeprefix('circa-')]['answer']) for r in uniq}
    print(f"{name:13s} unique-reply pairs only, full minus counter answer {fmean(g.values()):+.4f} {[round(x,4) for x in grade.bootstrap(uniq, g)]}")
