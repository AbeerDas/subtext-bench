"""M11 skeptic: symmetric recalibration of both arms, mix-only baseline, learned weights. Aggregates only."""
import os
from pathlib import Path
from statistics import fmean
import grade, external
from forecast_task import plan
from study_cases import cases
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
K = 8
rows = cases("pairs", TSV)
groups = sorted({r.group for r in rows})
print("rows", len(rows), "settings", len(groups), "pairs", len({r.unit for r in rows}))
tot = [sum(c) for c in zip(*(r.counts for r in rows))]
mix = {}
for block in grade.parts(rows, lambda r: r.unit).values():
    m = [a - sum(r.counts[i] for r in block) for i, a in enumerate(tot)]
    for r in block: mix[r.key] = [x / sum(m) for x in m]
def soften(f):
    out, ws = {}, []
    for g in groups:
        num = den = 0.
        for r in rows:
            if r.group == g or f[r.key] is None: continue
            n = sum(r.counts)
            for j in range(K):
                d = f[r.key][j] - mix[r.key][j]; num += d * (r.counts[j] / n - mix[r.key][j]); den += d * d
        w = min(1., max(0., num / den)); ws.append(w)
        for r in rows:
            if r.group == g: out[r.key] = None if f[r.key] is None else [mix[r.key][j] + w * (f[r.key][j] - mix[r.key][j]) for j in range(K)]
    return out, ws
L = lambda r, p: grade.primary(r, p)
print("mix-only (leave-pair-out usual mix) loss %.4f" % fmean(L(r, mix[r.key]) for r in rows))
for prov in ("openai", "anthropic", "sail", "ollama"):
    raw = external.import_responses(W / "normalized" / f"{prov}-pairs.jsonl", plan("pairs", rows, ["answer", "qa", "full"]))
    ps = grade.explicit("pairs", rows, raw, ["answer", "qa", "full"])
    sa, wa = soften(ps["answer"]); sf, wf = soften(ps["full"]); sq, wq = soften(ps["qa"])
    raw_a = fmean(L(r, ps["answer"][r.key]) for r in rows); raw_f = fmean(L(r, ps["full"][r.key]) for r in rows)
    rec_a = fmean(L(r, sa[r.key]) for r in rows); rec_f = fmean(L(r, sf[r.key]) for r in rows)
    d_raw = {r.key: L(r, ps["full"][r.key]) - L(r, ps["answer"][r.key]) for r in rows}
    d_asym = {r.key: L(r, ps["full"][r.key]) - L(r, sa[r.key]) for r in rows}
    d_sym = {r.key: L(r, sf[r.key]) - L(r, sa[r.key]) for r in rows}
    d_mix = {r.key: L(r, ps["full"][r.key]) - L(r, mix[r.key]) for r in rows}
    d_mixa = {r.key: L(r, sa[r.key]) - L(r, mix[r.key]) for r in rows}
    bi = lambda d: [round(x, 3) for x in grade.bootstrap(rows, d)]
    print(f"\n{prov}: w reply-only range {min(wa):.3f}-{max(wa):.3f} mean {fmean(wa):.3f}; w full range {min(wf):.3f}-{max(wf):.3f} mean {fmean(wf):.3f}; w qa mean {fmean(wq):.3f}")
    print(f"  reply raw {raw_a:.4f} recal {rec_a:.4f} (improves {raw_a-rec_a:.4f}); full raw {raw_f:.4f} recal {rec_f:.4f} (improves {raw_f-rec_f:.4f})")
    print(f"  gain raw {fmean(d_raw.values()):+.4f} {bi(d_raw)} | full raw vs reply recal {fmean(d_asym.values()):+.4f} {bi(d_asym)} | both recal {fmean(d_sym.values()):+.4f} {bi(d_sym)}")
    print(f"  full raw minus usual mix {fmean(d_mix.values()):+.4f} {bi(d_mix)} | reply recal minus usual mix {fmean(d_mixa.values()):+.4f} {bi(d_mixa)}")
    # valid-only (both arms valid)
    vk = [r for r in rows if ps["answer"][r.key] is not None and ps["full"][r.key] is not None]
    print(f"  valid both n={len(vk)}: raw gain {fmean(d_raw[r.key] for r in vk):+.4f}, asym {fmean(d_asym[r.key] for r in vk):+.4f}, sym {fmean(d_sym[r.key] for r in vk):+.4f}")
