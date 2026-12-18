"""Aggregate-only recheck of RQ1 flip discrimination on the pilot challenge. Never reads round4."""
import itertools
import math
import random
import statistics as st
import sys
from collections import Counter
from pathlib import Path

REPO = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench"
sys.path.insert(0, REPO)
import external
import grade
import references as refs
from forecast_task import plan
from study_cases import cases

W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
TSV = str(Path.home() / "Downloads/circa-data.tsv")
PROVIDERS = ["openai", "anthropic", "sail", "ollama"]
YES = ("Yes", "Probably yes / sometimes yes", "Conditional yes")
NO = ("No", "Probably no")

contrast = cases("contrast", TSV)
options = contrast[0].options
inputs = plan("contrast", contrast, ["full"])
cm = {p: grade.explicit("contrast", contrast, external.import_responses(W / "normalized" / f"{p}-contrast.jsonl", inputs), ["full"])["full"] for p in PROVIDERS}
wc = refs.word_counter(TSV, contrast)
cm_ref = dict(cm, wc_q_reply=wc["both"], wc_reply=wc["answer"])
units = list(grade.parts(contrast, lambda r: r.unit).values())
print("pairs", len(units), "rows", len(contrast), "options", options)


def side(p):
    y = sum(x for x, o in zip(p, options) if o in YES)
    n = sum(x for x, o in zip(p, options) if o in NO)
    neu = sum(p) - y - n
    if neu > max(y, n) or y == n:
        return None
    return "y" if y > n else "n"


def exact(counts):
    return grade.top(counts) if max(counts) > sum(counts) / 2 else None


def norm(c):
    return [x / sum(c) for x in c]

truth_side, truth_exact = {}, {}
for u in units:
    s = [side(norm(r.counts)) for r in u]
    truth_side[u[0].unit] = None if None in s else ("flip" if s[0] != s[1] else "stable")
    e = [exact(r.counts) for r in u]
    truth_exact[u[0].unit] = "flip" if set(e) == {0, 1} else ("stable" if e[0] is not None and e[0] == e[1] else None)
print("readers by sides", Counter(truth_side.values()))
print("readers by exact top", Counter(truth_exact.values()))
print("cross", Counter((truth_exact[k], truth_side[k]) for k in truth_side))
print("by screen group and sides", Counter((u[0].group, truth_side[u[0].unit]) for u in units))


def mflip_side(f, u):
    s = [side(f[r.key]) if f[r.key] is not None else None for r in u]
    return 1. if None not in s and s[0] != s[1] else 0.


def mflip_exact(f, u):
    # exact-label flip: model's top label moves between Yes and No
    t = [grade.top(f[r.key]) if f[r.key] is not None else None for r in u]
    return 1. if set(t) == {0, 1} else 0.


def disc(f, us, truth, mf):
    fl = [mf(f, u) for u in us if truth[u[0].unit] == "flip"]
    sb = [mf(f, u) for u in us if truth[u[0].unit] == "stable"]
    if not fl or not sb:
        return float("nan")
    return st.fmean(fl) - st.fmean(sb)


def boot(stat, draws=4000, seed=1):
    rng = random.Random(seed)
    vals = sorted(stat([rng.choice(units) for _ in units]) for _ in range(draws))
    return vals[int(draws * .025)], vals[int(draws * .975) - 1]

for label, truth, mf in (("sides", truth_side, mflip_side), ("exact", truth_exact, mflip_exact)):
    print(f"== discrimination, definition {label}")
    for name, f in cm_ref.items():
        v = disc(f, units, truth, mf)
        lo, hi = boot(lambda us: disc(f, us, truth, mf))
        print(f"  {name:11s} {v:+.3f} [{lo:+.3f},{hi:+.3f}] width {hi-lo:.3f}")
    pooled = lambda us: st.fmean(disc(cm[m], us, truth, mf) for m in PROVIDERS)
    lo, hi = boot(pooled)
    print(f"  pooled-4    {pooled(units):+.3f} [{lo:+.3f},{hi:+.3f}] width {hi-lo:.3f}")
    pmc = lambda us: pooled(us) - disc(wc["both"], us, truth, mf)
    lo, hi = boot(pmc)
    print(f"  pooled minus q+reply counter {pmc(units):+.3f} [{lo:+.3f},{hi:+.3f}]")
    for m in PROVIDERS:
        d = lambda us: disc(cm[m], us, truth, mf) - disc(wc["both"], us, truth, mf)
        lo, hi = boot(d)
        print(f"  {m:9s} minus q+reply counter {d(units):+.3f} [{lo:+.3f},{hi:+.3f}] width {hi-lo:.3f}")
    for a, b in itertools.combinations(PROVIDERS, 2):
        d = lambda us: disc(cm[a], us, truth, mf) - disc(cm[b], us, truth, mf)
        lo, hi = boot(d)
        print(f"  {a:9s} minus {b:9s} {d(units):+.3f} [{lo:+.3f},{hi:+.3f}] width {hi-lo:.3f}")
