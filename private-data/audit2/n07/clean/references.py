"""Score free reference forecasts on the exact rows each pilot test scores.

Reads only the pinned public data files, never model outputs, and prints or writes aggregates only.
"""
import argparse
import csv
import json
from pathlib import Path
from statistics import fmean

import circa_baseline as cb
import grade
from public_circa import iter_circa
from study_cases import cases

OUTPUT = Path(__file__).resolve().parent / "results" / "references.json"
UNIT = dict(pairs="pair", contrast="pair", cei="scenario", csc="writer")
# Pseudo-votes tried when pulling a sarcasm situation rate toward the usual mix. 128 votes is
# 32 replies' worth, far past the 1 to 10 other replies each situation has.
PSEUDO_VOTES = range(129)


def even_split(rows):
    return {r.key: [1 / len(r.options)] * len(r.options) for r in rows}


def vote_sum(rows):
    return [sum(c) for c in zip(*(r.counts for r in rows))]


def normalize(votes):
    if not sum(votes):
        raise ValueError("No votes left to form a mix")
    return [v / sum(votes) for v in votes]


def held_out_votes(rows, pool=lambda row: None):
    """Votes of the rows in each row's pool, leaving out every row of its own unit."""
    totals = {name: vote_sum(members) for name, members in grade.parts(rows, pool).items()}
    votes = {}
    for block in grade.parts(rows, lambda r: r.unit).values():
        for name, members in grade.parts(block, pool).items():
            left = [a - b for a, b in zip(totals[name], vote_sum(members))]
            votes.update((r.key, left) for r in members)
    return votes


def held_out_mix(rows, pool=lambda row: None):
    """With one pool this is the usual mix as the pilot's summary computes it."""
    return {key: normalize(v) for key, v in held_out_votes(rows, pool).items()}


def other_groups_mix(rows, group):
    total = vote_sum(rows)
    return {r.key: normalize([a - b for a, b in zip(total, vote_sum(members))])
            for members in grade.parts(rows, group).values() for r in members}


def commonest(forecasts):
    """Full certainty on each forecast's top option, split equally when options tie."""
    result = {}
    for key, p in forecasts.items():
        tops = [i for i, x in enumerate(p) if x == max(p)]
        result[key] = [1 / len(tops) if i in tops else 0. for i in range(len(p))]
    return result


def half_yes_no(rows):
    return {r.key: [.5 if option in ("Yes", "No") else 0. for option in r.options] for r in rows}


def word_counter(path, rows, block_replies=False):
    """circa_baseline's reply-only and question-plus-reply forecasts for the scored rows.

    Each setting's rows are forecast from the other nine settings, minus any row sharing a
    question with the setting. With block_replies, training also drops every row whose reply
    matches a scored reply of that setting word for word, as "Sure!" matching "sure".
    """
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        ids = ["circa-" + row["id"].strip() for row, _ in iter_circa(stream)]
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        examples = cb.load(stream)
    wanted = {r.key for r in rows}
    # Rows are matched by object, since two Circa rows can hold identical text and votes.
    scored = {id(e): key for key, e in zip(ids, examples) if key in wanted}
    if len(ids) != len(examples) or len(scored) != len(wanted):
        raise ValueError("A scored row is missing from the Circa file")
    forecasts = dict(answer={}, both={})
    for train, test in cb.folds(examples):
        targets = [e for e in test if id(e) in scored]
        if block_replies:
            replies = {e.answer for e in targets}
            train = [e for e in train if e.answer not in replies]
        for e, (_, _, answer, both) in zip(targets, cb.predict(train, targets)):
            forecasts["answer"][scored[id(e)]] = answer
            forecasts["both"][scored[id(e)]] = both
    return forecasts


def pull(votes, mix, pseudo_votes):
    return normalize([v + pseudo_votes * m for v, m in zip(votes, mix)])


def situation_rate(rows, situation):
    """Same-situation vote mix pulled toward the usual mix, cross-fitted by situation.

    For each situation the pull is the one that scores best on the other situations' rows,
    forecast from those rows alone. Returns the forecasts and the pulls chosen.
    """
    usual, votes = held_out_mix(rows), held_out_votes(rows, situation)
    forecasts, chosen = {}, []
    for name, held in grade.parts(rows, situation).items():
        train = [r for r in rows if situation(r) != name]
        train_usual, train_votes = held_out_mix(train), held_out_votes(train, situation)
        best = min(PSEUDO_VOTES, key=lambda a: fmean(
            grade.loss(pull(train_votes[r.key], train_usual[r.key], a), r.counts) for r in train))
        if best == PSEUDO_VOTES[-1]:
            raise ValueError("The fitted pull reached the largest one tried")
        chosen.append(best)
        forecasts.update((r.key, pull(votes[r.key], usual[r.key], best)) for r in held)
    return forecasts, chosen


def readers_each_other(rows):
    """Forecast each reader from the same row's other votes, half blended with the even split.

    Returns the mean loss and the share of held-out readers matching the forecast's top choice.
    """
    losses, shares = [], []
    for r in rows:
        k, n = len(r.counts), sum(r.counts)
        row_loss, row_share = [], []
        for i, count in enumerate(r.counts):
            if not count:
                continue
            p = [.5 * (c - (j == i)) / (n - 1) + .5 / k for j, c in enumerate(r.counts)]
            tops = [j for j, x in enumerate(p) if x == max(p)]
            row_loss += [grade.loss(p, [int(j == i) for j in range(k)])] * count
            row_share += [(i in tops) / len(tops)] * count
        losses.append(fmean(row_loss))
        shares.append(fmean(row_share))
    return fmean(losses), fmean(shares)


def reference(task, rows, key, label, description, forecasts, **extra):
    result = grade.analyze(task, rows, {"full": forecasts})
    item = dict(key=key, label=label, description=description, loss=result["views"]["full"]["loss"])
    if task == "contrast":
        item["by_screen"] = {
            screen: {name: result["by_screen"][screen][name] for name in names}
            for screen, names in (("shift", ("reversals", "both_reversed")),
                                  ("stable", ("same_majority", "both_stable")))}
    if task == "cei":
        item["favorite_vote_share"] = result["confidence"]["observed"]
    return dict(item, **extra)


def on_every_test(task, rows):
    return [
        reference(task, rows, "even_split", "Even split",
                  "Puts the same probability on every answer option.", even_split(rows)),
        reference(task, rows, "usual_mix", "Usual mix",
                  f"Forecasts the mix of reader votes on every other scored {UNIT[task]}, as the "
                  "pilot does.", held_out_mix(rows)),
    ]


def circa(task, path, rows):
    setting = held_out_mix(rows, lambda r: r.views["full"]["context"])
    result = on_every_test(task, rows) + [
        reference(task, rows, "setting_mix", "Usual mix in the same setting",
                  "Forecasts the mix of reader votes on the other scored pairs from the same "
                  "Circa setting.", setting)]
    if task == "contrast":
        result.append(reference(task, rows, "half_yes_no", "Half yes, half no",
                                "Puts half on Yes and half on No, which needs no votes because "
                                "the challenge screened every row to a Yes or No.",
                                half_yes_no(rows)))
    for blocked in (False, True):
        counter = word_counter(path, rows, blocked)
        suffix = "_blocked" if blocked else ""
        tag = ", repeat replies removed" if blocked else ""
        note = (" Training also drops every row whose reply matches a scored reply word for word."
                if blocked else "")
        result += [
            reference(task, rows, "word_counter_reply" + suffix, "Word counter, reply only" + tag,
                      "A naive Bayes word count trained on the other nine Circa settings, minus "
                      "rows asking the same question, reads only the reply." + note,
                      counter["answer"]),
            reference(task, rows, "word_counter_question_reply" + suffix,
                      "Word counter, question and reply" + tag,
                      "The same word count reads the question and the reply." + note,
                      counter["both"]),
        ]
    return result


def cei(rows):
    usual = held_out_mix(rows)
    same_type = held_out_mix(rows, lambda r: r.group)
    loss, share = readers_each_other(rows)
    return on_every_test("cei", rows) + [
        reference("cei", rows, "type_mix", "Usual mix in the same type",
                  "Forecasts the emotion mix of the other 59 scenarios of the same type, which "
                  "the same three readers judged, so it carries their habits.", same_type),
        reference("cei", rows, "other_types_mix", "Usual mix of the other four types",
                  "Forecasts the emotion mix of the 240 scenarios in the other four types, which "
                  "other readers judged.", other_groups_mix(rows, lambda r: r.group)),
        reference("cei", rows, "commonest_emotion", "Always the commonest emotion",
                  "Names with full certainty the emotion readers chose most on every other "
                  "scenario.", commonest(usual)),
        reference("cei", rows, "commonest_emotion_in_type", "Always the type's commonest emotion",
                  "Names with full certainty the emotion the same three readers chose most on "
                  "the other 59 scenarios of the same type.", commonest(same_type)),
        dict(key="readers_each_other", label="Readers predicting each other",
             description="Forecasts each reader's vote from the same scenario's other two votes, "
                         "blended half and half with the even split, so it uses votes no model "
                         "sees.", loss=loss, favorite_vote_share=share),
    ]


def csc(rows):
    situation = lambda r: r.views["full"]["situation"]
    pulled, chosen = situation_rate(rows, situation)
    return on_every_test("csc", rows) + [
        reference("csc", rows, "situation_mix", "Usual rate in the same situation",
                  "Forecasts the share of sarcastic votes on other writers' replies to the same "
                  "situation, without reading the reply.", held_out_mix(rows, situation)),
        reference("csc", rows, "situation_rate", "Situation rate pulled toward the usual mix",
                  "Pulls the same-situation rate toward the usual mix by a number of "
                  "pseudo-votes chosen on the other situations, never on the row's own.", pulled,
                  pseudo_votes=dict(min=min(chosen), max=max(chosen))),
    ]


def build(circa_path, cei_folder, csc_path):
    tests = {}
    for task in ("pairs", "contrast"):
        rows = cases(task, circa_path)
        tests[task] = dict(rows=len(rows), references=circa(task, circa_path, rows))
    rows = cases("cei", cei_folder)
    tests["cei"] = dict(rows=len(rows), references=cei(rows))
    rows = cases("csc", csc_path)
    tests["csc"] = dict(rows=len(rows), references=csc(rows))
    return dict(schema=1, tests=tests)


def compact(obj):
    if isinstance(obj, float):
        return round(obj, 7)
    if isinstance(obj, dict):
        return {k: compact(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [compact(v) for v in obj]
    return obj


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("circa", type=Path, help="circa-data.tsv")
    cli.add_argument("cei", type=Path, help="folder holding the five pinned CEI CSVs")
    cli.add_argument("csc", type=Path, help="CSC data_part2.csv")
    cli.add_argument("--write", action="store_true", help=f"write {OUTPUT.name} to results/")
    args = cli.parse_args()
    try:
        text = json.dumps(compact(build(args.circa, args.cei, args.csc)), indent=2,
                          allow_nan=False) + "\n"
    except (ValueError, OSError, csv.Error) as error:
        cli.error(str(error))
    if args.write:
        OUTPUT.write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
