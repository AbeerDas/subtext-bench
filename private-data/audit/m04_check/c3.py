"""Aggregates only: how many non-overlapping Circa pairs the frozen selector rule can yield."""
from pathlib import Path
import circa_task as ct, circa_pairs as cp
from public_circa import iter_circa
tsv = Path.home()/'Downloads/circa-data.tsv'
with tsv.open(encoding='utf-8-sig', newline='') as s:
    smoke = ct.select(s)
    s.seek(0)
    records = list(iter_circa(s))
rows = [r for r, _ in records]
excl = {x.case_id.removeprefix('circa-') for x in smoke}
print('groups with >=2 literal questions', len(cp.pool(rows)))
ok = 10
for k in (10, 12, 15, 20, 25, 30, 40, 50, 60, 80, 100):
    try:
        cp.choose(rows, excl, k); ok = k
    except ValueError:
        print('round robin fails at per_setting', k); break
print('largest tested per_setting that succeeds', ok, '-> pairs', ok*10)
# greedy without the round-robin cap: count pairs until every setting queue is exhausted
comp = cp.components(rows); ans = [cp.tokenize(r['answer-Y']) for r in rows]
ids = [r['id'].strip() for r in rows]
blocked = {i for i, c in enumerate(ids) if c in excl}
qs = {comp[i] for i in blocked}; ua = {ans[i] for i in blocked}
from itertools import combinations
cands = []
for (setting, a), idx in cp.pool(rows).items():
    for i, j in combinations(sorted(idx, key=ids.__getitem__), 2):
        if comp[i] == comp[j] or not ans[i]: continue
        cands.append((cp.digest([setting, a, ids[i], ids[j]]), i, j))
n = 0
for _, i, j in sorted(cands):
    if comp[i] in qs or comp[j] in qs or ans[i] in ua: continue
    qs.update((comp[i], comp[j])); ua.add(ans[i]); n += 1
print('greedy non-overlapping pairs, no per-setting balance', n)
