"""Word baseline for CSC trained on other writers (8 writer folds). Aggregates only."""
import hashlib
import math
import re
import sys
from collections import defaultdict
from pathlib import Path
from statistics import fmean

REPO = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
WORK = REPO.parent.parent / "work"
sys.path.insert(0, str(REPO))
import external
import grade
import public_csc as csc
import study_cases as sc

CSC = Path.home() / "Downloads/data_part2.csv"
with CSC.open(encoding="utf-8-sig", newline="") as f:
    resp, _ = csc.read_groups(f)
rows = sc.cases("csc", CSC)
lookup = {sc.stamp([r.writer, r.context_id]): r for r in resp}


def tok(s):
    return re.findall(r"\w+", s.casefold())


def fold(w):
    return hashlib.sha256(w.encode()).digest()[0] % 8


def fit(train, field):
    counts = defaultdict(lambda: [0.0, 0.0])
    totals = [0.0, 0.0]
    mass = [1.0, 1.0]
    for r in train:
        share = (r.high / 4, 1 - r.high / 4)
        words = field(r)
        for i in (0, 1):
            mass[i] += share[i]
            totals[i] += len(words) * share[i]
            for w in words:
                counts[w][i] += share[i]
    V = len(counts)
    logp = {w: tuple(math.log((1 + c) / (V + t)) for c, t in zip(v, totals)) for w, v in counts.items()}
    prior = [math.log(m / sum(mass)) for m in mass]
    return prior, logp


def predict(model, words):
    prior, logp = model
    s = list(prior)
    for w in words:
        if w in logp:
            s = [a + b for a, b in zip(s, logp[w])]
    m = max(s)
    e = [math.exp(x - m) for x in s]
    return [x / sum(e) for x in e]


fields = {"reply": lambda r: tok(r.reply), "full": lambda r: tok(r.role) + tok(r.context) + tok(r.reply)}
out = {}
for name, field in fields.items():
    losses, prior_losses = [], []
    for k in range(8):
        train = [r for r in resp if fold(r.writer) != k]
        model = fit(train, field)
        pm = model[0]
        for row in rows:
            r = lookup[row.key]
            if fold(r.writer) != k:
                continue
            losses.append(grade.loss(predict(model, field(r)), row.counts))
            pr = [math.exp(x) for x in pm]
            prior_losses.append(grade.loss([x / sum(pr) for x in pr], row.counts))
    out[name] = fmean(losses)
    out["prior"] = fmean(prior_losses)
print("CSC word model (other writers):", {k: round(v, 3) for k, v in out.items()})
jobs, _ = external.build_plan("csc", CSC)
for p in ("openai", "anthropic", "sail", "ollama"):
    raw = external.import_responses(WORK / "normalized" / f"{p}-csc.jsonl", jobs)
    ps = grade.explicit("csc", rows, raw, rows[0].views)
    print(p, "reply", round(grade.score_view(rows, ps["answer"])["loss"], 3), "full", round(grade.score_view(rows, ps["full"])["loss"], 3))
