"""M12 skeptic check. Splits each model's shuffle gain into sharpness and direction.
Loss = (1-1/K) + C - 2A, with C = mean ||p-u||^2 and A = mean <p-u, v-u>.
Shuffle keeps C and swaps A for A_shuf, so gain = 2(A - A_shuf).
Scaling every forecast's lean by s multiplies the gain by s, so a scale-free version is (A - A_shuf)/sqrt(C).
Aggregates only."""
import json, math, os
from collections import defaultdict
from pathlib import Path
from statistics import fmean
import grade, external
from forecast_task import plan
from study_cases import cases

W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
SRC = dict(pairs=os.path.expanduser("~/Downloads/circa-data.tsv"), contrast=os.path.expanduser("~/Downloads/circa-data.tsv"),
           csc=os.path.expanduser("~/Downloads/data_part2.csv"), cei=W / "cei")
VIEWS = dict(pairs=["answer", "qa", "full"], contrast=["full"], csc=["answer", "full"], cei=["answer", "full"])
NAME = dict(openai="GPT-4.1 mini", anthropic="Haiku 4.5", sail="DeepSeek", ollama="Gemma", astra="Astra", opus="Opus")


def spearman(a, b):
    ra = {k: i for i, k in enumerate(sorted(a, key=a.get))}
    rb = {k: i for i, k in enumerate(sorted(b, key=b.get))}
    n = len(a)
    return 1 - 6 * sum((ra[k] - rb[k]) ** 2 for k in a) / (n * (n * n - 1))


for task in ("pairs", "contrast", "csc", "cei"):
    rows = cases(task, SRC[task])
    strata = defaultdict(list)
    for r in rows:
        strata[r.group].append(r)
    provs = ["openai", "anthropic", "sail", "ollama"] + (["astra", "opus"] if task == "cei" else [])
    raw_loss, gain, scalefree, conc, soft_loss, soft_gain = {}, {}, {}, {}, {}, {}
    for prov in provs:
        if prov in ("astra", "opus"):
            log = [json.loads(l) for l in (W / "round2" / f"{prov}-cei.jsonl").open()]
            raw = {d["hash"]: d["text"] for d in log if d["status"] == 200}
        else:
            raw = external.import_responses(W / "normalized" / f"{prov}-{task}.jsonl", plan(task, rows, VIEWS[task]))
        f = grade.explicit(task, rows, raw, ["full"])["full"]
        ok = [r for r in rows if f[r.key] is not None]
        K = len(ok[0].options)
        u = 1 / K

        def lean(p):
            return [x - u for x in p]

        def share(r):
            n = sum(r.counts)
            return [c / n - u for c in r.counts]

        def dot(a, b):
            return sum(x * y for x, y in zip(a, b))

        C = fmean(dot(lean(f[r.key]), lean(f[r.key])) for r in ok)
        A = fmean(dot(lean(f[r.key]), share(r)) for r in ok)
        A_sh = fmean(fmean(dot(lean(f[x.key]), share(r)) for x in strata[r.group] if x.key != r.key and f[x.key] is not None) for r in ok)
        own = fmean(grade.primary(r, f[r.key]) for r in ok)
        # identity check against the loss function
        assert abs(own - ((1 - u) + C - 2 * A)) < 1e-9, (own, C, A)
        # cross-fit per-model softening, one weight per held-out stratum fitted on the other strata
        sl, sg = [], []
        for g, members in strata.items():
            train = [r for r in ok if r.group != g]
            test = [r for r in ok if r.group == g]
            if not test or not train:
                continue
            lam = fmean(dot(lean(f[r.key]), share(r)) for r in train) / fmean(dot(lean(f[r.key]), lean(f[r.key])) for r in train)
            lam = min(max(lam, 0), 1)
            for r in test:
                q = [u + lam * x for x in lean(f[r.key])]
                sl.append(grade.primary(r, q))
                others = [x for x in members if x.key != r.key and f[x.key] is not None]
                sg.append(fmean(grade.primary(r, [u + lam * y for y in lean(f[x.key])]) for x in others) - grade.primary(r, q))
        raw_loss[prov], gain[prov], conc[prov] = own, 2 * (A - A_sh), C
        scalefree[prov] = (A - A_sh) / math.sqrt(C)
        soft_loss[prov], soft_gain[prov] = fmean(sl), fmean(sg)
        print(f"{task:8s} {NAME[prov]:13s} n {len(ok)}  raw {own:.4f}  sharpness C {C:.4f}  shuffle gain {2*(A-A_sh):+.4f}"
              f"  scale-free gain {scalefree[prov]:+.4f}  softened {fmean(sl):.4f}  softened shuffle gain {fmean(sg):+.4f}")
    neg_raw = {k: -v for k, v in raw_loss.items()}
    neg_soft = {k: -v for k, v in soft_loss.items()}
    print(f"   rank corr (Spearman, higher=better on both): raw score vs shuffle gain {spearman(neg_raw, gain):+.2f};"
          f" raw vs scale-free gain {spearman(neg_raw, scalefree):+.2f}; sharpness vs shuffle gain {spearman(conc, gain):+.2f};"
          f" softened score vs scale-free gain {spearman(neg_soft, scalefree):+.2f}")
    for label, d, rev in (("shuffle gain", gain, True), ("scale-free gain", scalefree, True), ("sharpness", conc, True), ("softened score", soft_loss, False)):
        print(f"   order by {label:15s}: " + ", ".join(NAME[k] for k in sorted(d, key=d.get, reverse=rev)))
