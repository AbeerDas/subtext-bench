import json, sys, tempfile, http.client, threading
from pathlib import Path
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
import writer_game as wg
folder = Path(tempfile.mkdtemp())
bank = folder / "bank.json"
bank.write_text(json.dumps({"scenarios": wg.load_scenarios(wg.DEFAULT_SCENARIOS)}), "utf-8")
data = folder / "human" / "writer.jsonl"
server = wg.Server(0, bank, data)
threading.Thread(target=server.serve_forever, daemon=True).start()
port = server.server_address[1]
def call(method, path, body=None):
    c = http.client.HTTPConnection("127.0.0.1", port)
    c.request(method, path, None if body is None else json.dumps(body), {"Content-Type": "application/json"})
    r = c.getresponse(); return r.status, json.loads(r.read())
for n in range(3):
    item = call("GET", "/api/state")[1]["next"]
    call("POST", "/api/reply", {"scenario_id": item["scenario"]["id"], "scenario_sha256": item["scenario_sha256"], "stance": item["stance"],
        "reply": f"private reply {n}", "agreement": "no", "willingness": "neutral", "annoyance": "none", "would_send": "yes", "realistic": 4,
        "shown_at": "2026-12-18T10:00:00.000Z", "first_key_at": "2026-12-18T10:00:01.000Z", "sent_at": "2026-12-18T10:00:05.000Z", "typing_seconds": 4})
print("file mode", oct(data.stat().st_mode & 0o777), "lines", len(data.read_text().splitlines()))
# A caller with no page, no cookie and no Origin, as any process on the Mac can be.
taken = []
while True:
    last = call("GET", "/api/state")[1]["last"]
    if not last: break
    status, out = call("POST", "/api/undo", {"last_id": last["id"]})
    taken.append(out["undone"]["reply"])
print("read back by a plain local caller", taken, "| lines left", len(data.read_text().splitlines()))
server.shutdown()
