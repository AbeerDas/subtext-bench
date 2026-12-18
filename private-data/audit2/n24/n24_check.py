"""Aggregate-only skeptic check for N24, pilot records only (never round4).
Prints 95% and 90% intervals for every tie sentence, TOST verdicts at several margins,
and how stable the reply-only counter's lead over the other three counters is."""
import math, os, statistics as st
from collections import defaultdict
from pathlib import Path
from random import Random
import external, grade, references as refs
from forecast_task import plan
from study_cases import cases

W = Path(os.environ["W"]); TSV = os.environ["TSV"]; CSC = os.environ["CSC"]
P = ["openai", "anthropic", "sail", "ollama"]
NAME = dict(openai="GPT-4.1 mini", anthropic="Haiku", sail="DeepSeek", ollama="Gemma")

VIEWS = dict(contrast=["full"], csc=["answer", "full"], pairs=["answer", "qa", "full"])
def pilot(task, rows):
    inputs = plan(task, rows, VIEWS[task])
    return {p: grade.explicit(task, rows, external.import_responses(W / "normalized" / f"{p}-{task}.jsonl", inputs), VIEWS[task])["full"] for p in P}

def lossx(r, p): return grade.primary(r, p) if p is not None else 2.

def strata(rows, d):
    units = grade.parts(rows, lambda r: r.unit); s = defaultdict(list)
    for b in units.values(): s[tuple(sorted({r.group for r in b}))].append(st.fmean(d[r.key] for r in b))
    return s, len(units)

def boot(rows, ds, draws=10000):
    """Same stratified unit bootstrap and seed as grade.bootstrap, for several per-row series at once."""
    ss = [strata(rows, d) for d in ds]; n = ss[0][1]
    keys = list(ss[0][0].keys()); rng = Random(42); out = []
    for _ in range(draws):
        idx = {k: [rng.randrange(len(ss[0][0][k])) for _ in ss[0][0][k]] for k in keys}
        out.append([sum(sum(s[0][k][i] for i in idx[k]) for k in keys) / n for s in ss])
    return out

def q(xs, a): xs = sorted(xs); return xs[min(len(xs) - 1, max(0, int(len(xs) * a)))]

def compare(task, rows, models, refname, ref, margins):
    for p in P:
        d = {r.key: lossx(r, models[p][r.key]) - grade.primary(r, ref[r.key]) for r in rows}
        b = [x[0] for x in boot(rows, [d])]
        m = st.fmean(d.values()); l95, h95, l90, h90 = q(b, .025), q(b, .975), q(b, .05), q(b, .95)
        tost = " ".join(f"{mg:.3f}:{'equiv' if (l90 > -mg and h90 < mg) else 'cant-tell' if (l95 < 0 < h95) else 'differs'}" for mg in margins)
        print(f"{task:8s} {NAME[p]:12s} - {refname:18s} {m:+.3f} 95%[{l95:+.3f},{h95:+.3f}] 90%[{l90:+.3f},{h90:+.3f}] | {tost}")

def loo_ref(rows, w=.5):
    out = {}
    for r in rows:
        k, n = len(r.counts), sum(r.counts); vals = []
        for i, c in enumerate(r.counts):
            if not c: continue
            p = [w * (cc - (j == i)) / (n - 1) + (1 - w) / k for j, cc in enumerate(r.counts)]
            vals += [grade.loss(p, [int(j == i) for j in range(k)])] * c
        out[r.key] = st.fmean(vals)
    return out

if os.environ.get("SKIP_CONTRAST"):
    pass
else:
  contrast = cases("contrast", TSV); cm = pilot("contrast", contrast)
  M = [.0044, .065, .162]
  print("margins: 2x repeat noise .0044, 2x order noise .065, roadmap detectable gap on challenge .162")
  compare("contrast", contrast, cm, "usual_mix", refs.held_out_mix(contrast), M)
  compare("contrast", contrast, cm, "half_yes_no", refs.half_yes_no(contrast), M)
  compare("contrast", contrast, cm, "counter_reply", refs.word_counter(TSV, contrast)["answer"], M)

csc = cases("csc", CSC); sm = pilot("csc", csc)
lr = loo_ref(csc, float(os.environ.get("LOO_W", ".5")))
print(f"csc LOO human reference (half blend to even) mean {st.fmean(lr.values()):.3f}")
M2 = [.0044, .065, .105]
for p in P:
    d = {r.key: lossx(r, sm[p][r.key]) - lr[r.key] for r in csc}
    b = [x[0] for x in boot(csc, [d])]
    m = st.fmean(d.values()); l95, h95, l90, h90 = q(b, .025), q(b, .975), q(b, .05), q(b, .95)
    mod = st.fmean(lossx(r, sm[p][r.key]) for r in csc)
    tost = " ".join(f"{mg:.3f}:{'equiv' if (l90 > -mg and h90 < mg) else 'cant-tell' if (l95 < 0 < h95) else 'differs'}" for mg in M2)
    print(f"csc      {NAME[p]:12s} ({mod:.3f}) - human_loo {m:+.3f} 95%[{l95:+.3f},{h95:+.3f}] 90%[{l90:+.3f},{h90:+.3f}] | {tost}")
sr, _ = refs.situation_rate(csc, lambda r: r.views["full"]["situation"])
compare("csc", csc, sm, "situation_rate", sr, M2)

pairs = cases("pairs", TSV); wc, wcb = refs.word_counter(TSV, pairs), refs.word_counter(TSV, pairs, True)
four = {"reply": wc["answer"], "reply_blocked": wcb["answer"], "q_reply": wc["both"], "q_reply_blocked": wcb["both"]}
series = [{r.key: grade.primary(r, f[r.key]) for r in pairs} for f in four.values()]
print("pairs counters:", {k: round(st.fmean(s.values()), 4) for k, s in zip(four, series)})
bs = boot(pairs, series)
best = sum(1 for x in bs if x[0] == min(x)) / len(bs)
gap = [x[0] - min(x[1:]) for x in bs]
print(f"reply-only best of four in {best:.3f} of draws; reply-only minus next best mean {st.fmean(gap):+.4f} 95%[{q(gap,.025):+.4f},{q(gap,.975):+.4f}]")
