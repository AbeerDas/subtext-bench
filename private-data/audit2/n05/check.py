import sys, json, traceback
sys.path.insert(0, sys.argv[1])
import frontier, access
assert access.__file__.startswith(sys.argv[1]), access.__file__
frontier.CEILING_USD = float(sys.argv[2])
jobs = {f"h{i:03d}": (f"prompt {i}", tuple(range(8))) for i in range(40)}
try:
    frontier.evaluate("astra", "pairs", jobs, 0)
    print("evaluate returned normally")
except RuntimeError as e:
    print("evaluate raised:", e)
recs = [json.loads(l) for l in open(frontier.ROOT / "astra-pairs.jsonl")]
led = [l.split() for l in open(frontier.ROOT / "ledger")]
reserved = [x for x in led if float(x[0]) > 0]
settled = [x for x in led if float(x[0]) < 0]
net = sum(float(x[0]) for x in led)
written = {r["hash"] for r in recs}
answered_labels = [x[2] for x in settled]
print("reservations", len(reserved), "settled as answered", len(settled), "records written", len(recs))
print("net spend in ledger $%.4f" % net, "spend in written records $%.4f" % sum(r["usd"] for r in recs))
