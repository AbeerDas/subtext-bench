"""Text-blind, situation and lexical baselines for CSC on the 256 scored replies. Aggregates only."""
import math, os, re
from collections import defaultdict
from pathlib import Path
from statistics import fmean

import grade, external
from forecast_task import plan
from study_cases import cases

CSC = os.path.expanduser("~/Downloads/data_part2.csv")
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
rows = cases("csc", CSC)
print("rows", len(rows), "writers", len({r.unit for r in rows}), "situations", len({r.views['full']['situation'] for r in rows}))

def p2(x):
    return [x, 1 - x]

def show(name, ps):
    L = fmean(grade.primary(r, ps[r.key]) for r in rows)
    a = grade.analyze("csc", rows, {"full": ps})["sarcasm"]
    print(f"{name:52s} Brier {L:.4f} overcall {100*a['overcall']:.1f}% miss {100*a['miss']:.1f}%")
    return L

# observed share on low and high panels
low = [r for r in rows if r.counts[0] <= 1]; high = [r for r in rows if r.counts[0] >= 3]
print("readers' own sarcasm share on low panels %.1f%%, non-sarcasm share on high panels %.1f%%" % (
    100 * fmean(r.counts[0] / 4 for r in low), 100 * fmean(r.counts[1] / 4 for r in high)))

tot = sum(r.counts[0] for r in rows); n = 4 * len(rows)
units = grade.parts(rows, lambda r: r.unit)
mix = {}
for u, block in units.items():
    s = tot - sum(r.counts[0] for r in block); m = n - 4 * len(block)
    for r in block:
        mix[r.key] = p2(s / m)
show("even split", {r.key: [.5, .5] for r in rows})
show("usual mix, leave one writer out (pilot.json)", mix)
# per role
role = {}
for u, block in units.items():
    for r in block:
        same = [x for x in rows if x.group == r.group and x.unit != u]
        role[r.key] = p2(fmean(x.counts[0] / 4 for x in same))
show("usual mix by relationship, leave one writer out", role)
# situation prior: other writers' replies to the same situation text
sit = {}
for r in rows:
    same = [x for x in rows if x.views['full']['situation'] == r.views['full']['situation'] and x.unit != r.unit]
    sit[r.key] = p2(fmean(x.counts[0] / 4 for x in same)) if same else mix[r.key]
print("  rows whose situation has other writers:", sum(1 for r in rows if any(x.views['full']['situation'] == r.views['full']['situation'] and x.unit != r.unit for x in rows)))
show("situation rate from other writers (text-blind to reply)", sit)
# shrink situation rate toward mix with 4 pseudo-replies
sit2 = {}
for r in rows:
    same = [x for x in rows if x.views['full']['situation'] == r.views['full']['situation'] and x.unit != r.unit]
    k = len(same); s = sum(x.counts[0] / 4 for x in same)
    sit2[r.key] = p2((s + 4 * mix[r.key][0]) / (k + 4))
show("  same, shrunk toward usual mix (4 pseudo-replies)", sit2)

# human leave-one-observer-out
def human(w):
    out = []
    for r in rows:
        votes = [1] * r.counts[0] + [0] * r.counts[1]
        for j in range(4):
            o = votes[:j] + votes[j + 1:]
            q = w * fmean(o) + (1 - w) * .5
            out.append(2 * (q - votes[j]) ** 2)
    return fmean(out)
print("human: three other observers raw %.4f, half blended with even %.4f" % (human(1), human(.5)))

# lexical naive Bayes, leave writers out (8 folds) and leave situations out
def toks(r, view):
    return re.findall(r"\w+|[!?]", " ".join(r.views[view].values()).casefold())

def nb(train, test, view):
    cnt = defaultdict(lambda: [0., 0.]); totals = [0., 0.]; prior = [1., 1.]
    for r in train:
        w = toks(r, view); s = (r.counts[0] / 4, r.counts[1] / 4)
        for i in range(2):
            prior[i] += s[i]; totals[i] += len(w) * s[i]
            for t in w:
                cnt[t][i] += s[i]
    V = len(cnt); out = {}
    for r in test:
        z = [math.log(prior[i] / sum(prior)) for i in range(2)]
        for t in toks(r, view):
            if t in cnt:
                for i in range(2):
                    z[i] += math.log((1 + cnt[t][i]) / (V + totals[i]))
        m = max(z); e = [math.exp(x - m) for x in z]
        out[r.key] = [e[0] / sum(e), e[1] / sum(e)]
    return out

def soften(raw, groups):
    out = {}
    for g in set(groups.values()):
        tr = [r for r in rows if groups[r.key] != g]
        num = sum((raw[r.key][0] - .5) * (r.counts[0] / 4 - .5) for r in tr); den = sum((raw[r.key][0] - .5) ** 2 for r in tr)
        w = min(1, max(0, num / den))
        for r in rows:
            if groups[r.key] == g:
                out[r.key] = p2(.5 + w * (raw[r.key][0] - .5))
    return out

writers = sorted(units)
wfold = {r.key: writers.index(r.unit) % 8 for r in rows}
sits = sorted({r.views['full']['situation'] for r in rows})
sfold = {r.key: sits.index(r.views['full']['situation']) % 8 for r in rows}
for view in ("answer", "full"):
    for name, fold in (("writer folds", wfold), ("situation folds", sfold)):
        raw = {}
        for f in range(8):
            raw.update(nb([r for r in rows if fold[r.key] != f], [r for r in rows if fold[r.key] == f], view))
        show(f"word-count NB {view}, {name}", raw)
        show(f"  same, softened toward even (crossfit by fold)", soften(raw, fold))

# models for comparison
for prov in ("openai", "anthropic", "sail", "ollama"):
    inputs = plan("csc", rows, ["answer", "full"])
    raw = external.import_responses(W / "normalized" / f"{prov}-csc.jsonl", inputs)
    ps = grade.explicit("csc", rows, raw, ["answer", "full"])
    show(f"model {prov} full", ps["full"])
    gap = {r.key: grade.primary(r, ps["full"][r.key]) - grade.primary(r, sit2[r.key]) for r in rows}
    print(f"    minus shrunk situation rate {fmean(gap.values()):+.4f} {[round(x, 4) for x in grade.bootstrap(rows, gap)]}")
    gap = {r.key: grade.primary(r, ps["full"][r.key]) - grade.primary(r, mix[r.key]) for r in rows}
    print(f"    minus usual mix {fmean(gap.values()):+.4f} {[round(x, 4) for x in grade.bootstrap(rows, gap)]}")
