"""Gate G2, ticket T-006. Check saved shuffled prompts against their stored orders, then measure each model's
lean toward listed slots on Circa pairs and the flipped-meaning set. Rule in docs/followup-protocol.md,
"Position lean for gate G2, fixed before the table is built".

W=... TSV=... CSC=... PYTHONPATH=../outputs/subtext-bench python3.12 position_lean.py ../outputs/subtext-bench/results
Writes diagnostics/2026-12-18-position-lean.json.
"""
import json
import sys
from pathlib import Path
from statistics import fmean
from types import SimpleNamespace

import answer_order
import grade
from forecast_task import parse
from lineup import SOURCES
from lineup_aggregate import LABELS, ORIGINAL_ELEVEN, write_diag
from study_cases import cases, stamp

W = Path(__file__).resolve().parent
TASKS = ("pairs", "contrast")
LEAN = .05


def saved(name, task):
    """The first usable record per fingerprint, from the shuffled reruns or else the frontier check."""
    for path in (W / "round5" / f"{name}-{task}-main.jsonl", W / "round4" / f"{name}-{task}.jsonl"):
        if path.exists():
            first = {}
            for r in map(json.loads, path.open()):
                if r["status"] == 200 and not r.get("cut"):
                    first.setdefault(r["hash"], r)
            return first, path.parent.name
    return None, None


def main(out):
    plans = {}
    for task in TASKS:
        rows = cases(task, SOURCES[task])
        assigned = answer_order.assign(task, rows)
        plans[task] = (rows, {stamp(answer_order.ordered_prompt(task, r, "full", assigned[r.key])): r for r in rows}, assigned)
    result, mismatches = {}, []
    for name in ORIGINAL_ELEVEN:
        excess, sources, checked = {}, set(), 0
        for task in TASKS:
            first, source = saved(name, task)
            rows, by_hash, assigned = plans[task]
            if first is None or set(first) != set(by_hash):
                break
            sources.add(source)
            for digest, r in first.items():
                row, order = by_hash[digest], tuple(r["order"])
                checked += 1
                if order != assigned[row.key] or stamp(answer_order.ordered_prompt(task, row, "full", order)) != digest:
                    mismatches.append([name, task, row.key])
                shown = parse(r["text"], len(order))
                votes = sum(row.counts)
                excess[row.key] = None if shown is None else [shown[k] / 100 - row.counts[order[k]] / votes for k in range(len(order))]
        else:
            # Pair numbers restart in each test, so each unit and stratum is tagged with its test before resampling.
            all_rows = [SimpleNamespace(key=r.key, unit=(task, r.unit), group=(task, r.group))
                        for task in TASKS for r in plans[task][0]]
            slots = []
            for k in range(8):
                mean = fmean(e[k] for e in excess.values() if e is not None)
                delta = {r.key: excess[r.key][k] if excess[r.key] is not None else mean for r in all_rows}
                slots.append(dict(slot=k + 1, excess=mean, interval=grade.bootstrap(all_rows, delta)))
            # The rule as committed counts extra probability on a slot. Too little on a slot was added when the table was built.
            written = [s["slot"] for s in slots if s["excess"] >= LEAN and s["interval"][0] > 0]
            either = [s["slot"] for s in slots if abs(s["excess"]) >= LEAN and (s["interval"][0] > 0 or s["interval"][1] < 0)]
            result[name] = dict(label=LABELS[name][0], records=checked, source=sorted(sources), unusable=sum(e is None for e in excess.values()),
                                rows=len(all_rows), slots=slots, lean_slots=written, clear_lean=bool(written),
                                lean_slots_either_direction=either)
    write_diag(out, "2026-12-18-position-lean", dict(
        title="Probability by listed slot, against the readers",
        summary=("For each model, the probability it put in each listed slot minus the share of readers who chose the "
                 "answer shown there, averaged over the 400 shuffled Circa items. A positive number means the model "
                 "favours that slot whatever answer sits in it."),
        rule=("Gate G2 in TICKETS.md, fixed in docs/followup-protocol.md at cb7bd7f before this table was built. A clear "
              "lean is an average excess of .05 or more in any slot with its interval excluding zero, so only extra "
              "probability counts. Any saved prompt that doesn't match its stored order is a bug. The field "
              "lean_slots_either_direction also counts too little probability on a slot, a reading chosen only when "
              "the table was built and reported as a departure from the rule."),
        mismatched_records=len(mismatches), models=result, returned=0, usd=0.0))
    print("mismatched records", len(mismatches), mismatches[:5])


if __name__ == "__main__":
    main(sys.argv[1])
