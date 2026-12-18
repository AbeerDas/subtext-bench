import sys, json
sys.path.insert(0, sys.argv[1])
import frontier, access
from study_cases import stamp
assert access.__file__.startswith(sys.argv[1]), access.__file__
frontier.CEILING_USD = float(sys.argv[2])
texts = [f"prompt {i}" for i in range(40)]
jobs = dict(sorted({stamp(t): (t, tuple(range(8))) for t in texts}.items()))
try:
    print("evaluate returned", frontier.evaluate("astra", "pairs", jobs, 0))
except RuntimeError as e:
    print("evaluate raised:", e)
recs = [json.loads(l) for l in open(frontier.ROOT / "astra-pairs.jsonl")]
led = [l.split() for l in open(frontier.ROOT / "ledger")]
settled = [x[2].split("-", 1)[1] for x in led if float(x[0]) < 0]
written = [r["hash"] for r in recs]
from collections import Counter
paid = Counter(settled); wr = Counter(written)
print("answered calls in ledger", len(settled), "records written", len(written))
print("prompts paid for but with no record", sum(1 for h in paid if h not in wr))
print("prompts paid for more than once", sum(1 for h, n in paid.items() if n > 1))
print("net ledger $%.4f" % sum(float(x[0]) for x in led))
