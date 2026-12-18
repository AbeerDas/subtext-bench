import re, sys
REPO = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench"
sys.path.insert(0, REPO); sys.dont_write_bytecode = True
import study_cases as sc
csc = list(sc.csc_cases("/Users/abeerdas/Downloads/data_part2.csv"))
END = re.compile(r"[\"”]\s*[.!?]?\s*$")
from collections import Counter
print("scored CSC items whose situation ends on a quoted line", sum(bool(END.search(c.views["full"]["situation"])) for c in csc), "of", len(csc))
print("by relationship", dict(Counter(c.group for c in csc if END.search(c.views["full"]["situation"]))))
