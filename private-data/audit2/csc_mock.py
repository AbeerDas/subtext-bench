"""Aggregate-only: which CSC responses carry observer 'mock' and 'clever' ratings."""
import csv, sys
from collections import Counter, defaultdict
from statistics import fmean
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
import study_cases as sc
CSC = "/Users/abeerdas/Downloads/data_part2.csv"
def num(v):
    try: return float(v)
    except ValueError: return None
rows = list(csv.DictReader(open(CSC, encoding="utf-8-sig", newline="")))
per = defaultdict(list)
for r in rows:
    per[(r["global_speaker"], r["global_context_name"])].append(r)
with_mock = {k for k, rs in per.items() if all(num(r["mock_by_evaluator"]) is not None for r in rs)}
any_mock = {k for k, rs in per.items() if any(num(r["mock_by_evaluator"]) is not None for r in rs)}
print("responses", len(per), "all four observers rated mock", len(with_mock), "any observer", len(any_mock))
writers_mock = Counter(k[0] for k in with_mock)
print("writers with mock-rated responses", len(writers_mock), "of", len({k[0] for k in per}))
print("mock_by_speaker present", sum(num(rs[0]["mock_by_speaker"]) is not None for rs in per.values()))
print("clever_by_evaluator present", sum(num(r["clever_by_evaluator"]) is not None for r in rows), "funny_by_evaluator present", sum(num(r["funny_by_evaluator"]) is not None for r in rows))
# relation of mock to sarcasm on rated
pairs = [(num(r["sarcasm_score_by_evaluator"]), num(r["mock_by_evaluator"])) for r in rows if num(r["mock_by_evaluator"]) is not None]
xs, ys = zip(*pairs); mx, my = fmean(xs), fmean(ys)
r_ = sum((x-mx)*(y-my) for x, y in pairs) / (sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys)) ** .5
print(f"Pearson sarcasm vs mock (observer) {r_:.3f}")
# among sarcastic-by-majority responses, share with mock majority >=4
sar_hi = mock_hi = both = 0
for k in with_mock:
    rs = per[k]
    s = sum(num(r["sarcasm_score_by_evaluator"]) >= 4 for r in rs) >= 3
    m = sum(num(r["mock_by_evaluator"]) >= 4 for r in rs) >= 3
    sar_hi += s; mock_hi += m; both += s and m
print("among mock-rated responses: sarcasm majority", sar_hi, "mock majority", mock_hi, "both", both)
# overlap with the 256 selected cases
sel = sc.cases("csc", CSC)
selkeys = {(c.views["full"]["situation"], c.views["full"]["reply"]) for c in sel}
ov = sum((per[k][0]["context_text"], per[k][0]["response_text"]) in selkeys for k in with_mock)
print("selected 256 cases that carry four mock ratings", ov)
# writer vs observer mock disagreement
dis = n = 0
for k in with_mock:
    sp = num(per[k][0]["mock_by_speaker"])
    if sp is None: continue
    n += 1
    hi = sum(num(r["mock_by_evaluator"]) >= 4 for r in per[k])
    if (sp >= 4 and hi <= 1) or (sp < 4 and hi >= 3): dis += 1
print(f"writer opposite to >=3 of 4 observers on mock intent: {dis} of {n}")
