import json, sys, glob, os
from collections import Counter, defaultdict
W = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work"
for rnd in ("round2", "round3"):
    led = [l.split() for l in open(f"{W}/{rnd}/ledger")]
    total = sum(float(x[0]) for x in led)
    # per label: net
    net = defaultdict(float); n = Counter()
    for x in led:
        net[x[2]] += float(x[0]); n[x[2]] += 1
    open_res = sum(1 for k, v in net.items() if v > 0 and n[k] % 2 == 1)
    recs = []
    for p in sorted(glob.glob(f"{W}/{rnd}/*.jsonl")):
        rs = [json.loads(l) for l in open(p)]
        recs += [(os.path.basename(p), r) for r in rs]
        ok = [r for r in rs if r["status"] == 200]
        st = Counter(r["status"] for r in rs)
        usd = sum(r.get("usd", 0) for r in ok)
        el = [r["elapsed"] for r in rs]
        print(f"{rnd}/{os.path.basename(p)}: attempts {len(rs)}, statuses {dict(st)}, usd {usd:.4f}, mean usd/ok {usd/max(1,len(ok)):.5f}, max elapsed {max(el):.1f}s, cut {sum(bool(r.get('cut')) for r in ok)}, dup ok hashes {len(ok)-len({r['hash'] for r in ok})}")
    rec_usd = sum(r.get("usd", 0) for _, r in recs if r["status"] == 200)
    print(f"{rnd} ledger lines {len(led)} sum {total:.4f}; records usd {rec_usd:.4f}; labels {len(net)}; labels with odd line count {sum(1 for k in n if n[k]%2)}")
