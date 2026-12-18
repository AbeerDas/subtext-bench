"""Reviewer audit part 2. Aggregates only."""
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean, median

REPO = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
WORK = REPO.parent.parent / "work"
sys.path.insert(0, str(REPO))

import circa_baseline as cb
import external
import grade
import public_csc as csc
import study_cases as sc
from public_circa import iter_circa

CIRCA = Path.home() / "Downloads/circa-data.tsv"
CSC = Path.home() / "Downloads/data_part2.csv"
CEI = WORK / "cei"
SRC = {"pairs": CIRCA, "contrast": CIRCA, "cei": CEI, "csc": CSC}
PROV = ("openai", "anthropic", "sail", "ollama")
rows_by = {t: sc.cases(t, SRC[t]) for t in SRC}
preds = {}
for t, rows in rows_by.items():
    jobs, _ = external.build_plan(t, SRC[t])
    for p in PROV:
        raw = external.import_responses(WORK / "normalized" / f"{p}-{t}.jsonl", jobs)
        preds[t, p] = grade.explicit(t, rows, raw, rows[0].views)

# 1. Contrast stable controls by screening group, exact vs polarity
YES, NO = {0, 2, 4}, {1, 3}
def pol(p):
    y, n = sum(p[i] for i in YES), sum(p[i] for i in NO)
    return 0 if y > n else 1 if n > y else None
def maj(r):
    return grade.top(list(r.counts)) if max(r.counts) > sum(r.counts) / 2 else None
print("== Contrast by screening group ==")
rows = rows_by["contrast"]
for p in PROV:
    full = preds["contrast", p]["full"]
    out = {}
    for g, block in grade.parts(rows, lambda r: r.group).items():
        ex = po = n = 0
        for unit in grade.parts(block, lambda r: r.unit).values():
            a, b = unit
            truth = [maj(a), maj(b)]
            ok = (set(truth) == {0, 1}) if g == "shift" else (truth[0] is not None and truth[0] == truth[1])
            if not ok:
                continue
            n += 1
            fa, fb = full[a.key], full[b.key]
            if fa is None or fb is None:
                continue
            ex += [grade.top(fa), grade.top(fb)] == truth
            po += [pol(fa), pol(fb)] == [0 if t in YES else 1 if t in NO else None for t in truth]
        out[g] = f"exact {ex}/{n} polarity {po}/{n}"
    print(p, out)
# Human label granularity in held-out votes of confirmed rows
lab = Counter()
for r in rows:
    for i, c in enumerate(r.counts):
        lab[i] += c
tot = sum(lab.values())
print("contrast held votes share yes/no/prob-yes/prob-no:",
      [round(lab[i] / tot, 3) for i in (0, 1, 2, 3)])
for p in PROV:
    full = preds["contrast", p]["full"]
    tops = Counter(grade.top(full[r.key]) for r in rows if full[r.key] is not None)
    print(f"  {p} top-choice share yes/no/prob-yes/prob-no/tie:",
          [round(tops[i] / 200, 3) for i in (0, 1, 2, 3)], round(tops[None] / 200, 3))

# 2. Pairs: mass on middle/unsure/other (5,6,7) by view vs human share
print("\n== Pairs: mean probability on In the middle + Unsure + Other ==")
rows = rows_by["pairs"]
hum = fmean(sum(r.counts[i] for i in (5, 6, 7)) / sum(r.counts) for r in rows)
print(f"human vote share {hum:.3f}")
for p in PROV:
    s = []
    for v in ("answer", "qa", "full"):
        ps = [preds["pairs", p][v][r.key] for r in rows if preds["pairs", p][v][r.key] is not None]
        s.append(f"{v}={fmean(sum(x[i] for i in (5, 6, 7)) for x in ps):.3f}")
    print(f"  {p:9s}", " ".join(s))
# Per-label calibration, full view
print("\n== Pairs full: mean forecast per label vs human share (yes,no,pyes,pno,cond,mid,unsure,other) ==")
print("human", [round(fmean(r.counts[i] / sum(r.counts) for r in rows), 3) for i in range(8)])
for p in PROV:
    ps = [preds["pairs", p]["full"][r.key] for r in rows]
    print(f"{p:9s}", [round(fmean(x[i] for x in ps), 3) for i in range(8)])
print("word-answer NB on same rows computed in reviewer1")

# 3. CEI: top prob on unanimous vs 3-way rows
print("\n== CEI: mean top forecast probability and entropy by reader agreement ==")
rows = rows_by["cei"]
def kind(r):
    m = max(r.counts)
    return {3: "unanimous", 2: "two-one", 1: "three-way"}[m]
print("rows", Counter(kind(r) for r in rows))
for p in PROV:
    full = preds["cei", p]["full"]
    d = defaultdict(list)
    for r in rows:
        if full[r.key] is not None:
            d[kind(r)].append(max(full[r.key]))
    print(f"{p:9s}", {k: round(fmean(v), 3) for k, v in d.items()})
for name in ("astra", "opus"):
    path = WORK / "round2" / f"{name}-cei.jsonl"
    print(name, "round2 file exists", path.exists())

# 4. Stock distributions on CEI
print("\n== CEI: distinct forecast vectors and share covered by the 5 most common ==")
for p in PROV:
    full = preds["cei", p]["full"]
    vecs = Counter(tuple(round(x * 100) for x in full[r.key]) for r in rows if full[r.key] is not None)
    n = sum(vecs.values())
    top5 = sum(c for _, c in vecs.most_common(5))
    mult5 = fmean(all(v % 5 == 0 for v in vec) for vec in vecs.elements())
    print(f"{p:9s} distinct={len(vecs)}/{n} top5_share={top5 / n:.2f} all_multiples_of_5={mult5:.2f}")

# 5. CSC: does P(sarcastic) track the full scale and the writer's intent?
def spearman(a, b):
    def rank(v):
        order = sorted(range(len(v)), key=v.__getitem__)
        r = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2
            i = j + 1
        return r
    ra, rb = rank(a), rank(b)
    ma, mb = fmean(ra), fmean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    return num / math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
with CSC.open(encoding="utf-8-sig", newline="") as f:
    resp, _ = csc.read_groups(f)
lookup = {sc.stamp([r.writer, r.context_id]): r for r in resp}
rows = rows_by["csc"]
obs_mean = [fmean(lookup[r.key].observers) for r in rows]
writer = [lookup[r.key].score for r in rows]
print("\n== CSC: Spearman of model P(sarcastic) with mean observer rating and writer self-rating ==")
for p in PROV:
    full = preds["csc", p]["full"]
    py = [full[r.key][0] for r in rows]
    print(f"{p:9s} observer_mean={spearman(py, obs_mean):+.2f} writer={spearman(py, writer):+.2f}")
print(f"observer_mean vs writer {spearman(obs_mean, writer):+.2f}")
# Threshold sensitivity: share of observer votes high at >=3, >=4, >=5
allobs = [s for r in rows for s in lookup[r.key].observers]
for th in (3, 4, 5):
    print(f"observer share >= {th}: {fmean(s >= th for s in allobs):.3f}")
for p in PROV:
    full = preds["csc", p]["full"]
    print(f"  {p} mean P(yes) {fmean(full[r.key][0] for r in rows):.3f}")
for th in (3, 4, 5):
    out = []
    for p in PROV:
        full = preds["csc", p]["full"]
        L = fmean(grade.loss(full[r.key], (sum(s >= th for s in lookup[r.key].observers),
                                         4 - sum(s >= th for s in lookup[r.key].observers))) for r in rows)
        out.append(f"{p}={L:.3f}")
    print(f"loss if threshold were >= {th}: ", " ".join(out))

# 6. Representativeness of the 200 pairs vs all Circa
print("\n== Pairs vs all Circa ==")
with CIRCA.open(encoding="utf-8-sig", newline="") as f:
    allrows = list(iter_circa(f))
alltok = [len(cb.tokenize(r["answer-Y"])) for r, _ in allrows]
pairtok = [len(cb.tokenize(r.views["full"]["Y"])) for r in rows_by["pairs"]]
ctok = [len(cb.tokenize(r.views["full"]["Y"])) for r in rows_by["contrast"]]
print(f"reply tokens median all={median(alltok)} pairs={median(pairtok)} contrast={median(ctok)}; "
      f"mean all={fmean(alltok):.1f} pairs={fmean(pairtok):.1f} contrast={fmean(ctok):.1f}")
from public_circa import peer_loss
print(f"peer LOO all Circa={fmean(peer_loss(v) for _, v in allrows):.3f}")
uni_all = fmean(grade.loss([1 / 8] * 8, tuple(Counter(v)[c] for c in cb.CLASSES)) for _, v in allrows)
print(f"uniform all Circa={uni_all:.3f}")
yesno = Counter()
for _, v in allrows:
    for x in v:
        yesno[x] += 1
print("all Circa vote share yes/no:", round(yesno["Yes"] / sum(yesno.values()), 3), round(yesno["No"] / sum(yesno.values()), 3))
ph = Counter()
for r in rows_by["pairs"]:
    for i, c in enumerate(r.counts):
        ph[i] += c
print("pairs vote share yes/no:", round(ph[0] / sum(ph.values()), 3), round(ph[1] / sum(ph.values()), 3))

# 7. CEI repetition
rows = rows_by["cei"]
utt = Counter(r.views["full"]["utterance"].strip().casefold() for r in rows)
sit = Counter(r.views["full"]["situation"].strip().casefold() for r in rows)
print(f"\nCEI distinct utterances {len(utt)}/300, max repeat {max(utt.values())}; distinct situations {len(sit)}/300")
