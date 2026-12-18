"""Aggregate-only: hedge and action-cue counts in every scored test. Prints counts, no rows."""
import re
import sys
from collections import Counter
sys.dont_write_bytecode = True
REPO = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench"
sys.path.insert(0, REPO)
import study_cases as sc

TSV = "/Users/abeerdas/Downloads/circa-data.tsv"
CSC = "/Users/abeerdas/Downloads/data_part2.csv"
CEI = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work/cei"
PATS = {
    "i guess": r"\bi\s+guess\b",
    "i suppose": r"\bi\s+suppose\b",
    "whatever": r"\bwhatever\b",
    "fine": r"\bfine\b",
    "no worries": r"\bno worries\b|\bno problem\b|\bdon'?t worry\b",
    "k alone": r"^\s*k\.?\s*$|^\s*ok\.?\s*$|^\s*okay\.?\s*$",
    "sure": r"\bsure\b",
    "if you have time / only if": r"\bif you have (the )?time\b|\bonly if\b",
    "sorry": r"\bsorry\b",
    "i can do": r"\bi can (do|take|help|cover|grab|handle)\b",
    "great/nice/perfect/thanks": r"\b(great|nice|perfect|wonderful|thanks|thank you|lovely|brilliant|fantastic)\b",
    "glad / credit": r"\bglad\b|\bcredit\b|\bteam effort\b",
}
PATS = {k: re.compile(v, re.I) for k, v in PATS.items()}

def text(task, c):
    f = c.views["full"]
    if task in ("pairs", "contrast"):
        return f["Y"]
    if task == "cei":
        return f["utterance"]
    return f["reply"]

for task, path in (("pairs", TSV), ("contrast", TSV), ("cei", CEI), ("csc", CSC)):
    cases = sc.cases(task, path)
    hits = Counter()
    for c in cases:
        t = text(task, c)
        for k, p in PATS.items():
            if p.search(t):
                hits[k] += 1
    print(task, len(cases), dict(hits))
    if task == "cei":
        by = Counter()
        for c in cases:
            t = text(task, c)
            for k in ("i guess", "whatever", "fine", "no worries", "sure", "sorry"):
                if PATS[k].search(t):
                    by[(c.group, k)] += 1
        print("  cei by subtype", sorted(by.items()))
