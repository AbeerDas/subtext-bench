import sys
from collections import Counter
import answer_order as ao
from study_cases import cases
W = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work"
paths = {"pairs": sys.argv[1], "contrast": sys.argv[1], "cei": W + "/cei", "csc": sys.argv[2]}
for task, path in paths.items():
    rows = cases(task, path)
    a = ao.assign(task, rows)
    n = len(rows[0].options)
    first = Counter(a[r.key][0] for r in rows)
    last = Counter(a[r.key][-1] for r in rows)
    orders_used = Counter(a[r.key] for r in rows)
    # position of label 0 (yes / anger / yes) across rows
    pos0 = Counter(a[r.key].index(0) for r in rows)
    # per-stratum: how many distinct orders
    strata = Counter(r.group for r in rows)
    print(task, "rows", len(rows), "orders used", len(orders_used), "min/max rows per order", min(orders_used.values()), max(orders_used.values()))
    print("  label shown first, count by label index:", [first.get(i, 0) for i in range(n)])
    print("  label shown last, count by label index:", [last.get(i, 0) for i in range(n)])
    print("  position of label 0 by position:", [pos0.get(i, 0) for i in range(n)])
    rev = sum(1 for r in rows if a[r.key] in [o for k,o in enumerate(ao.orders(n)) if k % 2 == 1])
    print("  rows with a reversed order:", rev)
    # identity order count
    print("  rows shown the pilot's fixed order:", sum(a[r.key] == tuple(range(n)) for r in rows))
