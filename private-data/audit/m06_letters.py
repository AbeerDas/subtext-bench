"""M06 audit. Local letter route: forward-only vs reversed-only vs averaged loss, peakedness,
and a content-free position-bias forecaster swept over bias strength. Aggregates only."""
import json
import math
import sys
from pathlib import Path
from statistics import fmean

REPO = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
WORK = REPO.parent.parent / "work"
sys.path.insert(0, str(REPO))

import grade
import study_cases as sc
from local_probe import permutations

SRC = {"smoke": Path.home() / "Downloads/circa-data.tsv", "pairs": Path.home() / "Downloads/circa-data.tsv",
       "cei": WORK / "cei", "csc": Path.home() / "Downloads/data_part2.csv"}


def ent(p):
    return -sum(x * math.log(x) for x in p if x > 0) / math.log(len(p))


for task in ("smoke", "pairs", "cei", "csc"):
    rows = sc.cases(task, SRC[task])
    by = {r.key: r for r in rows}
    n = len(rows[0].options)
    print(f"== {task} rows={len(rows)} options={n}")
    for model in ("tiny", "mid"):
        recs = {}
        for line in (WORK / "logs" / f"{model}-{task}.jsonl").read_text().splitlines():
            o = json.loads(line)
            recs[o["id"]] = o["results"]
        fwd, rev, avg, top_f, top_a, ent_f, ent_a, fwd_pos = [], [], [], [], [], [], [], [0.0] * n
        for r in rows:
            left, right = recs[r.key]["full"]
            p, q = left["p"], right["p"]
            a = [(x + y) / 2 for x, y in zip(p, q)]
            fwd.append(grade.loss(p, r.counts))
            rev.append(grade.loss(q, r.counts))
            avg.append(grade.loss(a, r.counts))
            top_f.append(max(p)); top_a.append(max(a))
            ent_f.append(ent(p)); ent_a.append(ent(a))
            # forward letter distribution in prompt position order equals class order for identity order
            for k in range(n):
                fwd_pos[k] += p[k] / len(rows)
        # content-free: every row gets the model's mean forward letter-position distribution, averaged with its reversal
        cf = [(fwd_pos[k] + fwd_pos[n - 1 - k]) / 2 for k in range(n)]
        cf_loss = fmean(grade.loss(cf, r.counts) for r in rows)
        print(f"  {model}: loss fwd {fmean(fwd):.4f} rev {fmean(rev):.4f} avg {fmean(avg):.4f} | "
              f"mean top fwd {fmean(top_f):.3f} avg {fmean(top_a):.3f} | norm entropy fwd {fmean(ent_f):.3f} avg {fmean(ent_a):.3f} | "
              f"content-free position-only avg loss {cf_loss:.4f} (max share {max(cf):.3f})")
    # geometric position bias sweep, averaged with reversal, content-free
    out = []
    for ratio in (1.0, 0.9, 0.8, 0.7, 0.5, 0.3, 0.1):
        w = [ratio ** k for k in range(n)]
        s = sum(w)
        p = [x / s for x in w]
        cf = [(p[k] + p[n - 1 - k]) / 2 for k in range(n)]
        out.append(f"r={ratio}: {fmean(grade.loss(cf, r.counts) for r in rows):.4f} (A share {p[0]:.2f})")
    print("  geometric position bias, averaged:", "; ".join(out))
