"""M35 skeptic check: is the gold-lean gap's null zero? Label-identity and column-position controls. Aggregates only."""
import csv, json, sys
from collections import Counter
from pathlib import Path
from statistics import fmean
from random import Random

REPO = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench"
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
sys.path.insert(0, REPO)
import grade
import study_cases as sc
from forecast_task import plan

rows = sc.cases("cei", W / "cei")
gold, col0, conf = {}, {}, {}
for kind in sc.CEI_SHA:
    with (W / "cei" / f"data_{kind}.csv").open(encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        lab = [c for c in rd.fieldnames if c.startswith("sl_plutchik_primary_")]
        for r in rd:
            k = sc.stamp([kind, r["id"]])
            gold[k] = r["gold_standard"].strip().casefold()
            col0[k] = r[lab[0]].strip().casefold()
E = sc.EMOTIONS
three = [r for r in rows if sum(c > 0 for c in r.counts) == 3]
print("splits", len(three))
gl = Counter(gold[r.key] for r in three)
ol = Counter(E[i] for r in three for i, c in enumerate(r.counts) if c and E[i] != gold[r.key])
print("gold label counts on splits", dict(gl.most_common()))
print("non-gold voted label counts (x0.5 for per-slot)", {k: v / 2 for k, v in ol.most_common()})

def load(name):
    if name in ("astra", "opus"):
        log = [json.loads(l) for l in (W / "round2" / f"{name}-cei.jsonl").open()]
        raw = {d["hash"]: d["text"] for d in log if d["status"] == 200}
    else:
        raw = {d["hash"]: d["text"] for d in map(json.loads, (W / "normalized" / f"{name}-cei.jsonl").open())}
    return grade.explicit("cei", rows, raw, ["full"])["full"]

def boot(x, seed=1):
    rng = Random(seed)
    b = sorted(fmean(rng.choices(x, k=len(x))) for _ in range(5000))
    return b[125], b[4874]

for name, label in [("openai", "GPT-4.1 mini"), ("anthropic", "Haiku 4.5"), ("sail", "DeepSeek V4.1 Flash"),
                    ("ollama", "Gemma 4 31B"), ("astra", "GPT-6.3 Astra"), ("opus", "Opus 5.5")]:
    ps = load(name)
    # model's mean mass per label over the 206 non-split items (label propensity)
    nonsplit = [r for r in rows if sum(c > 0 for c in r.counts) < 3 and ps.get(r.key) is not None]
    prop = [fmean(ps[r.key][i] for r in nonsplit) for i in range(len(E))]
    raw, adj, c0 = [], [], []
    for r in three:
        p = ps.get(r.key)
        if p is None:
            continue
        gi = E.index(gold[r.key])
        others = [i for i, c in enumerate(r.counts) if c and i != gi]
        raw.append(p[gi] - fmean(p[i] for i in others))
        # label-identity null: same gap computed on the model's label propensities
        adj.append((p[gi] - prop[gi]) - fmean(p[i] - prop[i] for i in others))
        # placebo: lean toward column-0 reader's label when col0 != gold
        ci = E.index(col0[r.key])
        if ci != gi:
            rest = [i for i, c in enumerate(r.counts) if c and i != ci]
            c0.append(p[ci] - fmean(p[i] for i in rest))
    lo, hi = boot(raw); alo, ahi = boot(adj)
    null = fmean(raw) - fmean(adj)
    print(f"{label:20s} n={len(raw)} raw gap {fmean(raw):+.3f} [{lo:+.3f},{hi:+.3f}]  propensity-only null {null:+.3f}  "
          f"label-adjusted gap {fmean(adj):+.3f} [{alo:+.3f},{ahi:+.3f}]  ci-halfwidth {(ahi-alo)/2:.3f}")
