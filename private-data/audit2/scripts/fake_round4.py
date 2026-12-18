"""Write fake round4 records in the scratch copy: an oracle that answers the true vote shares in the shown order."""
import json, os, sys
sys.path.insert(0, sys.argv[1])  # scratch frontier folder
import answer_order, frontier
from study_cases import cases, stamp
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
        h = stamp(answer_order.ordered_prompt(task, r, "full", assigned[r.key]))
        by_hash.setdefault(h, r)
    with open(f"{sys.argv[1]}/round4/astra-{task}.jsonl", "w") as f:
        for h, (text, order) in jobs.items():
            truth = shares(by_hash[h].counts)
            f.write(json.dumps(dict(hash=h, model="gpt-6.3-astra", order=list(order), status=200,
                text=json.dumps([truth[k] for k in order]), finish="stop", input=1, output=1, reasoning=0,
                resolved="fake", usd=0.0, cut=False)) + "\n")
    print(task, "jobs", len(jobs), "rows", len(rows))
