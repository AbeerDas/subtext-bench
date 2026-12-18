import sys, json, threading, time
sys.path.insert(0, sys.argv[1])
import frontier, access
from study_cases import stamp
assert access.__file__.startswith(sys.argv[1])
frontier.CEILING_USD = 100
texts = [f"prompt {i}" for i in range(40)]
jobs = dict(sorted({stamp(t): (t, tuple(range(8))) for t in texts}.items()))
threading.Timer(float(sys.argv[2]), lambda: (frontier.ROOT / "STOP").touch()).start()
try:
    print("evaluate returned", frontier.evaluate("astra", "pairs", jobs, 0))
except RuntimeError as e:
    print("evaluate raised:", e)
recs = [json.loads(l) for l in open(frontier.ROOT / "astra-pairs.jsonl")]
led = [l.split() for l in open(frontier.ROOT / "ledger")]
print("answered calls in ledger", sum(float(x[0]) < 0 for x in led), "records written", len(recs))
