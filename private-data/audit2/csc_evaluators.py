"""Aggregates only. How many CSC observers score the 256 scored replies, and how much observers differ in
how often they rate a reply 4 or more, against what chance alone would give."""
import csv, sys, statistics as st
from collections import defaultdict, Counter
sys.path.insert(0, sys.argv[1])
from study_cases import cases, stamp
path = sys.argv[2]
rows = cases("csc", path)
scored = {r.key for r in rows}
votes = defaultdict(list)          # evaluator -> list of 0/1 on scored replies
with open(path, encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        key = stamp([row["global_speaker"], row["context_name"]]) if False else None
        votes_key = (row["global_speaker"], row["context_name"])
        votes[row["global_evaluator"]].append((votes_key, int(row["sarcasm_score_by_evaluator"]) >= 4))
all_eval = {e: [v for _, v in xs] for e, xs in votes.items()}
n = [len(v) for v in all_eval.values()]
rates = [st.fmean(v) for v in all_eval.values() if len(v) >= 20]
p = st.fmean(x for v in all_eval.values() for x in v)
k = st.fmean(len(v) for v in all_eval.values() if len(v) >= 20)
print("evaluators", len(all_eval), "ratings per evaluator median", st.median(n), "min", min(n), "max", max(n))
print("overall high rate %.3f; SD of evaluator high rates %.3f vs %.3f from chance alone (evaluators with 20+ ratings: %d)"
      % (p, st.pstdev(rates), (p * (1 - p) / k) ** .5, len(rates)))
