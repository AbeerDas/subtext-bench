"""Aggregate-only: refusal and conditional coverage in sampled Circa items."""
import sys
from collections import Counter
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
sys.path.insert(0, ".")
import study_cases as sc
from coverage import REQUEST_Q, INVITE_Q, circa_rows
TSV = "/Users/abeerdas/Downloads/circa-data.tsv"
print("options", sc.cases("pairs", TSV)[0].options)
for task in ("pairs", "contrast"):
    cases = sc.cases(task, TSV)
    maj = Counter()
    invite_no = 0
    request_rows = 0
    for c in cases:
        d = dict(zip(c.options, c.counts))
        n = sum(c.counts)
        top = [k for k, v in d.items() if v * 2 > n]
        maj[top[0] if top else "no majority"] += 1
        if INVITE_Q.search(c.views["full"]["X"]) or REQUEST_Q.search(c.views["full"]["X"]):
            request_rows += 1
            if d["No"] + d["Probably no"] > n / 2:
                invite_no += 1
    print(task, "majority labels", dict(maj))
    print(task, "invite or request rows", request_rows, "of which read as no/probably no by most readers", invite_no)
# full release: invites/requests with no-side majority
rows = list(circa_rows())
inv = [r for r in rows if INVITE_Q.search(r["question-X"]) or REQUEST_Q.search(r["question-X"])]
g = Counter(r["goldstandard1"].strip() for r in inv)
print("release invite/request rows", len(inv), "gold labels", g.most_common(6))
