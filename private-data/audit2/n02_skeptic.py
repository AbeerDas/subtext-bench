"""Skeptic checks for N02 on the challenge. Pilot records only, never round4. Aggregates only."""
import os
import random
import statistics as st
from collections import Counter
from pathlib import Path

import external
import grade
import references as refs
from forecast_task import plan
from study_cases import cases

TSV = os.environ["TSV"]
W = Path(os.environ["W"])
rows = cases("contrast", TSV)
options = rows[0].options
print("options", options)
half = refs.half_yes_no(rows)
wc = refs.word_counter(TSV, rows)
units = grade.parts(rows, lambda r: r.unit)
print("units", len(units), "by screen", Counter(u[0].group for u in units.values()))

# Held-out vote mix on the challenge
tot = [sum(c) for c in zip(*(r.counts for r in rows))]
print("held-out votes by option share", {o: round(t / sum(tot), 3) for o, t in zip(options, tot)})
yn = sum(t for o, t in zip(options, tot) if o in ("Yes", "No")) / sum(tot)
print("share of held-out votes on exactly Yes or No", round(yn, 3))


def vs_half(name, f):
    d = {r.key: grade.primary(r, f[r.key]) if f[r.key] is not None else 2. for r in rows}
    d = {k: v - grade.primary(r, half[r.key]) for r in rows for k, v in [(r.key, d[r.key])]}
    ci = grade.bootstrap(rows, d)
    by = {g: st.fmean(d[r.key] for r in rows if r.group == g) for g in ("shift", "stable")}
    same = sum(f[a.key] == f[b.key] for a, b in units.values())
    print(f"{name:28s} minus half {st.fmean(d.values()):+.4f} [{ci[0]:+.4f},{ci[1]:+.4f}] pass={ci[1] < 0}"
          f" shift {by['shift']:+.3f} stable {by['stable']:+.3f} identical-pairs {same}")


settings = sorted({r.views["full"]["context"] for r in rows})
setting_mix = refs.held_out_mix(rows, lambda r: r.views["full"]["context"])
usual = refs.held_out_mix(rows)
vs_half("usual mix", usual)
vs_half("setting mix", setting_mix)
vs_half("reply-only counter", wc["answer"])
vs_half("q+reply counter", wc["both"])
for w in (.3, .4, .5, .6):
    vs_half(f"fixed {w:.1f} counter + half", {r.key: [w * x + (1 - w) * y for x, y in zip(wc["answer"][r.key], half[r.key])] for r in rows})
for w in (.5,):
    vs_half(f"fixed {w:.1f} setting mix + half", {r.key: [w * x + (1 - w) * y for x, y in zip(setting_mix[r.key], half[r.key])] for r in rows})
    vs_half(f"fixed {w:.1f} usual mix + half", {r.key: [w * x + (1 - w) * y for x, y in zip(usual[r.key], half[r.key])] for r in rows})

# Does a setting fold ever split a pair? (cross-fit leakage check)
print("pairs whose rows share a setting", sum(a.views["full"]["context"] == b.views["full"]["context"] for a, b in units.values()))

# Pilot models (pilot records only)
inputs = plan("contrast", rows, ["full"])
pilot = {}
for p in ("openai", "anthropic", "sail", "ollama"):
    raw = external.import_responses(W / "normalized" / f"{p}-contrast.jsonl", inputs)
    pilot[p] = grade.explicit("contrast", rows, raw, ["full"])["full"]
    vs_half("pilot " + p, pilot[p])

# Swap gain by screen group: matched minus swapped, already in grade.pair_check
print("== swap gain (swapped minus matched loss) by screen group, pair bootstrap 4000 draws seed 1")


def swap_units(f, group):
    vals = []
    for a, b in units.values():
        if a.group != group or f[a.key] is None or f[b.key] is None:
            continue
        p, q = f[a.key], f[b.key]
        vals.append((grade.primary(a, q) + grade.primary(b, p) - grade.primary(a, p) - grade.primary(b, q)) / 2)
    return vals


def ci(vals, draws=4000, seed=1):
    rng = random.Random(seed)
    bs = sorted(st.fmean(rng.choices(vals, k=len(vals))) for _ in range(draws))
    return bs[int(draws * .025)], bs[int(draws * .975) - 1]


for name, f in [("reply-only counter", wc["answer"]), ("q+reply counter", wc["both"])] + [("pilot " + k, v) for k, v in pilot.items()]:
    line = f"  {name:22s}"
    for g in ("shift", "stable"):
        v = swap_units(f, g)
        lo, hi = ci(v)
        line += f" | {g} {st.fmean(v):+.3f} [{lo:+.3f},{hi:+.3f}] n={len(v)}"
    print(line)
