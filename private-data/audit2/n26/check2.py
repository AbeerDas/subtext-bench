"""Aggregate-only: does the described situation embed an earlier utterance? Prints no rows."""
import re, sys
REPO = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench"
sys.path.insert(0, REPO); sys.dont_write_bytecode = True
import study_cases as sc
CSC = "/Users/abeerdas/Downloads/data_part2.csv"
CEI = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work/cei"
DQ = re.compile(r"[\"“”]")
DQSPAN = re.compile(r"[\"“][^\"“”]{2,}[\"”]")
SQSPAN = re.compile(r"(?<![A-Za-z])'[^']{6,}'(?![A-Za-z])")
VERB_THEN_QUOTE = re.compile(r"\b(said|says|asks?|asked|tells?|told|texts?|texted|writes?|wrote|replies|replied|comments?|commented|says to you|exclaims?|remarks?)\b[^.]{0,40}?[:,]?\s*[\"“']", re.I)
def report(name, texts):
    n = len(texts)
    print(name, "n", n,
          "| double-quote span", sum(bool(DQSPAN.search(t)) for t in texts),
          "| single-quote span", sum(bool(SQSPAN.search(t)) for t in texts),
          "| speech verb then quote", sum(bool(VERB_THEN_QUOTE.search(t)) for t in texts),
          "| any quoted span", sum(bool(DQSPAN.search(t) or SQSPAN.search(t)) for t in texts))
cei = list(sc.cei_cases(CEI))
report("CEI situations", [c.views["full"]["situation"] for c in cei])
csc = list(sc.csc_cases(CSC))
report("CSC distinct situations", sorted({c.views["full"]["situation"] for c in csc}))
report("CSC scored items' situations", [c.views["full"]["situation"] for c in csc])
from collections import Counter
by = Counter(c.group for c in cei if DQSPAN.search(c.views["full"]["situation"]) or SQSPAN.search(c.views["full"]["situation"]))
print("CEI quoted-span situations by subtype", dict(by))
