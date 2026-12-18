"""Local dashboard over the committed aggregate results. Reads no private records or credentials.

python3 dashboard.py                    serve at http://127.0.0.1:8765, picking up new results within seconds
python3 dashboard.py --build out.html   write one offline file with today's results inside

It reads results/pilot.json, every results/runs/*.json and results/status.json.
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
TASKS = {"smoke", "pairs", "contrast", "cei", "csc"}


def load():
    pilot = json.loads((RESULTS / "pilot.json").read_text("utf-8"))
    runs = []
    for path in sorted((RESULTS / "runs").glob("*.json")):
        run = json.loads(path.read_text("utf-8"))
        missing = RUN_FIELDS - set(run)
        if missing:
            raise ValueError(f"{path.name} is missing {sorted(missing)}")
        if run["task"] not in TASKS or run["id"] != path.stem:
            raise ValueError(f"{path.name} names an unknown task or a different id")
        runs.append(run)
    status = json.loads((RESULTS / "status.json").read_text("utf-8"))
    return {"pilot": pilot, "runs": runs, "status": status}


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
