"""Local dashboard over the committed aggregate results. Reads no private records or credentials.

python3 dashboard.py                    serve at http://127.0.0.1:8765, picking up new results within seconds
python3 dashboard.py --build out.html   write one offline file with today's results inside

It reads results/pilot.json, every results/runs/*.json, results/status.json and, when present,
results/references.json, the free forecasts each chart compares models with, and results/diagnostics/*.json,
the order and wording checks that are not scores of their own.
"""
import argparse
import http.server
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
TEMPLATE = HERE / "dashboard.html"
DATA_SLOT = "/*DATA*/null"
RUN_FIELDS = {"schema", "id", "date", "title", "summary", "task", "comparable_to_pilot", "caveat", "models"}
MODEL_FIELDS = {"label", "provider", "settings", "views", "run"}
# What the dashboard reads from each model, per test, beyond the full-context score.
TASK_FIELDS = {
    "smoke": set(),
    "pairs": {"delta", "interval"},
    "contrast": {"by_screen"},
    "cei": {"confidence"},
    "csc": {"sarcasm"},
}
TASK_VIEWS = {"smoke": {"full"}, "pairs": {"answer", "qa", "full"}, "contrast": {"full"}, "cei": {"full"}, "csc": {"answer", "full"}}
REFERENCE_FIELDS = {"key", "label", "description", "loss"}
DIAGNOSTIC_FIELDS = {"schema", "id", "date", "title", "summary", "models", "returned", "usd"}
# What the dashboard reads from each reference, per test, beyond its loss.
REFERENCE_TASK_FIELDS = {"pairs": set(), "contrast": {"by_screen"}, "cei": {"favorite_vote_share"}, "csc": set()}


def read(path):
    try:
        return json.loads(path.read_text("utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"{path.name}: {error}") from None


def check_run(path, run):
    if not isinstance(run, dict):
        raise ValueError(f"{path.name} must hold one JSON object")
    missing = RUN_FIELDS - set(run)
    if missing:
        raise ValueError(f"{path.name} is missing {sorted(missing)}")
    if run["task"] not in TASK_FIELDS or run["id"] != path.stem:
        raise ValueError(f"{path.name} names an unknown test or a different id")
    # A run lists its views when it asked fewer than the pilot did, as the frontier check asked only the full view.
    views = set(run.get("views") or TASK_VIEWS[run["task"]])
    fields = TASK_FIELDS[run["task"]] if "answer" in views or run["task"] != "pairs" else set()
    for key, model in run["models"].items():
        lacking = (MODEL_FIELDS | fields) - set(model)
        lacking |= {"run." + f for f in ("model", "returned", "usd") if f not in model.get("run", {})}
        lacking |= {"views." + v for v in views if v not in model.get("views", {})}
        if lacking:
            raise ValueError(f"{path.name} model {key} is missing {sorted(lacking)}")


def check_references(path, references):
    if not isinstance(references, dict) or references.get("schema") != 1 or not isinstance(references.get("tests"), dict):
        raise ValueError(f"{path.name} must hold one JSON object with schema 1 and its tests")
    for task, test in references["tests"].items():
        if task not in REFERENCE_TASK_FIELDS:
            raise ValueError(f"{path.name} names an unknown test {task}")
        missing = {"rows", "references"} - set(test)
        if missing:
            raise ValueError(f"{path.name} test {task} is missing {sorted(missing)}")
        if not test["references"]:
            raise ValueError(f"{path.name} test {task} lists no references")
        for reference in test["references"]:
            lacking = (REFERENCE_FIELDS | REFERENCE_TASK_FIELDS[task]) - set(reference)
            if lacking:
                raise ValueError(f"{path.name} {task} reference {reference.get('key')} is missing {sorted(lacking)}")


def check_diagnostic(path, diagnostic):
    if not isinstance(diagnostic, dict):
        raise ValueError(f"{path.name} must hold one JSON object")
    missing = DIAGNOSTIC_FIELDS - set(diagnostic)
    if missing:
        raise ValueError(f"{path.name} is missing {sorted(missing)}")
    if diagnostic["id"] != path.stem:
        raise ValueError(f"{path.name} names a different id")


def load():
    pilot = read(RESULTS / "pilot.json")
    runs = []
    for path in sorted((RESULTS / "runs").glob("*.json")):
        run = read(path)
        check_run(path, run)
        runs.append(run)
    diagnostics = []
    for path in sorted((RESULTS / "diagnostics").glob("*.json")):
        diagnostic = read(path)
        check_diagnostic(path, diagnostic)
        diagnostics.append(diagnostic)
    status = read(RESULTS / "status.json")
    references = None
    path = RESULTS / "references.json"
    if path.exists():
        references = read(path)
        check_references(path, references)
    return {"pilot": pilot, "runs": runs, "diagnostics": diagnostics, "status": status, "references": references}


def build(data):
    template = TEMPLATE.read_text("utf-8")
    if template.count(DATA_SLOT) != 1:
        raise ValueError("The template needs exactly one data slot")
    return template.replace(DATA_SLOT, json.dumps(data, allow_nan=False).replace("<", "\\u003c"))


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/data.json":
            try:
                body, status = json.dumps(load(), allow_nan=False).encode(), 200
            except (OSError, ValueError) as error:
                body, status = json.dumps({"error": str(error)}).encode(), 500
            kind = "application/json"
        elif path in ("/", "/index.html"):
            body, status, kind = TEMPLATE.read_bytes(), 200, "text/html; charset=utf-8"
        else:
            self.send_error(404)
            return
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
    cli.add_argument("--build", type=Path, help="write a single offline HTML file instead of serving")
    cli.add_argument("--port", type=int, default=8765)
    args = cli.parse_args()
    if args.build:
        args.build.write_text(build(load()), encoding="utf-8")
        print("Wrote", args.build)
        return
    load()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"Subtext Bench dashboard at http://127.0.0.1:{args.port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
