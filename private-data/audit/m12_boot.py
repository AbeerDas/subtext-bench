"""Bootstrap the CEI shuffle-gain gaps between models on rows all six answered, resampling scenarios within subtype. Aggregates only."""
import json, os, random, itertools, math
from collections import defaultdict
from pathlib import Path
from statistics import fmean
import grade, external
from forecast_task import plan
from study_cases import cases
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
rows = cases("cei", W / "cei")
strata = defaultdict(list)
for r in rows: strata[r.group].append(r)
NAME = dict(openai="GPT-4.1 mini", anthropic="Haiku", sail="DeepSeek", ollama="Gemma", astra="Astra", opus="Opus")
F = {}
for prov in NAME:
    if prov in ("astra", "opus"):
        raw = {d["hash"]: d["text"] for d in map(json.loads, (W / "round2" / f"{prov}-cei.jsonl").open()) if d["status"] == 200}
    else:
        raw = external.import_responses(W / "normalized" / f"{prov}-cei.jsonl", plan("cei", rows, ["answer", "full"]))
    F[prov] = grade.explicit("cei", rows, raw, ["full"])["full"]
common = [r for r in rows if all(F[p][r.key] is not None for p in NAME)]
print("common rows", len(common))
def gains(prov, scalefree):
    f = F[prov]; u = 1/8
    out = {}
    for r in common:
        others = [x for x in strata[r.group] if x.key != r.key and f[x.key] is not None]
        out[r.key] = fmean(grade.primary(r, f[x.key]) for x in others) - grade.primary(r, f[r.key])
    if scalefree:
        C = fmean(sum((x-u)**2 for x in f[r.key]) for r in common)
        out = {k: v/(2*math.sqrt(C)) for k, v in out.items()}
    return out
by = defaultdict(list)
for r in common: by[r.group].append(r.key)
rng = random.Random(7)
for scalefree in (False, True):
    G = {p: gains(p, scalefree) for p in NAME}
    print("scale-free" if scalefree else "raw shuffle gain", {NAME[p]: round(fmean(G[p].values()), 4) for p in NAME})
    sep = 0; total = 0
    draws = []
    for _ in range(2000):
        keys = [k for g, ks in by.items() for k in (rng.choice(ks) for _ in ks)]
        draws.append({p: fmean(G[p][k] for k in keys) for p in NAME})
    for a, b in itertools.combinations(NAME, 2):
        d = sorted(x[a] - x[b] for x in draws)
        lo, hi = d[50], d[1949]
        total += 1; sep += (lo > 0 or hi < 0)
    print(f"   pairwise gaps whose 95% interval excludes zero: {sep} of {total}")
