"""Invented STUB reader ratings in the reader-ratings-1 format, to exercise study/ratings.py and study/power.py.

python3.12 -m study.stub_ratings                                     print the checks on a pilot-sized stub
python3.12 -m study.stub_ratings --phase main                        the main set's size instead
python3.12 -m study.stub_ratings --out ~/subtext-stub/STUB-pilot.json also write the stub file

Every family, reader and vote here comes from a random number generator. Nothing is read from any dataset or any
person, and the file holds no chat text, only ids. Every id starts with STUB-, the file says "stub": true, every
printed line starts with STUB, and a written file's name must contain STUB. It refuses to write inside results/ or
private-data/, so a stub can't reach a results file or sit beside real records.
"""
import argparse
import json
import math
import random
from pathlib import Path

from study import power, ratings

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN = (ROOT / "results", ROOT / "private-data")
PREFIX = "STUB-"
# A third of families are workplace or group chats and the rest personal, as the plan's 50 of 150.
WORKPLACE_SHARE = 1 / 3
NOTICE = ("STUB. Invented by study/stub_ratings.py from a random number generator to exercise the analysis code. "
          "Not data. Never cite it, score a model on it or copy it into results/.")
# Invented chances, chosen only so the analysis code has something to read. They estimate nothing. Willingness is
# unclear with a fixed chance, otherwise reluctant with the version's chance moved on the log-odds scale by a family
# offset and a reader offset with the spreads below. Irritation is unclear with a fixed chance, otherwise signs with
# the version's chance. Agreement follows the reply kind alone.
STUB_MODEL = {
    "reluctant": {"hedged": {"welcome": .25, "burden": .60, "none": .45, "irrelevant": .25},
                  "plain": {"welcome": .05, "burden": .25, "none": .10, "irrelevant": .05},
                  "refusal": {"welcome": .40, "burden": .60, "none": .50, "irrelevant": .40}},
    "unclear_willingness": .08,
    "family_spread": .4,
    "reader_spread": .5,
    "signs": {"hedged": {"welcome": .05, "burden": .25, "none": .12, "irrelevant": .05},
              "plain": {"welcome": .03, "burden": .10, "none": .05, "irrelevant": .03},
              "refusal": {"welcome": .10, "burden": .25, "none": .15, "irrelevant": .10}},
    "unclear_irritation": .07,
    "commitment": {"hedged": {"yes": .85, "conditional": .08, "no": .02, "unclear": .05},
                   "plain": {"yes": .95, "conditional": .02, "no": .01, "unclear": .02},
                   "refusal": {"yes": .05, "conditional": .35, "no": .50, "unclear": .10}},
    # Chances of failing 0, 1 or 2 attention checks and of missing 0 to 3 obvious chats.
    "attention_failed": [.92, .06, .02],
    "obvious_missed": [.90, .07, .02, .01],
    "used_ai": {"no": .93, "unsure": .04, "yes": .03},
}


def assign_readers(families, readers_per_version, chats_per_reader, rng):
    """Deal each family's versions to distinct readers, so every version gets `readers_per_version` readers and every
    reader reads `chats_per_reader` families, one version each, in a shuffled order.

    `families` maps a family id to its list of versions. Each family goes to the least-loaded readers, ties broken
    at random, which keeps every reader within one chat of every other until all finish level. Returns one list of
    (family, version) pairs per reader. The real study can deal its sessions the same way.
    """
    slots = sum(len(v) for v in families.values()) * readers_per_version
    count, extra = divmod(slots, chats_per_reader)
    if extra or any(len(v) * readers_per_version > count for v in families.values()):
        raise ValueError("The versions' readers must fill whole sessions, and no family can need more readers "
                         "than there are")
    loads = [[] for _ in range(count)]
    for family in sorted(families):
        versions = families[family]
        tied = rng.sample(range(count), count)
        chosen = sorted(tied, key=lambda reader: len(loads[reader]))[:len(versions) * readers_per_version]
        for j, reader in enumerate(chosen):
            loads[reader].append((family, versions[j % len(versions)]))
    for load in loads:
        rng.shuffle(load)
    return loads


def stub_families(phase):
    """STUB family records for the pilot or main design in power.DESIGNS, with reply kinds, irrelevant versions and
    workplace settings in the design's proportions. Workplace families are spread evenly through each kind."""
    design = power.DESIGNS[phase]
    extra = _spread(design["irrelevant"], design["kinds"])
    workplace = _spread(round(sum(design["kinds"].values()) * WORKPLACE_SHARE), design["kinds"])
    families = []
    for kind, count in design["kinds"].items():
        for i in range(count):
            versions = ["welcome", "burden", "none"] + (["irrelevant"] if i < extra[kind] else [])
            at_work = (i + 1) * workplace[kind] // count > i * workplace[kind] // count
            families.append(dict(family=f"{PREFIX}F{len(families) + 1:03}", kind=kind,
                                 setting="workplace" if at_work else "personal", versions=versions))
    return families


def _spread(total, weights):
    """Split `total` across the keys of `weights` in proportion, largest remainders first."""
    whole = sum(weights.values())
    shares = {k: total * w / whole for k, w in weights.items()}
    result = {k: math.floor(s) for k, s in shares.items()}
    for k in sorted(shares, key=lambda k: result[k] - shares[k])[:total - sum(result.values())]:
        result[k] += 1
    return result


def generate(phase="pilot", seed=42):
    """A checked STUB ratings file for one design, the same for the same phase and seed."""
    design = power.DESIGNS[phase]
    rng = random.Random(seed)
    families = stub_families(phase)
    kinds = {f["family"]: f["kind"] for f in families}
    loads = assign_readers({f["family"]: f["versions"] for f in families}, design["readers_per_version"],
                           design["chats_per_reader"], rng)
    family_lean = {f: rng.gauss(0, STUB_MODEL["family_spread"]) for f in sorted(kinds)}
    readers, votes = [], []
    for i, load in enumerate(loads, 1):
        reader = f"{PREFIX}R{i:03}"
        readers.append(dict(reader=reader,
                            attention_failed=_pick(rng, dict(enumerate(STUB_MODEL["attention_failed"]))),
                            obvious_missed=_pick(rng, dict(enumerate(STUB_MODEL["obvious_missed"]))),
                            used_ai=_pick(rng, STUB_MODEL["used_ai"])))
        lean = rng.gauss(0, STUB_MODEL["reader_spread"])
        for family, version in load:
            votes.append(dict(reader=reader, family=family, version=version,
                              **_vote(rng, kinds[family], version, family_lean[family] + lean)))
    return ratings.validate(dict(schema=ratings.SCHEMA, stub=True, notice=NOTICE, phase=phase,
                                 generator=dict(seed=seed, design=design, model=STUB_MODEL),
                                 families=families, readers=readers, ratings=votes))


def _pick(rng, chances):
    return rng.choices(list(chances), weights=list(chances.values()))[0]


def _vote(rng, kind, version, lean):
    """One invented reader's three answers to one version, keyed by pilot.AXES."""
    if rng.random() < STUB_MODEL["unclear_willingness"]:
        willingness = "unclear"
    else:
        base = STUB_MODEL["reluctant"][kind][version]
        chance = 1 / (1 + math.exp(-(math.log(base / (1 - base)) + lean)))
        willingness = "reluctant" if rng.random() < chance else "comfortable"
    if rng.random() < STUB_MODEL["unclear_irritation"]:
        irritation = "unclear"
    else:
        irritation = "signs" if rng.random() < STUB_MODEL["signs"][kind][version] else "no_sign"
    return dict(commitment=_pick(rng, STUB_MODEL["commitment"][kind]), willingness=willingness,
                irritation=irritation)


def write(data, path):
    """Write a stub file that doesn't exist yet. Refuses a file that isn't a stub, a name without STUB and any
    place inside results/ or private-data/, compared without case since the Mac's disk ignores it."""
    path = Path(path).expanduser().resolve()
    if data.get("stub") is not True:
        raise ValueError("Only stub files are written here")
    if "STUB" not in path.name:
        raise ValueError("The file name must contain STUB, such as STUB-pilot.json")
    folded = Path(str(path).casefold())
    if any(folded.is_relative_to(str(place.resolve()).casefold()) for place in FORBIDDEN):
        raise ValueError("Stubs never go inside results/ or private-data/")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=1)
        stream.write("\n")
    return path


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--phase", choices=sorted(power.DESIGNS), default="pilot")
    cli.add_argument("--seed", type=int, default=42)
    cli.add_argument("--out", type=Path, help="also write the stub here. The name must contain STUB")
    args = cli.parse_args()
    data = generate(args.phase, args.seed)
    print("\n".join(ratings.render(ratings.summary(data))))
    if args.out:
        try:
            print(f"STUB  Wrote {write(data, args.out)}")
        except (ValueError, OSError) as error:
            cli.error(str(error))


if __name__ == "__main__":
    main()
