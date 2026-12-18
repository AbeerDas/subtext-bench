import sys, json
sys.path.insert(0, sys.argv[1])
import frontier
frontier.CEILING_USD = 1.0   # astra reserves about 0.17 per call and spends 0.0808
jobs = {f"h{i:03d}": (f"prompt {i}", tuple(range(8))) for i in range(40)}
try:
    frontier.evaluate("astra", "pairs", jobs, 0)
except RuntimeError as e:
    print("evaluate raised:", e)
recs = [json.loads(l) for l in open(frontier.ROOT / "astra-pairs.jsonl")]
led = [l.split() for l in open(frontier.ROOT / "ledger")]
settled = sum(1 for x in led if float(x[0]) < 0)
print("records written", len(recs), "| calls settled in the ledger as answered", settled)
