"""Aggregate-only checks of CSC mock-intent ratings. Prints counts, no rows."""
import csv, sys
from collections import Counter, defaultdict
from statistics import fmean
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
import study_cases as sc
import public_csc as csc
CSC = "/Users/abeerdas/Downloads/data_part2.csv"
def num(v):
    try: return float(v)
    except ValueError: return None
rows = list(csv.DictReader(open(CSC, encoding="utf-8-sig", newline="")))
per = defaultdict(list)
for r in rows:
    per[(r["global_speaker"], r["global_context_name"])].append(r)
rated = {k: rs for k, rs in per.items() if all(num(r["mock_by_evaluator"]) is not None for r in rs)}
cells = Counter()
for k, rs in rated.items():
    s = sum(num(r["sarcasm_score_by_evaluator"]) >= 4 for r in rs)
    m = sum(num(r["mock_by_evaluator"]) >= 4 for r in rs)
    cells[s, m] += 1
sar_not_mock = {m: sum(v for (s, mm), v in cells.items() if s >= 3 and mm == m) for m in range(3)}
mock_not_sar = {s: sum(v for (s2, m), v in cells.items() if m >= 3 and s2 == s) for s in range(3)}
print("sarcasm majority, mock<3, by mock votes:", sar_not_mock, "total", sum(sar_not_mock.values()))
print("mock majority, sarcasm<3, by sarcasm votes:", mock_not_sar, "total", sum(mock_not_sar.values()))
print("sarcasm<=1 and mock<=1:", sum(v for (s, m), v in cells.items() if s <= 1 and m <= 1),
      " sarcasm>=3 and mock<=1:", sum(v for (s, m), v in cells.items() if s >= 3 and m <= 1),
      " sarcasm<=1 and mock>=3:", sum(v for (s, m), v in cells.items() if s <= 1 and m >= 3))
# response-level correlation of mean ratings
xs = [fmean(num(r["sarcasm_score_by_evaluator"]) for r in rs) for rs in rated.values()]
ys = [fmean(num(r["mock_by_evaluator"]) for r in rs) for rs in rated.values()]
mx, my = fmean(xs), fmean(ys)
cor = sum((x-mx)*(y-my) for x, y in zip(xs, ys)) / (sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys)) ** .5
hs = [sum(num(r["sarcasm_score_by_evaluator"]) >= 4 for r in rs) for rs in rated.values()]
hm = [sum(num(r["mock_by_evaluator"]) >= 4 for r in rs) for rs in rated.values()]
a, b = fmean(hs), fmean(hm)
cor2 = sum((x-a)*(y-b) for x, y in zip(hs, hm)) / (sum((x-a)**2 for x in hs) * sum((y-b)**2 for y in hm)) ** .5
print(f"response-level Pearson mean sarcasm vs mean mock {cor:.3f}; high-vote counts {cor2:.3f}")
# overlap with selected 256 by writer and context id
with open(CSC, encoding="utf-8-sig", newline="") as f:
    grows, _ = csc.read_groups(f)
sel = sc.cases("csc", CSC)
selkeys = {c.key for c in sel}
ratedkeys = set(rated)
ov = sum(sc.stamp([r.writer, r.context_id]) in selkeys and (r.writer, r.context_id) in ratedkeys for r in grows)
print("selected 256 carrying mock ratings (by writer, context id):", ov)
# low-sarcasm (0-1) selected rows: how many carry mock ratings
low = sum(1 for r in grows if sc.stamp([r.writer, r.context_id]) in selkeys and r.high <= 1)
lowm = sum(1 for r in grows if sc.stamp([r.writer, r.context_id]) in selkeys and r.high <= 1 and (r.writer, r.context_id) in ratedkeys)
print("selected rows with 0-1 sarcasm votes:", low, "of which mock-rated:", lowm)
# mock among rated low-sarcasm responses
print("rated responses with 0-1 sarcasm votes:", sum(v for (s, m), v in cells.items() if s <= 1))
# all rated replies: how many contexts per role
print("roles", Counter(rs[0]["interlocutor_relationship"] for rs in rated.values()))
