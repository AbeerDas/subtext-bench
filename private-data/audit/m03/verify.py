"""M03 skeptic recheck. Aggregates only."""
import os
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean, median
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

def preds(ids):
    want = defaultdict(list)
    for i in ids: want[ex[i].context].append(i)
    out, ntrain = {}, []
    for ctx, tids in want.items():
        blocked = {k for e in allrows if e.context == ctx for k in e.keys}
        train = [e for e in allrows if e.context != ctx and blocked.isdisjoint(e.keys)]
        ntrain.append((len(train), sum(sum(e.counts) for e in train)))
        for i, p in zip(tids, cb.predict(train, [ex[i] for i in tids])):
            out[i] = dict(zip(cb.METHODS, p))
    return out, ntrain

rows = cases("pairs", TSV)
ids = [r.key.removeprefix("circa-") for r in rows]
nb, ntrain = preds(ids)
print("training rows per fold min/max", min(t[0] for t in ntrain), max(t[0] for t in ntrain),
      "training votes min/max", min(t[1] for t in ntrain), max(t[1] for t in ntrain))
# all-Circa median tokens, and over unique replies
print("all Circa median reply tokens (rows)", median(len(e.answer) for e in allrows),
      "pairs sample median", median(len(ex[i].answer) for i in ids),
      "distinct pair replies", len({ex[i].answer for i in ids}))
rec = {r.key for r in rows if len(ctxs[ex[r.key.removeprefix('circa-')].answer]) > 1}
print("rows with reply in another setting", len(rec))
NAMES = dict(openai="GPT-4.1 mini", anthropic="Haiku", sail="DeepSeek", ollama="Gemma")
for prov in NAMES:
    inputs = plan("pairs", rows, ["answer", "qa", "full"])
    raw = external.import_responses(W / "normalized" / f"{prov}-pairs.jsonl", inputs)
    mp = grade.explicit("pairs", rows, raw, ["answer", "qa", "full"])
    L = {r.key: grade.primary(r, mp["full"][r.key]) for r in rows}
    La = {r.key: grade.primary(r, mp["answer"][r.key]) for r in rows}
    u = [L[r.key] for r in rows if r.key not in rec]; d = [L[r.key] for r in rows if r.key in rec]
    ua = [La[r.key] for r in rows if r.key not in rec]
    print(f"{NAMES[prov]:13s} full {fmean(L.values()):.4f} reply {fmean(La.values()):.4f} | unique-reply rows {len(u)} full {fmean(u):.4f} reply-only {fmean(ua):.4f} | recurring {len(d)} full {fmean(d):.4f}")
    for m in ("answer", "both"):
        gap = {r.key: L[r.key] - grade.primary(r, nb[r.key.removeprefix('circa-')][m]) for r in rows}
        print(f"    full minus counter {m}: {fmean(gap.values()):+.4f} {[round(x,3) for x in grade.bootstrap(rows, gap)]}")
    # model reply-only vs counter reply-only (like for like)
    gap = {r.key: La[r.key] - grade.primary(r, nb[r.key.removeprefix('circa-')]['answer']) for r in rows}
    print(f"    reply-only minus counter answer: {fmean(gap.values()):+.4f} {[round(x,3) for x in grade.bootstrap(rows, gap)]}")
