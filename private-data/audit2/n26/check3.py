"""Aggregate-only structure of quoted speech in CSC situations. Prints no rows."""
import re, sys
from statistics import fmean
REPO = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench"
sys.path.insert(0, REPO); sys.dont_write_bytecode = True
import study_cases as sc
CSC = "/Users/abeerdas/Downloads/data_part2.csv"
DQSPAN = re.compile(r"[\"“]([^\"“”]{2,})[\"”]")
csc = list(sc.csc_cases(CSC))
us = sorted({c.views["full"]["situation"] for c in csc})
spans = [DQSPAN.findall(s) for s in us]
withq = [(s, sp) for s, sp in zip(us, spans) if sp]
ends = sum(1 for s, sp in withq if re.search(r"[\"”]\s*[.!?]?\s*$", s))
print("distinct situations", len(us), "with quoted span", len(withq))
print("  situations whose text ends on the quoted span", ends)
print("  quoted spans per situation mean", f"{fmean(len(sp) for _, sp in withq):.2f}")
print("  words in last quoted span mean", f"{fmean(len(sp[-1].split()) for _, sp in withq):.1f}", "max", max(len(sp[-1].split()) for _, sp in withq))
print("  last quoted span ends with ?", sum(sp[-1].strip().endswith('?') for _, sp in withq))
# second-person framing
print("  situations using 'you'", sum(bool(re.search(r"\byou(r)?\b", s, re.I)) for s in us))
