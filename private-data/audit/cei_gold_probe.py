"""Zero-cost exposure probe on saved CEI forecasts: do models lean toward the released gold on three-way splits?"""
import csv, json, sys
REPO = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench"
W = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work"
sys.path.insert(0, REPO)
from pathlib import Path
from statistics import fmean
from random import Random

import grade
import study_cases as sc
from forecast_task import plan

rows = sc.cases("cei", Path(W) / "cei")
jobs = plan("cei", rows, ["full"])
gold = {}
for kind in sc.CEI_SHA:
    with (Path(W) / "cei" / f"data_{kind}.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            gold[sc.stamp([kind, r["id"]])] = r["gold_standard"].strip().casefold()
three = [r for r in rows if sum(c > 0 for c in r.counts) == 3]
print(f"Three-way splits: {len(three)}")

def load(name):
    if name in ("astra", "opus"):
        log = [json.loads(l) for l in (Path(W) / "round2" / f"{name}-cei.jsonl").open()]
        raw = {d["hash"]: d["text"] for d in log if d["status"] == 200}
    else:
        raw = {d["hash"]: d["text"] for d in map(json.loads, (Path(W) / "normalized" / f"{name}-cei.jsonl").open())}
    return grade.explicit("cei", rows, raw, ["full"])["full"]

E = sc.EMOTIONS
for name, label in [("openai", "GPT-4.1 mini"), ("anthropic", "Haiku 4.5"), ("sail", "DeepSeek V4.1 Flash"),
                    ("ollama", "Gemma 4 31B"), ("astra", "GPT-6.3 Astra"), ("opus", "Opus 5.5")]:
    ps = load(name)
    g_mass, o_mass, g_top, o_top, n = [], [], 0, 0, 0
    for r in three:
        p = ps[r.key]
        if p is None:
            continue
        n += 1
        voted = [E[i] for i, c in enumerate(r.counts) if c]
        gi = E.index(gold[r.key])
        others = [E.index(v) for v in voted if v != gold[r.key]]
        g_mass.append(p[gi]); o_mass.append(fmean(p[i] for i in others))
        t = grade.top(p)
        if t is not None:
            g_top += t == gi
            o_top += (t in others) / 2
    diff = [a - b for a, b in zip(g_mass, o_mass)]
    rng = Random(1)
    boots = sorted(fmean(rng.choices(diff, k=len(diff))) for _ in range(5000))
    print(f"{label}: n={n} mass on gold {fmean(g_mass):.3f} vs each other voted label {fmean(o_mass):.3f}, "
          f"gap {fmean(diff):+.3f} [{boots[125]:+.3f},{boots[4874]:+.3f}]; top choice = gold {g_top}, = a given other voted label {o_top:.1f}")
