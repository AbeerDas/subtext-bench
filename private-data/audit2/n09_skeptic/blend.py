"""N09 skeptic. Aggregates only: human leave-one-reader-out loss at several blend weights,
toward the even split and toward the held-out usual mix, the noise floor, and a cross-fitted weight."""
import sys
from statistics import fmean

REPO = sys.argv[1]
sys.path.insert(0, REPO)
import grade
import references as refs
from study_cases import cases

SRC = {"cei": sys.argv[2], "csc": sys.argv[3], "pairs": sys.argv[4], "contrast": sys.argv[4]}
WEIGHTS = (1.0, .9, .75, .5, .35, .25, 0.0)


def row_loo(r, w, base):
    k, n = len(r.counts), sum(r.counts)
    out = []
    for i, c in enumerate(r.counts):
        if not c:
            continue
        p = [w * (cc - (j == i)) / (n - 1) + (1 - w) * base[j] for j, cc in enumerate(r.counts)]
        out += [grade.loss(p, [int(j == i) for j in range(k)])] * c
    return fmean(out)


def loo(rows, w, base):
    return fmean(row_loo(r, w, base[r.key]) for r in rows)


def floor(r):
    n = sum(r.counts)
    return 1 - sum(c * (c - 1) for c in r.counts) / (n * (n - 1))


for task in ("pairs", "contrast", "csc", "cei"):
    rows = cases(task, SRC[task])
    even, mix = refs.even_split(rows), refs.held_out_mix(rows)
    ns = sorted({sum(r.counts) for r in rows})
    print(f"== {task} rows {len(rows)} votes/row {ns} options {len(rows[0].options)}")
    print("   toward even: " + "  ".join(f"w{w}:{loo(rows, w, even):.4f}" for w in WEIGHTS))
    print("   toward mix:  " + "  ".join(f"w{w}:{loo(rows, w, mix):.4f}" for w in WEIGHTS))
    fl = fmean(floor(r) for r in rows)
    scaled = fmean(floor(r) * sum(r.counts) / (sum(r.counts) - 1) for r in rows)
    print(f"   noise floor {fl:.4f}   n/(n-1)*floor {scaled:.4f}")
    grid = [g / 20 for g in range(21)]
    best_even = min(grid, key=lambda w: loo(rows, w, even))
    print(f"   in-sample best weight toward even {best_even:.2f} -> {loo(rows, best_even, even):.4f}")
    # Cross-fitted by group (setting, subtype, situation), as situation_rate cross-fits by situation.
    out = {}
    chosen = []
    for name, held in grade.parts(rows, lambda r: r.group).items():
        train = [r for r in rows if r.group != name]
        w = min(grid, key=lambda w: loo(train, w, even))
        chosen.append(w)
        out.update((r.key, row_loo(r, w, even[r.key])) for r in held)
    print(f"   cross-fitted toward even by group: weights {min(chosen):.2f}-{max(chosen):.2f} -> "
          f"{fmean(out[r.key] for r in rows):.4f}")
    # The 0.5 blend's identity check against references.readers_each_other.
    if task == "cei":
        print(f"   references.readers_each_other loss {refs.readers_each_other(rows)[0]:.4f}")
