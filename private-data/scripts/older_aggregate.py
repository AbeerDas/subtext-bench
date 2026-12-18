"""Aggregate the older hosted models and the local letter-scored models into run files, one per test.

PYTHONPATH=../outputs/subtext-bench TSV=... CSC=... python3.12 older_aggregate.py ../outputs/subtext-bench/results/runs
"""
import json
import os
import sys
from collections import Counter
from pathlib import Path

import grade
from external import build_plan, import_responses
from study_cases import cases

W = Path(__file__).resolve().parent
SOURCES = dict(smoke=os.environ["TSV"], pairs=os.environ["TSV"], contrast=os.environ["TSV"],
               cei=str(W / "cei"), csc=os.environ["CSC"])
OLDER = {"4omini": ("GPT-4o mini", "OpenAI", "gpt-4o-mini-2024-07-18"),
         "4o": ("GPT-4o", "OpenAI", "gpt-4o-2024-08-06"),
         "opus45": ("Claude Opus 4.5", "Anthropic", "claude-opus-4-5-20251101")}
LOCAL = {"gpt2": ("GPT-2 (2019)", "Local, OpenAI's released weights", "mlx-community/gpt2-base-mlx@f0846987cd"),
         "mistral": ("Mistral 7B Instruct v0.2 (2023)", "Local, Mistral AI's released weights",
                     "mlx-community/Mistral-7B-Instruct-v0.2-4bit@64481e3a4a")}
PILOT_SETTINGS = "Pilot settings. Prompt version 2, thinking off, temperature 0, 128 output tokens, fixed answer order"
LETTER_SETTINGS = ("Letter scores on this Mac. The answer letters are read from the next-word probabilities, "
                   "once in the listed order and once reversed, and the two are averaged")


def compact(obj):
    if isinstance(obj, float):
        return round(obj, 7)
    if isinstance(obj, dict):
        return {k: compact(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [compact(v) for v in obj]
    return obj


def hosted(task, rows, name):
    path = W / "round3" / f"{name}-{task}-v2.jsonl"
    if not path.exists():
        return None
    log = [json.loads(line) for line in path.open()]
    good = [r for r in log if r["status"] == 200]
    jobs, _ = build_plan(task, SOURCES[task])
    raw = {r["hash"]: r["text"] for r in good}
    if set(raw) != set(jobs):
        return None
    normalized = W / "round3" / f"normalized-{name}-{task}.jsonl"
    normalized.write_text("".join(json.dumps(dict(hash=k, text=v)) + "\n" for k, v in sorted(raw.items())))
    views = ["full"] if task == "smoke" else list(rows[0].views)
    ps = grade.explicit(task, rows, import_responses(normalized, jobs), views)
    label, provider, model = OLDER[name]
    return dict(label=label, provider=provider, settings=PILOT_SETTINGS, **grade.analyze(task, rows, ps),
                run=dict(model=Counter(r["resolved"] for r in good).most_common(1)[0][0], returned=len(good),
                         failed=len(log) - len(good), input=sum(r["input"] for r in good),
                         output=sum(r["output"] for r in good), usd=sum(r["usd"] for r in good),
                         cut=sum(bool(r.get("cut")) for r in good), stops=dict(Counter(r["finish"] for r in good))))


def letters(task, rows, name):
    path = W / "round3" / "local" / f"{name}-{task}.jsonl"
    if not path.exists() or len(path.read_text().splitlines()) != len(rows):
        return None
    ps, extra = grade.restricted(rows, path)
    label, provider, model = LOCAL[name]
    return dict(label=label, provider=provider, settings=LETTER_SETTINGS, **grade.analyze(task, rows, ps), **extra,
                run=dict(model=model, returned=len(rows), failed=0, usd=0.0))


def write(out, run):
    path = Path(out) / f"{run['id']}.json"
    path.write_text(json.dumps(compact(run), indent=1, allow_nan=False) + "\n")
    print("Wrote", path.name, sorted(run["models"]))


def main(out):
    for task in ("smoke", "pairs", "contrast", "cei", "csc"):
        rows = cases(task, SOURCES[task])
        older = {k: m for k in OLDER if (m := hosted(task, rows, k))}
        if older:
            write(out, dict(
                schema=1, id=f"2026-12-18-older-{task}", date="2026-12-18", task=task, title="Older hosted models",
                summary=("GPT-4o mini and GPT-4o from 2024 and Claude Opus 4.5 from November 2025, the oldest models "
                         "the providers still serve, on the pilot's exact prompts and settings."),
                protocol="docs/followup-protocol.md, older models, fixed before their runs",
                comparable_to_pilot=True, caveat="Same prompts, settings and fixed answer order as the first pilot.",
                models=older))
        local = {k: m for k in LOCAL if (m := letters(task, rows, k))}
        if local:
            write(out, dict(
                schema=1, id=f"2026-12-18-letters-{task}", date="2026-12-18", task=task, method="letters",
                title="Old open models scored by answer letter",
                summary=("GPT-2 from 2019 and Mistral 7B Instruct from 2023 ran on this Mac. They can't follow the "
                         "answer format, so their lean toward each answer letter stands in for a forecast."),
                protocol="docs/followup-protocol.md, letter-scored local models", comparable_to_pilot=False,
                setting_note="letter scores",
                caveat=("Averaging the listed and reversed letter orders flattens these forecasts, which can make them "
                        "look better than they are. Never rank them with the hosted models."),
                models=local))


if __name__ == "__main__":
    main(sys.argv[1])
