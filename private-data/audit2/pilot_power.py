"""Aggregates only. Per-pair loss gaps of pilot models against the frontier rule's yardsticks:
mean, SD, skewness, pilot bootstrap interval, and the gap a single comparison detects 80% of the time."""
import sys, statistics as st, math
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import grade, external, references as refs
from study_cases import cases
tsv, norm = sys.argv[2], Path(sys.argv[3])
stick = {"pairs": "word_counter_reply", "contrast": "half_yes_no"}
for task in ("pairs", "contrast"):
    rows = cases(task, tsv)
    jobs, _ = external.build_plan(task, tsv)
    ref = refs.word_counter(tsv, rows)["answer"] if task == "pairs" else refs.half_yes_no(rows)
    for prov in ("openai", "anthropic", "sail", "ollama"):
        raw = external.import_responses(norm / f"{prov}-{task}.jsonl", jobs)
        ps = grade.explicit(task, rows, raw, ["full"])["full"]
        delta = {r.key: (grade.primary(r, ps[r.key]) if ps[r.key] is not None else 2.) - grade.primary(r, ref[r.key]) for r in rows}
        units = grade.parts(rows, lambda r: r.unit)
        d = [st.fmean(delta[r.key] for r in u) for u in units.values()]
        m, sd = st.fmean(d), st.stdev(d)
        skew = sum((x - m) ** 3 for x in d) / len(d) / sd ** 3
        se = sd / math.sqrt(len(d))
        lo, hi = grade.bootstrap(rows, delta)
        print(f"{task:8s} {prov:9s} vs {stick[task]:18s} gap {m:+.3f} sd {sd:.3f} skew {skew:+.2f} "
              f"boot [{lo:+.3f},{hi:+.3f}] clt [{m-1.96*se:+.3f},{m+1.96*se:+.3f}] mde80 {2.8*se:.3f}")
