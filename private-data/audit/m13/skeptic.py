"""M13 skeptic checks. Aggregates only."""
import sys
sys.path.insert(0, '/private/tmp/claude-501/-Users-abeerdas-Library-Application-Support-Claude-scratch-workspaces-afa169ef-8d36-4013-8431-09abc8838324-8e28150f-a97d-4e17-bc97-b6796ab50916-scratch-2026-12-18-14eb70/c970d713-2d35-450b-acab-da1d4d13a7af/scratchpad/audit')
import load, grade
from statistics import fmean
from random import Random
from collections import Counter

# strict ORDER: Y, N, PY, PN, CondY, Mid, Unsure, Other
REL = [0, 1, 0, 1, 2, 3, 3, 4]       # Circa relaxed: Y, N, CondY, Mid(+Unsure), Other
PYONLY = [0, 1, 0, 2, 3, 4, 5, 6]    # merge only PY into Yes
PNONLY = [0, 1, 2, 1, 3, 4, 5, 6]    # merge only PN into No
UNONLY = [0, 1, 2, 3, 4, 5, 5, 6]    # merge only Unsure into Mid
def col(v, m):
    o = [0.0] * (max(m) + 1)
    for i, x in enumerate(v):
        o[m[i]] += x
    return o
def L(p, c, m=None):
    if p is None:
        return 2.0
    return grade.loss(p, c) if m is None else grade.loss(col(p, m), col(c, m))

def boot_pairs(rows, delta, draws=4000):
    return grade.bootstrap(rows, delta, draws)

rows, out = load.load('pairs')
print('== pairs: qa -> full change (invalid scores 2), strict vs merges ==')
for p, ps in out.items():
    line = f'{load.NAME[p]:20s}'
    for name, m in (('strict', None), ('relaxed', REL), ('PYonly', PYONLY), ('PNonly', PNONLY), ('UNonly', UNONLY)):
        qa = fmean(L(ps['qa'][r.key], r.counts, m) for r in rows)
        fu = fmean(L(ps['full'][r.key], r.counts, m) for r in rows)
        line += f' | {name} qa {qa:.3f} full {fu:.3f} d {fu-qa:+.3f}'
    print(line)
print('-- bootstrap of full minus qa (settings strata), strict and relaxed')
for p, ps in out.items():
    for name, m in (('strict', None), ('relaxed', REL)):
        d = {r.key: L(ps['full'][r.key], r.counts, m) - L(ps['qa'][r.key], r.counts, m) for r in rows}
        lo, hi = boot_pairs(rows, d)
        print(f'  {load.NAME[p]:20s} {name:8s} {fmean(d.values()):+.3f} [{lo:+.3f}, {hi:+.3f}]')
print('-- mean forecast on Yes and PY, qa vs full')
for p, ps in out.items():
    for v in ('qa', 'full'):
        f = [ps[v][r.key] for r in rows if ps[v][r.key] is not None]
        print(f'  {load.NAME[p]:20s} {v:4s} Y {fmean(x[0] for x in f):.3f} PY {fmean(x[2] for x in f):.3f} N {fmean(x[1] for x in f):.3f} PN {fmean(x[3] for x in f):.3f}')
# references
tot = Counter()
for r in rows:
    for i, c in enumerate(r.counts):
        tot[i] += c
units = grade.parts(rows, lambda r: r.unit)
def prior(r):
    blk = units[r.unit]
    m = [tot[i] - sum(x.counts[i] for x in blk) for i in range(8)]
    s = sum(m)
    return [x / s for x in m]
for name, m in (('strict', None), ('relaxed', REL)):
    k = 8 if m is None else 5
    print(f'pairs reference {name}: uniform {fmean(L([1/8]*8, r.counts, m) for r in rows):.3f} LOO-prior {fmean(L(prior(r), r.counts, m) for r in rows):.3f}')

rows, out = load.load('contrast')
units = grade.parts(rows, lambda r: r.unit)
def top(xs):
    mx = max(xs); return xs.index(mx) if xs.count(mx) == 1 else None
def maj(c):
    return top(list(c)) if max(c) > sum(c) / 2 else None
print('\n== contrast: per-model counts and pairwise bootstrap of count differences (strict) ==')
shift = [u for u in units.values() if u[0].group == 'shift']
print('shift units', len(shift), 'groups', Counter(u[0].group for u in units.values()))
def both(f, u, m=None):
    a, b = u
    if f[a.key] is None or f[b.key] is None:
        return 0
    if m is None:
        return [top(f[a.key]), top(f[b.key])] == [maj(a.counts), maj(b.counts)]
    tr = [maj(col(a.counts, m)), maj(col(b.counts, m))]
    return [top(col(f[a.key], m)), top(col(f[b.key], m))] == tr
rev = [u for u in shift if set([maj(u[0].counts), maj(u[1].counts)]) == {0, 1}]
print('strict confirmed reversals', len(rev))
hits = {p: [both(ps['full'], u) for u in rev] for p, ps in out.items()}
print({load.NAME[p]: sum(v) for p, v in hits.items()})
rng = Random(7)
ps_ = list(hits)
for i in range(len(ps_)):
    for j in range(i + 1, len(ps_)):
        a, b = hits[ps_[i]], hits[ps_[j]]
        diffs = sorted(sum(a[k] - b[k] for k in idx) for idx in ([rng.randrange(len(rev)) for _ in rev] for _ in range(4000)))
        print(f'  {load.NAME[ps_[i]]:20s} minus {load.NAME[ps_[j]]:20s} {sum(a)-sum(b):+d} [{diffs[100]:+d}, {diffs[3899]:+d}]')
print('\n== contrast: relaxed truth AND relaxed forecast (denominator recomputed) ==')
for name, m in (('relaxed', REL),):
    revr = [u for u in shift if set([maj(col(u[0].counts, m)), maj(col(u[1].counts, m))]) == {0, 1}]
    ctl = [u for u in units.values() if u[0].group != 'shift']
    stab = [u for u in ctl if maj(col(u[0].counts, m)) is not None and maj(col(u[0].counts, m)) == maj(col(u[1].counts, m))]
    print(f'{name}: confirmed reversals {len(revr)}, stable controls {len(stab)}')
    for p, ps in out.items():
        print(f'  {load.NAME[p]:20s} reversals {sum(both(ps["full"], u, m) for u in revr)}/{len(revr)} stable {sum(both(ps["full"], u, m) for u in stab)}/{len(stab)}')
print('\n== contrast full loss strict vs relaxed (invalid scores 2) ==')
for p, ps in out.items():
    print(f'  {load.NAME[p]:20s} strict {fmean(L(ps["full"][r.key], r.counts) for r in rows):.3f} relaxed {fmean(L(ps["full"][r.key], r.counts, REL) for r in rows):.3f}')
