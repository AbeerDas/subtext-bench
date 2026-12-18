"""Skeptic check of M08. Aggregates only."""
import os, csv
from collections import defaultdict, Counter
from pathlib import Path
from statistics import fmean
from random import Random
import grade, external
from forecast_task import plan
from study_cases import cases

CSC = os.path.expanduser("~/Downloads/data_part2.csv")
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
rows = cases("csc", CSC)
NAMES = dict(openai='GPT-4.1 mini', anthropic='Haiku', sail='DeepSeek', ollama='Gemma')
def p2(x): return [x, 1 - x]
sit_of = {r.key: r.views['full']['situation'] for r in rows}
units = grade.parts(rows, lambda r: r.unit)
tot = sum(r.counts[0] for r in rows); n = 4 * len(rows)
mix = {}
for u, block in units.items():
    s = tot - sum(r.counts[0] for r in block); m = n - 4 * len(block)
    for r in block: mix[r.key] = p2(s / m)
def sitk(k):
    out = {}
    for r in rows:
        same = [x for x in rows if sit_of[x.key] == sit_of[r.key] and x.unit != r.unit]
        s = sum(x.counts[0] / 4 for x in same)
        out[r.key] = p2((s + k * mix[r.key][0]) / (len(same) + k))
    return out
L = lambda ps: {r.key: grade.primary(r, ps[r.key]) for r in rows}
# situation sizes
ns = Counter(sit_of.values())
print("situations", len(ns), "replies per situation min/median/max", min(ns.values()), sorted(ns.values())[len(ns)//2], max(ns.values()))
others = [sum(1 for x in rows if sit_of[x.key]==sit_of[r.key] and x.unit!=r.unit) for r in rows]
print("other-writer replies per row min/median/max", min(others), sorted(others)[128], max(others))
# roles per situation text
roles = defaultdict(set)
for r in rows: roles[sit_of[r.key]].add(r.group)
print("situation texts used under both relationships", sum(len(v)==2 for v in roles.values()))
# model preds
preds = {}
for prov in NAMES:
    inputs = plan("csc", rows, ["answer", "full"])
    raw = external.import_responses(W / "normalized" / f"{prov}-csc.jsonl", inputs)
    preds[prov] = grade.explicit("csc", rows, raw, ["answer", "full"])
    nn = sum(preds[prov]['full'][r.key] is None for r in rows) + sum(preds[prov]['answer'][r.key] is None for r in rows)
    print(prov, "missing preds", nn)
# shrink sensitivity
print("\nshrink k sensitivity: reference Brier, then model gap point estimates")
for k in (0, 1, 2, 4, 8, 16, 32, 1e9):
    ref = L(sitk(k)); line = f" k={k:>5}: ref {fmean(ref.values()):.4f} |"
    for prov in NAMES:
        g = L(preds[prov]['full']); line += f" {NAMES[prov]} {fmean(g[x]-ref[x] for x in g):+.4f}"
    print(line)
# situation-cluster bootstrap vs writer-block bootstrap
def clusterboot(delta, key, draws=10000):
    cl = defaultdict(list)
    for r in rows: cl[key(r)].append(delta[r.key])
    v = list(cl.values()); rng = Random(7); out = []
    for _ in range(draws):
        pick = rng.choices(v, k=len(v)); out.append(sum(sum(x) for x in pick) / sum(len(x) for x in pick))
    out.sort(); return out[int(draws*.025)], out[int(draws*.975)-1]
ref4 = L(sitk(4)); refmix = L(mix); refeven = {r.key: 0.5 for r in rows}
print("\nfull view gaps: [writer-block bootstrap (task's)] vs [situation-cluster bootstrap]")
for prov in NAMES:
    g = L(preds[prov]['full'])
    for nm, ref in (("sit4", ref4), ("mix", refmix), ("even", refeven)):
        d = {x: g[x] - ref[x] for x in g}
        wb = grade.bootstrap(rows, d); cb = clusterboot(d, lambda r: sit_of[r.key])
        print(f" {NAMES[prov]:12s} vs {nm:4s} {fmean(d.values()):+.4f} writer [{wb[0]:+.3f},{wb[1]:+.3f}] situation [{cb[0]:+.3f},{cb[1]:+.3f}]")
print("\nanswer (reply-only) view: Brier and gaps")
for prov in NAMES:
    g = L(preds[prov]['answer'])
    s = f" {NAMES[prov]:12s} reply-only {fmean(g.values()):.4f}"
    for nm, ref in (("mix", refmix), ("even", refeven), ("sit4", ref4)):
        d = {x: g[x] - ref[x] for x in g}; wb = grade.bootstrap(rows, d)
        s += f" | vs {nm} {fmean(d.values()):+.4f} [{wb[0]:+.3f},{wb[1]:+.3f}]"
    print(s)
# situation-only model scores can't be computed (no such view). Reference blended: does reply-only model add to situation rate?
print("\nblend 50/50 of situation rate (k=4) and model reply-only forecast")
for prov in NAMES:
    b = {r.key: p2(.5*sitk(4)[r.key][0] + .5*preds[prov]['answer'][r.key][0]) for r in rows} if False else None
s4 = sitk(4)
for prov in NAMES:
    a = preds[prov]['answer']
    for w in (.25, .5):
        b = {r.key: p2((1-w)*s4[r.key][0] + w*a[r.key][0]) for r in rows}
        g = L(b); d = {x: g[x]-ref4[x] for x in g}; wb = grade.bootstrap(rows, d)
        print(f" {NAMES[prov]:12s} w={w}: {fmean(g.values()):.4f} gap vs sit4 {fmean(d.values()):+.4f} [{wb[0]:+.3f},{wb[1]:+.3f}]")
# overcall/miss human reference without selection on the same votes: leave-one-observer-out
lo_ov, hi_ms = [], []
for r in rows:
    votes = [1]*r.counts[0] + [0]*r.counts[1]
    for j in range(4):
        o = votes[:j] + votes[j+1:]; mean3 = sum(o)/3
        # rows selected by the other three: at most 0 of 3 sarcastic -> low; 3 of 3 -> high
        if sum(o) == 0: lo_ov.append(votes[j])
        if sum(o) == 3: hi_ms.append(1 - votes[j])
print(f"\nheld-out reader: P(sarcastic | other three all said no) {100*fmean(lo_ov):.1f}% n={len(lo_ov)}; P(not | other three all said yes) {100*fmean(hi_ms):.1f}% n={len(hi_ms)}")
lo = [r for r in rows if r.counts[0] <= 1]; hi = [r for r in rows if r.counts[0] >= 3]
print("low rows", len(lo), "high rows", len(hi), "ties", sum(r.counts[0]==2 for r in rows))
print("overall sarcasm vote share %.3f" % (tot/n))
