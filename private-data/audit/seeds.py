import sys, os
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
from collections import Counter
import circa_task as ct, contrast as cx
from public_circa import iter_circa
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
with open(TSV, encoding="utf-8-sig", newline="") as f:
    rows, panels = zip(*iter_circa(f))
ids = [r["id"].strip() for r in rows]
dev = {x.case_id.removeprefix("circa-") for s in ("smoke", "pairs") for x in ct.load_items(TSV, s)}
def run(version):
    cx.VERSION = version
    sel = cx.select(rows, panels, dev)
    sh = [(i, j) for g, i, j in sel if g == "shift"]
    def hm(i):
        held = [panels[i][k] for k in cx.vote_order(ids[i])[2:]]
        l, n = Counter(held).most_common(1)[0]
        return l if n >= 2 else None
    conf = sum({hm(i), hm(j)} == {"Yes", "No"} for i, j in sh)
    return len(sh), conf, {frozenset((ids[i], ids[j])) for i, j in sh}
n0, c0, base = run("contrast-v1")
print("official", n0, c0)
res = [run(f"contrast-alt{k}") for k in range(20)]
print("alt shifts selected:", sorted(r[0] for r in res))
print("alt confirmed:", sorted(r[1] for r in res))
print("alt overlap with official pairs:", sorted(len(r[2] & base) for r in res))
