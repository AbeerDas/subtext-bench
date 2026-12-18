"""Reviewer audit: references (uniform, oracle, human peer), trained word baseline on the
scored rows, polarity-collapsed reversal counts, entropy tracking. Prints aggregates only."""
import math
import sys
from collections import Counter
from pathlib import Path
from statistics import fmean

REPO = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
WORK = REPO.parent.parent / "work"
sys.path.insert(0, str(REPO))

import circa_baseline as cb
import external
import grade
import study_cases as sc
from public_circa import iter_circa

CIRCA = Path.home() / "Downloads/circa-data.tsv"
CSC = Path.home() / "Downloads/data_part2.csv"
CEI = WORK / "cei"
SRC = {"pairs": CIRCA, "contrast": CIRCA, "cei": CEI, "csc": CSC}
PROV = ("openai", "anthropic", "sail", "ollama")


def brier(p, counts):
    return grade.loss(p, counts)


def peer(counts):
    n = sum(counts)
    tot = 0.0
    for i, c in enumerate(counts):
        if not c:
            continue
        f = [(cc - (j == i)) / (n - 1) for j, cc in enumerate(counts)]
        tot += c * sum((f[j] - (j == i)) ** 2 for j in range(len(counts)))
    return tot / n


def ent(p):
    return -sum(x * math.log(x) for x in p if x > 0)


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
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den


rows_by = {t: sc.cases(t, SRC[t]) for t in SRC}
preds = {}
for t, rows in rows_by.items():
    jobs, _ = external.build_plan(t, SRC[t])
    views = rows[0].views
    for p in PROV:
        raw = external.import_responses(WORK / "normalized" / f"{p}-{t}.jsonl", jobs)
        preds[t, p] = grade.explicit(t, rows, raw, views)

print("== References per task (mean over rows) ==")
for t, rows in rows_by.items():
    k = len(rows[0].options)
    uni = fmean(brier([1 / k] * k, r.counts) for r in rows)
    oracle = fmean(brier([c / sum(r.counts) for c in r.counts], r.counts) for r in rows)
    hp = fmean(peer(r.counts) for r in rows)
    nv = Counter(sum(r.counts) for r in rows)
    print(f"{t:9s} k={k} votes/row={dict(nv)} uniform={uni:.3f} oracle(empirical)={oracle:.3f} "
          f"human_peer_LOO={hp:.3f}")
    for p in PROV:
        full = preds[t, p]["full"]
        sv = grade.score_view(rows, full)
        print(f"    {p:9s} full={sv['loss']:.3f} invalid={sv['invalid']}")

print("\n== Word baseline (leave-one-situation-out naive Bayes from circa_baseline) on scored Circa rows ==")
with CIRCA.open(encoding="utf-8-sig", newline="") as f:
    allrows = list(iter_circa(f))
examples = []
ids = []
for row, labels in allrows:
    votes = Counter(labels)
    examples.append(cb.Example(row["context"].strip(), cb.tokenize(row["question-X"]),
                               cb.tokenize(row["canquestion-X"]), cb.tokenize(row["answer-Y"]),
                               tuple(votes[c] for c in cb.CLASSES)))
    ids.append("circa-" + row["id"].strip())
idx = {cid: i for i, cid in enumerate(ids)}
nb = {}
for train, test in cb.folds(examples):
    for ex, pr in zip(test, cb.predict(train, test)):
        nb[id(ex)] = pr
nb_by_id = {cid: nb[id(examples[i])] for cid, i in idx.items()}
for t in ("pairs", "contrast"):
    rows = rows_by[t]
    res = {m: fmean(brier(nb_by_id[r.key][j], r.counts) for r in rows) for j, m in enumerate(cb.METHODS)}
    print(f"{t:9s} " + " ".join(f"{m}={v:.3f}" for m, v in res.items()))
    if t == "pairs":
        for p in PROV:
            ans = grade.score_view(rows, preds[t, p]["answer"])["loss"]
            qa = grade.score_view(rows, preds[t, p]["qa"])["loss"]
            full = grade.score_view(rows, preds[t, p]["full"])["loss"]
            print(f"    {p:9s} reply={ans:.3f} qa={qa:.3f} full={full:.3f}")
    # Paired comparison: model full vs word-both, bootstrap over pairs within setting
    for p in PROV:
        full = preds[t, p]["full"]
        delta = {r.key: grade.primary(r, full[r.key]) - brier(nb_by_id[r.key][3], r.counts) for r in rows}
        lo, hi = grade.bootstrap(rows, delta)
        print(f"    {p:9s} full minus word-both = {fmean(delta.values()):+.3f} [{lo:+.3f}, {hi:+.3f}]")
    if t == "pairs":
        for p in PROV:
            ans = preds[t, p]["answer"]
            delta = {r.key: grade.primary(r, ans[r.key]) - brier(nb_by_id[r.key][2], r.counts) for r in rows}
            lo, hi = grade.bootstrap(rows, delta)
            print(f"    {p:9s} reply-only minus word-answer = {fmean(delta.values()):+.3f} [{lo:+.3f}, {hi:+.3f}]")

print("\n== Contrast reversals: exact top label vs polarity (yes-side vs no-side) ==")
YES = {0, 2, 4}   # yes, probably yes, conditional yes
NO = {1, 3}       # no, probably no
rows = rows_by["contrast"]
units = grade.parts(rows, lambda r: r.unit)


def maj(r):
    return grade.top(list(r.counts)) if max(r.counts) > sum(r.counts) / 2 else None


def pol(p):
    y = sum(p[i] for i in YES)
    n = sum(p[i] for i in NO)
    return 0 if y > n else 1 if n > y else None


for p in PROV:
    full = preds["contrast", p]["full"]
    exact_rev = pol_rev = exact_stab = pol_stab = nrev = nstab = 0
    near = 0
    for unit in units.values():
        a, b = unit
        truth = [maj(a), maj(b)]
        fa, fb = full[a.key], full[b.key]
        flip = set(truth) == {0, 1}
        stable = truth[0] is not None and truth[0] == truth[1]
        if flip:
            nrev += 1
        if stable:
            nstab += 1
        if fa is None or fb is None:
            continue
        exact = [grade.top(fa), grade.top(fb)] == truth
        if flip:
            exact_rev += exact
            pr = [pol(fa), pol(fb)] == truth
            pol_rev += pr
            near += pr and not exact
        if stable and truth[0] in (0, 1):
            exact_stab += exact
            pol_stab += [pol(fa), pol(fb)] == truth
    print(f"{p:9s} reversals exact={exact_rev}/{nrev} polarity={pol_rev}/{nrev} "
          f"(gained by polarity {near}); stable yes/no exact={exact_stab} polarity={pol_stab} of {nstab} stable")

# Human: how often do the two screening-free held votes' majority (3 votes) agree with polarity? skip.

print("\n== Does forecast spread track reader disagreement? Spearman(model entropy, vote entropy), full view ==")
for t, rows in rows_by.items():
    he = [ent([c / sum(r.counts) for c in r.counts]) for r in rows]
    out = []
    for p in PROV:
        full = preds[t, p]["full"]
        pairs = [(ent(full[r.key]), h) for r, h in zip(rows, he) if full[r.key] is not None]
        out.append(f"{p}={spearman([x for x, _ in pairs], [y for _, y in pairs]):+.2f}")
    print(f"{t:9s} " + " ".join(out))
