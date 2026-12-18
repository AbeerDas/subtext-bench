"""Aggregate-only sampling audit of the Circa primary pairs and contrast challenge."""
import sys
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
import os
from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from statistics import fmean, median

import circa_pairs as cp
import circa_task as ct
import contrast as cx
from circa_baseline import tokenize
from public_circa import iter_circa, LABELS

TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
ORDER = ct.ORDER
YESNO = {"yes", "yeah", "yep", "yup", "no", "nope", "nah"}
NEG = {"not", "never", "dislike", "hate", "against", "avoid", "t"}  # 't' catches don't/isn't after \w+ split

with open(TSV, encoding="utf-8-sig", newline="") as f:
    rows, panels = zip(*iter_circa(f))
rows, panels = list(rows), list(panels)
ids = [r["id"].strip() for r in rows]
pos = {cid: i for i, cid in enumerate(ids)}


def stats(idx, label):
    toks = [tokenize(rows[i]["answer-Y"]) for i in idx]
    five = [i for i in idx if len(panels[i]) == 5]
    unan = sum(len(set(panels[i])) == 1 for i in idx)
    explicit = sum(bool(set(t) & YESNO) for t in toks)
    first = sum(bool(t) and t[0] in YESNO for t in toks)
    c = Counter(v for i in idx for v in panels[i])
    tot = sum(c.values())
    print(f"{label}: n={len(idx)} median_answer_tokens={median(len(t) for t in toks)} "
          f"mean={fmean(len(t) for t in toks):.2f} explicit_yesno_token={explicit/len(idx):.1%} "
          f"starts_with_yesno={first/len(idx):.1%} unanimous={unan/len(idx):.1%} five_votes={len(five)/len(idx):.1%} "
          f"vote_share_yes={c['Yes']/tot:.1%} no={c['No']/tot:.1%}")


print("== Whole release vs primary pairs ==")
stats(range(len(rows)), "All Circa")
items = ct.load_items(TSV, "pairs")
pair_idx = [pos[x.case_id.removeprefix("circa-")] for x in items]
stats(pair_idx, "Primary pairs (200)")

# Identical vote vectors: observed vs random re-pairing within setting
counts = {i: tuple(panels[i].count(l) for l in ORDER) for i in pair_idx}
pairs = [(pair_idx[k], pair_idx[k + 1]) for k in range(0, 200, 2)]
obs_ident = sum(counts[a] == counts[b] for a, b in pairs)
obs_ident_unan = sum(counts[a] == counts[b] and len(set(panels[a])) == 1 for a, b in pairs)
by_setting = defaultdict(list)
for a, b in pairs:
    by_setting[rows[a]["context"]].append((a, b))
rng = Random(7)
sims = []
for _ in range(2000):
    n = 0
    for s, ps in by_setting.items():
        lefts = [a for a, _ in ps]
        rights = [b for _, b in ps]
        rng.shuffle(rights)
        n += sum(counts[a] == counts[b] for a, b in zip(lefts, rights))
    sims.append(n)
sims.sort()
print(f"Identical vote count vectors: observed {obs_ident}/100 (of which unanimous {obs_ident_unan}); "
      f"random re-pairing within setting mean {fmean(sims):.1f}, 99th pct {sims[int(.99*len(sims))]}")

# Majority-of-5 by pair
def maj(i, need):
    c = Counter(panels[i]); l, n = c.most_common(1)[0]
    return l if n >= need else None
same = sum(maj(a, 3) is not None and maj(a, 3) == maj(b, 3) for a, b in pairs)
print(f"Same strict majority in pair: {same}/100")
# Near duplicate questions across different pairs (token Jaccard)
def jac(x, y):
    x, y = set(x), set(y)
    return len(x & y) / len(x | y) if x | y else 0
comp = cp.components(rows)
qs = [(i, tokenize(rows[i]["question-X"])) for i in pair_idx]
near = sum(1 for (i, a), (j, b) in combinations(qs, 2) if comp[i] != comp[j] and jac(a, b) >= 0.8)
near7 = sum(1 for (i, a), (j, b) in combinations(qs, 2) if comp[i] != comp[j] and jac(a, b) >= 0.6)
print(f"Question pairs across different components with Jaccard>=.8: {near}, >=.6: {near7}")

# Exact duplicate full texts elsewhere in Circa
key = lambda i: (rows[i]["context"], tokenize(rows[i]["question-X"]), tokenize(rows[i]["answer-Y"]))
dup = Counter(key(i) for i in range(len(rows)))
print(f"Release rows whose normalized (setting, question, answer) recurs: {sum(n for n in dup.values() if n > 1)} "
      f"in {sum(1 for n in dup.values() if n > 1)} groups")
print(f"Primary rows with a duplicate elsewhere: {sum(dup[key(i)] > 1 for i in pair_idx)}")

print("\n== Contrast challenge ==")
excluded = {x.case_id.removeprefix("circa-") for split in ("smoke", "pairs") for x in ct.load_items(TSV, split)}
sel = cx.select(rows, panels, excluded)
shifts = [(i, j) for g, i, j in sel if g == "shift"]
ctrls = [(i, j) for g, i, j in sel if g == "stable"]
print(f"Selected shifts {len(shifts)}, controls {len(ctrls)}")

# Count raw candidates with and without exclusions/reuse limits
def raw_candidates(block):
    answers = [tokenize(r["answer-Y"]) for r in rows]
    sh = ct_ = 0
    for (setting, _), indices in cp.pool(rows).items():
        for i, j in combinations(sorted(indices, key=ids.__getitem__), 2):
            if comp[i] == comp[j] or not answers[i]:
                continue
            if block and (ids[i] in excluded or ids[j] in excluded):
                continue
            l, r = cx.screen(ids[i], panels[i]), cx.screen(ids[j], panels[j])
            if l is None or r is None:
                continue
            if l != r:
                sh += 1
            else:
                ct_ += 1
    return sh, ct_
print("Raw shift/control candidates before reuse limits (no exclusion):", raw_candidates(False))
print("Raw shift/control candidates excluding development and primary rows only:", raw_candidates(True))

def held(i):
    order = cx.vote_order(ids[i])
    return [panels[i][k] for k in order[2:]]
def screenlab(i):
    return cx.screen(ids[i], panels[i])
def hmaj(i):
    c = Counter(held(i)); l, n = c.most_common(1)[0]
    return l if n >= 2 else None

conf = [(i, j) for i, j in shifts if {hmaj(i), hmaj(j)} == {"Yes", "No"}]
stab = [(i, j) for i, j in ctrls if hmaj(i) is not None and hmaj(i) == hmaj(j)]
print(f"Confirmed reversals {len(conf)}/50, stable controls {len(stab)}/50")
ctrl_kind = Counter(screenlab(i) for i, j in ctrls)
stab_kind = Counter(hmaj(i) for i, j in stab)
print(f"Control screening label: {dict(ctrl_kind)}; confirmed stable held-out majority: {dict(stab_kind)}")
strength = Counter(max(Counter(held(i)).values()) for p in conf for i in p)
strength_c = Counter(max(Counter(held(i)).values()) for p in stab for i in p)
print(f"Held-out majority strength (3=unanimous of 3) in confirmed reversal rows: {dict(strength)}; controls: {dict(strength_c)}")

# Baselines on the both-correct counts
always_yes_ctrl = sum(hmaj(i) == "Yes" and hmaj(j) == "Yes" for i, j in stab)
always_no_ctrl = sum(hmaj(i) == "No" and hmaj(j) == "No" for i, j in stab)
print(f"A forecaster always topping Yes: reversals 0/{len(conf)}, controls {always_yes_ctrl}/{len(stab)}; "
      f"always No: controls {always_no_ctrl}/{len(stab)}")
# Screening votes as a forecaster (the two discarded votes)
scr_rev = sum(screenlab(i) == hmaj(i) and screenlab(j) == hmaj(j) for i, j in conf)
scr_ctrl = sum(screenlab(i) == hmaj(i) and screenlab(j) == hmaj(j) for i, j in stab)
print(f"Two screening votes as forecaster: reversals {scr_rev}/{len(conf)}, controls {scr_ctrl}/{len(stab)}")

# Settings spread
sc = Counter(rows[i]["context"] for i, j in shifts)
cc = Counter(rows[i]["context"] for i, j in conf)
print(f"Shift settings: {len(sc)} distinct, per-setting counts sorted {sorted(sc.values(), reverse=True)}")
print(f"Confirmed reversal settings sorted {sorted(cc.values(), reverse=True)}")

# Answer lengths and polarity cues
alen = lambda ps: fmean(len(tokenize(rows[i]["answer-Y"])) for i, _ in ps)
print(f"Mean answer tokens: shifts {alen(shifts):.2f}, controls {alen(ctrls):.2f}")
def neg(i):
    t = set(tokenize(rows[i]["question-X"]))
    return bool(t & NEG)
pol_sh = sum(neg(i) != neg(j) for i, j in conf)
pol_ct = sum(neg(i) != neg(j) for i, j in stab)
print(f"Pairs where exactly one question has a negation/aversion word: reversals {pol_sh}/{len(conf)}, controls {pol_ct}/{len(stab)}")
# Shared tokens between the two questions
ov = lambda ps: fmean(jac(tokenize(rows[i]["question-X"]), tokenize(rows[j]["question-X"])) for i, j in ps)
print(f"Mean question-question token Jaccard within pair: reversals {ov(conf):.2f}, controls {ov(stab):.2f}")
# Unanimity of all five votes in challenge rows
u5 = lambda ps: sum(len(set(panels[i])) == 1 for p in ps for i in p) / (2 * len(ps))
print(f"All-five-unanimous rows: reversals {u5(conf):.1%}, controls {u5(stab):.1%}")

# Positional structure of votes in the release
pos_yes = [Counter() for _ in range(5)]
for p in panels:
    if len(p) == 5:
        for k, v in enumerate(p):
            pos_yes[k][v] += 1
print("Per-position Yes share across five-vote rows:",
      [f"{c['Yes']/sum(c.values()):.3f}" for c in pos_yes],
      "Unsure share:", [f"{c['Unsure']/sum(c.values()):.4f}" for c in pos_yes],
      "Other share:", [f"{c['Other']/sum(c.values()):.4f}" for c in pos_yes])
# Are vote strings sorted?
sorted_like = sum(1 for p in panels if len(p) == 5 and p == sorted(p))
print(f"Five-vote rows whose votes are already in sorted order: {sorted_like}/{sum(len(p)==5 for p in panels)}")
