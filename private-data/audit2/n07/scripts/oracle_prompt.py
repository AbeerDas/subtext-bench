"""Like oracle.py, but the fake reads the answer list from the prompt text itself and never sees the order field."""
import json, os, sys
sys.path[:0] = [sys.argv[1], sys.argv[2]]
import answer_order, frontier
from study_cases import cases, stamp
assert str(frontier.ROOT).startswith(sys.argv[1])
opts = list(answer_order.CIRCA_OPTIONS)
assert not any(", " in o for o in opts)
def shares(counts):
    n = sum(counts); raw = [100 * c // n for c in counts]
    raw[max(range(len(raw)), key=lambda i: counts[i])] += 100 - sum(raw)
    return raw
for task in ("pairs", "contrast"):
    rows = cases(task, os.environ["TSV"])
    jobs = frontier.jobs_for(task)
    by_hash = {}
    for r in rows:
        a = answer_order.assign(task, rows)[r.key] if False else None
    assigned = answer_order.assign(task, rows)
    for r in rows:
        by_hash.setdefault(stamp(answer_order.ordered_prompt(task, r, "full", assigned[r.key])), r)
    mismatch = 0
    with open(frontier.ROOT / f"astra-{task}.jsonl", "w") as f:
        for h, (text, order) in jobs.items():
            shown = text.split("in this order: ", 1)[1].split(".", 1)[0].split(", ")
            read_order = [opts.index(s) for s in shown]
            mismatch += read_order != list(order)
            truth = shares(by_hash[h].counts)
            f.write(json.dumps(dict(hash=h, model="gpt-6.3-astra", order=list(order), status=200,
                text=json.dumps([truth[k] for k in read_order]), finish="stop", input=1, output=1, reasoning=0,
                resolved="fake", usd=0.0, cut=False)) + "\n")
    print(task, "prompts whose shown list differs from the order field", mismatch)
