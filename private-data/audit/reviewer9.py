import sys
from collections import defaultdict
from pathlib import Path
from statistics import fmean
REPO = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
sys.path.insert(0, str(REPO))
import circa_baseline as cb, study_cases as sc, grade
from public_circa import iter_circa
CIRCA = Path.home() / "Downloads/circa-data.tsv"
with CIRCA.open(encoding="utf-8-sig", newline="") as f:
    allrows = list(iter_circa(f))
settings_by_reply = defaultdict(set)
for r, _ in allrows:
    settings_by_reply[cb.tokenize(r["answer-Y"])].add(r["context"].strip())
for t in ("pairs", "contrast"):
    rows = sc.cases(t, CIRCA)
    other = [len(settings_by_reply[cb.tokenize(r.views["full"]["Y"])] - {r.views["full"]["context"].strip()}) > 0 for r in rows]
    print(t, f"rows whose exact reply also appears in another setting: {sum(other)}/{len(rows)}")
