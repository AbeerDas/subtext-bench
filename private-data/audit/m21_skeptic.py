"""Skeptic check of M21: is the two-way widening real or an artifact of product-weight bootstrap?"""
import sys, os, math
REPO = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench"
W = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work"
sys.path.insert(0, REPO)
from collections import Counter, defaultdict
from random import Random
from statistics import fmean
from pathlib import Path
import study_cases as sc, external, grade
from forecast_task import plan

CSV = os.path.expanduser("~/Downloads/data_part2.csv")
rows = sc.cases("csc", CSV)
sit = {r.key: r.views["full"]["situation"] for r in rows}
wr = {r.key: r.unit for r in rows}
cnt = Counter(sit.values())
print(f"situations {len(cnt)} min {min(cnt.values())} max {max(cnt.values())}")
cells = Counter((wr[k], sit[k]) for k in sit)
print(f"writer-situation cells with >1 row: {sum(v>1 for v in cells.values())}")

inputs = plan("csc", rows, ["answer", "full"])
deltas, fulls = {}, {}
for p in ("openai", "anthropic", "sail", "ollama"):
    raw = external.import_responses(Path(W) / "normalized" / f"{p}-csc.jsonl", inputs)
    ps = grade.explicit("csc", rows, raw, ["answer", "full"])
    lf = {r.key: grade.loss(ps["full"][r.key], r.counts) for r in rows}
    la = {r.key: grade.loss(ps["answer"][r.key], r.counts) for r in rows}
    deltas[p] = {k: lf[k] - la[k] for k in lf}
    fulls[p] = lf

def cluster_var(d, key):
    m = fmean(d.values()); N = len(d)
    sums = defaultdict(float)
    for k, v in d.items():
        sums[key(k)] += v - m
    G = len(sums)
    return G / (G - 1) * sum(s * s for s in sums.values()) / N ** 2

def cgm(d):
    vw = cluster_var(d, lambda k: wr[k]); vs = cluster_var(d, lambda k: sit[k]); vr = cluster_var(d, lambda k: k)
    return vw, vs, vr, vw + vs - vr

def boot(d, sitmap, both, draws=4000, seed=42):
    rng = Random(seed)
    writers = defaultdict(list)
    for k in d: writers[wr[k]].append(k)
    wk = list(writers); sk = sorted(set(sitmap.values()))
    out = []
    for _ in range(draws):
        wm = Counter(rng.choices(wk, k=len(wk)))
        sm = Counter(rng.choices(sk, k=len(sk))) if both else None
        num = den = 0.0
        for w, m in wm.items():
            for k in writers[w]:
                s = sm[sitmap[k]] if both else 1
                num += m * s * d[k]; den += m * s
        out.append(num / den)
    out.sort()
    return out[int(.025 * draws)], out[int(.975 * draws) - 1]

z = 1.959964
def report(name, d):
    m = fmean(d.values())
    vw, vs, vr, v2 = cgm(d)
    ww = 2 * z * math.sqrt(vw); w2 = 2 * z * math.sqrt(max(v2, vw, vs))
    # null: shuffle situation labels across rows, keep cluster sizes
    keys = list(d); labs = [sit[k] for k in keys]
    widths = []
    for s in range(5):
        r = Random(100 + s); l2 = labs[:]; r.shuffle(l2)
        smap = dict(zip(keys, l2))
        lo, hi = boot(d, smap, True, draws=2000, seed=s)
        widths.append(hi - lo)
    lo1, hi1 = boot(d, sit, False); lo2, hi2 = boot(d, sit, True)
    print(f"{name}: mean {m:+.4f} | writer-only boot [{lo1:+.3f},{hi1:+.3f}] w {hi1-lo1:.3f} | product boot [{lo2:+.3f},{hi2:+.3f}] w {hi2-lo2:.3f} ratio {(hi2-lo2)/(hi1-lo1):.2f}"
          f" | product boot with SHUFFLED situations mean width {fmean(widths):.3f} ratio {fmean(widths)/(hi1-lo1):.2f}"
          f" | CGM: Vw {vw:.2e} Vs {vs:.2e} Vrow {vr:.2e}; writer-only normal CI [{m - z*math.sqrt(vw):+.3f},{m + z*math.sqrt(vw):+.3f}] w {ww:.3f};"
          f" two-way CGM CI [{m - z*math.sqrt(v2):+.3f},{m + z*math.sqrt(v2):+.3f}] w {2*z*math.sqrt(v2):.3f} ratio {math.sqrt(v2/vw):.2f}")

for p in deltas:
    report(f"delta {p}", deltas[p])
names = list(fulls)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a, b = names[i], names[j]
        g = {k: fulls[a][k] - fulls[b][k] for k in fulls[a]}
        report(f"gap {a}-{b}", g)
