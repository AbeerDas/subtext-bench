import sys, os
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
from itertools import combinations
import circa_pairs as cp, circa_task as ct, contrast as cx
from circa_baseline import tokenize
from public_circa import iter_circa
TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
with open(TSV, encoding="utf-8-sig", newline="") as f:
    rows, panels = zip(*iter_circa(f))
ids = [r["id"].strip() for r in rows]
comp = cp.components(rows); ans = [tokenize(r["answer-Y"]) for r in rows]
dev = {x.case_id.removeprefix("circa-") for s in ("smoke", "pairs") for x in ct.load_items(TSV, s)}
sel = cx.select(rows, panels, dev)
used = {ids[i] for _, i, j in sel} | {ids[j] for _, i, j in sel} | dev
uq = {comp[k] for k, c in enumerate(ids) if c in used}; ua = {ans[k] for k, c in enumerate(ids) if c in used}
left = 0; any_screen_any_pos = 0
for (s, _), idx in cp.pool(rows).items():
    for i, j in combinations(idx, 2):
        if comp[i] == comp[j] or not ans[i] or comp[i] in uq or comp[j] in uq or ans[i] in ua:
            continue
        a, b = cx.screen(ids[i], panels[i]), cx.screen(ids[j], panels[j])
        if a and b and a != b:
            left += 1
        # any yes/no majority-of-5 opposite, ignoring the screen
        from collections import Counter
        m = [Counter(panels[k]).most_common(1)[0] for k in (i, j)]
        if all(n >= 3 for _, n in m) and {m[0][0], m[1][0]} == {"Yes", "No"}:
            any_screen_any_pos += 1
print("Shift candidates still independent of every used question and reply:", left)
print("Unused independent pairs with opposite Yes/No five-vote majorities (no screen):", any_screen_any_pos)
