"""Skeptic check of M05: loss change under reversed label order. Aggregates only."""
import json, hashlib, os, sys, math
from statistics import fmean, stdev
from random import Random
from pathlib import Path
REPO = '/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
W = Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
sys.path.insert(0, REPO)
from study_cases import cases
from forecast_task import parse, prompt
import grade
TSV = os.path.expanduser('~/Downloads/circa-data.tsv')
rows = cases('pairs', TSV)[:20:2]
allrows = cases('pairs', TSV)
M = ['openai', 'anthropic', 'sail', 'ollama']
def h(t): return hashlib.sha256(json.dumps(t, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
L = {}  # model -> cond -> item -> loss
for m in M:
    recs = {(r['group'], r['i']): r for r in map(json.loads, open(W/'hosted'/f'{m}-diagnostics.jsonl'))}
    orig = {}
    for line in open(W/'hosted'/f'{m}-pairs-v2.jsonl'):
        r = json.loads(line)
        if r['status'] == 200: orig[r['hash']] = r['text']
    L[m] = dict(orig={}, rep={}, rev={})
    for i, row in enumerate(rows):
        o = parse(orig[h(prompt('pairs', row, 'full'))], 8)
        rp = parse(recs[('repeat', i)]['text'], 8)
        rv = parse(recs[('reverse', i)]['text'], 8)
        if o: L[m]['orig'][i] = grade.loss([x/100 for x in o], row.counts)
        if rp: L[m]['rep'][i] = grade.loss([x/100 for x in rp], row.counts)
        if rv: L[m]['rev'][i] = grade.loss([x/100 for x in rv[::-1]], row.counts)
def boot(vals, draws=20000, seed=1):
    rng = Random(seed); n = len(vals)
    b = sorted(fmean(rng.choices(vals, k=n)) for _ in range(draws))
    return b[int(draws*.025)], b[int(draws*.975)-1]
print('per-model loss shift, items common to orig/rep/rev')
for m in M:
    c = sorted(set(L[m]['orig']) & set(L[m]['rev']) & set(L[m]['rep']))
    d_rev = [L[m]['rev'][i]-L[m]['orig'][i] for i in c]
    d_rep = [L[m]['rep'][i]-L[m]['orig'][i] for i in c]
    d_rr = [L[m]['rev'][i]-L[m]['rep'][i] for i in c]
    se = stdev(d_rev)/math.sqrt(len(c))
    pos = sum(x > 0 for x in d_rev)
    print(m, 'n', len(c), 'orig %.3f rep %.3f rev %.3f' % (fmean(L[m]['orig'][i] for i in c), fmean(L[m]['rep'][i] for i in c), fmean(L[m]['rev'][i] for i in c)),
          '| rev-orig %+.3f SE %.3f CI %s |d| %.3f items worse %d/%d' % (fmean(d_rev), se, tuple(round(x, 3) for x in boot(d_rev)), fmean(abs(x) for x in d_rev), pos, len(c)),
          '| rep-orig %+.3f |d| %.3f' % (fmean(d_rep), fmean(abs(x) for x in d_rep)),
          '| rev-rep %+.3f CI %s' % (fmean(d_rr), tuple(round(x, 3) for x in boot(d_rr))))
# Interaction: does the order shift differ between models? paired over common items
print('\nmodel x order interaction (difference of shifts), paired over common items')
from itertools import combinations
for a, b in combinations(M, 2):
    c = sorted(set(L[a]['orig']) & set(L[a]['rev']) & set(L[b]['orig']) & set(L[b]['rev']))
    di = [(L[a]['rev'][i]-L[a]['orig'][i]) - (L[b]['rev'][i]-L[b]['orig'][i]) for i in c]
    print(a, b, 'n', len(c), 'shift diff %+.3f CI %s' % (fmean(di), tuple(round(x, 3) for x in boot(di))))
# Flip check Haiku vs DeepSeek on the 10 items
c = sorted(set(L['anthropic']['orig']) & set(L['sail']['orig']) & set(L['anthropic']['rev']) & set(L['sail']['rev']))
for cond in ('orig', 'rep', 'rev'):
    g = [L['sail'][cond][i]-L['anthropic'][cond][i] for i in c]
    print('DeepSeek minus Haiku', cond, 'gap %+.3f CI %s' % (fmean(g), tuple(round(x, 3) for x in boot(g))))
gchange = [(L['sail']['rev'][i]-L['anthropic']['rev'][i]) - (L['sail']['orig'][i]-L['anthropic']['orig'][i]) for i in c]
print('change of gap under reversal %+.3f CI %s' % (fmean(gchange), tuple(round(x, 3) for x in boot(gchange))))
# Ranking on the 10 items per condition vs the 200-row ranking
for cond in ('orig', 'rep', 'rev'):
    print(cond, 'ranking', sorted(M, key=lambda m: fmean(L[m][cond].values())), {m: round(fmean(L[m][cond].values()), 3) for m in M})
# 10-item subset representativeness: full-view 200-row means from normalized forecasts
import external
from forecast_task import plan
inputs = plan('pairs', allrows, ['answer', 'qa', 'full'])
full = {}
for m in M:
    raw = external.import_responses(W/'normalized'/f'{m}-pairs.jsonl', inputs)
    ps = grade.explicit('pairs', allrows, raw, ['answer', 'qa', 'full'])['full']
    full[m] = ps
print('200-row full ranking', sorted(M, key=lambda m: fmean(grade.primary(r, full[m][r.key]) for r in allrows)),
      {m: round(fmean(grade.primary(r, full[m][r.key]) for r in allrows), 3) for m in M})
# sanity: normalized orig loss on the 10 items equals hosted orig loss
for m in M:
    keys = {r.key: i for i, r in enumerate(rows)}
    a = fmean(grade.primary(r, full[m][r.key]) for r in rows if full[m][r.key] is not None)
    print(m, 'normalized 10-item orig %.4f' % a)
# Sampling spread of a 10-item subset gap: draw 10 rows (one per setting) at random from the 200
rng = Random(7)
groups = {}
for r in allrows: groups.setdefault(r.group, []).append(r)
print('settings', len(groups), [len(v) for v in groups.values()][:12])
flips = 0; draws = 5000
for _ in range(draws):
    sub = [rng.choice(v) for v in groups.values()]
    ga = fmean(grade.primary(r, full['sail'][r.key]) - grade.primary(r, full['anthropic'][r.key]) for r in sub)
    flips += ga < 0
print('share of random one-per-setting 10-row subsets where DeepSeek beats Haiku in usual order: %.3f' % (flips/draws))
# Pooled main effect, cluster bootstrap by item
print('\npooled main effect')
items = list(range(10))
def pooled(sample):
    v = [L[m]['rev'][i]-L[m]['orig'][i] for i in sample for m in M if i in L[m]['rev'] and i in L[m]['orig']]
    return fmean(v)
rng = Random(3); b = sorted(pooled(rng.choices(items, k=10)) for _ in range(20000))
print('pooled rev-orig %+.3f CI (%.3f, %.3f)' % (pooled(items), b[500], b[19499]))
# median shift and max
for m in M:
    c = sorted(set(L[m]['orig']) & set(L[m]['rev']))
    d = sorted(L[m]['rev'][i]-L[m]['orig'][i] for i in c)
    print(m, 'median %+.3f max %+.3f min %+.3f' % (d[len(d)//2] if len(d)%2 else (d[len(d)//2-1]+d[len(d)//2])/2, d[-1], d[0]))
# MDD for one comparison, pure python version of stats1 approach
from statistics import NormalDist
from collections import defaultdict
units = grade.parts(allrows, lambda r: r.unit)
strat = defaultdict(list)
for u, blk in units.items(): strat[tuple(sorted({r.group for r in blk}))].append(u)
ses = []
for a, bb in combinations(M, 2):
    dv = {r.key: grade.primary(r, full[a][r.key]) - grade.primary(r, full[bb][r.key]) for r in allrows}
    um = {u: fmean(dv[r.key] for r in blk) for u, blk in units.items()}
    rng = Random(42); draws = []
    for _ in range(4000):
        s = 0
        for st, us in strat.items():
            vals = [um[u] for u in us]
            s += sum(rng.choices(vals, k=len(vals)))
        draws.append(s/len(units))
    ses.append(stdev(draws))
ses.sort(); med = (ses[2]+ses[3])/2
z = NormalDist().inv_cdf
print('median boot SE %.4f  MDD80 one comparison %.3f' % (med, (z(.975)+z(.8))*med))
