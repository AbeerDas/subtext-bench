"""Aggregate the stronger-model CEI run into a committable results file. Reads private records, writes aggregates only.

Run from the work folder with the checkout on PYTHONPATH:
PYTHONPATH=../outputs/subtext-bench python3.12 round2_aggregate.py ../outputs/subtext-bench/results/runs/2026-12-17-strong-emotion.json
"""
import json
import sys
from collections import Counter
from pathlib import Path

import grade
from forecast_task import plan
from study_cases import cases

W = Path(__file__).resolve().parent
sys.path.insert(0, str(W / "validity"))
import cei_audit  # noqa: E402

NEW = {
    "astra": dict(label="GPT-6.3 Astra", provider="OpenAI", settings="Reasoning effort low, up to 1,024 output tokens, provider default sampling"),
    "opus": dict(label="Claude Opus 5.5", provider="Anthropic", settings="Effort low, up to 1,024 output tokens, provider default sampling"),
}
PILOT = {"openai": "GPT-4.1 mini", "anthropic": "Claude Haiku 4.5", "sail": "DeepSeek V4.1 Flash", "ollama": "Gemma 4 31B"}


def compact(obj):
    if isinstance(obj, float):
        return round(obj, 7)
    if isinstance(obj, dict):
        return {k: compact(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [compact(v) for v in obj]
    return obj


def run_metrics(log):
    good = [r for r in log if r["status"] == 200]
    resolved = {r["resolved"] for r in good}
    assert len(resolved) == 1, resolved
    return dict(model=resolved.pop(), returned=len(good), failed=len(log) - len(good),
                input=sum(r["input"] for r in good), output=sum(r["output"] for r in good),
                usd=sum(r["usd"] for r in good), stops=dict(Counter(r["finish"] for r in good)))


def shared_softening(audit_rows, forecasts, shared):
    """Pull every system toward uniform by one weight, fitted on four subtypes across all systems."""
    losses, weights = {name: [] for name in forecasts}, {}
    for kind in sorted({audit_rows[h].kind for h in shared}):
        train = [(audit_rows[h], f[h]) for f in forecasts.values() for h in shared if audit_rows[h].kind != kind]
        w = cei_audit.fit(train, cei_audit.UNIFORM)
        weights[kind] = w
        for name, f in forecasts.items():
            for h in shared:
                if audit_rows[h].kind == kind:
                    p = tuple(y + w * (x - y) for x, y in zip(f[h], cei_audit.UNIFORM))
                    losses[name].append(cei_audit.brier(p, audit_rows[h]))
    return dict(weights=weights, losses={name: sum(v) / len(v) for name, v in losses.items()})


def usual_mix(audit_rows, shared):
    """Vote shares from every other scenario, the leave-one-scenario-out prior the pilot reports."""
    rows = list(audit_rows.values())
    total = [sum(r.votes.count(i) for r in rows) for i in range(8)]
    losses = []
    for h in shared:
        r = audit_rows[h]
        counts = [total[i] - r.votes.count(i) for i in range(8)]
        losses.append(cei_audit.brier(tuple(c / sum(counts) for c in counts), r))
    return sum(losses) / len(losses)


def main(out):
    rows = cases("cei", W / "cei")
    jobs = plan("cei", rows, ["full"])
    audit_rows = {cei_audit.sha(r.prompt("full")): r for r in cei_audit.read_items(W / "cei")}
    assert set(audit_rows) == set(jobs)
    forecasts, models = {}, {}
    for name, meta in NEW.items():
        log = [json.loads(line) for line in (W / "round2" / f"{name}-cei.jsonl").open()]
        assert all(r["hash"] in jobs for r in log)
        raw = {r["hash"]: r["text"] for r in log if r["status"] == 200}
        assert set(raw) == set(jobs), "Incomplete run"
        ps = grade.explicit("cei", rows, raw, ["full"])
        record = grade.analyze("cei", rows, ps)
        forecasts[name] = {h: cei_audit.parse(t)[0] for h, t in raw.items()}
        models[name] = dict(**meta, **record, run=run_metrics(log))
    for name in PILOT:
        lines = (W / "normalized" / f"{name}-cei.jsonl").read_text().splitlines()
        forecasts[name] = {d["hash"]: cei_audit.parse(d["text"])[0]
                           for d in map(json.loads, lines) if d["hash"] in jobs}
    shared = [h for h in jobs if all(f.get(h) is not None for f in forecasts.values())]
    prior = cei_audit.crossfit([(audit_rows[h], forecasts["opus"][h]) for h in shared])["heldout_means"]["prior"]
    one_weight = shared_softening(audit_rows, forecasts, shared)
    comparison = {}
    for name, f in forecasts.items():
        everything = cei_audit.diagnose([(audit_rows[h], f.get(h)) for h in jobs])
        common = cei_audit.diagnose([(audit_rows[h], f[h]) for h in shared])
        soft = cei_audit.crossfit([(audit_rows[h], f[h]) for h in shared])["heldout_means"]
        comparison[name] = dict(
            label=NEW.get(name, {}).get("label") or PILOT[name], pilot=name in PILOT,
            all_rows=everything["all_loss"], valid=everything["valid"], shared_rows=common["valid_loss"],
            favorite_probability=common["peak_probability"], favorite_vote_share=common["top_vs_reader"],
            favorite_matches_adjudicated=common["top_vs_adjudicated"],
            softened_one_weight=one_weight["losses"][name],
            softened_own_weight=soft["toward_uniform"], softened_toward_prior=soft["toward_prior"])
    result = dict(
        schema=1, id="2026-12-17-strong-emotion", date="2026-12-17", task="cei", view="full",
        title="Two newer models on the emotion test",
        summary=("GPT-6.3 Astra and Claude Opus 5.5 forecast how three readers split across eight emotions in 300 "
                 "constructed scenarios. Both lost to an even 12.5% split, like the four pilot models. Pulling every "
                 "model's forecasts toward the even split by one shared amount, learned on the other scenario types, "
                 "put all six ahead of the even split and within about 0.01 of each other. Softened toward the usual "
                 "mix of emotions instead, four of six still beat that mix by a small but real amount."),
        softening=dict(method="One weight for all six systems, fitted on four scenario types and scored on the fifth",
                       kept_share_of_lean=one_weight["weights"]),
        setting_note="low thinking",
        protocol="docs/followup-protocol.md at 13c5f4f",
        comparable_to_pilot=False,
        caveat=("The pilot models ran with reasoning off at temperature 0. These two ran at low reasoning effort with "
                "provider default sampling, so differences can come from the setting as well as the model."),
        references=dict(even_split=0.875, usual_mix=usual_mix(audit_rows, shared),
                        prior_from_other_subtypes=prior, human_two_votes_blended=0.8099),
        shared_rows=len(shared), models=models, comparison=comparison)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(compact(result), indent=1, allow_nan=False) + "\n")
    print("Wrote", out, "shared rows", len(shared))


if __name__ == "__main__":
    main(sys.argv[1])
