"""TF-IDF nearest neighbours and a top-choice-only control on CEI. Aggregates only."""
import json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
sys.path.insert(0, str(W / "validity"))
import cei_audit as ca
rows = ca.read_items(W / "cei"); K = 8; U = ca.UNIFORM
key = {r.key: ca.sha(r.prompt("full")) for r in rows}
def load(p):
    out = {}
    for line in p.read_text().splitlines():
        d = json.loads(line)
        if d.get("status", 200) == 200: out[d["hash"]] = ca.parse(d["text"])[0]
    return out
F = {p: load(W / "normalized" / f"{p}-cei.jsonl") for p in ("openai", "anthropic", "sail", "ollama")}
F.update({p: load(W / "round2" / f"{p}-cei.jsonl") for p in ("astra", "opus")})
shared = [r for r in rows if all(F[p].get(key[r.key]) is not None for p in F)]
by_kind = defaultdict(list)
for r in rows: by_kind[r.kind].append(r)
def norm(c): t = sum(c); return tuple(x / t for x in c)
def B(ps, rs=shared): return fmean(ca.brier(ps[r.key], r) for r in rs)
def fav(ps, rs=shared):
    return fmean(fmean(r.votes.count(i) / 3 for i in range(K) if ps[r.key][i] == max(ps[r.key])) for r in rs)
# TF-IDF kNN
docs = {r.key: Counter(re.findall(r"\w+", " ".join(r.views["full"].values()).casefold())) for r in rows}
df = Counter(t for d in docs.values() for t in d)
N = len(rows)
vec = {}
for k, d in docs.items():
    v = {t: c * math.log(N / df[t]) for t, c in d.items()}
    n = math.sqrt(sum(x * x for x in v.values())) or 1
    vec[k] = {t: x / n for t, x in v.items()}
def cos(a, b): return sum(x * b.get(t, 0) for t, x in a.items())
for scheme in ("leave one scenario out", "other subtypes only"):
    for k in (10, 30):
        ps = {}
        for r in rows:
            pool = [x for x in rows if x.key != r.key and (scheme.endswith("scenario out") or x.kind != r.kind)]
            nn = sorted(pool, key=lambda x: -cos(vec[r.key], vec[x.key]))[:k]
            ps[r.key] = norm([sum(x.votes.count(i) for x in nn) + .5 for i in range(K)])
        print(f"tf-idf kNN k={k:2d} {scheme:24s} Brier {B(ps):.4f} fav-share {100*fav(ps):.1f}%")
# top-choice-only control: c on model's favourite (ties share), rest = same-subtype leave-one-out mix, c crossfit by subtype
kc = {k: [sum(r.votes.count(i) for r in rs) for i in range(K)] for k, rs in by_kind.items()}
sub = {r.key: norm([kc[r.kind][i] - r.votes.count(i) + .5 for i in range(K)]) for r in rows}
tot = [sum(r.votes.count(i) for r in rows) for i in range(K)]
pooled = {r.key: norm([tot[i] - r.votes.count(i) for i in range(K)]) for r in rows}
for name, f in F.items():
    fs = {r.key: f[key[r.key]] for r in shared}
    for basename, base in (("pooled mix", pooled), ("subtype mix", sub)):
        out = {}
        for kind in by_kind:
            tr = [r for r in shared if r.kind != kind]
            best = None
            for c100 in range(0, 101, 2):
                c = c100 / 100
                def mk(r, c=c):
                    p = fs[r.key]; top = [i for i in range(K) if p[i] == max(p)]
                    return tuple((1 - c) * base[r.key][i] + c * (1 / len(top) if i in top else 0) for i in range(K))
                l = fmean(ca.brier(mk(r), r) for r in tr)
                if best is None or l < best[0]: best = (l, c, mk)
            for r in shared:
                if r.kind == kind: out[r.key] = best[2](r)
        # full-distribution blend toward same base, crossfit, for comparison
        soft = {}
        for kind in by_kind:
            tr = [r for r in shared if r.kind != kind]
            num = den = 0.
            for r in tr:
                for j in range(K):
                    d = fs[r.key][j] - base[r.key][j]; num += d * (r.counts()[j] / 3 - base[r.key][j]); den += d * d
            w = min(1, max(0, num / den))
            for r in shared:
                if r.kind == kind: soft[r.key] = tuple(base[r.key][i] + w * (fs[r.key][i] - base[r.key][i]) for i in range(K))
        print(f"{name:9s} toward {basename:11s}: top-choice only {B(out):.4f}  whole forecast blended {B(soft):.4f}  base alone {B(base):.4f}")

# paired bootstrap, stratified by subtype, of (whole forecast blended toward base) minus (base alone)
from random import Random
def boot(delta, draws=10000):
    strata = defaultdict(list)
    for r in shared: strata[r.kind].append(delta[r.key])
    rng = Random(42); n = len(shared)
    vals = sorted(sum(sum(rng.choices(v, k=len(v))) for v in strata.values()) / n for _ in range(draws))
    return round(vals[250], 4), round(vals[9749], 4)
print("--- blended minus base, 95% interval resampling scenarios within subtype")
for name, f in F.items():
    fs = {r.key: f[key[r.key]] for r in shared}
    for basename, base in (("pooled mix", pooled), ("subtype mix", sub)):
        soft = {}
        for kind in by_kind:
            tr = [r for r in shared if r.kind != kind]
            num = den = 0.
            for r in tr:
                for j in range(K):
                    d = fs[r.key][j] - base[r.key][j]; num += d * (r.counts()[j] / 3 - base[r.key][j]); den += d * d
            w = min(1, max(0, num / den))
            for r in shared:
                if r.kind == kind: soft[r.key] = tuple(base[r.key][i] + w * (fs[r.key][i] - base[r.key][i]) for i in range(K))
        d = {r.key: ca.brier(soft[r.key], r) - ca.brier(base[r.key], r) for r in shared}
        print(f"{name:9s} toward {basename:11s}: {fmean(d.values()):+.4f} {boot(d)}")
