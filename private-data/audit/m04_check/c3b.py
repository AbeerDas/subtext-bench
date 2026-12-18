from pathlib import Path
import circa_task as ct, circa_pairs as cp
from public_circa import iter_circa
tsv = Path.home()/'Downloads/circa-data.tsv'
with tsv.open(encoding='utf-8-sig', newline='') as s:
    smoke = ct.select(s); s.seek(0); records = list(iter_circa(s))
rows = [r for r, _ in records]; excl = {x.case_id.removeprefix('circa-') for x in smoke}
for k in range(41, 50):
    try: cp.choose(rows, excl, k)
    except ValueError: print('fails at', k); break
