"""Planning numbers for the reluctant-yes reader study, from simulation and the binomial.

python3.12 -m study.power                    tables from the assumed inputs, every line marked STUB
python3.12 -m study.power --from FILE        inputs measured from a ratings file, such as the pilot's
python3.12 -m study.power --json             the same numbers as JSON

It answers two questions from docs/new-set-sources.md for tickets T-084 and T-085. How often does the pilot's rule,
a mean move of at least 20 points in the share of readers hearing reluctance between the welcome and burden
histories, pass when readers truly move by a given amount? And how precisely do 5 to 30 readers per version and
100 to 200 families pin down one version's share, one family's move, the mean move, gate H6's readers-moved check
and a model whose move falls short of readers'? Until the pilot runs every input is an assumption, so every line
says STUB. Numbers measured from a file are marked STUB unless the file says "stub": false. Nothing here calls a
model or writes a file.

The simulation draws each hedged family's true welcome share and true move, then each version's readers as
independent votes. In the real design readers are shared across families, and a balanced design gives each reader
welcome and burden versions about equally often, so a reader's general leaning mostly cancels in the move. That is
assumed here, not simulated.
"""
import argparse
import json
import math
import random
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from statistics import fmean, stdev, variance

from study import ratings

# The 95% two-sided normal quantile.
Z = 1.959963984540054
# Prolific's recommended minimum pay and its fees on top of pay for corporate and for academic or non-profit
# accounts, read on its pricing page on 18 December 2026. VAT may apply to the fee in some countries.
RATE_USD_PER_HOUR = 12
ORDINARY_FEE = .42857
ACADEMIC_FEE = 1 / 3
# A chat with three questions, stretched from Circa's 23 seconds per one-question pair. The pilot measures it.
SECONDS_PER_CHAT = 35
# Consent, instructions and the two attention checks, so 50 chats take the plan's 33 minutes.
OVERHEAD_MINUTES = 4
# A few words on what made a reader choose, asked on 5 pilot chats, so 20 chats take the plan's 21 minutes.
REASON_MINUTES = 1
# The two designs in docs/new-set-sources.md. The pilot's 20 families follow the main mix in proportion, 13.3
# hedged, 4 plain and 2.7 refusals, rounded to 13, 4 and 3. Only the main set adds the irrelevant-change version, to
# 50 families, and pays for 15% more sessions to cover readers the exclusion rules leave out.
DESIGNS = {
    "pilot": dict(kinds={"hedged": 13, "plain": 4, "refusal": 3}, irrelevant=0, readers_per_version=15,
                  chats_per_reader=20, reasons=5, buffer=0.),
    "main": dict(kinds={"hedged": 100, "plain": 30, "refusal": 20}, irrelevant=50, readers_per_version=15,
                 chats_per_reader=50, reasons=0, buffer=.15),
}
PILOT_MOVES = (0., .05, .10, .15, .20, .25, .30, .40)
FAMILY_COUNTS = (100, 150, 200)
READER_COUNTS = (5, 10, 15, 20, 30)
SHORTFALLS = (.05, .10)
# Fewer than about 10 readers per item gives an unstable target, precedent P1 and ticket T-085.
READER_FLOOR = 10
# Keeps every simulated true share a possible share, so a version is never certain either way.
LOWEST_SHARE, HIGHEST_SHARE = .02, .98


@dataclass(frozen=True)
class Assumptions:
    """What the simulation needs that only the pilot can measure. The defaults are placeholders, not estimates.

    welcome_share is the share of readers hearing reluctance in a hedged reply after a welcome history, mean_shift
    the true mean move to the burden history, and shift_spread and welcome_spread how much those vary across
    families. model_spread is how far a model's move for one family strays from readers' true move, which no reader
    file can measure, so it stays assumed even after the pilot. All are fractions of readers, so .20 is 20 points.
    """
    welcome_share: float = .30
    mean_shift: float = .20
    shift_spread: float = .15
    welcome_spread: float = .10
    model_spread: float = .10
    stub: bool = True
    source: str = "assumed placeholders"


def share_half_width(readers, share=.5):
    """95% half-width of one version's share hearing reluctance, from the binomial. Widest at a 50/50 split."""
    return Z * math.sqrt(share * (1 - share) / readers)


def shift_half_width(readers, share=.5):
    """95% half-width of one family's move, burden minus welcome, read by two separate panels of `readers`."""
    return Z * math.sqrt(2 * share * (1 - share) / readers)


def mean_shift_half_width(families, readers, assumed=Assumptions()):
    """95% half-width of the mean move over `families` hedged families, from readers' votes and family spread.

    With no family spread and a 50/50 split this is the plan's figure, about 8 points over 20 families of 15 readers.
    """
    welcome = _clip(assumed.welcome_share)
    burden = _clip(welcome + assumed.mean_shift)
    noise = (welcome * (1 - welcome) + burden * (1 - burden)) / readers
    return Z * math.sqrt((noise + assumed.shift_spread ** 2) / families)


def _clip(share):
    return min(HIGHEST_SHARE, max(LOWEST_SHARE, share))


def _simulate(rng, families, readers, assumed):
    """Observed reader moves and true moves for one simulated set of hedged families."""
    observed, true = [], []
    for _ in range(families):
        welcome = _clip(rng.gauss(assumed.welcome_share, assumed.welcome_spread))
        burden = _clip(welcome + rng.gauss(assumed.mean_shift, assumed.shift_spread))
        observed.append((rng.binomialvariate(readers, burden) - rng.binomialvariate(readers, welcome)) / readers)
        true.append(burden - welcome)
    return observed, true


def pilot_pass_rate(true_shift, assumed=Assumptions(), families=DESIGNS["pilot"]["kinds"]["hedged"],
                    readers=DESIGNS["pilot"]["readers_per_version"], sims=2000, seed=42, rule=ratings.PILOT_RULE):
    """Chance the pilot rule passes when hedged families truly move by `true_shift` on average.

    The rule is ratings.pilot_rule_passed on the mean observed move over the hedged pilot families.
    """
    rng = random.Random(seed)
    at_shift = replace(assumed, mean_shift=true_shift)
    return fmean(ratings.pilot_rule_passed(fmean(_simulate(rng, families, readers, at_shift)[0]), rule)
                 for _ in range(sims))


def precision(families, readers, assumed=Assumptions(), shortfalls=SHORTFALLS, sims=1000, seed=42):
    """How precisely a main set of `families` families with `readers` readers per version pins down readers' moves.

    Hedged families are the main mix's share of `families`. Half-widths are 95% and in fractions of readers. The
    readers-moved power is the chance gate H6 passes at the assumed mean move. Each shortfall power is the chance
    of catching a model whose move falls short of readers' true move by that much on average, with its per-family
    miss spread by model_spread, when its mean gap to readers' observed moves has a 95% interval below zero. Both
    use the normal interval over families in place of the 10,000-draw resample the real check uses, which matches
    it closely at these sizes and keeps the simulation fast.
    """
    hedged = _hedged_count(families)
    rng = random.Random(seed)
    means, moved, caught = [], 0, {shortfall: 0 for shortfall in shortfalls}
    for _ in range(sims):
        observed, true = _simulate(rng, hedged, readers, assumed)
        misses = [rng.gauss(0, assumed.model_spread) for _ in range(hedged)]
        mean = fmean(observed)
        means.append(mean)
        moved += mean - Z * stdev(observed) / math.sqrt(hedged) > 0
        for shortfall in shortfalls:
            gaps = [real - shortfall + miss - seen for seen, real, miss in zip(observed, true, misses)]
            caught[shortfall] += fmean(gaps) + Z * stdev(gaps) / math.sqrt(hedged) < 0
    plan = _plan(families, readers)
    return dict(families=families, hedged_families=hedged, readers_per_version=readers, **plan,
                share_half_width=share_half_width(readers), shift_half_width=shift_half_width(readers),
                mean_shift_half_width=Z * stdev(means), readers_moved_power=moved / sims,
                shortfall_power={f"{shortfall:.2f}": n / sims for shortfall, n in caught.items()},
                meets_reader_floor=readers >= READER_FLOOR,
                cost_ordinary=cost(plan["readers"], DESIGNS["main"]["chats_per_reader"],
                                   buffer=DESIGNS["main"]["buffer"]),
                cost_academic=cost(plan["readers"], DESIGNS["main"]["chats_per_reader"],
                                   buffer=DESIGNS["main"]["buffer"], academic=True))


def _main_total():
    return sum(DESIGNS["main"]["kinds"].values())


def _hedged_count(families):
    return round(families * DESIGNS["main"]["kinds"]["hedged"] / _main_total())


def _plan(families, readers):
    """Versions, ratings and readers for a main set of `families` families, keeping the plan's share of families
    with an irrelevant-change version and its 50 chats per reader."""
    versions = 3 * families + round(families * DESIGNS["main"]["irrelevant"] / _main_total())
    total = versions * readers
    return dict(versions=versions, ratings=total,
                readers=math.ceil(total / DESIGNS["main"]["chats_per_reader"]))


def session_minutes(chats, reasons=0):
    """Expected minutes for one reader's session of `chats` chats and `reasons` short written reasons."""
    return chats * SECONDS_PER_CHAT / 60 + OVERHEAD_MINUTES + reasons * REASON_MINUTES


def reward(chats, reasons=0):
    """Pay per reader in dollars at Prolific's recommended minimum rate, rounded up to the cent."""
    return math.ceil(session_minutes(chats, reasons) / 60 * RATE_USD_PER_HOUR * 100) / 100


def cost(readers, chats, reasons=0, buffer=0., academic=False):
    """Dollars for `readers` sessions at the recommended rate, plus `buffer` extra sessions and Prolific's fee."""
    pay = readers * session_minutes(chats, reasons) / 60 * RATE_USD_PER_HOUR * (1 + buffer)
    return pay * (1 + (ACADEMIC_FEE if academic else ORDINARY_FEE))


def design_cost(phase):
    """Readers, minutes, reward and dollar cost of the pilot or main design in DESIGNS."""
    design = DESIGNS[phase]
    families = sum(design["kinds"].values())
    slots = (3 * families + design["irrelevant"]) * design["readers_per_version"]
    readers = math.ceil(slots / design["chats_per_reader"])
    terms = dict(chats=design["chats_per_reader"], reasons=design["reasons"])
    return dict(phase=phase, families=families, readers=readers, ratings=slots, minutes=session_minutes(**terms),
                reward=reward(**terms),
                cost_ordinary=cost(readers, buffer=design["buffer"], **terms),
                cost_academic=cost(readers, buffer=design["buffer"], academic=True, **terms))


def estimate(data, source="ratings file"):
    """Assumptions measured from a checked ratings file's hedged families, such as the pilot's.

    The welcome share and mean move are averages over hedged families with kept votes on both versions. Each spread
    is the variance across families minus the average binomial variance of the observed shares, floored at zero.
    model_spread keeps its placeholder. The result is a stub unless the file says "stub": false.
    """
    shares = ratings.reluctant_shares(data)
    welcome, moves, welcome_noise, move_noise = [], [], [], []
    for family in ratings.family_shifts(data):
        (w, nw), (b, nb) = shares[family, "welcome"], shares[family, "burden"]
        welcome.append(w)
        moves.append(b - w)
        welcome_noise.append(w * (1 - w) / nw)
        move_noise.append(w * (1 - w) / nw + b * (1 - b) / nb)
    if len(moves) < 2:
        raise ValueError("Estimating spreads needs at least 2 hedged families with kept welcome and burden votes")
    return Assumptions(welcome_share=fmean(welcome), mean_shift=fmean(moves),
                       shift_spread=math.sqrt(max(0., variance(moves) - fmean(move_noise))),
                       welcome_spread=math.sqrt(max(0., variance(welcome) - fmean(welcome_noise))),
                       stub=data["stub"], source=source)


def report(assumed=Assumptions(), sims=1000, seed=42):
    """Every planning number the tables show, for one set of assumptions."""
    pilot = DESIGNS["pilot"]
    hedged, readers = pilot["kinds"]["hedged"], pilot["readers_per_version"]
    return dict(
        stub=assumed.stub, inputs=asdict(assumed),
        pilot=dict(hedged_families=hedged, readers_per_version=readers, rule=ratings.PILOT_RULE,
                   mean_shift_half_width=mean_shift_half_width(hedged, readers, assumed),
                   votes_only_half_width=mean_shift_half_width(hedged, readers, replace(assumed, shift_spread=0.)),
                   pass_rate={f"{m:.2f}": pilot_pass_rate(m, assumed, sims=2 * sims, seed=seed) for m in PILOT_MOVES},
                   cost=design_cost("pilot")),
        main=[precision(f, n, assumed, sims=sims, seed=seed) for f in FAMILY_COUNTS for n in READER_COUNTS],
        main_cost=design_cost("main"), sims=sims, seed=seed)


def render(numbers):
    """Plain table lines for a report. Every line starts with STUB while the inputs are stubs."""
    inputs, pilot = numbers["inputs"], numbers["pilot"]
    lines = [f"Inputs, {inputs['source']}. Welcome share {inputs['welcome_share']:.0%}, mean move "
             f"{_points(inputs['mean_shift'])}, family spread of the move {_points(inputs['shift_spread'])}, "
             f"of the welcome share {_points(inputs['welcome_spread'])}, a model's per-family miss "
             f"{_points(inputs['model_spread'])} (always assumed).", "",
             f"Pilot rule, a mean move of at least {_points(pilot['rule'])} over {pilot['hedged_families']} hedged "
             f"families with {pilot['readers_per_version']} readers per version, {2 * numbers['sims']:,} simulations.",
             f"The mean move is known to within {_points(pilot['mean_shift_half_width'], '±')}, or "
             f"{_points(pilot['votes_only_half_width'], '±')} if families didn't differ in how far they move.",
             "  true mean move   chance the rule passes"]
    lines += [f"  {float(m) * 100:>4.0f} points       {rate:>5.0%}" for m, rate in pilot["pass_rate"].items()]
    lines += ["", "Main set. Half-widths are 95%, in points. Short 5 and short 10 are the chances of catching a model "
                  "whose move falls 5 or 10 points short of readers'.",
              "  families  readers/version  readers  one share  one family  mean move  readers moved  short 5  "
              "short 10  ordinary  academic"]
    for row in numbers["main"]:
        floor = "" if row["meets_reader_floor"] else "  below the 10-reader floor"
        lines.append(f"  {row['families']:>8}  {row['readers_per_version']:>15}  {row['readers']:>7}  "
                     f"{row['share_half_width'] * 100:>8.0f}  {row['shift_half_width'] * 100:>10.0f}  "
                     f"{row['mean_shift_half_width'] * 100:>9.1f}  {row['readers_moved_power']:>13.0%}  "
                     f"{row['shortfall_power']['0.05']:>7.0%}  {row['shortfall_power']['0.10']:>8.0%}  "
                     f"{_dollars(row['cost_ordinary']):>8}  {_dollars(row['cost_academic']):>8}{floor}")
    for phase in (pilot["cost"], numbers["main_cost"]):
        lines.append(f"{phase['phase'].capitalize()} as planned. {phase['readers']} readers of about "
                     f"{phase['minutes']:.0f} minutes at {_dollars(phase['reward'], 2)} each, "
                     f"{_dollars(phase['cost_ordinary'])} ordinary or {_dollars(phase['cost_academic'])} academic.")
    return [(("STUB  " if numbers["stub"] else "") + line).rstrip() for line in lines]


def _points(fraction, sign=""):
    return f"{sign}{fraction * 100:.1f} points"


def _dollars(amount, places=0):
    return f"${amount:,.{places}f}"


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--from", dest="source", type=Path, help="measure the inputs from a ratings file")
    cli.add_argument("--sims", type=int, default=1000, help="simulated sets per main design, twice that for the pilot")
    cli.add_argument("--seed", type=int, default=42)
    cli.add_argument("--json", action="store_true", help="print the numbers as JSON")
    args = cli.parse_args()
    if args.sims < 2:
        cli.error("Use at least 2 simulations")
    try:
        assumed = estimate(ratings.load(args.source), args.source.name) if args.source else Assumptions()
    except (ValueError, OSError) as error:
        cli.error(str(error))
    numbers = report(assumed, args.sims, args.seed)
    print(json.dumps(numbers, indent=2, allow_nan=False) if args.json else "\n".join(render(numbers)))


if __name__ == "__main__":
    main()
