"""Text-blind and lexical baselines for CEI on the same rows the run file uses. Aggregates only."""
import json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean

W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
sys.path.insert(0, str(W / "validity"))
import cei_audit as ca  # noqa: E402

rows = ca.read_items(W / "cei")
key = {r.key: ca.sha(r.prompt("full")) for r in rows}
K = 8
U = ca.UNIFORM

def load(path):
    out = {}
    for line in path.read_text().splitlines():
        d = json.loads(line)
        if "status" in d and d["status"] != 200:
            continue
        out[d["hash"]] = ca.parse(d["text"])[0]
    return out

F = {p: load(W / "normalized" / f"{p}-cei.jsonl") for p in ("openai", "anthropic", "sail", "ollama")}
for p in ("astra", "opus"):
    F[p] = load(W / "round2" / f"{p}-cei.jsonl")
full_hashes = {key[r.key] for r in rows}
F = {p: {h: v for h, v in f.items() if h in full_hashes} for p, f in F.items()}
shared = [r for r in rows if all(F[p].get(key[r.key]) is not None for p in F)]
print("rows", len(rows), "shared", len(shared))

def share_top(p, r):
    top = [i for i in range(K) if p[i] == max(p)]
    return fmean(r.votes.count(i) / 3 for i in top)

def report(name, preds, sets=(("all300", rows), ("shared290", shared))):
    out = []
    for label, rs in sets:
        b = fmean(ca.brier(preds[r.key], r) for r in rs)
        s = fmean(share_top(preds[r.key], r) for r in rs)
        out.append(f"{label} Brier {b:.4f} fav-share {100*s:.1f}%")
    print(f"{name:42s}", " | ".join(out))

def norm(c):
    t = sum(c)
    return tuple(x / t for x in c)

tot = [sum(r.votes.count(i) for r in rows) for i in range(K)]
print("pooled vote shares", [round(x / sum(tot), 3) for x in tot])
by_kind = defaultdict(list)
for r in rows:
    by_kind[r.kind].append(r)
for k, rs in by_kind.items():
    c = [sum(r.votes.count(i) for r in rs) for i in range(K)]
    print("  subtype", k[:12], "top label share", round(max(c) / sum(c), 3), "label", ca.LABELS[c.index(max(c))])

# 1. pooled leave-one-scenario-out usual mix (pilot.json definition)
pooled = {r.key: norm([tot[i] - r.votes.count(i) for i in range(K)]) for r in rows}
report("usual mix, pooled, leave one scenario out", pooled)
# 2. per-subtype leave-one-scenario-out usual mix
kc = {k: [sum(r.votes.count(i) for r in rs) for i in range(K)] for k, rs in by_kind.items()}
sub = {r.key: norm([kc[r.kind][i] - r.votes.count(i) + 0 for i in range(K)]) for r in rows}
# add-half smoothing so no zero
sub_s = {r.key: norm([kc[r.kind][i] - r.votes.count(i) + .5 for i in range(K)]) for r in rows}
report("usual mix, same subtype, leave one out", sub)
report("usual mix, same subtype, +0.5 smoothing", sub_s)
# 3. leave-one-subtype-out usual mix (run-file prior_from_other_subtypes)
other = {r.key: norm([tot[i] - kc[r.kind][i] for i in range(K)]) for r in rows}
report("usual mix, other four subtypes", other)
report("even split", {r.key: U for r in rows})
# 4. one-hot on adjudicated label (majority oracle) and in-sample floor
report("one-hot on adjudicated label (oracle)", {r.key: tuple(float(i == r.gold) for i in range(K)) for r in rows})
report("own three votes (in-sample floor)", {r.key: tuple(r.votes.count(i) / 3 for i in range(K)) for r in rows})
# 5. human two-vote blended, 300 vs 290 rows, and with the blend toward the subtype mix
def human(rs, w, base):
    tot_l = []
    for r in rs:
        for j in range(3):
            others = [v for t, v in enumerate(r.votes) if t != j]
            p = [w * others.count(i) / 2 + (1 - w) * base(r)[i] for i in range(K)]
            tot_l.append(sum((p[i] - (i == r.votes[j])) ** 2 for i in range(K)))
    return fmean(tot_l)
print("human two votes half+half uniform: all300 %.4f shared290 %.4f" % (human(rows, .5, lambda r: U), human(shared, .5, lambda r: U)))
best = min((human(rows, w / 100, lambda r: U), w) for w in range(0, 101, 5))
print("human two votes best uniform blend weight (in-sample) %.4f at w=%.2f" % (best[0], best[1] / 100))

# 6. favourite for the six models on shared rows, own valid rows
for p, f in F.items():
    valid = [r for r in rows if f.get(key[r.key]) is not None]
    print(f"  model {p:9s} fav-share shared290 {100*fmean(share_top(f[key[r.key]], r) for r in shared):.1f}%  own-valid {len(valid)} {100*fmean(share_top(f[key[r.key]], r) for r in valid):.1f}%")

# 7. lexical naive Bayes, soft labels, add-one smoothing, two CV schemes
def toks(r, view):
    return re.findall(r"\w+", " ".join(r.views[view].values()).casefold())

def nb_fit(train, view):
    cnt = defaultdict(lambda: [0.0] * K); totals = [0.0] * K; prior = [1.0] * K
    for r in train:
        w = toks(r, view)
        for i in range(K):
            s = r.votes.count(i) / 3
            prior[i] += s
            totals[i] += len(w) * s
            for t in w:
                cnt[t][i] += s
    V = len(cnt)
    lp = [math.log(x / sum(prior)) for x in prior]
    ll = {t: [math.log((1 + c[i]) / (V + totals[i])) for i in range(K)] for t, c in cnt.items()}
    return lp, ll

def nb_pred(model, r, view, temp=1.0):
    lp, ll = model
    s = lp[:]
    for t in toks(r, view):
        if t in ll:
            for i in range(K):
                s[i] += ll[t][i]
    m = max(s); e = [math.exp((x - m) / temp) for x in s]
    return norm(e)

def cv(scheme, view, temp=1.0):
    out = {}
    if scheme == "loso":  # leave one subtype out
        for k, rs in by_kind.items():
            model = nb_fit([r for r in rows if r.kind != k], view)
            for r in rs:
                out[r.key] = nb_pred(model, r, view, temp)
    else:  # leave one scenario out, 10-fold within each subtype for speed
        for k, rs in by_kind.items():
            for fold in range(10):
                test = rs[fold::10]
                tk = {r.key for r in test}
                model = nb_fit([r for r in rows if r.key not in tk], view)
                for r in test:
                    out[r.key] = nb_pred(model, r, view, temp)
    return out

for view in ("answer", "full"):
    for scheme in ("10fold", "loso"):
        raw = cv(scheme, view)
        report(f"word-count NB {view} {scheme}", raw)
        # cross-fit shrink toward uniform by subtype, like the run file's softening
        shr = {}
        for k in by_kind:
            tr = [(r, raw[r.key]) for r in rows if r.kind != k]
            w = ca.fit(tr, U)
            for r in by_kind[k]:
                shr[r.key] = tuple(y + w * (x - y) for x, y in zip(raw[r.key], U))
        report(f"  same, softened toward even (crossfit)", shr)
