"""N20 skeptic. Aggregates only: how precisely a 211 train / 41 test split could measure a newer-minus-older
gain difference on CEI, using per-scenario Brier loss from existing (non-round4) records."""
import json
import random
import statistics as st
import sys
from pathlib import Path

W = Path(sys.argv[1])
sys.path.insert(0, str(W / "validity"))
import cei_audit as ca  # noqa: E402

items = ca.read_items(W / "cei")
rows = {ca.sha(r.prompt("full")): r for r in items}


def load(path, ok=lambda d: True):
    out = {}
    for line in path.open():
        d = json.loads(line)
        if d["hash"] in rows and ok(d):
            out[d["hash"]] = ca.parse(d["text"])[0]
    return out


F = {
    "astra": load(W / "round2/astra-cei.jsonl", lambda d: d["status"] == 200),
    "opus55": load(W / "round2/opus-cei.jsonl", lambda d: d["status"] == 200),
    "gpt41mini": load(W / "normalized/openai-cei.jsonl"),
    "haiku45": load(W / "normalized/anthropic-cei.jsonl"),
    "deepseek": load(W / "normalized/sail-cei.jsonl"),
    "gemma": load(W / "normalized/ollama-cei.jsonl"),
    "4o": load(W / "round3/normalized-4o-cei.jsonl"),
    "4omini": load(W / "round3/normalized-4omini-cei.jsonl"),
    "opus45": load(W / "round3/normalized-opus45-cei.jsonl"),
}
for k, f in F.items():
    print(k, "rows", len(f), "valid", sum(v is not None for v in f.values()))

SOFT = 0.5  # fixed pull toward the even split, only to see how softening changes the spread


def loss(p, r, soft=False):
    if soft and p is not None:
        p = tuple(SOFT * x + (1 - SOFT) / 8 for x in p)
    return ca.brier(p, r)


kinds = sorted({r.kind for r in items})
by_kind = {k: [h for h, r in rows.items() if r.kind == k] for k in kinds}
# HF card sizes 211/48/41; per subtype of 60, test is 8 or 9. Use 8,8,8,8,9 = 41 test, 12,12,12,12,12 = ... keep val out.
TEST = [8, 8, 8, 8, 9]
VAL = [10, 10, 10, 9, 9]  # 48
rng = random.Random(20)

newer, older = ["astra", "opus55"], ["gpt41mini", "haiku45", "4o", "4omini", "opus45"]
for soft in (False, True):
    print("\nsoftened toward even split by fixed half" if soft else "\nraw loss")
    for n in newer:
        for o in older:
            shared = [h for h in rows if F[n].get(h) is not None and F[o].get(h) is not None]
            d = {h: loss(F[n][h], rows[h], soft) - loss(F[o][h], rows[h], soft) for h in shared}
            sd = st.pstdev(d.values())
            analytic = sd * (1 / 211 + 1 / 41) ** 0.5
            sims = []
            for _ in range(4000):
                tr, te = [], []
                for k, t, v in zip(kinds, TEST, VAL):
                    hs = [h for h in by_kind[k] if h in d]
                    rng.shuffle(hs)
                    te += hs[:t]
                    tr += hs[t + v:]
                sims.append(st.mean(d[h] for h in tr) - st.mean(d[h] for h in te))
            se = st.pstdev(sims)
            print(f"{n:>7} - {o:<10} n={len(shared)} mean gain(neg=newer better) {st.mean(d.values()):+.4f} "
                  f"sd/item {sd:.4f} analytic SE {analytic:.4f} sim SE {se:.4f} 80% MDE {2.80 * se:.4f}")
