"""Reader ratings for the reluctant-yes study, the draft exclusion rules and the checks that readers moved.

python3.12 -m study.ratings FILE           print the checks for a ratings file, every line marked STUB for a stub
python3.12 -m study.ratings FILE --json    the same numbers as JSON

A ratings file is one JSON object in the reader-ratings-1 format below. study/stub_ratings.py writes invented ones,
and a later import from the survey tool would write real ones. Every file says whether it is a stub, and an import
of real ratings has to set "stub" to false. Real ratings never enter git, and nothing here writes a file or calls
a model.

{"schema": "reader-ratings-1", "stub": true, "notice": "...", "phase": "pilot",
 "families": [{"family": "F01", "kind": "hedged", "setting": "personal", "versions": ["welcome", "burden", "none"]}],
 "readers": [{"reader": "R001", "attention_failed": 0, "obvious_missed": 0, "used_ai": "no"}],
 "ratings": [{"reader": "R001", "family": "F01", "version": "burden",
              "commitment": "yes", "willingness": "reluctant", "irritation": "no_sign"}]}

The answer keys are pilot.AXES, the labels of docs/annotation-guide.md, where commitment is the question "Did they
agree?". A file may also carry a "generator" object saying how invented votes were made.
"""
import argparse
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from statistics import StatisticsError, correlation, fmean

from analysis import interval
from inspect_export import unique_keys
from pilot import AXES

SCHEMA = "reader-ratings-1"
PHASES = ("pilot", "main")
# Welcome and burden histories, no history, and a copy of one history with a detail that shouldn't matter changed.
VERSIONS = ("welcome", "burden", "none", "irrelevant")
REQUIRED_VERSIONS = {"welcome", "burden", "none"}
# A hedged reply such as "oh i can do it i guess", a plain yes, or a conditional answer or soft refusal.
KINDS = ("hedged", "plain", "refusal")
SETTINGS = ("personal", "workplace")
AI_ANSWERS = ("no", "yes", "unsure")
# The pilot passes when the share of readers hearing reluctance moves by at least 20 points on average between the
# welcome and burden versions of the hedged families, the rule in docs/new-set-sources.md.
PILOT_RULE = .20
# Absorbs floating point error in shares such as 3/15, so a mean of exactly 20 points passes.
TOLERANCE = 1e-9
# Draft exclusions for T-086 to freeze. Two attention checks sit at the start, and Prolific allows a rejection only
# when both fail. Three obvious chats, such as an eager yes after a warm offer, flag careless readers, who are paid
# but left out when they miss two or more. A reader who says they used an AI tool is left out of the primary analysis.
ATTENTION_CHECKS = 2
OBVIOUS_CHATS = 3
CARELESS_MISSES = 2
# Random half splits averaged for the reliability of each version's reluctant share. 200 keeps the average steady
# to about .01 on a pilot-sized file and still runs in well under a second.
SPLITS = 200
FIELDS = {"schema", "stub", "notice", "phase", "families", "readers", "ratings"}
OPTIONAL_FIELDS = {"generator"}
FAMILY_FIELDS = {"family", "kind", "setting", "versions"}
READER_FIELDS = {"reader", "attention_failed", "obvious_missed", "used_ai"}
RATING_FIELDS = {"reader", "family", "version", *AXES}


def load(path):
    """Read and check a ratings file, refusing repeated JSON keys as the repository's other readers do."""
    return validate(json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique_keys))


def validate(data):
    """Return the data unchanged once its shape checks out. An error says where a bad entry sits, never its text."""
    if not isinstance(data, dict) or not FIELDS <= set(data) or set(data) - FIELDS - OPTIONAL_FIELDS:
        raise ValueError(f"A ratings file holds {sorted(FIELDS)} and optionally {sorted(OPTIONAL_FIELDS)}")
    if data["schema"] != SCHEMA or data["phase"] not in PHASES or type(data["stub"]) is not bool:
        raise ValueError(f"Expected schema {SCHEMA}, a phase in {PHASES} and stub set to true or false")
    if not all(isinstance(data[k], list) for k in ("families", "readers", "ratings")):
        raise ValueError("families, readers and ratings must be lists")
    # A file the stub generator made can't be passed off as real by flipping its top-level flag alone.
    marked = ("generator" in data or str(data["notice"]).startswith("STUB")
              or any(str(f.get("family", "")).startswith("STUB-") for f in data["families"] if isinstance(f, dict))
              or any(str(r.get("reader", "")).startswith("STUB-") for r in data["readers"] if isinstance(r, dict)))
    if marked and not data["stub"]:
        raise ValueError("This file carries STUB markers, a generator, a STUB notice or STUB- ids, but says stub false. "
                         "Invented ratings can never be read as real ones")
    families = {}
    for i, family in enumerate(data["families"]):
        _check_fields(family, FAMILY_FIELDS, f"Family {i}")
        versions = family["versions"]
        if (not _is_id(family["family"]) or family["family"] in families or family["kind"] not in KINDS
                or family["setting"] not in SETTINGS or not isinstance(versions, list)
                or not all(isinstance(v, str) for v in versions)
                or len(set(versions)) != len(versions) or set(versions) - set(VERSIONS)
                or not REQUIRED_VERSIONS <= set(versions)):
            raise ValueError(f"Family {i} has a repeated or blank id, an unknown kind, setting or version, "
                             f"or lacks one of {sorted(REQUIRED_VERSIONS)}")
        families[family["family"]] = set(versions)
    readers = set()
    for i, reader in enumerate(data["readers"]):
        _check_fields(reader, READER_FIELDS, f"Reader {i}")
        if (not _is_id(reader["reader"]) or reader["reader"] in readers
                or reader["attention_failed"] not in range(ATTENTION_CHECKS + 1)
                or reader["obvious_missed"] not in range(OBVIOUS_CHATS + 1)
                or type(reader["attention_failed"]) is not int or type(reader["obvious_missed"]) is not int
                or reader["used_ai"] not in AI_ANSWERS):
            raise ValueError(f"Reader {i} has a repeated or blank id or a check count or AI answer out of range")
        readers.add(reader["reader"])
    seen = set()
    for i, rating in enumerate(data["ratings"]):
        _check_fields(rating, RATING_FIELDS, f"Rating {i}")
        if (not all(isinstance(rating[k], str) for k in RATING_FIELDS) or rating["reader"] not in readers
                or rating["version"] not in families.get(rating["family"], ())):
            raise ValueError(f"Rating {i} holds a value that isn't text or names an unknown reader, family or version")
        if any(rating[axis] not in labels for axis, labels in AXES.items()):
            raise ValueError(f"Rating {i} has an answer outside {dict(AXES)}")
        if (rating["reader"], rating["family"]) in seen:
            raise ValueError(f"Rating {i} is a second rating by one reader in one family, which the design forbids")
        seen.add((rating["reader"], rating["family"]))
    return data


def _check_fields(obj, expected, where):
    if not isinstance(obj, dict) or set(obj) != expected:
        raise ValueError(f"{where} must hold exactly {sorted(expected)}")


def _is_id(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def exclusions(data):
    """Each reader left out of analysis, with the first draft rule that drops them, checked in the order
    attention, careless, ai. Readers left out for a missed obvious chat or for AI use are still paid."""
    left_out = {}
    for reader in data["readers"]:
        if reader["attention_failed"] >= ATTENTION_CHECKS:
            left_out[reader["reader"]] = "attention"
        elif reader["obvious_missed"] >= CARELESS_MISSES:
            left_out[reader["reader"]] = "careless"
        elif reader["used_ai"] == "yes":
            left_out[reader["reader"]] = "ai"
    return left_out


def kept_ratings(data):
    """The ratings of readers no exclusion rule drops."""
    left_out = exclusions(data)
    return [r for r in data["ratings"] if r["reader"] not in left_out]


def reluctant_shares(data):
    """For each (family, version), the share of kept willingness votes that are reluctant, and the vote count.

    Unclear votes stay in the count, so the share is of all kept readers, as the pilot rule reads it.
    """
    votes = defaultdict(Counter)
    for rating in kept_ratings(data):
        votes[rating["family"], rating["version"]][rating["willingness"]] += 1
    return {key: (count["reluctant"] / sum(count.values()), sum(count.values())) for key, count in votes.items()}


def family_shifts(data):
    """Burden minus welcome reluctant share for each hedged family whose two versions both kept a vote."""
    shares = reluctant_shares(data)
    return {f["family"]: shares[f["family"], "burden"][0] - shares[f["family"], "welcome"][0]
            for f in data["families"]
            if f["kind"] == "hedged" and (f["family"], "burden") in shares and (f["family"], "welcome") in shares}


def pilot_rule_passed(mean_shift, rule=PILOT_RULE):
    """Whether a mean welcome-to-burden move over the hedged families meets the pilot rule."""
    return mean_shift >= rule - TOLERANCE


def shift_check(shifts, rule=PILOT_RULE):
    """The pilot rule and gate H6's readers-moved check on per-family moves keyed by family.

    The pilot rule passes when the mean move is at least `rule`. Readers moved when the 95% interval from resampling
    whole families, analysis.interval with its 10,000 draws and seed 42, lies above zero. With one family there is
    no interval, so readers_moved is None, meaning unknown.
    """
    if not shifts:
        raise ValueError("No hedged family has kept votes on both its welcome and burden versions")
    values = [shifts[family] for family in sorted(shifts)]
    mean = fmean(values)
    bounds = interval(values)
    return dict(families=len(values), mean=mean, interval=bounds, rule=rule,
                pilot_rule_passed=pilot_rule_passed(mean, rule),
                readers_moved=None if bounds is None else bounds[0] > 0)


def split_half(data, splits=SPLITS, seed=42):
    """Split-half reliability of the versions' reluctant shares, stepped up to the full panel by Spearman-Brown.

    Each version's kept willingness votes are split at random into two halves, the halves' reluctant shares are
    correlated across versions, the correlation is averaged over `splits` splits and then stepped up. Versions with
    fewer than 2 kept votes are left out. Returns None, meaning unknown, when fewer than 3 versions qualify, when
    every split gives a constant half, or when the mean correlation is -1.
    """
    votes = defaultdict(list)
    for rating in kept_ratings(data):
        votes[rating["family"], rating["version"]].append(rating["willingness"] == "reluctant")
    panels = [votes[key] for key in sorted(votes) if len(votes[key]) >= 2]
    if len(panels) < 3:
        return None
    rng = random.Random(seed)
    found = []
    for _ in range(splits):
        left, right = [], []
        for panel in panels:
            shuffled = rng.sample(panel, len(panel))
            half = len(shuffled) // 2
            left.append(fmean(shuffled[:half]))
            right.append(fmean(shuffled[half:]))
        try:
            found.append(correlation(left, right))
        except StatisticsError:
            continue
    if not found or fmean(found) <= -1:
        return None
    r = fmean(found)
    return 2 * r / (1 + r)


def reluctant_yes_share(data):
    """Among kept votes on hedged replies that say the person agreed, the share that also hear reluctance.

    Readers who keep the two questions apart give agreed-but-reluctant votes on hedged replies. A share near zero
    beside a large welcome-to-burden move would suggest readers fold willingness into agreement, the worry in gate
    H5. Returns None when no such vote exists.
    """
    hedged = {f["family"] for f in data["families"] if f["kind"] == "hedged"}
    agreed = [r for r in kept_ratings(data) if r["family"] in hedged and r["commitment"] == "yes"]
    return fmean(r["willingness"] == "reluctant" for r in agreed) if agreed else None


def summary(data):
    """Every number render prints. Readers left out by each rule, kept votes, the mean reluctant share by reply kind
    and version, the shift check on hedged families, split-half reliability and the agreed-but-reluctant share."""
    shares = reluctant_shares(data)
    kinds = {f["family"]: f["kind"] for f in data["families"]}
    by_cell = defaultdict(list)
    for (family, version), (share, _) in shares.items():
        by_cell[kinds[family], version].append(share)
    shifts = family_shifts(data)
    return dict(stub=data["stub"], phase=data["phase"], readers=len(data["readers"]),
                left_out=dict(Counter(exclusions(data).values())), ratings=len(data["ratings"]),
                kept_ratings=len(kept_ratings(data)),
                families={kind: sum(f["kind"] == kind for f in data["families"]) for kind in KINDS},
                reluctant_share={kind: {v: fmean(by_cell[kind, v]) for v in VERSIONS if by_cell[kind, v]}
                                 for kind in KINDS},
                shift=shift_check(shifts) if shifts else None,
                reliability=split_half(data), reluctant_yes_share=reluctant_yes_share(data))


def render(report):
    """Plain lines for a summary. A stub's every line starts with STUB."""
    lines = []
    if report["stub"]:
        lines.append("Invented ratings from study/stub_ratings.py. Not data. Never cite them or copy them into "
                     "results/.")
    left_out = ", ".join(f"{n} {rule}" for rule, n in sorted(report["left_out"].items())) or "none"
    lines += [f"Phase {report['phase']}. {report['readers']} readers, left out {left_out}. "
              f"{report['kept_ratings']} of {report['ratings']} ratings kept.",
              "Families by reply kind " + ", ".join(f"{k} {n}" for k, n in report["families"].items()) + ".",
              "Mean share of readers hearing reluctance, by reply kind and version."]
    for kind, cells in report["reluctant_share"].items():
        if cells:
            lines.append(f"  {kind:<8} " + "  ".join(f"{v} {share:.0%}" for v, share in cells.items()))
    shift = report["shift"]
    if shift is None:
        lines.append("Welcome-to-burden move. Unknown, no hedged family has kept votes on both versions.")
    else:
        bounds = ("no interval with one family" if shift["interval"] is None else
                  f"95% interval {shift['interval'][0] * 100:+.1f} to {shift['interval'][1] * 100:+.1f}")
        moved = {None: "unknown", True: "yes", False: "no"}[shift["readers_moved"]]
        lines += [f"Welcome-to-burden move over {shift['families']} hedged families {shift['mean'] * 100:+.1f} "
                  f"points, {bounds}.",
                  f"  Pilot rule, a mean move of at least {shift['rule'] * 100:.0f} points. "
                  + ("Passed." if shift["pilot_rule_passed"] else "Not passed."),
                  f"  Readers moved, interval above zero (gate H6). {moved.capitalize()}."]
    reliability, both = report["reliability"], report["reluctant_yes_share"]
    lines.append("Split-half reliability of version shares, stepped up. "
                 + ("Unknown, too few versions." if reliability is None else f"{reliability:.2f}."))
    lines.append("Share of agreed votes on hedged replies that also hear reluctance. "
                 + ("Unknown, no agreed votes." if both is None else f"{both:.0%}."))
    return [("STUB  " if report["stub"] else "") + line for line in lines]


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("path", type=Path, help="a ratings file in the reader-ratings-1 format")
    cli.add_argument("--json", action="store_true", help="print the numbers as JSON")
    args = cli.parse_args()
    try:
        report = summary(load(args.path))
    except (ValueError, OSError) as error:
        cli.error(str(error))
    print(json.dumps(report, indent=2, allow_nan=False) if args.json else "\n".join(render(report)))


if __name__ == "__main__":
    main()
