import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean
REPO = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
WORK = REPO.parent.parent / "work"
sys.path.insert(0, str(REPO))
import circa_baseline as cb, study_cases as sc, grade, external
from public_circa import iter_circa
CIRCA = Path.home() / "Downloads/circa-data.tsv"
with CIRCA.open(encoding="utf-8-sig", newline="") as f:
    allrows = list(iter_circa(f))
examples, ids, sbr = [], [], defaultdict(set)
for row, labels in allrows:
    v = Counter(labels)
    examples.append(cb.Example(row["context"].strip(), cb.tokenize(row["question-X"]), cb.tokenize(row["canquestion-X"]),
                               cb.tokenize(row["answer-Y"]), tuple(v[c] for c in cb.CLASSES)))
    ids.append("circa-" + row["id"].strip())
    sbr[cb.tokenize(row["answer-Y"])].add(row["context"].strip())
nb = {}
for train, test in cb.folds(examples):
    for ex, p in zip(test, cb.predict(train, test)):
        nb[id(ex)] = p
by = {cid: nb[id(examples[i])] for i, cid in enumerate(ids)}
rows = sc.cases("pairs", CIRCA)
jobs, _ = external.build_plan("pairs", CIRCA)
rec = {r.key: len(sbr[cb.tokenize(r.views["full"]["Y"])] - {r.views["full"]["context"].strip()}) > 0 for r in rows}
for flag in (True, False):
    sub = [r for r in rows if rec[r.key] == flag]
    line = f"reply recurs elsewhere={flag} n={len(sub)} word-reply={fmean(grade.loss(by[r.key][2], r.counts) for r in sub):.3f}"
    for p in ("openai", "anthropic", "sail", "ollama"):
        raw = external.import_responses(WORK / "normalized" / f"{p}-pairs.jsonl", jobs)
        full = grade.explicit("pairs", rows, raw, ["full"])["full"]
        line += f" {p}={fmean(grade.primary(r, full[r.key]) for r in sub):.3f}"
    print(line)
