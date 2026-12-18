"""Aggregate noise floors: expected Brier of the true vote distribution, 1 - sum p^2, estimated unbiasedly per item."""
import os, sys
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
from study_cases import cases
W = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work"
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
def floor(rows):
    tot = 0
    for r in rows:
        n = sum(r.counts)
        s2 = (sum(c * c for c in r.counts) - n) / (n * (n - 1))
        tot += 1 - s2
    return tot / len(rows), len(rows)
for task, path in (("pairs", TSV), ("cei", W + "/cei"), ("contrast", TSV)):
    rows = cases(task, path)
    k = len(rows[0].options)
    f, n = floor(rows)
    print(task, "rows", n, "options", k, "even", round(1 - 1 / k, 3), "floor", round(f, 3), "range", round(1 - 1 / k - f, 3))
