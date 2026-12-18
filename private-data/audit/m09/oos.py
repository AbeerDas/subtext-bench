"""Model gaps against an out-of-sample constant (label frequencies from other Circa situations) and a 50/50 yes-no constant. Aggregates only."""
import os, sys
from statistics import fmean
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import grade
from circa_nb import predictions, model_full, cb  # reuses the audit's leave-one-situation-out word counter (prints its own aggregates first)
from study_cases import cases
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
rows = cases("contrast", TSV)
nb = predictions([r.key.removeprefix("circa-") for r in rows])
prior = {r.key: nb[r.key.removeprefix("circa-")]["prior"] for r in rows}
half = {r.key: [.5, .5, 0, 0, 0, 0, 0, 0] for r in rows}
print("\n== M09 extra")
for name, ref in (("oos label mix", prior), ("50/50 yes-no", half)):
    print(name, "loss", round(fmean(grade.primary(r, ref[r.key]) for r in rows), 4))
    for prov in ("openai", "anthropic", "sail", "ollama"):
        f = model_full("contrast", rows, prov, ["full"])["full"]
        gap = {r.key: grade.primary(r, f[r.key]) - grade.primary(r, ref[r.key]) for r in rows}
        print(f"   {prov:9s} minus {name}: {fmean(gap.values()):+.4f} {[round(x, 4) for x in grade.bootstrap(rows, gap)]}")
