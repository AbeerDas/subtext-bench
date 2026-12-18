"""Score today's shuffled reruns and order checks into aggregate-only files.

PYTHONPATH=../outputs/subtext-bench W=... TSV=... CSC=... python3.12 lineup_aggregate.py ../outputs/subtext-bench/results
Writes runs/2026-12-18-shuffled-<task>.json for the shuffled battery, and diagnostics/2026-12-18-order-subset.json,
-order-bridge.json and -listener.json for the order and wording checks. Only complete model and task pairs are scored.
"""
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import fmean

import answer_order
import emotion_design
import grade
import order_subset
import references as refs
from forecast_task import parse, prompt
from frontier_aggregate import compact, gaps, yardstick_forecasts
from frontier_aggregate import score as frontier_score
from lineup import SPECS, SOURCES, jobs_for
from study_cases import cases, stamp

W = Path(__file__).resolve().parent
LABELS = {"gpt41mini": ("GPT-4.1 mini", "OpenAI"), "haiku45": ("Claude Haiku 4.5", "Anthropic"),
          "deepseek": ("DeepSeek V4.1 Flash", "Sail"), "gemma": ("Gemma 4 31B", "Ollama"),
          "4omini": ("GPT-4o mini", "OpenAI"), "4o": ("GPT-4o", "OpenAI"), "opus45": ("Claude Opus 4.5", "Anthropic"),
          "astra": ("GPT-6.3 Astra", "OpenAI"), "opus55": ("Claude Opus 5.5", "Anthropic"),
          "carbon": ("Gemini 4 Carbon", "Google"), "fable52": ("Claude Fable 5.2", "Anthropic"),
          "sol62": ("GPT-6.2 Sol", "OpenAI"), "luna6": ("GPT-6 Luna", "OpenAI"), "sonnet55": ("Claude Sonnet 5.5", "Anthropic"),
          "haiku55": ("Claude Haiku 5.5", "Anthropic"), "hydrogen": ("Gemini 4 Hydrogen", "Google"),
          "kimi31": ("Kimi K3.1 Pro", "Sail"), "glm53flash": ("GLM-5.3 Flash", "Sail"), "glm54": ("GLM-5.4", "Ollama"),
          "mistral4": ("Mistral Large 4", "Ollama"), "muse": ("Muse Spark open", "Ollama")}
# Which run each model first joined, so tables and charts can group them.
GROUPS = {**dict.fromkeys(("gpt41mini", "haiku45", "deepseek", "gemma"), "pilot"),
          **dict.fromkeys(("4omini", "4o", "opus45"), "older"),
          **dict.fromkeys(("astra", "opus55", "carbon", "fable52"), "frontier")}
# The original eleven, whose position check and order bridge were fixed before the rest of the lineup ran.
ORIGINAL_ELEVEN = tuple(GROUPS)
# The fixed-order answers each model gave earlier, for the noise comparison.
ORIGINAL = {"gpt41mini": "normalized/openai", "haiku45": "normalized/anthropic", "deepseek": "normalized/sail",
            "gemma": "normalized/ollama", "4omini": "round3/normalized-4omini", "4o": "round3/normalized-4o",
            "opus45": "round3/normalized-opus45"}
# Each listener model's own earlier speaker answers. The two frontier models answered on 17 December with up to 1,024 output tokens.
SPEAKER = {**ORIGINAL, "astra": "round2/astra", "opus55": "round2/opus"}


def records(name, task, arm):
    """First successful, uncut answer per prompt, plus the run's cost metrics, or None when incomplete."""
    path = W / "round5" / f"{name}-{task}-{arm}.jsonl"
    if not path.exists():
        return None, None
    log = [json.loads(line) for line in path.open()]
    first = {}
    for r in log:
        if r["status"] == 200 and not r.get("cut"):
            first.setdefault(r["hash"], r)
    if set(first) != set(jobs_for(task, arm)):
        return None, None
    used = list(first.values())
    run = dict(model=Counter(r["resolved"] for r in used).most_common(1)[0][0], returned=len(used),
               failed=len(log) - len(used), input=sum(r["input"] for r in used), output=sum(r["output"] for r in used),
               reasoning=sum(r.get("reasoning", 0) for r in used), usd=cost(name, log),
               stops=dict(Counter(str(r["finish"]) for r in used)))
    return first, run


def cost(name, log):
    """Every answered call, cut-off ones included, priced at the current listed rates, which corrected Fable 5.2's."""
    rate, out_rate = SPECS[name]["rates"]
    return sum((r["input"] * rate + (r["output"] + r.get("reasoning", 0)) * out_rate) * 1e-6 for r in log if "input" in r)


def decoded(first, text_of):
    out = {}
    for key, text in text_of.items():
        r = first[stamp(text)]
        values = answer_order.decode(r["text"], r["order"])
        out[key] = [v / 100 for v in values] if values else None
    return out


def yardsticks(task, rows):
    """Item-by-item forecasts of the yardsticks in results/references.json that a model has to beat on each test."""
    if task in ("pairs", "contrast"):
        circa = yardstick_forecasts(task, rows)
        return {k: circa[k] for k in ("word_counter_reply", "setting_mix", "usual_mix")
                + (("half_yes_no",) if task == "contrast" else ())}
    if task == "cei":
        return {"type_mix": refs.held_out_mix(rows, lambda r: r.group), "usual_mix": refs.held_out_mix(rows),
                "even_split": refs.even_split(rows)}
    situation = lambda r: r.views["full"]["situation"]
    return {"situation_rate": refs.situation_rate(rows, situation)[0], "situation_mix": refs.held_out_mix(rows, situation),
            "usual_mix": refs.held_out_mix(rows), "even_split": refs.even_split(rows)}


def shuffled(task, out):
    rows = cases(task, SOURCES[task])
    assigned = answer_order.assign(task, rows)
    texts = {r.key: answer_order.ordered_prompt(task, r, "full", assigned[r.key]) for r in rows}
    sticks = yardsticks(task, rows)
    models, comparison = {}, {}
    for name in LABELS:
        first, run = records(name, task, "main")
        if first is not None:
            forecasts = decoded(first, texts)
            label, provider = LABELS[name]
            models[name] = dict(label=label, provider=provider, settings=SPECS[name]["settings"],
                                group=GROUPS.get(name, "lineup"), **grade.analyze(task, rows, {"full": forecasts}), run=run)
        elif (W / "round4" / f"{name}-{task}.jsonl").exists():
            # The frontier check already asked these prompts in these orders, so its answers are rescored here.
            forecasts, models[name] = frontier_score(task, name, rows, assigned)
            # No new calls, so this run adds no replies or cost. The frontier run file counts them.
            source = models[name]["run"]
            models[name].update(source="frontier check", group=GROUPS[name], run=dict(model=source["model"], returned=0, failed=0, usd=0.0,
                                                                   rescored_from=f"2026-12-18-frontier-{task}"))
        else:
            continue
        comparison[name] = gaps(task, rows, forecasts, sticks)
    if not models:
        return
    run_file = dict(
        schema=1, id=f"2026-12-18-shuffled-{task}", date="2026-12-18", task=task, views=["full"], method="shuffled",
        title="Shuffled reruns",
        summary=("Every model tested so far on the full view, with each item's answer list in one of the balanced "
                 "orders and the order undone before scoring. Models marked as from the frontier check had already "
                 "answered these exact prompts there, so their saved answers are rescored rather than asked again."),
        protocol="docs/followup-protocol.md, Shuffled reruns and order checks, fixed before running",
        comparable_to_pilot=False, setting_note="shuffled order",
        caveat=("Pilot and older models kept their pilot settings, thinking off at temperature 0. Frontier models kept "
                "their lowest thinking setting with provider default sampling. Order now matches across all of them, "
                "settings do not."),
        models=models)
    run_file.update(yardsticks=list(sticks), comparison=comparison)
    path = Path(out) / "runs" / f"{run_file['id']}.json"
    path.write_text(json.dumps(compact(run_file), indent=1, allow_nan=False) + "\n")
    print("Wrote", path.name, sorted(models))


def total_variation(p, q):
    return sum(abs(a - b) for a, b in zip(p, q)) / 2


def original_forecasts(name, task, rows, sources=ORIGINAL):
    stem = sources.get(name)
    path = W / f"{stem}-{task}.jsonl" if stem else None
    if not path or not path.exists():
        return None
    texts = {r["hash"]: r["text"] for r in map(json.loads, path.open()) if r.get("status", 200) == 200}
    out = {}
    for row in rows:
        values = parse(texts.get(stamp(prompt(task, row, "full"))), len(row.options))
        out[row.key] = [v / 100 for v in values] if values else None
    return out


def order_subset_diagnostics(out):
    result = {}
    for task in ("pairs", "contrast", "cei", "csc"):
        rows_all = cases(task, SOURCES[task])
        rows = order_subset.subset(task, rows_all)
        texts = {arm: {r.key: order_subset.arm_prompt(task, r, arm) for r in rows} for arm in ("repeat", "reverse")}
        for name in LABELS:
            rep, run_rep = records(name, task, "repeat")
            rev, run_rev = records(name, task, "reverse")
            if rep is None or rev is None:
                continue
            a, b = decoded(rep, texts["repeat"]), decoded(rev, texts["reverse"])
            both = [r for r in rows if a[r.key] is not None and b[r.key] is not None]
            # An unusable answer scores 2, as in every run's loss.
            delta = {r.key: grade.primary(r, b[r.key]) - grade.primary(r, a[r.key]) for r in rows}
            item = dict(rows=len(rows), valid_both=len(both),
                        loss_repeat=grade.score_view(rows, a)["loss"], loss_reverse=grade.score_view(rows, b)["loss"],
                        order_shift_tv=fmean(total_variation(a[r.key], b[r.key]) for r in both) if both else None,
                        reverse_minus_repeat=fmean(delta.values()), interval=grade.bootstrap(rows, delta),
                        returned=run_rep["returned"] + run_rev["returned"], usd=run_rep["usd"] + run_rev["usd"])
            orig = original_forecasts(name, task, rows)
            if orig:
                same = [r for r in rows if orig[r.key] is not None and a[r.key] is not None]
                item.update(loss_original=grade.score_view(rows, orig)["loss"],
                            repeat_noise_tv=fmean(total_variation(a[r.key], orig[r.key]) for r in same) if same else None)
            result.setdefault(name, dict(label=LABELS[name][0], settings=SPECS[name]["settings"], tasks={}))["tasks"][task] = item
    write_diag(out, "2026-12-18-order-subset", dict(
        title="Repeat and reversed answer order on the 224-item subset",
        summary=("Each model answered the same subset twice more, once in the fixed order and once with the answer list "
                 "reversed. Order shift is half the summed absolute change in probability between the two. For the seven "
                 "fixed-order models, repeat noise compares the fixed-order answer with the one they gave originally."),
        models=result, returned=sum(t["returned"] for m in result.values() for t in m["tasks"].values()),
        usd=sum(t["usd"] for m in result.values() for t in m["tasks"].values())))


def order_bridge_diagnostics(out):
    """Gate G5 in TICKETS.md. Each fixed-order model's shuffled score minus its own fixed-order score on the same
    rows, with a clustered interval. Material means a change of more than .02 with the interval clear of zero."""
    result, pairs = {}, {}
    for task in ("pairs", "contrast", "cei", "csc"):
        rows = cases(task, SOURCES[task])
        assigned = answer_order.assign(task, rows)
        texts = {r.key: answer_order.ordered_prompt(task, r, "full", assigned[r.key]) for r in rows}
        scores = {}
        for name in ORIGINAL:
            first, _ = records(name, task, "main")
            fixed = original_forecasts(name, task, rows)
            if fixed is None:
                continue
            if first is not None:
                shuffled_ps = decoded(first, texts)
            elif (W / "round4" / f"{name}-{task}.jsonl").exists():
                shuffled_ps = frontier_score(task, name, rows, assigned)[0]
            else:
                continue
            delta = {r.key: grade.primary(r, shuffled_ps[r.key]) - grade.primary(r, fixed[r.key]) for r in rows}
            change, interval = fmean(delta.values()), grade.bootstrap(rows, delta)
            scores[name] = (grade.score_view(rows, fixed)["loss"], grade.score_view(rows, shuffled_ps)["loss"])
            result.setdefault(name, dict(label=LABELS[name][0], tasks={}))["tasks"][task] = dict(
                loss_fixed=scores[name][0], loss_shuffled=scores[name][1], shuffled_minus_fixed=change,
                interval=interval, material=abs(change) > .02 and (interval[0] > 0 or interval[1] < 0))
        names = sorted(scores)
        pairs[task] = [[a, b] for i, a in enumerate(names) for b in names[i + 1:]
                       if (scores[a][0] - scores[b][0]) * (scores[a][1] - scores[b][1]) < 0]
    write_diag(out, "2026-12-18-order-bridge", dict(
        title="Fixed against shuffled answer order, the same model on the same items",
        summary=("For each model first run with one fixed answer order, its score with balanced shuffled orders minus "
                 "its score with the fixed order, on every item of each test. Positive means shuffling made it worse."),
        rule=("Gate G5 in TICKETS.md. A material order effect is a change of more than .02 with its interval clear "
              "of zero. Order becomes a headline finding if any model other than Claude Haiku 4.5 has one, or if the "
              "order change reverses which of two fixed-order models scores better."),
        models=result, reversed_pairs=pairs, returned=0, usd=0.0))


def listener_diagnostics(out):
    rows = cases("cei", SOURCES["cei"])
    unanimous = [r for r in rows if max(r.counts) == sum(r.counts)]
    listener_texts = {r.key: emotion_design.control_prompt(r, "listener") for r in rows}
    result = {}
    for name in ("gpt41mini", "haiku45", "astra", "opus55"):
        first, run = records(name, "cei", "listener")
        speaker = original_forecasts(name, "cei", rows, SPEAKER)
        if first is None or speaker is None:
            continue
        listener = decoded(first, listener_texts)
        delta = {r.key: grade.primary(r, listener[r.key]) - grade.primary(r, speaker[r.key]) for r in rows}

        def unanimous_hits(f):
            return sum(f[r.key] is not None and grade.top(f[r.key]) == r.counts.index(max(r.counts)) for r in unanimous)
        result[name] = dict(label=LABELS[name][0], loss_speaker=grade.score_view(rows, speaker)["loss"],
                            loss_listener=grade.score_view(rows, listener)["loss"],
                            listener_minus_speaker=fmean(delta.values()), interval=grade.bootstrap(rows, delta),
                            unanimous=len(unanimous), unanimous_hits_speaker=unanimous_hits(speaker),
                            unanimous_hits_listener=unanimous_hits(listener), run=run)
    moved = [m for m in result.values() if abs(m["listener_minus_speaker"]) > .02
             and (m["interval"][0] > 0 or m["interval"][1] < 0)]
    write_diag(out, "2026-12-18-listener", dict(
        title="Speaker or listener wording on emotions",
        summary=("Each model answered all 300 emotion scenarios with 'speaker' changed to 'listener', compared with "
                 "its own earlier speaker answers on the same reader votes, in the same fixed answer order. The "
                 "speaker answers came a day earlier, so drift between the two days is part of any change."),
        rule=("Gate G6 in TICKETS.md, frozen at 5ee4cf4. The listener wording matters when it moves the score by "
              "more than .02 with its interval excluding zero for at least two of the four models."),
        gate_models_moved=len(moved), gate_models_run=len(result), gate_triggered=len(moved) >= 2,
        models=result, returned=sum(m["run"]["returned"] for m in result.values()),
        usd=sum(m["run"]["usd"] for m in result.values())))


def same_day_listener_diagnostics(out):
    """The same-day listener check in docs/followup-protocol.md. Each model's shuffled listener answers against its
    shuffled speaker answers from the morning, on the same scenarios in the same orders, and each wording's gap to
    the within-type mix."""
    rows = cases("cei", SOURCES["cei"])
    assigned = answer_order.assign("cei", rows)
    speaker_texts = {r.key: answer_order.ordered_prompt("cei", r, "full", assigned[r.key]) for r in rows}
    listener_texts = {k: v.replace("to the speaker?", "to the listener?") for k, v in speaker_texts.items()}
    type_mix = refs.held_out_mix(rows, lambda r: r.group)
    unanimous = [r for r in rows if max(r.counts) == sum(r.counts)]
    result = {}
    for name in LABELS:
        speaker_first, _ = records(name, "cei", "main")
        listener_first, run = records(name, "cei", "listener-shuffled")
        if speaker_first is None or listener_first is None:
            continue
        speaker, listener = decoded(speaker_first, speaker_texts), decoded(listener_first, listener_texts)

        def gap(a, b):
            delta = {r.key: grade.primary(r, a[r.key]) - grade.primary(r, b[r.key]) for r in rows}
            return dict(delta=fmean(delta.values()), interval=grade.bootstrap(rows, delta))

        def hits(f):
            return sum(f[r.key] is not None and grade.top(f[r.key]) == r.counts.index(max(r.counts)) for r in unanimous)
        change = gap(listener, speaker)
        result[name] = dict(label=LABELS[name][0], settings=SPECS[name]["settings"],
                            loss_speaker=grade.score_view(rows, speaker)["loss"],
                            loss_listener=grade.score_view(rows, listener)["loss"],
                            unusable_speaker=sum(v is None for v in speaker.values()),
                            unusable_listener=sum(v is None for v in listener.values()),
                            same_day_change=change["delta"], same_day_interval=change["interval"],
                            speaker_vs_type_mix=gap(speaker, type_mix), listener_vs_type_mix=gap(listener, type_mix),
                            unanimous=len(unanimous), unanimous_hits_speaker=hits(speaker),
                            unanimous_hits_listener=hits(listener), run=run)
    g6 = [m for k, m in result.items() if k in ("gpt41mini", "haiku45", "astra", "opus55")]
    moved = [m for m in g6 if m["same_day_change"] < -.02 and m["same_day_interval"][1] < 0]
    write_diag(out, "2026-12-18-listener-same-day", dict(
        title="Speaker or listener on emotions, same day and shuffled orders, every model",
        summary=("Each model answered all 300 emotion scenarios about the listener in the balanced shuffled order each "
                 "scenario had in the morning's reruns, compared with its own speaker answers from those reruns. "
                 "Negative changes favour the listener wording. Morning and afternoon blocks still differ in time."),
        rule=("docs/followup-protocol.md, Same-day listener check. The finding is confirmed when at least two of the four "
              "gate G6 models move by more than .02 with an interval excluding zero in the same direction as before."),
        g6_models_moved=len(moved), confirmed=len(moved) >= 2, models=result,
        returned=sum(m["run"]["returned"] for m in result.values()), usd=sum(m["run"]["usd"] for m in result.values())))


FRONTIER = ("astra", "opus55", "carbon", "fable52")


def frontier_order_diagnostics(out):
    """Ticket T-112 in docs/followup-protocol.md. Each frontier model's repeat noise on the subset, its reversed-list
    shift beside that noise, and its fixed-minus-shuffled change on the Circa tests under gate G5's rule. Kept under
    their own keys, apart from the fixed-order models' bridge."""
    result = {name: dict(label=LABELS[name][0], settings=SPECS[name]["settings"], repeat={}, fixed_order={})
              for name in FRONTIER}
    spent, returned = 0.0, 0
    for task in ("pairs", "contrast", "cei", "csc"):
        rows = order_subset.subset(task, cases(task, SOURCES[task]))
        same = {r.key: order_subset.arm_prompt(task, r, "repeat") for r in rows}
        flipped = {r.key: order_subset.arm_prompt(task, r, "reverse") for r in rows}
        for name in FRONTIER:
            first, _ = records(name, task, "repeat")
            second, run = records(name, task, "repeat2")
            reverse, _ = records(name, task, "reverse")
            if first is None or second is None or reverse is None:
                continue
            a, b, r = decoded(first, same), decoded(second, same), decoded(reverse, flipped)
            noise = fmean(total_variation(a[x.key], b[x.key]) for x in rows if a[x.key] and b[x.key])
            shift = fmean(total_variation(a[x.key], r[x.key]) for x in rows if a[x.key] and r[x.key])
            delta = {x.key: grade.primary(x, b[x.key]) - grade.primary(x, a[x.key]) for x in rows}
            result[name]["repeat"][task] = dict(rows=len(rows), repeat_noise_tv=noise, reversed_shift_tv=shift,
                                                shift_within_twice_noise=shift <= 2 * noise,
                                                second_minus_first=fmean(delta.values()),
                                                interval=grade.bootstrap(rows, delta))
            spent, returned = spent + run["usd"], returned + run["returned"]
    for task in ("pairs", "contrast"):
        rows = cases(task, SOURCES[task])
        assigned = answer_order.assign(task, rows)
        texts = {r.key: prompt(task, r, "full") for r in rows}
        for name in FRONTIER:
            fixed_records, run = records(name, task, "fixed")
            if fixed_records is None:
                continue
            fixed = decoded(fixed_records, texts)
            shuffled_forecasts = frontier_score(task, name, rows, assigned)[0]
            delta = {r.key: grade.primary(r, shuffled_forecasts[r.key]) - grade.primary(r, fixed[r.key]) for r in rows}
            change, interval = fmean(delta.values()), grade.bootstrap(rows, delta)
            item = dict(loss_fixed=grade.score_view(rows, fixed)["loss"],
                        loss_shuffled=grade.score_view(rows, shuffled_forecasts)["loss"],
                        shuffled_minus_fixed=change, interval=interval,
                        material=abs(change) > .02 and (interval[0] > 0 or interval[1] < 0))
            if task == "contrast":
                screen = grade.analyze(task, rows, {"full": fixed})["by_screen"]
                item.update(flips_fixed=screen["shift"]["both_reversed"], stable_fixed=screen["stable"]["both_stable"])
            result[name]["fixed_order"][task] = item
            spent, returned = spent + run["usd"], returned + run["returned"]
    write_diag(out, "2026-12-18-frontier-order", dict(
        title="Frontier models asked again, and in the fixed order",
        summary=("The four frontier models answered the subset a second time unchanged, and the Circa tests once in "
                 "the original fixed order. Repeat noise is half the summed absolute change between the two identical "
                 "asks. The fixed-order change is the shuffled score minus the fixed one, as for the older models."),
        rule=("docs/followup-protocol.md, Frontier repeat noise and fixed order. Gate G5's rule, a change of more than "
              ".02 with its interval clear of zero, marks a material order effect. A reversed-list shift inside twice "
              "the model's repeat noise is not called an order effect."),
        models=result, returned=returned, usd=spent))


def settings_bridge_diagnostics(out):
    """Gate G8 in TICKETS.md, settings bridge rule in docs/followup-protocol.md. For Claude Opus 4.5 and Claude
    Haiku 4.5, the policy and thinking arms against the pilot arm on the same shuffled rows, each arm's repeat noise
    from its two draws, and the thinking arm's measured output tokens and cost."""
    result, spent, returned, above = {}, 0.0, 0, []
    for base in ("opus45", "haiku45"):
        entry = result.setdefault(base, dict(label=LABELS[base][0], arms={}))
        for task in ("cei", "contrast"):
            rows = cases(task, SOURCES[task])
            assigned = answer_order.assign(task, rows)
            texts = {r.key: answer_order.ordered_prompt(task, r, "full", assigned[r.key]) for r in rows}
            first, _ = records(base, task, "main")
            pilot = decoded(first, texts) if first else frontier_score(task, base, rows, assigned)[0]
            for arm in ("policy", "think"):
                one, run_one = records(f"{base}-{arm}", task, "main")
                two, run_two = records(f"{base}-{arm}", task, "main2")
                if one is None or two is None:
                    continue
                a, b = decoded(one, texts), decoded(two, texts)
                change = {r.key: grade.primary(r, a[r.key]) - grade.primary(r, pilot[r.key]) for r in rows}
                again = {r.key: grade.primary(r, b[r.key]) - grade.primary(r, a[r.key]) for r in rows}
                item = dict(loss_pilot=grade.score_view(rows, pilot)["loss"], loss=grade.score_view(rows, a)["loss"],
                            loss_second=grade.score_view(rows, b)["loss"], unusable=sum(v is None for v in a.values()),
                            minus_pilot=fmean(change.values()), interval=grade.bootstrap(rows, change),
                            repeat_noise_tv=fmean(total_variation(a[r.key], b[r.key]) for r in rows if a[r.key] and b[r.key]),
                            second_minus_first=fmean(again.values()), second_interval=grade.bootstrap(rows, again),
                            mean_output_tokens=(run_one["output"] + run_two["output"]) / (run_one["returned"] + run_two["returned"]),
                            usd=run_one["usd"] + run_two["usd"])
                if task == "contrast":
                    item["flips_both_right"] = grade.analyze(task, rows, {"full": a})["by_screen"]["shift"]["both_reversed"]
                item["past_g8"] = abs(item["minus_pilot"]) > .03 and (item["interval"][0] > 0 or item["interval"][1] < 0)
                if item["past_g8"]:
                    above.append(f"{base} {arm} {task}")
                entry["arms"].setdefault(arm, {})[task] = item
                spent, returned = spent + item["usd"], returned + run_one["returned"] + run_two["returned"]
    write_diag(out, "2026-12-18-settings-bridge", dict(
        title="Settings bridge for Claude Opus 4.5 and Claude Haiku 4.5",
        summary=("Each model ran the emotion and flipped-meaning tests in the shuffled orders under three settings. "
                 "Pilot is thinking off at temperature 0 with 128 output tokens. Policy is thinking off at default "
                 "sampling with 4,096. Thinking adds a 1,024-token thinking budget. Policy and thinking ran twice. "
                 "Changes are each arm's score minus the pilot arm's on the same rows."),
        rule=("Gate G8 in TICKETS.md. A change from the pilot arm of more than .03 on either test, with the interval "
              "excluding zero, on either model, puts the lineup in setting panels."),
        past_g8=above, g8_fires=bool(above), models=result, returned=returned, usd=spent))


def write_diag(out, ident, body):
    folder = Path(out) / "diagnostics"
    folder.mkdir(exist_ok=True)
    path = folder / f"{ident}.json"
    path.write_text(json.dumps(compact(dict(schema=1, id=ident, date="2026-12-18", **body)), indent=1, allow_nan=False) + "\n")
    print("Wrote", path.name)


if __name__ == "__main__":
    out = sys.argv[1]
    for task in ("pairs", "contrast", "cei", "csc"):
        shuffled(task, out)
    order_subset_diagnostics(out)
    order_bridge_diagnostics(out)
    listener_diagnostics(out)
    same_day_listener_diagnostics(out)
    frontier_order_diagnostics(out)
    settings_bridge_diagnostics(out)
