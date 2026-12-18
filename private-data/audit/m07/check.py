"""M07 skeptic check. Aggregates only."""
import csv, json, sys
from collections import defaultdict
from pathlib import Path
from random import Random
from statistics import fmean
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
sys.path.insert(0, str(W / "validity"))
import cei_audit as ca
rows = ca.read_items(W / "cei"); K = 8
# reader columns per subtype
for kind in ca.SOURCES:
    with (W/"cei"/f"data_{kind}.csv").open(encoding="utf-8-sig", newline="") as f:
        names = next(csv.reader(f))
    print(kind, "reader columns", len(set(names[5:8])))
key = {r.key: ca.sha(r.prompt("full")) for r in rows}
def load(p):
    out = {}
    for line in p.read_text().splitlines():
        d = json.loads(line)
        if d.get("status", 200) == 200: out[d["hash"]] = ca.parse(d["text"])[0]
    return out
F = {p: load(W/"normalized"/f"{p}-cei.jsonl") for p in ("openai","anthropic","sail","ollama")}
F.update({p: load(W/"round2"/f"{p}-cei.jsonl") for p in ("astra","opus")})
shared = [r for r in rows if all(F[p].get(key[r.key]) is not None for p in F)]
print("shared", len(shared))
tot = [sum(r.votes.count(i) for r in rows) for i in range(K)]
pooled = {r.key: tuple((tot[i]-r.votes.count(i))/(3*len(rows)-3) for i in range(K)) for r in rows}
def boot(delta, draws=10000):
    strata = defaultdict(list)
    for r in shared: strata[r.kind].append(delta[r.key])
    rng = Random(42); n = len(shared)
    vals = sorted(sum(sum(rng.choices(v, k=len(v))) for v in strata.values())/n for _ in range(draws))
    return round(vals[250],4), round(vals[9749],4)
# Recompute the run file's softened_toward_prior per row (crossfit toward other-four-subtype mix on shared rows)
for name, f in F.items():
    valid = [(r, f[key[r.key]]) for r in shared]
    soft, base = {}, {}
    for kind in ca.SOURCES:
        tr = [(r,p) for r,p in valid if r.kind != kind]
        b = ca.frequency([r for r,_ in tr]); w = ca.fit(tr, b)
        for r,p in valid:
            if r.kind == kind:
                soft[r.key] = ca.brier(tuple(y + w*(x-y) for x,y in zip(p,b)), r); base[r.key] = ca.brier(b, r)
    loso = {r.key: ca.brier(pooled[r.key], r) for r in shared}
    d1 = {k: soft[k]-loso[k] for k in soft}; d2 = {k: soft[k]-base[k] for k in soft}
    print(f"{name:9s} toward other-four mix {fmean(soft.values()):.4f} | minus LOSO .854 {fmean(d1.values()):+.4f} {boot(d1)} | minus its own base {fmean(base.values()):.4f}: {fmean(d2.values()):+.4f} {boot(d2)}")
print("LOSO pooled on shared", round(fmean(ca.brier(pooled[r.key], r) for r in shared),4))
