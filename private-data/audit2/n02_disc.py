"""Sides-based flip discrimination for the q+reply counter and pilot models. Pilot records only. Aggregates only."""
import os, random, statistics as st
from collections import Counter
from pathlib import Path
import external, grade, references as refs
from forecast_task import plan
from study_cases import cases
TSV = os.environ["TSV"]; W = Path(os.environ["W"])
rows = cases("contrast", TSV); options = rows[0].options
def side(p):
    yes = sum(x for x, o in zip(p, options) if o in ("Yes", "Probably yes / sometimes yes", "Conditional yes"))
    no = sum(x for x, o in zip(p, options) if o in ("No", "Probably no"))
    if 1 - yes - no > max(yes, no) or yes == no: return None
    return "y" if yes > no else "n"
units = list(grade.parts(rows, lambda r: r.unit).values())
truth = {}
for u in units:
    s = [side([c / sum(r.counts) for c in r.counts]) for r in u]
    truth[u[0].unit] = "flip" if None not in s and s[0] != s[1] else ("stable" if None not in s else None)
print("reader truth", Counter(truth.values()))
def disc(f, us):
    def rate(g):
        v = [1. if (lambda s: None not in s and s[0] != s[1])([side(f[r.key]) if f[r.key] is not None else None for r in u]) else 0. for u in g]
        return st.fmean(v)
    return rate([u for u in us if truth[u[0].unit] == "flip"]) - rate([u for u in us if truth[u[0].unit] == "stable"])
def ci(f):
    rng = random.Random(1); b = sorted(disc(f, [rng.choice(units) for _ in units]) for _ in range(2000))
    return b[50], b[1949]
wc = refs.word_counter(TSV, rows)
inputs = plan("contrast", rows, ["full"])
fs = [("q+reply counter", wc["both"]), ("reply-only counter", wc["answer"])]
for p in ("openai", "anthropic", "sail", "ollama"):
    raw = external.import_responses(W / "normalized" / f"{p}-contrast.jsonl", inputs)
    fs.append(("pilot " + p, grade.explicit("contrast", rows, raw, ["full"])["full"]))
for n, f in fs:
    lo, hi = ci(f); print(f"{n:20s} {disc(f, units):+.3f} [{lo:+.3f},{hi:+.3f}]")
