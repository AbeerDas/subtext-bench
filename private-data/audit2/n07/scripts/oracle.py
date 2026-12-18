"""Fake round4 records in the scratch folder only: an oracle answering the true vote shares in the order shown."""
import json, os, sys
sys.path[:0] = [sys.argv[1], sys.argv[2]]   # scratch frontier copy first, then the clean repo copy
import answer_order, frontier
from study_cases import cases, stamp
assert str(frontier.ROOT).startswith(sys.argv[1]), frontier.ROOT
def shares(counts):
    n = sum(counts); raw = [100 * c // n for c in counts]
    raw[max(range(len(raw)), key=lambda i: counts[i])] += 100 - sum(raw)
    return raw
for task in ("pairs", "contrast"):
    rows = cases(task, os.environ["TSV"])
    jobs = frontier.jobs_for(task)
    assigned = answer_order.assign(task, rows)
    by_hash = {}
    for r in rows:
        by_hash.setdefault(stamp(answer_order.ordered_prompt(task, r, "full", assigned[r.key])), []).append(r)
    clash = sum(1 for v in by_hash.values() if len({tuple(x.counts) for x in v}) > 1)
    with open(frontier.ROOT / f"astra-{task}.jsonl", "w") as f:
        for h, (text, order) in jobs.items():
            truth = shares(by_hash[h][0].counts)
            f.write(json.dumps(dict(hash=h, model="gpt-6.3-astra", order=list(order), status=200,
                text=json.dumps([truth[k] for k in order]), finish="stop", input=1, output=1, reasoning=0,
                resolved="fake", usd=0.0, cut=False)) + "\n")
    print(task, "rows", len(rows), "distinct prompts", len(jobs), "prompts shared by rows with different votes", clash)
