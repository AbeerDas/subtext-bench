import json, sys, tempfile, http.client, threading
from pathlib import Path
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
import writer_game as wg
real = wg.load_scenarios(wg.DEFAULT_SCENARIOS)
folder = Path(tempfile.mkdtemp())
bank = folder / "bank.json"
bank.write_text(json.dumps({"scenarios": real[:60]}), "utf-8")
server = wg.Server(0, bank, folder / "human" / "writer.jsonl")
threading.Thread(target=server.serve_forever, daemon=True).start()
port = server.server_address[1]
def call(method, path, body=None):
    c = http.client.HTTPConnection("127.0.0.1", port)
    c.request(method, path, None if body is None else json.dumps(body), {"Content-Type": "application/json"})
    r = c.getresponse(); return r.status, json.loads(r.read())
_, s = call("GET", "/api/state")
item = s["next"]
body = {"scenario_id": item["scenario"]["id"], "scenario_sha256": item["scenario_sha256"], "stance": item["stance"],
        "reply": "a reply the owner wants to fix", "agreement": "yes", "willingness": "reluctant", "annoyance": "none",
        "would_send": "yes", "realistic": 4, "shown_at": "2026-12-18T10:00:00.000Z", "first_key_at": "2026-12-18T10:00:01.000Z",
        "sent_at": "2026-12-18T10:00:05.000Z", "typing_seconds": 4}
st, s = call("POST", "/api/reply", body)
print("saved", st, item["scenario"]["id"], item["stance"])
# The bank gains its other 60 situations between the save and the undo.
bank.write_text(json.dumps({"scenarios": real}), "utf-8")
st, s = call("POST", "/api/undo", {"last_id": s["last"]["id"]})
u = s["undone"]
print("undo", st, "undone", u["scenario_id"], u["stance"], "| next after undo", s["next"]["scenario"]["id"], s["next"]["stance"])
print("page restores draft?", s["next"]["scenario"]["id"] == u["scenario_id"] and s["next"]["stance"] == u["stance"])
print("lines left in file", len((folder / "human" / "writer.jsonl").read_text().splitlines()))
print("files in folder", sorted(p.name for p in (folder / "human").iterdir()))
server.shutdown()
