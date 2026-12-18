"""Aggregate-only CSC sampling audit: situation recurrence, role cues, crossed clustering."""
import sys
REPO = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench"
W = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work"
sys.path.insert(0, REPO)
import os, re
from collections import Counter, defaultdict
from random import Random
from statistics import fmean, pvariance
from pathlib import Path

import public_csc as csc
import study_cases as sc
import external, grade
from forecast_task import plan

CSV = os.path.expanduser("~/Downloads/data_part2.csv")
with open(CSV, encoding="utf-8-sig", newline="") as f:
    allrows, _ = csc.read_groups(f)
rows = sc.cases("csc", CSV)
print(f"Sample rows {len(rows)}")
ctx = Counter(r.views["full"]["situation"] for r in rows)
print(f"Distinct situation texts {len(ctx)}; rows per situation sorted top 8 {sorted(ctx.values(), reverse=True)[:8]}; "
      f"situations used once {sum(v == 1 for v in ctx.values())}")
role_by_ctx = defaultdict(set)
for r in rows:
    role_by_ctx[r.views["full"]["situation"]].add(r.group)
print(f"Situations used under both roles in the sample: {sum(len(v) == 2 for v in role_by_ctx.values())}")
rep = Counter(" ".join(re.findall(r"\w+", r.views["full"]["reply"].casefold())) for r in rows)
print(f"Replies whose normalized text repeats in the sample: {sum(v for v in rep.values() if v > 1)} rows in {sum(1 for v in rep.values() if v > 1)} groups")

# Does the situation text itself name the relationship?
FRIEND = re.compile(r"\bfriend", re.I)
WORK = re.compile(r"\b(colleague|co-?worker|boss|office|manager|work|meeting|team|project|client)", re.I)
for role in csc.ROLES:
    sub = [r for r in rows if r.group == role]
    f = sum(bool(FRIEND.search(r.views["full"]["situation"])) for r in sub)
    w = sum(bool(WORK.search(r.views["full"]["situation"])) for r in sub)
    hi = fmean(r.counts[0] / 4 for r in sub)
    print(f"{role}: n={len(sub)} situation mentions friend {f/len(sub):.0%}, work words {w/len(sub):.0%}; "
          f"observer high share {hi:.1%}")

# Situation-level clustering of the human target
def icc(groups):
    vals = [v for g in groups for v in g]
    grand = fmean(vals)
    k = len(groups); n = len(vals)
    n0 = (n - sum(len(g) ** 2 for g in groups) / n) / (k - 1)
    msb = sum(len(g) * (fmean(g) - grand) ** 2 for g in groups) / (k - 1)
    msw = sum((v - fmean(g)) ** 2 for g in groups for v in g) / (n - k)
    return (msb - msw) / (msb + (n0 - 1) * msw)
by_ctx = defaultdict(list)
for r in rows:
    by_ctx[r.views["full"]["situation"]].append(r.counts[0] / 4)
print(f"ICC of observer high share by situation text: {icc([g for g in by_ctx.values() if len(g) > 1]):.3f}")

# Per-row model losses, then writer-only vs writer+situation bootstrap of full-minus-reply
inputs = plan("csc", rows, ["answer", "full"])
rng_seed = 42
def boot(rows, delta, by_situation, draws=4000):
    rng = Random(rng_seed)
    writers = grade.parts(rows, lambda r: r.unit)
    wkeys = list(writers)
    sits = sorted({r.views["full"]["situation"] for r in rows})
    out = []
    for _ in range(draws):
        wmult = Counter(rng.choices(wkeys, k=len(wkeys)))
        smult = Counter(rng.choices(sits, k=len(sits))) if by_situation else None
        num = den = 0.0
        for w, m in wmult.items():
            for r in writers[w]:
                s = smult[r.views["full"]["situation"]] if by_situation else 1
                num += m * s * delta[r.key]; den += m * s
        out.append(num / den if den else 0.0)
    out.sort()
    return out[int(.025 * draws)], out[int(.975 * draws) - 1]

for p in ("openai", "anthropic", "sail", "ollama"):
    path = Path(W) / "normalized" / f"{p}-csc.jsonl"
    raw = external.import_responses(path, inputs)
    ps = grade.explicit("csc", rows, raw, ["answer", "full"])
    full, ans = ps["full"], ps["answer"]
    lf = {r.key: grade.loss(full[r.key], r.counts) for r in rows}
    la = {r.key: grade.loss(ans[r.key], r.counts) for r in rows}
    delta = {k: lf[k] - la[k] for k in lf}
    i_loss = icc([[lf[r.key] for r in rows if r.views["full"]["situation"] == s] for s in by_ctx if len(by_ctx[s]) > 1])
    i_delta = icc([[delta[r.key] for r in rows if r.views["full"]["situation"] == s] for s in by_ctx if len(by_ctx[s]) > 1])
    w_only = boot(rows, delta, False)
    both = boot(rows, delta, True)
    print(f"{p}: full loss {fmean(lf.values()):.3f}, delta {fmean(delta.values()):+.3f}; ICC by situation loss {i_loss:.3f}, delta {i_delta:.3f}; "
          f"writer-only 95% [{w_only[0]:+.3f},{w_only[1]:+.3f}] width {w_only[1]-w_only[0]:.3f}; "
          f"writer+situation [{both[0]:+.3f},{both[1]:+.3f}] width {both[1]-both[0]:.3f}")
