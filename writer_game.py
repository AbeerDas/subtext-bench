"""A private writing game. You answer everyday text requests in an assigned stance, then label what your reply means.

python3.12 writer_game.py                            serve on port 8770 at the address it prints
python3.12 writer_game.py --data PATH --scenarios PATH --port N

It reads the situation bank in writer_scenarios.json and appends one JSON line per saved reply or skip to the
data file, ../../work/human/writer.jsonl by default. The data file must sit outside every git checkout and only
this Mac account can read it. The printed address ends in a key made at startup, and the game answers only a page
that sends it, so another program or account on this Mac can't read or change the replies. Nothing is sent
anywhere, and the page loads nothing from the internet.
"""
import argparse
import hashlib
import hmac
import http.server
import itertools
import json
import os
import random
import secrets
import threading
import uuid
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = HERE / "writer_game.html"
DEFAULT_SCENARIOS = HERE / "writer_scenarios.json"
DEFAULT_DATA = HERE.parent.parent / "work" / "human" / "writer.jsonl"
DEFAULT_PORT = 8770
APP_VERSION = "writer-game-2"
KEY_HEADER = "X-Game-Key"
# The pilot is five blocks of 8. The first result is 30 replies in each stance.
GOALS = {"pilot": 40, "first_result": 240}
# Far longer than any text reply or skip note, so these caps only stop a runaway paste.
MAX_REPLY_CHARS = 2000
MAX_NOTE_CHARS = 500
MAX_BODY_BYTES = 64 * 1024
# A stance's meaning lists, for each of the first three questions, the answer keys a reply in that stance should get,
# so a later count can compare what was asked with what came out. The two irritated stances take either strength of
# annoyance.
STANCES = [
    {"key": "happy_yes", "name": "Happy yes", "description": "Say yes and mean it. You're glad to do it.",
     "meaning": {"agreement": ["yes"], "willingness": ["comfortable"], "annoyance": ["none"]}},
    {"key": "reluctant_yes", "name": "Reluctant yes",
     "description": "Say yes, but let it show you'd rather not. You're not upset with them.",
     "meaning": {"agreement": ["yes"], "willingness": ["reluctant"], "annoyance": ["none"]}},
    {"key": "irritated_yes", "name": "Irritated yes",
     "description": "Say yes, and let your annoyance show, a little or a lot.",
     "meaning": {"agreement": ["yes"], "willingness": ["reluctant"], "annoyance": ["a_little", "clearly"]}},
    {"key": "maybe", "name": "Maybe or conditional",
     "description": "Don't fully commit. Say maybe, or yes only if something works out.",
     "meaning": {"agreement": ["conditional"], "willingness": ["neutral"], "annoyance": ["none"]}},
    {"key": "dodge", "name": "Dodge",
     "description": "Avoid committing. Stay vague, stall or change the subject, without a clear yes or no.",
     "meaning": {"agreement": ["unclear"], "willingness": ["reluctant"], "annoyance": ["none"]}},
    {"key": "soft_no", "name": "Soft no",
     "description": "Say no gently and kindly, and let it show you'd have liked to help. A sorry or another offer "
                    "can go with it.",
     "meaning": {"agreement": ["no"], "willingness": ["comfortable"], "annoyance": ["none"]}},
    {"key": "direct_no", "name": "Direct no",
     "description": "Say no plainly and calmly. No long apology, no edge.",
     "meaning": {"agreement": ["no"], "willingness": ["neutral"], "annoyance": ["none"]}},
    {"key": "irritated_no", "name": "Irritated no",
     "description": "Say no, and let your annoyance show.",
     "meaning": {"agreement": ["no"], "willingness": ["reluctant"], "annoyance": ["a_little", "clearly"]}},
]
STANCE_KEYS = [s["key"] for s in STANCES]
MEANING_KEYS = ["agreement", "willingness", "annoyance"]
# Stances whose meanings differ in exactly one of the three questions, such as a happy and a reluctant yes. A second
# reply to a situation goes to one of these where it can, so the two replies differ in one thing a reader must notice.
ONE_LABEL_APART = {frozenset((a["key"], b["key"])) for a, b in itertools.combinations(STANCES, 2)
                   if sum(a["meaning"][k] != b["meaning"][k] for k in MEANING_KEYS) == 1}
QUESTIONS = [
    {"key": "agreement", "question": "Did you agree?",
     "explain": "Yes if your reply commits to doing it. Conditional if it depends on something, or is a maybe. "
                "No if you turned it down. Unclear if your reply doesn't settle it, as in a dodge.",
     "options": [["yes", "Yes"], ["conditional", "Conditional"], ["no", "No"], ["unclear", "Unclear"]]},
    {"key": "willingness", "question": "How much did you mean to show you wanted to do it?",
     "explain": "Whether you said yes or no, how much you meant to show you wanted to do what they asked. After a no, "
                "Wanted to means you'd have liked to, as in “wish I could”. No feeling either way fits a plain answer "
                "that shows neither, as in “can't, I'm working”. Would rather not means you didn't want to. Unclear "
                "if you can't say.",
     "options": [["comfortable", "Wanted to"], ["neutral", "No feeling either way"], ["reluctant", "Would rather not"],
                 ["unclear", "Unclear"]]},
    {"key": "annoyance", "question": "How annoyed did you mean to sound?",
     "explain": "Annoyance at the person or the request, as you meant it to come across. Not at all, a little, or clearly.",
     "options": [["none", "Not at all"], ["a_little", "A little"], ["clearly", "Clearly"]]},
    {"key": "would_send", "question": "Would you really send this?",
     "explain": "Yes if you'd send these words as they are. Close if you'd send something like it with small changes. "
                "No if you never would, for example because you'd never answer this person in this stance.",
     "options": [["yes", "Yes"], ["close", "Close"], ["no", "No"]]},
    {"key": "realistic", "question": "Was the situation realistic?",
     "explain": "Picture people in the roles the setting gives. 1 means people in those roles would never text like "
                "this. 5 means it's an everyday exchange for them. It rates the situation, not your reply.",
     "options": [[1, "1"], [2, "2"], [3, "3"], [4, "4"], [5, "5"]]},
]
# A skip for stance_misfit rules out only that situation in that stance. Every other reason rules out the situation.
SKIP_REASONS = [
    ["stance_misfit", "This stance doesn't fit this situation"],
    ["implausible", "Wouldn't happen between these people"],
    ["unclear", "Hard to follow or picture"],
    ["personal", "Too close to something personal"],
    ["other", "Something else"],
]
# The bank's context field labels the earlier messages as welcome, burden or neutral. It is kept for analysis, and the
# page never shows it so it can't steer the reply.
SCENARIO_FIELDS = {"id": str, "relationship": str, "asker": str, "setting": str, "history": list,
                   "request": str, "context": str, "provenance": dict}
SENDERS = {"writer", "asker"}
REPLY_FIELDS = ["kind", "id", "scenario_id", "scenario_sha256", "stance", "reply", "agreement", "willingness",
                "annoyance", "would_send", "realistic", "shown_at", "first_key_at", "sent_at", "saved_at",
                "typing_seconds", "app_version"]
SKIP_FIELDS = ["kind", "id", "scenario_id", "scenario_sha256", "stance", "reason", "note", "shown_at", "saved_at",
               "app_version"]


class Refusal(Exception):
    """A request the game turns away, with the HTTP status and a message the page shows as it is."""

    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def private_data_path(path):
    """The resolved data file, refused inside any git checkout. Creates its folder readable only by this account."""
    path = Path(path).expanduser().resolve()
    checkout = HERE if path.is_relative_to(HERE) else next((p for p in path.parents if (p / ".git").exists()), None)
    if checkout:
        raise ValueError(f"{path} is inside the git checkout {checkout}. Replies stay out of git, "
                         f"so choose a folder outside it, such as {DEFAULT_DATA}")
    if not path.parent.exists():
        path.parent.mkdir(mode=0o700, parents=True)
        path.parent.chmod(0o700)
    if path.exists() and path.stat().st_mode & 0o077:
        path.chmod(0o600)
    return path


def scenario_sha256(scenario):
    """Fingerprint of a situation's exact text, so a reply stays tied to the version it answered."""
    return hashlib.sha256(json.dumps(scenario, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def load_scenarios(path):
    try:
        bank = json.loads(Path(path).read_text("utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"The situation bank {Path(path).name} couldn't be read: {error}") from None
    scenarios = bank.get("scenarios") if isinstance(bank, dict) else None
    if not isinstance(scenarios, list) or not scenarios:
        raise ValueError(f"{Path(path).name} must be an object whose scenarios field is a non-empty list")
    seen = set()
    for n, s in enumerate(scenarios, 1):
        if not isinstance(s, dict):
            raise ValueError(f"{Path(path).name} situation {n} is not an object")
        name = s.get("id", f"number {n}")
        wrong = [k for k, kind in SCENARIO_FIELDS.items() if not isinstance(s.get(k), kind)]
        if wrong:
            raise ValueError(f"{Path(path).name} situation {name} is missing or has the wrong type for {wrong}")
        if not s["request"].strip() or s["id"] in seen:
            raise ValueError(f"{Path(path).name} situation {name} has an empty request or a repeated id")
        if not all(isinstance(m, dict) and m.get("from") in SENDERS and isinstance(m.get("text"), str)
                   for m in s["history"]):
            raise ValueError(f"{Path(path).name} situation {name} has an earlier message not from the writer or "
                             f"the asker, or without text")
        if not isinstance(s["provenance"].get("written_by"), str):
            raise ValueError(f"{Path(path).name} situation {name} doesn't say who wrote it in provenance.written_by")
        seen.add(s["id"])
    return scenarios


def read_records(path):
    """Every saved reply and skip, oldest first. A line that can't be read stops the game rather than being dropped."""
    try:
        lines = Path(path).read_text("utf-8").splitlines()
    except FileNotFoundError:
        return []
    records = []
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except ValueError:
            raise ValueError(f"{Path(path).name} line {n} is not valid JSON. Fix or remove that line by hand.") from None
        if not isinstance(record, dict) or record.get("kind") not in ("reply", "skip") or not all(
                isinstance(record.get(k), str) for k in ("id", "scenario_id", "stance")):
            raise ValueError(f"{Path(path).name} line {n} is not a saved reply or skip. Fix or remove that line by hand.")
        records.append(record)
    return records


def append_record(path, record):
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    with os.fdopen(fd, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def undone_path(path):
    """The private file that keeps a copy of every undone record, beside the data file."""
    return path.with_name(path.stem + "-undone" + path.suffix)


def drop_last_record(path, last_id, scenarios):
    """Removes the newest line when it is the record the page means, by writing a copy and swapping it in.

    It refuses when the game wouldn't offer that record's situation and stance again, as after situations are added
    to the bank, since the page could then only show the reply rather than put it back. A copy of the record goes to
    the undone file first, so the reply survives even if the answer never reaches the page.
    """
    records = read_records(path)
    if not records:
        raise Refusal(409, "There is nothing saved to undo.")
    last = records[-1]
    if last["id"] != last_id:
        raise Refusal(409, "The last save changed since this page loaded, perhaps in another tab. Nothing was undone.")
    again = next_item(scenarios, records[:-1])
    if again is None or (again["scenario"]["id"], again["stance"], again["scenario_sha256"]) != (
            last["scenario_id"], last["stance"], last.get("scenario_sha256")):
        raise Refusal(409, "The situation bank changed since that save, so undo couldn't bring the same situation "
                           "and stance back. Nothing was undone.")
    append_record(undone_path(path), {**last, "undone_at": now_utc()})
    temporary = path.with_name(path.name + ".undo")
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in records[:-1])
        f.flush()
        os.fsync(f.fileno())
    os.replace(temporary, path)
    return records[-1]


def draw_order(scenario_id):
    return hashlib.sha256(f"writer-game:{scenario_id}".encode()).hexdigest()


def next_item(scenarios, records):
    """The next situation and stance, worked out only from what is saved, so a restart continues where it stopped.

    Every block of 8 replies uses each stance once, in an order shuffled per block. A skip doesn't use up its stance.
    A skip because the stance doesn't fit rules out that situation in that stance only, and any other skip rules out
    the situation for good. Of the situations open to the stance, the one with fewest replies goes first, so every
    situation has a reply before any gets a second. Ties go to the earlier messages' context (welcome, burden or
    neutral) this stance has had least, so no stance gathers on one kind. Next come situations whose earlier reply
    is in a stance one label apart from this one, the kind of pair made least so far first, so a happy and a
    reluctant yes get paired about as often as a yes and a no. Last comes a fixed shuffle of the bank. None once no
    stance left in the block has a situation to go with it.
    """
    replies = [r for r in records if r["kind"] == "reply"]
    misfits = {(r["scenario_id"], r["stance"]) for r in records
               if r["kind"] == "skip" and r.get("reason") == "stance_misfit"}
    dropped = {r["scenario_id"] for r in records if r["kind"] == "skip" and r.get("reason") != "stance_misfit"}
    block, done = divmod(len(replies), len(STANCES))
    used_in_block = {r["stance"] for r in replies[len(replies) - done:]}
    stances_of = defaultdict(set)
    for r in replies:
        stances_of[r["scenario_id"]].add(r["stance"])
    context_of = {s["id"]: s["context"] for s in scenarios}
    context_uses = Counter((context_of.get(r["scenario_id"]), r["stance"]) for r in replies)
    pairs_made = Counter(frozenset(stances) for stances in stances_of.values() if len(stances) == 2)

    def same_pairs_made(scenario, stance):
        """How many one-label pairs like the one this pick would make exist already. A pick that makes no such pair
        gets a count above any real one, so it comes after every pick that does."""
        pairs = [frozenset((stance, earlier)) for earlier in stances_of[scenario["id"]]]
        return min((pairs_made[p] for p in pairs if p in ONE_LABEL_APART), default=len(replies) + 1)

    for stance in random.Random(f"writer-game-block-{block}").sample(STANCE_KEYS, len(STANCE_KEYS)):
        if stance in used_in_block:
            continue
        pool = [s for s in scenarios if s["id"] not in dropped and stance not in stances_of[s["id"]]
                and (s["id"], stance) not in misfits]
        if pool:
            pick = min(pool, key=lambda s: (len(stances_of[s["id"]]), context_uses[(s["context"], stance)],
                                            same_pairs_made(s, stance), draw_order(s["id"])))
            return {"scenario": pick, "scenario_sha256": scenario_sha256(pick), "stance": stance,
                    "block": block + 1, "position": done + 1}
    return None


def game_state(scenarios_path, data_path):
    scenarios = load_scenarios(scenarios_path)
    records = read_records(data_path)
    replies = [r for r in records if r["kind"] == "reply"]
    by_id = {s["id"]: s for s in scenarios}
    last = None
    if records:
        r = records[-1]
        scenario = by_id.get(r["scenario_id"], {})
        last = {"id": r["id"], "kind": r["kind"], "stance": r["stance"],
                "asker": scenario.get("asker"), "request": scenario.get("request")}
    def shown(path):
        return str(path).replace(str(Path.home()), "~", 1)

    return {
        "stances": STANCES, "questions": QUESTIONS, "skip_reasons": SKIP_REASONS, "goals": GOALS,
        "limits": {"reply": MAX_REPLY_CHARS, "note": MAX_NOTE_CHARS}, "data_file": shown(data_path),
        "undone_file": shown(undone_path(data_path)),
        "counts": {"replies": len(replies), "skips": len(records) - len(replies),
                   "per_stance": {k: sum(r["stance"] == k for r in replies) for k in STANCE_KEYS}},
        "next": next_item(scenarios, records), "last": last,
    }


def now_utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def utc_time(body, key):
    value = body.get(key)
    if isinstance(value, str) and value.endswith("Z"):
        try:
            datetime.fromisoformat(value)
            return value
        except ValueError:
            pass
    raise Refusal(400, f"{key} must be a UTC time ending in Z")


def choice(body, question):
    value = body.get(question["key"])
    if isinstance(value, bool) or value not in [o[0] for o in question["options"]]:
        raise Refusal(400, f"Choose an answer for “{question['question']}”")
    return value


def check_current(body, item):
    if item is None:
        raise Refusal(409, "There is nothing left to answer.")
    if (body.get("scenario_id"), body.get("stance"), body.get("scenario_sha256")) != (
            item["scenario"]["id"], item["stance"], item["scenario_sha256"]):
        raise Refusal(409, "The game moved on since this page loaded, perhaps in another tab. "
                           "The current situation is shown now.")


def reply_record(body, item):
    check_current(body, item)
    text = body.get("reply")
    if not isinstance(text, str) or not text.strip() or len(text) > MAX_REPLY_CHARS:
        raise Refusal(400, f"Write a reply of 1 to {MAX_REPLY_CHARS} characters")
    seconds = body.get("typing_seconds")
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or not 0 <= seconds <= 86400:
        raise Refusal(400, "typing_seconds must be a number of seconds from 0 to one day")
    record = {"kind": "reply", "id": uuid.uuid4().hex, "scenario_id": item["scenario"]["id"],
              "scenario_sha256": item["scenario_sha256"], "stance": item["stance"], "reply": text.strip()}
    record.update({q["key"]: choice(body, q) for q in QUESTIONS})
    record.update({k: utc_time(body, k) for k in ("shown_at", "first_key_at", "sent_at")})
    record.update({"saved_at": now_utc(), "typing_seconds": round(float(seconds), 1), "app_version": APP_VERSION})
    return record


def skip_record(body, item):
    check_current(body, item)
    reason, note = body.get("reason"), body.get("note", "")
    if reason not in [r[0] for r in SKIP_REASONS]:
        raise Refusal(400, "Choose a reason for skipping")
    if not isinstance(note, str) or len(note) > MAX_NOTE_CHARS:
        raise Refusal(400, f"The note can be at most {MAX_NOTE_CHARS} characters")
    return {"kind": "skip", "id": uuid.uuid4().hex, "scenario_id": item["scenario"]["id"],
            "scenario_sha256": item["scenario_sha256"], "stance": item["stance"], "reason": reason,
            "note": note.strip(), "shown_at": utc_time(body, "shown_at"), "saved_at": now_utc(),
            "app_version": APP_VERSION}


class Server(http.server.ThreadingHTTPServer):
    def __init__(self, port, scenarios_path, data_path):
        self.scenarios_path = Path(scenarios_path)
        self.data_path = private_data_path(data_path)
        self.key = secrets.token_urlsafe(24)
        self.lock = threading.RLock()
        super().__init__(("127.0.0.1", port), Handler)

    def address(self):
        """The page's address. The key sits after the #, which a browser never sends to the server."""
        return f"http://127.0.0.1:{self.server_address[1]}/#{self.key}"

    def state(self):
        with self.lock:
            return game_state(self.scenarios_path, self.data_path)

    def save(self, make_record, body):
        with self.lock:
            item = next_item(load_scenarios(self.scenarios_path), read_records(self.data_path))
            append_record(self.data_path, make_record(body, item))
            return self.state()

    def undo(self, body):
        with self.lock:
            undone = drop_last_record(self.data_path, body.get("last_id"), load_scenarios(self.scenarios_path))
            return {"undone": undone, **self.state()}


class Handler(http.server.BaseHTTPRequestHandler):
    def local_origin(self):
        """Only this Mac's own page may call the game. A wrong Host means another site reached it by DNS rebinding."""
        port = self.server.server_address[1]
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        origin = self.headers.get("Origin")
        if self.headers.get("Host") not in hosts or (origin is not None and origin not in {"http://" + h for h in hosts}):
            self.send_error(403)
            return False
        return True

    def do_GET(self):
        if not self.local_origin():
            return
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif path == "/api/state":
            self.answer(self.server.state)
        else:
            self.send_error(404)

    def do_POST(self):
        if not self.local_origin():
            return
        actions = {"/api/reply": lambda b: self.server.save(reply_record, b),
                   "/api/skip": lambda b: self.server.save(skip_record, b),
                   "/api/undo": self.server.undo}
        action = actions.get(self.path)
        if action is None:
            self.send_error(404)
            return
        if self.headers.get_content_type() != "application/json":
            self.send_error(415)
            return
        self.answer(lambda: action(self.body()))

    def body(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY_BYTES:
            raise Refusal(413, "That request is too large")
        try:
            body = json.loads(self.rfile.read(length) or b"null")
        except ValueError:
            body = None
        if not isinstance(body, dict):
            raise Refusal(400, "The request must be one JSON object")
        return body

    def answer(self, work):
        """Runs an /api request. Each must carry the startup key, which only the page opened from the printed
        address has, so a program on this Mac that reaches the port can't read, add or undo replies."""
        try:
            if not hmac.compare_digest(self.headers.get(KEY_HEADER, "").encode(), self.server.key.encode()):
                raise Refusal(403, "Open the game from the address writer_game.py printed in Terminal. It ends in a "
                                   "key, and the game answers only a page that has it.")
            body, status = work(), 200
        except Refusal as refusal:
            body, status = {"error": str(refusal)}, refusal.status
        except (OSError, ValueError) as error:
            body, status = {"error": str(error)}, 500
        self.send(status, json.dumps(body, ensure_ascii=False).encode(), "application/json")

    def send(self, status, body, kind):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--data", type=Path, default=DEFAULT_DATA, help="private file the replies are appended to")
    cli.add_argument("--scenarios", type=Path, default=DEFAULT_SCENARIOS, help="the situation bank")
    cli.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = cli.parse_args()
    try:
        server = Server(args.port, args.scenarios, args.data)
        server.state()
    except (OSError, ValueError) as error:
        cli.error(str(error))
    print(f"Writer game at {server.address()}  (Ctrl+C to stop)")
    print("Open that whole address. The part after the # is a key that keeps other programs on this Mac out.")
    print(f"Replies are saved only to {server.data_path}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
