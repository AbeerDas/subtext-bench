"""Human leave-one-out, per-situation mix, softened model forecasts and usual-mix gaps on Circa rows."""
import os
from collections import Counter
from pathlib import Path
from statistics import fmean

import grade, external
from forecast_task import plan
from study_cases import cases

TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
K = 8
U = [1 / K] * K

def norm(c):
    t = sum(c); return [x / t for x in c]

def usual_mix(rows):
    tot = [sum(c) for c in zip(*(r.counts for r in rows))]
    out = {}
    for block in grade.parts(rows, lambda r: r.unit).values():
        m = [a - sum(r.counts[i] for r in block) for i, a in enumerate(tot)]
        for r in block:
            out[r.key] = norm(m)
    return out

def models(task, rows, views):
    out = {}
    for prov in ("openai", "anthropic", "sail", "ollama"):
        inputs = plan(task, rows, views)
        raw = external.import_responses(W / "normalized" / f"{prov}-{task}.jsonl", inputs)
        out[prov] = grade.explicit(task, rows, raw, views)
    return out

def human(rows, w, base):
    out = []
    for r in rows:
        votes = [i for i, c in enumerate(r.counts) for _ in range(c)]
        n = len(votes)
        per = []
        for j in range(n):
            o = votes[:j] + votes[j + 1:]
            q = [w * o.count(i) / len(o) + (1 - w) * base[r.key][i] for i in range(K)]
            per.append(sum((q[i] - (i == votes[j])) ** 2 for i in range(K)))
        out.append(fmean(per))
    return fmean(out)

def L(rows, ps):
    return fmean(grade.primary(r, ps[r.key]) for r in rows)

def fit(train, base):
    num = den = 0.
    for r, p in train:
        n = sum(r.counts)
        for j in range(K):
            d = p[j] - base[r.key][j]; num += d * (r.counts[j] / n - base[r.key][j]); den += d * d
    return min(1., max(0., num / den)) if den else 0.

for task, views in (("pairs", ["answer", "qa", "full"]), ("contrast", ["full"])):
    rows = cases(task, TSV)
    mix = usual_mix(rows)
    uni = {r.key: U for r in rows}
    print(f"== {task}: usual mix {L(rows, mix):.4f}")
    # per-situation usual mix, leave one pair out within setting
    sit = {}
    for r in rows:
        same = [x for x in rows if x.group == r.group and x.unit != r.unit]
        sit[r.key] = norm([sum(x.counts[i] for x in same) + .5 for i in range(K)])
    print(f"   usual mix within setting (+0.5) {L(rows, sit):.4f}")
    for w in (1.0, .5):
        print(f"   human leave-one-vote-out, weight {w} on other votes, rest even: {human(rows, w, uni):.4f}; rest usual mix: {human(rows, w, mix):.4f}")
    M = models(task, rows, views)
    for prov, ps in M.items():
        f = ps["full"]
        # crossfit softening toward usual mix by setting, invalid kept at 2
        soft = {}
        for g in {r.group for r in rows}:
            tr = [(r, f[r.key]) for r in rows if r.group != g and f[r.key] is not None]
            w = fit(tr, mix)
            for r in rows:
                if r.group == g:
                    soft[r.key] = None if f[r.key] is None else [mix[r.key][i] + w * (f[r.key][i] - mix[r.key][i]) for i in range(K)]
        gap = {r.key: grade.primary(r, f[r.key]) - grade.primary(r, mix[r.key]) for r in rows}
        print(f"   {prov:9s} full {L(rows, f):.4f} softened-to-mix(crossfit by setting) {L(rows, soft):.4f}  full minus usual mix {fmean(gap.values()):+.4f} {[round(x, 4) for x in grade.bootstrap(rows, gap)]}")
