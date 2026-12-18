import json, sys
from collections import Counter
from pathlib import Path
REPO = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
WORK = REPO.parent.parent / "work"
sys.path.insert(0, str(REPO))
import external, grade, study_cases as sc
CEI = WORK / "cei"
rows = sc.cases("cei", CEI)
E = sc.EMOTIONS
un = [r for r in rows if max(r.counts) == 3]
print("unanimous rows by label:", dict(Counter(E[r.counts.index(3)] for r in un)))
print("unanimous rows by subtype:", dict(Counter(r.group for r in un)))
ej, _ = external.build_plan("cei", CEI)
for p in ("openai", "anthropic", "sail", "ollama"):
    raw = external.import_responses(WORK / "normalized" / f"{p}-cei.jsonl", ej)
    f = grade.explicit("cei", rows, raw, ["full"])["full"]
    fav = Counter(E[grade.top(f[r.key])] if f[r.key] and grade.top(f[r.key]) is not None else "none" for r in un)
    print(p, "favorites on unanimous rows:", dict(fav.most_common(4)))
for name in ("astra", "opus"):
    log = [json.loads(l) for l in (WORK / "round2" / f"{name}-cei.jsonl").open()]
    raw = {r["hash"]: r["text"] for r in log if r["status"] == 200}
    f = grade.explicit("cei", rows, raw, ["full"])["full"]
    fav = Counter(E[grade.top(f[r.key])] if f[r.key] and grade.top(f[r.key]) is not None else "none" for r in un)
    print(name, "favorites on unanimous rows:", dict(fav.most_common(4)))
