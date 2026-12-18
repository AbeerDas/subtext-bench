"""M16 skeptic check part 2: reliability-matched comparison. Aggregates only."""
import sys, math, random
from statistics import fmean
sys.path.insert(0, '/private/tmp/claude-501/-Users-abeerdas-Library-Application-Support-Claude-scratch-workspaces-afa169ef-8d36-4013-8431-09abc8838324-8e28150f-a97d-4e17-bc97-b6796ab50916-scratch-2026-12-18-14eb70/c970d713-2d35-450b-acab-da1d4d13a7af/scratchpad/audit')
sys.path.insert(0, '/private/tmp/claude-501/-Users-abeerdas-Library-Application-Support-Claude-scratch-workspaces-afa169ef-8d36-4013-8431-09abc8838324-8e28150f-a97d-4e17-bc97-b6796ab50916-scratch-2026-12-18-14eb70/c970d713-2d35-450b-acab-da1d4d13a7af/scratchpad/audit/m16')
import load, grade
import public_csc as csc
import study_cases as sc
from check import spearman, pearson, rows, out, lookup, R  # reuse
writer = [r.score for r in R]
obs_mean = [fmean(r.observers) for r in R]
def partial(a, b, c):
    rab, rac, rbc = spearman(a, b), spearman(a, c), spearman(b, c)
    return (rab - rac*rbc) / math.sqrt((1-rac**2)*(1-rbc**2))
print('--- model vs a single observer (avg over 4 slots) vs writer (single rater) ---')
for p, ps in out.items():
    full = ps['full']
    py = [full[row.key][0] for row in rows]
    single = fmean(spearman(py, [r.observers[s] for r in R]) for s in range(4))
    print(f"{load.NAME[p]:20s} single observer {single:+.3f} writer {spearman(py, writer):+.3f} all4 mean {spearman(py, obs_mean):+.3f} | partial(model,writer | obs mean) {partial(py, writer, obs_mean):+.3f}")
print(f'single observer vs writer spearman avg {fmean(spearman([r.observers[s] for r in R], writer) for s in range(4)):.3f}')
print(f'single observer vs other observers single avg {fmean(spearman([r.observers[s] for r in R],[r.observers[t] for r in R]) for s in range(4) for t in range(4) if s!=t):.3f}')
# within-writer only: is writer-observer agreement driven by between-writer style?
