"""Aggregate-only construct coverage counts. Prints no rows."""
import csv
import re
import sys
from collections import Counter, defaultdict
from statistics import fmean

REPO = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench"
sys.path.insert(0, REPO)
sys.dont_write_bytecode = True

import study_cases as sc  # noqa: E402
from public_circa import LABELS  # noqa: E402

TSV = "/Users/abeerdas/Downloads/circa-data.tsv"
CSC = "/Users/abeerdas/Downloads/data_part2.csv"
CEI = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work/cei"

REQUEST_Q = re.compile(r"^\s*(can|could|would|will)\s+you\b(?!\s+(like|want|prefer|rather|enjoy|be interested))|^\s*would you mind\b|^\s*can i (get|borrow|ask)\b", re.I)
INVITE_Q = re.compile(r"^\s*(do you want|would you like|want to|are you up for|shall we|wanna|do you wanna|are you interested|would you be interested|how about)\b", re.I)
HEDGE = {
    "i guess": re.compile(r"\bi\s+guess\b", re.I),
    "i suppose": re.compile(r"\bi\s+suppose\b", re.I),
    "fine": re.compile(r"\bfine\b", re.I),
    "if i have to": re.compile(r"\bif i (have|had) to\b", re.I),
    "i don't mind": re.compile(r"\bi (don't|do not|wouldn't|would not) mind\b", re.I),
    "i'd rather": re.compile(r"\bi'?d rather\b|\bi would rather\b", re.I),
    "not really": re.compile(r"\bnot really\b", re.I),
    "sure": re.compile(r"\bsure\b", re.I),
    "whatever": re.compile(r"\bwhatever\b", re.I),
}


def ok(v):
    try:
        float(v)
        return True
    except ValueError:
        return False


def circa_rows():
    with open(TSV, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            yield row


def circa_section():
    rows = list(circa_rows())
    n = len(rows)
    q = Counter()
    hedge = Counter()
    for r in rows:
        question = r["question-X"]
        if REQUEST_Q.search(question):
            q["request for action"] += 1
        elif INVITE_Q.search(question):
            q["invitation or offer"] += 1
        else:
            q["other yes/no question"] += 1
        for name, pat in HEDGE.items():
            if pat.search(r["answer-Y"]):
                hedge[name] += 1
    print("CIRCA full release rows", n)
    for k, v in q.most_common():
        print(f"  question type {k}: {v} ({v/n:.1%})")
    for k, v in hedge.most_common():
        print(f"  answers containing '{k}': {v}")
    gold = Counter(r["goldstandard1"].strip() for r in rows)
    print("  goldstandard1 conditional-yes majority:", gold.get("Yes, subject to some conditions", 0))
    # Sampled items
    for task in ("pairs", "contrast"):
        cases = sc.cases(task, TSV)
        qt = Counter()
        hd = Counter()
        cond_major = 0
        for c in cases:
            full = c.views["full"]
            if REQUEST_Q.search(full["X"]):
                qt["request"] += 1
            elif INVITE_Q.search(full["X"]):
                qt["invite"] += 1
            else:
                qt["other"] += 1
            for name, pat in HEDGE.items():
                if pat.search(full["Y"]):
                    hd[name] += 1
            counts = dict(zip(c.options, c.counts))
            if counts.get("yes under some conditions", 0) * 2 > sum(c.counts):
                cond_major += 1
        print(f"CIRCA sample {task}: rows {len(cases)} question types {dict(qt)} hedges {dict(hd)} conditional-yes majority rows {cond_major}")
        lens = [len(c.views['full']['Y'].split()) for c in cases]
        print(f"  reply length words mean {fmean(lens):.1f} max {max(lens)}; turns shown per item 2 (question+reply)")


def csc_section():
    with open(CSC, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    print("CSC part 2 rating rows", len(rows))
    # per response aggregates
    per = defaultdict(list)
    meta = {}
    for r in rows:
        key = (r["global_speaker"], r["global_context_name"])
        per[key].append(r)
        meta[key] = r
    print("  responses", len(per))
    ann_obs = [int(float(r["annoying_by_evaluator"])) for r in rows if ok(r["annoying_by_evaluator"])]
    mock_obs = [int(float(r["mock_by_evaluator"])) for r in rows if ok(r["mock_by_evaluator"])]
    print("  annoying_by_evaluator ratings present", len(ann_obs), "distribution", sorted(Counter(ann_obs).items()))
    print("  mock_by_evaluator ratings present", len(mock_obs), "distribution", sorted(Counter(mock_obs).items()))
    ann_spk = Counter(r["annoying_by_speaker"] for r in meta.values())
    print("  annoying_by_speaker distribution (per response)", sorted(ann_spk.items()))
    # within-response variance of annoying_by_evaluator: if annoyance is about the situation, it should vary by context not by reply
    by_ctx = defaultdict(list)
    for r in rows:
        if ok(r["annoying_by_evaluator"]):
            by_ctx[r["global_context_name"]].append(int(float(r["annoying_by_evaluator"])))
    allv = [int(float(r["annoying_by_evaluator"])) for r in rows if ok(r["annoying_by_evaluator"])]
    grand = fmean(allv)
    ss_tot = sum((x - grand) ** 2 for x in allv)
    ss_ctx = sum(len(v) * (fmean(v) - grand) ** 2 for v in by_ctx.values())
    print(f"  share of annoying_by_evaluator variance between contexts {ss_ctx/ss_tot:.3f} over {len(by_ctx)} contexts")
    # correlation sarcasm vs annoying at rating level
    pairs = [(int(float(r["sarcasm_score_by_evaluator"])), int(float(r["annoying_by_evaluator"]))) for r in rows if ok(r["annoying_by_evaluator"])]
    xs, ys = zip(*pairs)
    mx, my = fmean(xs), fmean(ys)
    cov = sum((x - mx) * (y - my) for x, y in pairs)
    vx = sum((x - mx) ** 2 for x in xs)
    vy = sum((y - my) ** 2 for y in ys)
    print(f"  Pearson r sarcasm vs annoying (evaluator ratings) {cov/(vx*vy)**0.5:.3f}")
    # selected 256
    sel = sc.cases("csc", CSC)
    print("  selected CSC cases", len(sel), "situations", len({c.views['full']['situation'] for c in sel}))
    # writer vs observer disagreement in selected 256
    sel_keys = set()
    for c in sel:
        sel_keys.add((c.views['full']['reply'], c.views['full']['situation']))
    disagree = 0
    n = 0
    for key, rs in per.items():
        r0 = rs[0]
        if (r0["response_text"], r0["context_text"]) in sel_keys:
            n += 1
            spk = int(r0["sarcasm_score_by_speaker"]) >= 4
            obs = sum(int(float(r["sarcasm_score_by_evaluator"])) >= 4 for r in rs)
            if (spk and obs <= 1) or ((not spk) and obs >= 3):
                disagree += 1
    print(f"  selected responses matched {n}; writer opposite to >=3 of 4 observers {disagree}")


def cei_section():
    import os
    totals = {}
    for kind in sc.CEI_SHA:
        with open(os.path.join(CEI, f"data_{kind}.csv"), encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        votes = Counter()
        conf = []
        val = []
        for r in rows:
            for k, v in r.items():
                if k and k.startswith("sl_plutchik_primary_"):
                    votes[v] += 1
                if k and k.startswith("sl_confidence_") and v and v.strip():
                    conf.append(v.strip())
                if k and k.startswith("sl_v_") and v and v.strip():
                    val.append(v.strip())
        tot = sum(votes.values())
        totals[kind] = votes
        neg = votes["anger"] + votes["disgust"]
        print(f"CEI {kind}: anger {votes['anger']/tot:.2f} anger+disgust {neg/tot:.2f} joy+trust {(votes['joy']+votes['trust'])/tot:.2f}")
        print(f"   confidence values {sorted(Counter(conf).items())[:8]} valence values (n={len(val)}) {sorted(Counter(val).items())[:9]}")
        roles = Counter((r['sd_speaker_role'] != '' , ) for r in rows)
    # count speaker/listener roles kinds
    print("CEI note: all items single utterance; no negative-control subtype (every item is one of five subtext kinds)")


if __name__ == "__main__":
    circa_section()
    csc_section()
    cei_section()
