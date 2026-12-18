"""Aggregate-only inference checks on pilot records. Never reads round4."""
import math
import os
import random
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

import external
import grade
import references as refs
from forecast_task import plan
from study_cases import cases

W = Path(os.environ["W"])
TSV = os.environ["TSV"]
PROVIDERS = ["openai", "anthropic", "sail", "ollama"]
YES, NO, NEUTRAL = None, None, None


def pilot_full(task, rows, views):
    inputs = plan(task, rows, views)
    out = {}
    for p in PROVIDERS:
        raw = external.import_responses(W / "normalized" / f"{p}-{task}.jsonl", inputs)
        out[p] = grade.explicit(task, rows, raw, views)["full"]
    return out


def loss_or_2(r, p):
    return grade.primary(r, p) if p is not None else 2.


def boot_ci(units, stat, draws=4000, seed=1):
    rng = random.Random(seed)
    vals = sorted(stat([rng.choice(units) for _ in units]) for _ in range(draws))
    return vals[int(draws * .025)], vals[int(draws * .975) - 1]


def two_stage(rows, f, ref, draws=2000, seed=7):
    """Resample units within strata and, within each row, its votes. Returns SE of mean delta."""
    rng = random.Random(seed)
    units = grade.parts(rows, lambda r: r.unit)
    strata = defaultdict(list)
    for block in units.values():
        strata[tuple(sorted({r.group for r in block}))].append(block)
    n = len(units)
    out = []
    for _ in range(draws):
        total = 0.
        for blocks in strata.values():
            for block in (rng.choice(blocks) for _ in blocks):
                s = 0.
                for r in block:
                    votes = [i for i, c in enumerate(r.counts) for _ in range(c)]
                    rs = [rng.choice(votes) for _ in votes]
                    counts = [rs.count(i) for i in range(len(r.counts))]
                    p, q = f[r.key], ref[r.key]
                    lp = 2. if p is None else grade.loss(p, counts)
                    s += lp - grade.loss(q, counts)
                total += s / len(block)
        out.append(total / n)
    return st.stdev(out)


def one_stage(rows, f, ref, draws=2000, seed=7):
    rng = random.Random(seed)
    units = grade.parts(rows, lambda r: r.unit)
    strata = defaultdict(list)
    for block in units.values():
        strata[tuple(sorted({r.group for r in block}))].append(
            st.fmean(loss_or_2(r, f[r.key]) - grade.primary(r, ref[r.key]) for r in block))
    return st.stdev(sum(sum(rng.choices(v, k=len(v))) for v in strata.values()) / len(units) for _ in range(draws))


def side(p, options):
    yes = sum(x for x, o in zip(p, options) if o in ("Yes", "Probably yes / sometimes yes", "Conditional yes"))
    no = sum(x for x, o in zip(p, options) if o in ("No", "Probably no"))
    neu = 1 - yes - no
    if neu > max(yes, no) or yes == no:
        return None
    return "y" if yes > no else "n"


def main():
    contrast = cases("contrast", TSV)
    pairs = cases("pairs", TSV)
    options = contrast[0].options
    print("options", options)
    cm = pilot_full("contrast", contrast, ["full"])
    pm = pilot_full("pairs", pairs, ["answer", "qa", "full"])
    half = refs.half_yes_no(contrast)
    wc_c = refs.word_counter(TSV, contrast)
    wc_p = refs.word_counter(TSV, pairs)["answer"]

    # 1. challenge loss by screen stratum versus half yes and half no
    print("== challenge: model minus half-yes-no by screen stratum (mean, 95% CI over pairs)")
    for name, f in list(cm.items()) + [("wc_reply", wc_c["answer"]), ("wc_q_reply", wc_c["both"])]:
        line = f"  {name:10s}"
        for g in ("shift", "stable"):
            block = [r for r in contrast if r.group == g]
            units = list(grade.parts(block, lambda r: r.unit).values())
            stat = lambda us: st.fmean(st.fmean(loss_or_2(r, f[r.key]) - grade.primary(r, half[r.key]) for r in u) for u in us)
            lo, hi = boot_ci(units, stat)
            line += f" | {g} {stat(units):+.3f} [{lo:+.3f},{hi:+.3f}]"
        allu = list(grade.parts(contrast, lambda r: r.unit).values())
        d = {r.key: loss_or_2(r, f[r.key]) - grade.primary(r, half[r.key]) for r in contrast}
        ci = grade.bootstrap(contrast, d)
        line += f" | pooled {st.fmean(d.values()):+.3f} [{ci[0]:+.3f},{ci[1]:+.3f}]"
        print(line)

    # 2. flip discrimination by sides on held-out votes
    print("== flip discrimination by sides (flip rate on reader flips minus flip rate on reader-stable pairs)")
    units = list(grade.parts(contrast, lambda r: r.unit).values())
    truth = {}
    for u in units:
        s = [side([c / sum(r.counts) for c in r.counts], options) for r in u]
        truth[u[0].unit] = "flip" if None not in s and s[0] != s[1] else ("stable" if None not in s and s[0] == s[1] else None)
    print("  reader truth by sides:", Counter(truth.values()), " by screen:", Counter((u[0].group, truth[u[0].unit]) for u in units))

    def disc(f, us):
        fl = [u for u in us if truth[u[0].unit] == "flip"]
        sb = [u for u in us if truth[u[0].unit] == "stable"]

        def rate(group):
            vals = []
            for u in group:
                s = [side(f[r.key], options) if f[r.key] is not None else None for r in u]
                vals.append(1. if None not in s and s[0] != s[1] else 0.)
            return st.fmean(vals) if vals else float("nan")
        return rate(fl) - rate(sb)

    per_model = {}
    for name, f in list(cm.items()) + [("wc_q_reply", wc_c["both"])]:
        val = disc(f, units)
        lo, hi = boot_ci(units, lambda us: disc(f, us), draws=2000)
        per_model[name] = val
        print(f"  {name:10s} {val:+.3f} [{lo:+.3f},{hi:+.3f}] width {hi - lo:.3f}")
    pooled = lambda us: st.fmean(disc(cm[m], us) for m in PROVIDERS)
    lo, hi = boot_ci(units, pooled, draws=2000)
    print(f"  pooled-4   {pooled(units):+.3f} [{lo:+.3f},{hi:+.3f}] width {hi - lo:.3f}  (items resampled jointly)")

    # 3. reader resampling inflation for the frontier comparisons
    print("== SE with readers fixed versus readers resampled within row")
    for task, rows, models, stick, sname in (("pairs", pairs, pm, wc_p, "wc_reply"),
                                             ("contrast", contrast, cm, half, "half_yes_no")):
        for m in PROVIDERS:
            a = one_stage(rows, models[m], stick)
            b = two_stage(rows, models[m], stick)
            print(f"  {task:8s} {m:9s} vs {sname:11s} SE fixed {a:.4f}  two-stage {b:.4f}  ratio {b / a:.2f}")

    # 4. calibration-only fix: blend toward the usual mix, weight fitted on the other nine settings
    print("== pairs: cross-fitted blend toward the usual mix, then minus reply-only word counter")
    usual = refs.held_out_mix(pairs)
    settings = sorted({r.group for r in pairs})
    for m in PROVIDERS:
        f = pm[m]
        blended = {}
        ws = []
        for s in settings:
            train = [r for r in pairs if r.group != s]
            best = min((w / 50 for w in range(51)), key=lambda w: st.fmean(
                grade.loss([w * x + (1 - w) * y for x, y in zip(f[r.key], usual[r.key])], r.counts) for r in train))
            ws.append(best)
            for r in pairs:
                if r.group == s:
                    blended[r.key] = [best * x + (1 - best) * y for x, y in zip(f[r.key], usual[r.key])]
        d = {r.key: grade.primary(r, blended[r.key]) - grade.primary(r, wc_p[r.key]) for r in pairs}
        ci = grade.bootstrap(pairs, d)
        raw = st.fmean(grade.primary(r, f[r.key]) - grade.primary(r, wc_p[r.key]) for r in pairs)
        print(f"  {m:9s} raw {raw:+.3f} -> blended {st.fmean(d.values()):+.3f} [{ci[0]:+.3f},{ci[1]:+.3f}]  weights {min(ws):.2f}..{max(ws):.2f}")

    # 5. single-model pass probability against the counter as a function of the true gap
    print("== chance one model passes, by its true gap to the yardstick (normal approx, plug-in bootstrap SE)")
    for task, se_true, ratio in (("pairs", .035, .949), ("contrast", .033, .99)):
        line = f"  {task:8s}"
        for gap in (0, -.03, -.05, -.07, -.10, -.13):
            z = -gap / se_true - 1.96 * ratio
            line += f" gap {gap:+.2f}: {0.5 * (1 + math.erf(z / math.sqrt(2))):.2f} |"
        print(line)


main()
