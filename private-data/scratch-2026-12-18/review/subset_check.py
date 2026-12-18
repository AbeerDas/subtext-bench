import random, sys
from collections import Counter
from dataclasses import replace
sys.path.insert(0, sys.argv[1])
import order_subset as o
import answer_order as ao
from study_cases import cases
paths = dict(cei=sys.argv[3], pairs=sys.argv[2], csc=sys.argv[4], contrast=sys.argv[2])
rng = random.Random(7)
for task, path in paths.items():
    rows = cases(task, path)
    keys = [r.key for r in o.subset(task, rows)]
    shuffled = [replace(r, counts=tuple(rng.randint(0, 3) for _ in r.counts)) for r in rows]
    rng.shuffle(shuffled)
    same = sorted(r.key for r in o.subset(task, shuffled)) == sorted(keys)
    picked = o.subset(task, rows)
    bad = 0
    for r in picked:
        a, b = o.arm_prompt(task, r, "repeat"), o.arm_prompt(task, r, "reverse")
        ia, da = a.split("\n\n", 1); ib, db = b.split("\n\n", 1)
        if da != db or len(ia) != len(ib) or ia == ib: bad += 1
        # only the list span may differ
        i = next(k for k in range(len(ia)) if ia[k] != ib[k]); j = next(k for k in range(1, len(ia)+1) if ia[-k] != ib[-k])
        span_a = ia[i:len(ia)-j+1]
        if "," not in span_a and len(r.options) > 2: bad += 1
    strata = Counter(tuple(sorted({x.group for x in picked if x.unit == u})) for u in {x.unit for x in picked})
    # answer order balance
    assigned = ao.assign(task, rows)
    pair_ok = all(len({assigned[x.key] for x in rows if x.unit == u}) == 1 for u in {x.unit for x in rows})
    per = Counter()
    for g in {x.group for x in rows}:
        c = Counter(assigned[x.key] for x in rows if x.group == g and x.key == min(y.key for y in rows if y.unit == x.unit))
        per[g] = max(c.values()) - min(c.values()) if len(c) == len(ao.orders(len(rows[0].options))) else ('missing', len(c))
    print(task, "vote_blind", same, "bad_prompts", bad, "strata_units", sorted(strata.values()), "groups", sorted(set(x.group for x in rows))[:3] if task=='contrast' else '', "order_pair_shared", pair_ok, "order_spread", dict(per) if task != 'csc' else dict(per))
