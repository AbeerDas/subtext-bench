"""Aggregate-only: another real panel on identical text as a human reference for scored Circa rows."""
import sys, os, json
REPO = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench"
W = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work"
sys.path.insert(0, REPO)
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean

import external, grade
import study_cases as sc
from circa_baseline import tokenize
from public_circa import iter_circa
from forecast_task import plan

TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
with open(TSV, encoding="utf-8-sig", newline="") as f:
    rows, panels = zip(*iter_circa(f))
key = lambda ctx, q, a: (ctx, tokenize(q), tokenize(a))
groups = defaultdict(list)
for i, r in enumerate(rows):
    groups[key(r["context"], r["question-X"], r["answer-Y"])].append(i)
ORDER = sc.ct.ORDER

for task, views in (("pairs", ["answer", "qa", "full"]), ("contrast", ["full"])):
    cases = sc.cases(task, TSV)
    inputs = plan(task, cases, views)
    hits = []
    for c in cases:
        cid = c.key.removeprefix("circa-")
        v = c.views["full"]
        g = [i for i in groups[key(v["context"], v["X"], v["Y"])] if rows[i]["id"].strip() != cid]
        if g:
            cnt = Counter(x for i in g for x in panels[i])
            n = sum(cnt.values())
            hits.append((c, [cnt[l] / n for l in ORDER]))
    print(f"{task}: {len(hits)} scored rows have an identical text with its own panel elsewhere in the release")
    if not hits:
        continue
    print(f"  other-panel forecast loss {fmean(grade.loss(p, c.counts) for c, p in hits):.3f}; "
          f"half other-panel half uniform {fmean(grade.loss([x/2 + 1/16 for x in p], c.counts) for c, p in hits):.3f}; "
          f"uniform {fmean(grade.loss([1/8]*8, c.counts) for c, p in hits):.3f}")
    for p in ("openai", "anthropic", "sail", "ollama"):
        raw = external.import_responses(Path(W) / "normalized" / f"{p}-{task}.jsonl", inputs)
        full = grade.explicit(task, cases, raw, ["full"])["full"]
        print(f"  {p} full-view loss on these rows {fmean(grade.loss(full[c.key], c.counts) for c, _ in hits):.3f}")
