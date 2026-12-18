"""Score the frontier check offline and write aggregate-only run files, one per test.

PYTHONPATH=../outputs/subtext-bench TSV=... python3.12 frontier_aggregate.py ../outputs/subtext-bench/results/runs
"""
import json
import os
import sys
from collections import Counter
from pathlib import Path
from statistics import fmean

import answer_order
import grade
import references as refs
from frontier import SPECS
from study_cases import cases, stamp

W = Path(__file__).resolve().parent
LABELS = {"astra": ("GPT-6.3 Astra", "OpenAI"), "opus55": ("Claude Opus 5.5", "Anthropic"),
          "carbon": ("Gemini 4 Carbon", "Google"), "fable52": ("Claude Fable 5.2", "Anthropic"),
          "haiku45": ("Claude Haiku 4.5", "Anthropic")}
YARDSTICKS = {"pairs": ("word_counter_reply", "setting_mix", "usual_mix"),
              "contrast": ("word_counter_reply", "half_yes_no", "usual_mix")}
TITLES = {"pairs": "Frontier check, indirect answers", "contrast": "Frontier check, flipped meaning"}


def compact(obj):
    if isinstance(obj, float):
        return round(obj, 7)
    if isinstance(obj, dict):
        return {k: compact(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [compact(v) for v in obj]
    return obj


def yardstick_forecasts(task, rows):
    counter = refs.word_counter(os.environ["TSV"], rows)
    return {"word_counter_reply": counter["answer"],
            "setting_mix": refs.held_out_mix(rows, lambda r: r.views["full"]["context"]),
            "usual_mix": refs.held_out_mix(rows),
            "half_yes_no": refs.half_yes_no(rows) if task == "contrast" else None}


def score(task, name, rows, assigned):
    log = [json.loads(line) for line in (W / "round4" / f"{name}-{task}.jsonl").open()]
    good = {r["hash"]: r for r in log if r["status"] == 200}
    forecasts, cut = {}, 0
    for row in rows:
        r = good[stamp(answer_order.ordered_prompt(task, row, "full", assigned[row.key]))]
        values = answer_order.decode(r["text"], r["order"])
        cut += bool(r.get("cut"))
        forecasts[row.key] = [v / 100 for v in values] if values else None
    record = grade.analyze(task, rows, {"full": forecasts})
    used = list(good.values())
    run = dict(model=Counter(r["resolved"] for r in used).most_common(1)[0][0], returned=len(used),
               failed=len(log) - len(used), input=sum(r["input"] for r in used), output=sum(r["output"] for r in used),
               reasoning=sum(r.get("reasoning", 0) for r in used), usd=sum(r["usd"] for r in used),
               cut=cut, stops=dict(Counter(str(r["finish"]) for r in used)))
    return forecasts, dict(label=LABELS[name][0], provider=LABELS[name][1], settings=SPECS[name]["settings"],
                           **record, run=run)


def gaps(task, rows, forecasts, sticks):
    """Model loss minus each yardstick's loss, row by row, with the pilot's unit bootstrap."""
    result = {}
    for key, ref in sticks.items():
        if ref is None:
            continue
        delta = {r.key: (grade.primary(r, forecasts[r.key]) if forecasts[r.key] is not None else 2.)
                 - grade.primary(r, ref[r.key]) for r in rows}
        result[key] = dict(delta=fmean(delta.values()), interval=grade.bootstrap(rows, delta))
    return result


def main(out):
    for task in ("pairs", "contrast"):
        rows = cases(task, os.environ["TSV"])
        assigned = answer_order.assign(task, rows)
        sticks = yardstick_forecasts(task, rows)
        models, comparison = {}, {}
        for name in LABELS:
            if not (W / "round4" / f"{name}-{task}.jsonl").exists():
                continue
            forecasts, models[name] = score(task, name, rows, assigned)
            comparison[name] = gaps(task, rows, forecasts, {k: sticks[k] for k in YARDSTICKS[task]})
        result = dict(
            schema=1, id=f"2026-12-18-frontier-{task}", date="2026-12-18", task=task, views=["full"],
            title=TITLES[task],
            summary=("Four frontier models and one pilot model forecast how readers split on the same Circa rows "
                     "the pilot scored, full view only, with each pair's answer list shown in one of 16 balanced "
                     "orders and the order undone before scoring. Each model is compared row by row with yardsticks "
                     "that never use a language model."),
            protocol="Frontier check, answer_order.py answer-order-v1, prompt version 2",
            comparable_to_pilot=False, setting_note="shuffled order",
            caveat=("The pilot ran every model with one fixed answer order. Here each pair gets one of 16 orders. "
                    "Claude Haiku 4.5 ran both ways, which shows how much the order change alone moves a score. "
                    "The frontier models also ran with their lowest thinking setting and provider default sampling."),
            yardsticks=list(YARDSTICKS[task]), models=models, comparison=comparison)
        path = Path(out) / f"{result['id']}.json"
        path.write_text(json.dumps(compact(result), indent=1, allow_nan=False) + "\n")
        print("Wrote", path)
        for name, m in models.items():
            line = f"{name:8s} loss {m['views']['full']['loss']:.3f} invalid {m['views']['full']['invalid']}"
            for key, g in comparison[name].items():
                line += f" | vs {key} {g['delta']:+.3f} [{g['interval'][0]:+.3f},{g['interval'][1]:+.3f}]"
            if task == "contrast":
                s = m["by_screen"]
                line += f" | flips both right {s['shift']['both_reversed']}/{s['shift']['reversals']} stable {s['stable']['both_stable']}/{s['stable']['same_majority']}"
            print(line, f"${m['run']['usd']:.3f}")


if __name__ == "__main__":
    main(sys.argv[1])
