"""Build a frontier-shaped run file from even-split forecasts (no model output) and see if the dashboard loads it."""
import json, sys
from pathlib import Path
import grade, dashboard
from study_cases import cases
for task in ("pairs", "contrast"):
    rows = cases(task, sys.argv[1])
    even = {r.key: [1/8]*8 for r in rows}
    record = grade.analyze(task, rows, {"full": even})
    model = dict(label="Fake", provider="X", settings="s", **record,
                 run=dict(model="m", returned=200, usd=0.0))
    run = dict(schema=1, id=f"2026-12-18-frontier-{task}", date="2026-12-18", task=task, view="full", title="t",
               summary="s", comparable_to_pilot=False, setting_note="shuffled order", caveat="c",
               yardsticks=[], models={"fake": model}, comparison={})
    (dashboard.RESULTS / "runs" / f"{run['id']}.json").write_text(json.dumps(run))
    try:
        dashboard.load(); print(task, "dashboard loads")
    except ValueError as e:
        print(task, "dashboard refuses:", e)
    (dashboard.RESULTS / "runs" / f"{run['id']}.json").unlink()
