"""Split Gemma's recalibrated reply-only gain into invalid-row penalty and valid rows; classify invalid shapes. Aggregates only."""
import os, json
from pathlib import Path
from statistics import fmean
from collections import Counter
import grade, external
from forecast_task import plan, prompt
from study_cases import cases, stamp
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
rows = cases("pairs", TSV)
raw = external.import_responses(W / "normalized" / "ollama-pairs.jsonl", plan("pairs", rows, ["answer", "qa", "full"]))
ps = grade.explicit("pairs", rows, raw, ["answer", "qa", "full"])
bad = [r for r in rows if ps["answer"][r.key] is None]
full_on_bad = fmean(grade.primary(r, ps["full"][r.key]) for r in bad)
print("invalid reply-only rows", len(bad), "mean full loss on them %.3f" % full_on_bad,
      "contribution to 200-row gain %.4f" % (sum(grade.primary(r, ps['full'][r.key]) - 2 for r in bad) / 200))
shapes = Counter()
for r in bad:
    t = raw[stamp(prompt("pairs", r, "answer"))]
    try:
        a = json.loads(t)
        if isinstance(a, list):
            shapes["all zero" if all(x == 0 for x in a) else f"list sum {sum(a) if all(isinstance(x,(int,float)) for x in a) else 'nonnum'} len {len(a)}"] += 1
        else:
            shapes[type(a).__name__] += 1
    except Exception:
        shapes["not json"] += 1
print("invalid shapes", dict(shapes))
