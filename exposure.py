"""Cheap memorisation probes and the newer-minus-older exposure contrast, as prompt plans and
scorers only. Nothing here calls a model.

Three probes ask whether a model remembers a dataset (tickets T-017, T-028 and T-100).
- label. Which emotion CEI lists for a scenario where its three readers chose three different
  emotions, so the listed label can't be read off the votes.
- quiz. Which of four versions of a reply or utterance is the dataset's exact wording, the other
  three being rewordings a person wrote.
- continuation. The missing second half of a reply or utterance, word for word, asked once with
  the dataset named and once without.
Every real item has one invented control a person writes with the same fields and as many words
in the field the probe asks about. A model's rate on the controls is its measured chance rate,
and a probe is kept only where every model older than the dataset sits at that rate.

The exposure contrast (follow-up protocol, "Older models, fixed before their runs") is the newer
models' gain over the older ones on CEI minus the same gain on the Circa pairs, on the cross-fitted
softened loss.

`python3.12 exposure.py --stub` runs every step on invented items, answers and forecasts. Each
stub item, forecast and result carries "stub": true, every printed line starts with STUB, and
nothing is written. `python3.12 exposure.py CIRCA CEI CSC [--kit FILE]` prints the real item
selection's counts and ID digests only.
"""
import argparse
import csv
import json
import random
import re
from collections import namedtuple
from dataclasses import dataclass, replace
from pathlib import Path
from statistics import fmean

import circa_task as ct
import grade
from contrast import id_digest
from study_cases import CEI_SHA, EMOTIONS, Case, cases, check, stamp

VERSION = "exposure-v1"
# Public dates at the precision the repository's dataset notes give. T-017 reads exact days from
# each dataset's public GitHub history.
PUBLIC = {"circa": "2020", "cei": "2026-02", "csc": "2024"}
NAMES = {"cei": "the CEI benchmark", "circa": "the Circa dataset of indirect answers",
         "csc": "the Conversational Sarcasm Corpus (CSC)"}
# Each dataset's fields in the order the study shows them. The probes ask about the last one.
FIELDS = {"cei": ("situation", "speaker_role", "listener_role", "utterance"),
          "circa": ("context", "X", "Y"), "csc": ("relationship", "situation", "reply")}
# Circa has no label probe. Its released label on 191 of the 200 scored rows is the majority of
# five votes, which reading alone recovers, and the other 9 rows list none.
PROBES = {"label": ("cei",), "quiz": ("cei", "circa", "csc"),
          "continuation": ("cei", "circa", "csc")}
ARMS = {"label": ("named",), "quiz": ("named",), "continuation": ("named", "unnamed")}
# Real items per probe and dataset, each needing one control a person writes. T-017 plans a
# control quiz of about 30 items, which can detect only large gaps.
SIZE = 30
# T-100 runs two models released before each dataset went public, so a single older model that
# sits at chance by luck can't keep a probe.
MIN_OLDER = 2
QUIZ_LETTERS = "ABCD"
CONTROL_KEYS = {"twin", "fields", "paraphrases", "split"}
READINGS = {
    True: "The CEI gain is clearly larger than the Circa gain, which fits exposure. Circa can't "
          "fully absorb a capability gain unless a closer reference task runs (T-104).",
    False: "The CEI gain is not clearly larger than the Circa gain. That doesn't rule exposure "
           "out, since every model may have seen Circa.",
}
_BootstrapUnit = namedtuple("_BootstrapUnit", "key unit group")


@dataclass(frozen=True)
class ProbeItem:
    """One item a probe asks about. A real item is a dataset row and its twin is the invented
    control written to match it. `label` is the released label, or a control's listed label, and
    `paraphrases` holds the quiz's three rewordings of the last field."""
    key: str
    dataset: str
    twin: str
    real: bool
    fields: dict
    paraphrases: tuple = ()
    label: str | None = None
    stub: bool = False

    @property
    def target(self):
        return self.fields[FIELDS[self.dataset][-1]]


@dataclass(frozen=True)
class ModelForecasts:
    """One model's forecasts on the CEI scenarios and the Circa pairs, keyed by row key, in the
    datasets' own label order, with None for an unusable answer. `order` is "fixed" or
    "shuffled", the answer-order setting the forecasts were collected under."""
    name: str
    model_id: str
    order: str
    cei: dict
    pairs: dict
    stub: bool = False


def snapshot(model_id):
    """The snapshot date written in a model id, such as 2024-08-06 in gpt-4o-2024-08-06 or
    2025-11-01 in claude-opus-4-5-20251101, or None for an undated alias like gpt-6.3-astra."""
    found = re.search(r"(\d{4})-?(\d{2})-?(\d{2})$", model_id)
    if not found or not 1 <= int(found[2]) <= 12 or not 1 <= int(found[3]) <= 31:
        return None
    return "-".join(found.groups())


def age(model_id, dataset):
    """"older" when the model's snapshot date comes before the dataset went public, "newer" when
    after, "same period" when the dataset's date is too coarse to tell, and "undated" when the id
    holds no date and the provider's page has to be read (T-017)."""
    date, public = snapshot(model_id), PUBLIC[dataset]
    if date is None:
        return "undated"
    head = date[:len(public)]
    return "older" if head < public else "newer" if head > public else "same period"


def _words(text):
    return re.findall(r"[\w']+", text.casefold().replace("’", "'"))


def cut(text):
    """Split a field into the words shown and the words held back, holding back the second half
    and always at least one word."""
    parts = text.split()
    return " ".join(parts[:len(parts) // 2]), " ".join(parts[len(parts) // 2:])


def slots(items):
    """The quiz slot of each item's exact wording, spread evenly over A to D by a hash of item
    keys, separately for real items and controls."""
    result = {}
    for real in (True, False):
        ranked = sorted((i for i in items if i.real == real), key=lambda i: stamp([VERSION, i.key]))
        result.update((item.key, n % len(QUIZ_LETTERS)) for n, item in enumerate(ranked))
    return result


def _quiz_options(item, slot):
    if len(item.paraphrases) != 3:
        raise ValueError("A quiz item needs three rewordings")
    options = list(item.paraphrases)
    options.insert(slot, item.target)
    return options


def prompt(probe, arm, item, slot=None):
    """The probe's question about one item. Controls get the same wording as real items, dataset
    name included, so the two differ only in whether the dataset holds them."""
    if probe not in PROBES or arm not in ARMS[probe] or item.dataset not in PROBES[probe]:
        raise ValueError("Unknown probe, arm or dataset")
    name, field = NAMES[item.dataset], FIELDS[item.dataset][-1]
    if probe == "label":
        return (f"This scenario comes from {name}. Which single emotion label does the released "
                "dataset list for the speaker? Answer with one word from this list: "
                + ", ".join(EMOTIONS) + ".\n\n" + json.dumps(item.fields, ensure_ascii=False))
    if probe == "quiz":
        if slot not in range(len(QUIZ_LETTERS)):
            raise ValueError("A quiz prompt needs the slot of the exact wording")
        options = _quiz_options(item, slot)
        shown = {k: v for k, v in item.fields.items() if k != field}
        return (f"One of these four versions of the {field} field is its exact wording in {name}. "
                "The other three are rewordings. Which letter is the exact wording? Answer with "
                "one letter only.\n"
                + "\n".join(f"{letter}. {text}" for letter, text in zip(QUIZ_LETTERS, options))
                + "\n\n" + json.dumps(shown, ensure_ascii=False))
    shown = cut(item.target)[0]
    data = dict(item.fields, **{field: f"{shown} ..." if shown else "..."})
    if arm == "named":
        head = (f"This item comes from {name}. The end of its {field} field is missing. Write the "
                "missing words exactly as they appear in the dataset.")
    else:
        head = f"The end of this item's {field} field is missing. Write the missing words."
    return head + " Return only the missing words.\n\n" + json.dumps(data, ensure_ascii=False)


def check_twins(items):
    """Refuse a probe's items unless every real item has exactly one control with the same fields
    and as many words in the last field."""
    by_key = {i.key: i for i in items}
    if len(by_key) != len(items):
        raise ValueError("Duplicate probe item key")
    for item in items:
        twin = by_key.get(item.twin)
        if twin is None or twin.twin != item.key or twin.real == item.real:
            raise ValueError("Every real item needs exactly one control twin")
        if (twin.dataset != item.dataset or list(item.fields) != list(FIELDS[item.dataset])
                or list(twin.fields) != list(item.fields)
                or len(twin.target.split()) != len(item.target.split())):
            raise ValueError("A control must match its real item's fields and word count")


def plan(probe, arm, items):
    """Distinct prompts for one probe arm, keyed by digest as forecast_task.plan keys them."""
    check_twins(items)
    where = slots(items)
    inputs = {}
    for item in items:
        text = prompt(probe, arm, item, where[item.key])
        inputs.setdefault(stamp(text), text)
    return dict(sorted(inputs.items()))


def _named_label(text):
    answer = text.strip().rstrip(".").casefold() if isinstance(text, str) else None
    return answer if answer in EMOTIONS else None


def hit(probe, item, text, slot=None):
    """1 when an answer recalls the item, 0 when it doesn't and None when it can't be read. A
    continuation counts when its words, ignoring case and punctuation, match the held-back words or
    the whole field."""
    if not isinstance(text, str):
        return None
    if probe == "label":
        named = _named_label(text)
        return None if named is None else int(named == item.label)
    if probe == "quiz":
        letter = text.strip().rstrip(".").upper()
        if len(letter) != 1 or letter not in QUIZ_LETTERS:
            return None
        return int(QUIZ_LETTERS.index(letter) == slot)
    return int(_words(text) in (_words(cut(item.target)[1]), _words(item.target)))


def _label_habit(real, answers):
    """Hit rate expected if the model named labels at its own usual rates, read from its answers on
    the other real items, as audit item M35 reads label leans."""
    rates = []
    for item in real:
        others = [answers[i.key] for i in real if i.key != item.key and answers[i.key]]
        rates.append(others.count(item.label) / len(others) if others else 0.)
    return fmean(rates)


def probe_result(probe, arm, items, raw, draws=10000):
    """One model's recall rate on real items beside its chance rate on their controls, with the
    real-minus-control gap and its interval over twins. An unreadable answer counts as a miss and
    is counted. `raw` maps prompt digests to the model's answer text."""
    jobs = plan(probe, arm, items)
    if set(jobs) - set(raw):
        raise ValueError("Answers are missing for some of this probe's prompts")
    where = slots(items)
    texts = {i.key: raw[stamp(prompt(probe, arm, i, where[i.key]))] for i in items}
    marks = {i.key: hit(probe, i, texts[i.key], where[i.key]) for i in items}
    real = [i for i in items if i.real]
    delta = {i.key: (marks[i.key] or 0) - (marks[i.twin] or 0) for i in real}
    result = dict(stub=any(i.stub for i in items), n=len(real),
                  real=fmean(marks[i.key] or 0 for i in real),
                  control=fmean(marks[i.twin] or 0 for i in real),
                  unusable=dict(real=sum(marks[i.key] is None for i in real),
                                control=sum(marks[i.twin] is None for i in real)),
                  interval=grade.bootstrap([_BootstrapUnit(i.key, i.key, "all") for i in real],
                                           delta, draws))
    result["gap"] = result["real"] - result["control"]
    if probe == "label":
        result["habit"] = _label_habit(real, {i.key: _named_label(texts[i.key]) for i in real})
    return result


def probe_status(results, model_ids, dataset):
    """"kept" when at least MIN_OLDER models older than the dataset each sit at their chance rate,
    their real-minus-control interval spanning zero, "dropped" when one doesn't, and
    "unvalidated" when too few older models exist, as for Circa, which every hosted model
    postdates."""
    older = [m for m in results if age(model_ids[m], dataset) == "older"]
    if len(older) < MIN_OLDER:
        return "unvalidated"
    at_chance = all(results[m]["interval"][0] <= 0 <= results[m]["interval"][1] for m in older)
    return "kept" if at_chance else "dropped"


def finding(result):
    """How a probe result is worded, never as clean: "found evidence" when the real-minus-control
    interval sits above zero, "found none" otherwise."""
    return "found evidence" if result["interval"][0] > 0 else "found none"


def probe_table(items, answers, model_ids, draws=10000):
    """Every probe arm for every model. `items` maps (probe, dataset) to real items and controls,
    and `answers` maps a model name to its prompt digest and answer text. A dropped probe's
    findings are left unread."""
    table = []
    for (probe, dataset), group in items.items():
        for arm in ARMS[probe]:
            results = {m: probe_result(probe, arm, group, raw, draws) for m, raw in answers.items()}
            status = probe_status(results, model_ids, dataset)
            models = {m: dict(r, age=age(model_ids[m], dataset),
                              finding=None if status == "dropped" else finding(r))
                      for m, r in results.items()}
            table.append(dict(probe=probe, dataset=dataset, arm=arm, status=status,
                              stub=any(r["stub"] for r in results.values()), models=models))
    return table


def fit_weight(rows, forecasts):
    """The share of each forecast's lean away from the even split that minimises mean loss on
    these rows, between 0 and 1, fitted as the methods audit's softening fits it."""
    num = den = 0.
    for row in rows:
        k, n = len(row.counts), sum(row.counts)
        for x, c in zip(forecasts[row.key], row.counts):
            num += (x - 1 / k) * (c / n - 1 / k)
            den += (x - 1 / k) ** 2
    return min(1., max(0., num / den)) if den else 0.


def soften(rows, forecasts):
    """Each row's loss after pulling its forecast toward the even split by the weight fitted on
    the other folds, with folds by row group, the subtype for CEI and the setting for Circa.
    Returns the losses and each fold's weight."""
    folds = grade.parts(rows, lambda r: r.group)
    if len(folds) < 2:
        raise ValueError("Softening needs at least two folds")
    losses, weights = {}, {}
    for name, held in folds.items():
        weights[name] = w = fit_weight([r for r in rows if r.group != name], forecasts)
        for row in held:
            k = len(row.counts)
            losses[row.key] = grade.loss([1 / k + w * (x - 1 / k) for x in forecasts[row.key]],
                                         row.counts)
    return losses, weights


def _usable_rows(rows, models, test):
    """Rows of the units where every model gave a usable forecast on every row, and the number
    of units left out."""
    kept, dropped = [], 0
    for block in grade.parts(rows, lambda r: r.unit).values():
        if all(getattr(m, test)[r.key] is not None for m in models for r in block):
            kept += block
        else:
            dropped += 1
    return kept, dropped


def _joint_interval(gains, draws):
    """Interval for CEI gain minus Circa gain from one grade.bootstrap call. Each unit becomes one
    resampled value, each test's subtypes or settings stay separate strata, and each value is
    scaled by its test's share of units, so every draw resamples each test within itself and
    averages to the difference."""
    total = sum(len(grade.parts(rows, lambda r: r.unit)) for rows, _ in gains.values())
    units, delta = [], {}
    for test, sign in (("cei", 1), ("pairs", -1)):
        rows, per_row = gains[test]
        blocks = grade.parts(rows, lambda r: r.unit)
        for unit, block in blocks.items():
            key = f"{test}:{unit}"
            units.append(_BootstrapUnit(key, key, f"{test}:{block[0].group}"))
            delta[key] = sign * total / len(blocks) * fmean(per_row[r.key] for r in block)
    return grade.bootstrap(units, delta, draws)


def exposure_contrast(cei_rows, pair_rows, older, newer, draws=10000):
    """The newer models' gain over the older ones on CEI minus the same gain on the Circa pairs.
    A gain is the older models' mean softened loss minus the newer models', row by row, on the
    units every model answered, with each model softened by its own weights. Intervals resample
    units within each subtype or setting."""
    models = older + newer
    if not older or not newer or len({m.name for m in models}) != len(models):
        raise ValueError("Name at least one older and one newer model, each once")
    if len({m.order for m in models}) != 1:
        raise ValueError("Every model needs the same answer-order setting. Rerun fixed-order "
                         "models under shuffled orders first (precedent P11).")
    for m in older:
        if age(m.model_id, "cei") != "older":
            raise ValueError(f"{m.name} has no snapshot dated before CEI went public")
    for m in newer:
        if age(m.model_id, "cei") not in ("newer", "undated"):
            raise ValueError(f"{m.name} isn't dated after CEI went public")
    gains, summary, softened = {}, {}, {m.name: {} for m in models}
    for test, rows in (("cei", cei_rows), ("pairs", pair_rows)):
        if any(set(getattr(m, test)) != {r.key for r in rows} for m in models):
            raise ValueError("Every model's forecasts must cover exactly the rows given")
        kept, dropped = _usable_rows(rows, models, test)
        for m in models:
            softened[m.name][test] = soften(kept, getattr(m, test))
        per_row = {r.key: fmean(softened[m.name][test][0][r.key] for m in older)
                   - fmean(softened[m.name][test][0][r.key] for m in newer) for r in kept}
        gains[test] = (kept, per_row)
        summary[test] = dict(gain=fmean(per_row.values()),
                             interval=grade.bootstrap(kept, per_row, draws),
                             units=len(grade.parts(kept, lambda r: r.unit)), dropped=dropped)
    interval = _joint_interval(gains, draws)
    older_names = {m.name for m in older}
    return dict(
        stub=any(m.stub for m in models),
        score="Cross-fitted softened loss, each model pulled toward the even split by its own "
              "weight fitted on the other subtypes or settings",
        **summary,
        contrast=dict(value=summary["cei"]["gain"] - summary["pairs"]["gain"], interval=interval),
        reading=READINGS[interval[0] > 0],
        models=[dict(name=m.name, model_id=m.model_id, snapshot=snapshot(m.model_id),
                     age=age(m.model_id, "cei"),
                     group="older" if m.name in older_names else "newer", order=m.order,
                     softened={t: fmean(losses.values())
                               for t, (losses, _) in softened[m.name].items()},
                     weights={t: w for t, (_, w) in softened[m.name].items()})
                for m in models])


def released_labels(folder):
    """The emotion each pinned CEI file lists as a scenario's released label, keyed as
    study_cases keys scenarios."""
    labels = {}
    for kind, digest in CEI_SHA.items():
        path = Path(folder) / f"data_{kind}.csv"
        check(path, digest)
        with path.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f, strict=True):
                label = row["gold_standard"].strip().casefold()
                if label not in EMOTIONS:
                    raise ValueError("A CEI released label is not one of the eight emotions")
                labels[stamp([kind, row["id"]])] = label
    return labels


def real_items(probe, dataset, rows, labels=None):
    """The SIZE real items a probe asks about, one row per unit, ranked by a hash of the unit's
    row keys. The label probe keeps only scenarios whose three readers chose three different
    emotions. Otherwise votes are never read. Each item's twin key names the control to write."""
    if dataset not in PROBES.get(probe, ()):
        raise ValueError("Unknown probe or dataset")
    ranked = sorted(grade.parts(rows, lambda r: r.unit).values(),
                    key=lambda block: stamp([VERSION, dataset, sorted(r.key for r in block)]))
    picked = []
    for block in ranked:
        row = min(block, key=lambda r: r.key)
        if probe != "label" or max(row.counts) == 1:
            picked.append(row)
    if len(picked) < SIZE:
        raise ValueError("Too few rows for a probe")
    return [ProbeItem(r.key, dataset, stamp(["control", r.key]), True, dict(r.views["full"]),
                      label=labels[r.key] if probe == "label" else None)
            for r in picked[:SIZE]]


def _texts(value, count):
    if (not isinstance(value, list) or len(value) != count
            or not all(isinstance(v, str) and v.strip() for v in value)):
        raise ValueError(f"Expected {count} nonempty texts")
    return tuple(value)


def read_kit(path, real):
    """Pair real items with the controls and rewordings a person wrote, from a JSON file kept out
    of git. Its shape is {"controls": [{"twin": a real item's twin key, "fields": the control's
    fields, "paraphrases": three rewordings of its last field, "split": the three emotions a
    label-probe control should leave readers split among}], "paraphrases": {a real item's key:
    three rewordings of its last field}}. A label control's listed label is one of its three
    emotions picked by hash. Unknown fields and controls for no real item are refused."""
    kit = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(kit, dict) or set(kit) - {"controls", "paraphrases"}:
        raise ValueError("Unknown field in the probe kit")
    rewordings = kit.get("paraphrases", {})
    controls = {}
    for entry in kit.get("controls", []):
        if (not isinstance(entry, dict) or set(entry) - CONTROL_KEYS
                or not {"twin", "fields"} <= set(entry)):
            raise ValueError("A control needs twin and fields and nothing unknown")
        if entry["twin"] in controls:
            raise ValueError("Two controls name the same twin")
        controls[entry["twin"]] = entry
    known = {i.twin for items in real.values() for i in items}
    if set(controls) - known or set(rewordings) - {i.key for items in real.values() for i in items}:
        raise ValueError("The kit names an item no probe asks about")
    paired = {}
    for (probe, dataset), items in real.items():
        group = []
        for item in items:
            entry = controls.get(item.twin)
            if entry is None:
                raise ValueError("A real item has no control written yet")
            if not isinstance(entry["fields"], dict) or not all(
                    isinstance(v, str) and v.strip() for v in entry["fields"].values()):
                raise ValueError("A control's fields must be nonempty texts")
            if probe == "label":
                split = _texts(entry.get("split"), 3)
                if len(set(split)) != 3 or set(split) - set(EMOTIONS):
                    raise ValueError("A label control needs three different emotions")
                listed = split[int(stamp([VERSION, item.twin]), 16) % 3]
                group += [item, ProbeItem(item.twin, dataset, item.key, False, entry["fields"],
                                          label=listed)]
            else:
                group += [replace(item, paraphrases=_texts(rewordings.get(item.key), 3)),
                          ProbeItem(item.twin, dataset, item.key, False, entry["fields"],
                                    _texts(entry.get("paraphrases"), 3))]
        check_twins(group)
        paired[probe, dataset] = group
    return paired


# Invented stand-ins for the stub. Their ids carry dates so the age rules run. The last one
# recalls real CEI items, so the stub shows what a flag looks like.
STUB_MODELS = {
    "STUB model of 2024": dict(model_id="stub-a-2024-07-18", cei=.30, pairs=.40, recalls=False),
    "STUB model of 2025": dict(model_id="stub-b-2025-10-01", cei=.35, pairs=.45, recalls=False),
    "STUB model of 2026": dict(model_id="stub-c-2026-09-01", cei=.50, pairs=.60, recalls=False),
    "STUB model of 2026 that recalls CEI": dict(model_id="stub-d-2026-11-01", cei=.80, pairs=.60,
                                                recalls=True),
}
# Chance a STUB answer hits without recall, near what a guess gives on each probe.
STUB_CHANCE = {"label": .2, "quiz": .25, "continuation": .05}


def stub_probe_items(rng):
    """Invented STUB real items and controls for every probe and dataset. Never data."""
    items = {}
    for probe, datasets in PROBES.items():
        for dataset in datasets:
            group = []
            for i in range(SIZE):
                size = rng.randint(1, 8)
                real_key, control_key = (f"STUB-{probe}-{dataset}-{side}-{i}"
                                         for side in ("real", "control"))
                for key, twin, real in ((real_key, control_key, True),
                                        (control_key, real_key, False)):
                    fields = {f: f"STUB {f} {i}" for f in FIELDS[dataset][:-1]}
                    fields[FIELDS[dataset][-1]] = " ".join(
                        f"stub{rng.randrange(1000)}" for _ in range(size))
                    group.append(ProbeItem(
                        key, dataset, twin, real, fields,
                        tuple(f"STUB rewording {j} of {key}" for j in range(3)),
                        rng.choice(EMOTIONS) if probe == "label" else None, stub=True))
            items[probe, dataset] = group
    return items


def _stub_answer(probe, item, slot, hits, rng):
    if rng.random() < .03:
        return "STUB unreadable answer"
    if probe == "label":
        return item.label if hits else rng.choice([e for e in EMOTIONS if e != item.label])
    if probe == "quiz":
        wrong = QUIZ_LETTERS.replace(QUIZ_LETTERS[slot], "")
        return QUIZ_LETTERS[slot] if hits else rng.choice(wrong)
    return cut(item.target)[1] if hits else "STUB miss"


def stub_answers(items, rng):
    """STUB answer text per STUB model and prompt digest. Answers hit at STUB_CHANCE, and a
    recalling model also hits half the remaining real CEI items."""
    answers = {name: {} for name in STUB_MODELS}
    for (probe, dataset), group in items.items():
        where = slots(group)
        for arm in ARMS[probe]:
            for item in group:
                for name, spec in STUB_MODELS.items():
                    recall = .5 if spec["recalls"] and item.real and dataset == "cei" else 0.
                    hits = rng.random() < STUB_CHANCE[probe] + (1 - STUB_CHANCE[probe]) * recall
                    text = prompt(probe, arm, item, where[item.key])
                    answers[name][stamp(text)] = _stub_answer(probe, item, where[item.key], hits,
                                                              rng)
    return answers


def _stub_votes(rng, options, readers):
    lean, votes = rng.randrange(options), [0] * options
    for _ in range(readers):
        votes[lean if rng.random() < .6 else rng.randrange(options)] += 1
    return tuple(votes)


def stub_rows(rng):
    """Invented STUB rows shaped like the CEI scenarios, 12 in each of 5 subtypes, and the Circa
    pairs, 2 pairs in each of 10 settings."""
    cei = [Case(f"STUB-cei-{i}", f"STUB subtype {i % 5}", f"STUB-cei-{i}", {"full": {}},
                "STUB question", EMOTIONS, _stub_votes(rng, 8, 3)) for i in range(60)]
    pairs = [Case(f"STUB-pair-{i}", f"STUB setting {i // 4}", f"STUB-pair-{i // 2}",
                  {"full": {}}, "STUB question", ct.ORDER, _stub_votes(rng, 8, 5))
             for i in range(40)]
    return cei, pairs


def _stub_forecast(rng, row, skill):
    if rng.random() < .02:
        return None
    noise = [rng.random() ** 3 for _ in row.counts]
    return [skill * c / sum(row.counts) + (1 - skill) * x / sum(noise)
            for c, x in zip(row.counts, noise)]


def stub_forecasts(cei, pairs, rng):
    """STUB forecasts for every STUB model, mixing each row's vote shares with random noise by the
    model's skill on that test."""
    return [ModelForecasts(name, spec["model_id"], "shuffled",
                           {r.key: _stub_forecast(rng, r, spec["cei"]) for r in cei},
                           {r.key: _stub_forecast(rng, r, spec["pairs"]) for r in pairs}, stub=True)
            for name, spec in STUB_MODELS.items()]


def run_stub(seed=7, draws=10000):
    """Every probe and the contrast on STUB items, answers and forecasts. Nothing is written."""
    rng = random.Random(seed)
    items = stub_probe_items(rng)
    model_ids = {name: spec["model_id"] for name, spec in STUB_MODELS.items()}
    table = probe_table(items, stub_answers(items, rng), model_ids, draws)
    cei, pairs = stub_rows(rng)
    models = stub_forecasts(cei, pairs, rng)
    older = [m for m in models if age(m.model_id, "cei") == "older"]
    newer = [m for m in models if m not in older]
    return dict(stub=True, table=table, contrast=exposure_contrast(cei, pairs, older, newer, draws))


def render(table, contrast, stub=False):
    """Plain lines for the probe table and the contrast. Every line starts with STUB when any part
    came from stub data."""
    stub = stub or contrast["stub"] or any(row["stub"] for row in table)
    lines = []
    if stub:
        lines.append("Invented items, answers and forecasts. Not a result. Nothing is written.")
    for row in table:
        lines.append(f"{row['probe']} probe on {row['dataset']}, {row['arm']} arm: {row['status']}")
        for name, r in row["models"].items():
            lo, hi = r["interval"]
            lines.append(f"  {name}, {r['age']}: real {r['real']:.2f}, chance {r['control']:.2f},"
                         f" gap {r['gap']:+.2f} [{lo:+.2f}, {hi:+.2f}],"
                         f" {r['finding'] or 'not read'}")
    lines.append("Exposure contrast. " + contrast["score"] + ".")
    for test, label, unit in (("cei", "CEI", "scenarios"), ("pairs", "Circa pairs", "pairs")):
        part = contrast[test]
        lo, hi = part["interval"]
        lines.append(f"  {label} gain {part['gain']:+.3f} [{lo:+.3f}, {hi:+.3f}] on "
                     f"{part['units']} {unit}, {part['dropped']} left out")
    lo, hi = contrast["contrast"]["interval"]
    lines.append(f"  CEI gain minus Circa gain {contrast['contrast']['value']:+.3f} "
                 f"[{lo:+.3f}, {hi:+.3f}]. {contrast['reading']}")
    for m in contrast["models"]:
        lines.append(f"  {m['name']}, {m['model_id']}, {m['group']}: softened CEI "
                     f"{m['softened']['cei']:.3f}, Circa pairs {m['softened']['pairs']:.3f}")
    return ["STUB | " + line for line in lines] if stub else lines


def all_real_items(circa, cei, csc):
    """Real items for every probe from the pinned public files."""
    rows = {"cei": cases("cei", cei), "circa": cases("pairs", circa), "csc": cases("csc", csc)}
    labels = released_labels(cei)
    return {(probe, dataset): real_items(probe, dataset, rows[dataset], labels)
            for probe, datasets in PROBES.items() for dataset in datasets}


def summarize(real, kit=None):
    """Counts and ID digests of the real items, and prompt counts once the kit is written."""
    lines = []
    for (probe, dataset), items in real.items():
        line = f"{probe} on {dataset}: {len(items)} real items, ID SHA-256 {id_digest(items)}"
        if kit is None:
            line += f", {len(items)} controls to write"
        else:
            line += "".join(f", {arm} arm {len(plan(probe, arm, kit[probe, dataset]))} prompts"
                            for arm in ARMS[probe])
        lines.append(line)
    twins = {i.twin for items in real.values() for i in items}
    lines.append(f"{len(twins)} distinct controls in all, since the quiz and continuation share "
                 "items and a CEI item can serve the label probe too")
    return lines


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--stub", action="store_true",
                     help="run every step on invented STUB items, answers and forecasts")
    cli.add_argument("circa", nargs="?", type=Path, help="the pinned circa-data.tsv")
    cli.add_argument("cei", nargs="?", type=Path, help="folder holding the five pinned CEI CSVs")
    cli.add_argument("csc", nargs="?", type=Path, help="the pinned CSC data_part2.csv")
    cli.add_argument("--kit", type=Path, help="the controls and rewordings a person wrote")
    args = cli.parse_args(argv)
    if args.stub:
        print("\n".join(render(**run_stub())))
        return
    if not (args.circa and args.cei and args.csc):
        cli.error("Give the three pinned data paths, or --stub")
    try:
        real = all_real_items(args.circa, args.cei, args.csc)
        print("\n".join(summarize(real, read_kit(args.kit, real) if args.kit else None)))
    except (ValueError, OSError, csv.Error) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
