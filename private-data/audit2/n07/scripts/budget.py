import sys, json
sys.path[:0] = [sys.argv[1], sys.argv[2]]
import frontier
assert str(frontier.ROOT).startswith(sys.argv[1])
frontier.CEILING_USD = 1.0
jobs = {f"h{i:03d}": (f"prompt {i}", tuple(range(8))) for i in range(40)}
try:
    print("evaluate returned", frontier.evaluate("astra", "pairs", jobs, 0))
except RuntimeError as e:
    print("evaluate raised:", e)
import time; time.sleep(1.5)
recs = [json.loads(l) for l in open(frontier.ROOT / "astra-pairs.jsonl")]
led = [l.split() for l in open(frontier.ROOT / "ledger")]
print("records written", len(recs), "| calls settled as answered in the ledger", sum(1 for x in led if float(x[0]) < 0))
