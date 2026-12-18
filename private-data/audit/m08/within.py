"""Do model forecasts track the reply within a situation? Aggregates only."""
import os
from collections import defaultdict
from pathlib import Path
from statistics import fmean
from random import Random
import grade, external
from forecast_task import plan
from study_cases import cases
rows = cases("csc", os.path.expanduser("~/Downloads/data_part2.csv"))
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
NAMES = dict(openai='GPT-4.1 mini', anthropic='Haiku', sail='DeepSeek', ollama='Gemma')
sit = [r.views['full']['situation'] for r in rows]
y = [r.counts[0] / 4 for r in rows]
groups = defaultdict(list)
for i, s in enumerate(sit): groups[s].append(i)
def demean(v):
    out = list(v)
    for idx in groups.values():
        m = sum(v[i] for i in idx) / len(idx)
        for i in idx: out[i] = v[i] - m
    return out
def corr(a, b):
    ma, mb = fmean(a), fmean(b)
    num = sum((x-ma)*(z-mb) for x, z in zip(a, b))
    den = (sum((x-ma)**2 for x in a) * sum((z-mb)**2 for z in b)) ** .5
    return num / den
yd = demean(y)
my = fmean(y); print(f"share of variance in observed sarcasm share between situations: {1 - sum(v*v for v in yd)/sum((v-my)**2 for v in y):.3f}")
rng = Random(11)
def perm_within(p):
    obs = corr(demean(p), yd); cnt = 0; B = 2000
    for _ in range(B):
        q = list(p)
        for idx in groups.values():
            sh = idx[:]; rng.shuffle(sh)
            for i, j in zip(idx, sh): q[i] = p[j]
        cnt += corr(demean(q), yd) >= obs
    return obs, (cnt + 1) / (B + 1)
for prov in NAMES:
    inputs = plan("csc", rows, ["answer", "full"])
    raw = external.import_responses(W / "normalized" / f"{prov}-csc.jsonl", inputs)
    ps = grade.explicit("csc", rows, raw, ["answer", "full"])
    for v in ("answer", "full"):
        p = [ps[v][r.key][0] for r in rows]
        r_all = corr(p, y)
        r_w, pv = perm_within(p)
        print(f"{NAMES[prov]:12s} {v:6s} corr with observed share {r_all:+.3f} | within-situation corr {r_w:+.3f} (permutation p={pv:.4f})")
