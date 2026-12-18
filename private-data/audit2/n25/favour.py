"""Aggregate-only: CEI and CSC items where the situation is a request and the reply reads as agreement. Counts only."""
import re
import sys
from collections import Counter
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
import study_cases as sc
CSC = "/Users/abeerdas/Downloads/data_part2.csv"
CEI = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work/cei"
REQ = re.compile(r"\bask(s|ed)\b[^.]{0,60}\b(to|if|for)\b|\bfavou?r\b|\brequest(s|ed)?\b", re.I)
AGREE = re.compile(r"^\W*(sure|of course|happy to|no problem|yeah|yes|ok|okay|fine|absolutely|alright|all right)\b|\bi'?ll (do|take|cover|handle|help|get|make)\b|\bi can (do|take|help|cover|grab|handle|make)\b|\bi guess\b|\bi suppose\b", re.I)
HEDGE = re.compile(r"\bi guess\b|\bi suppose\b|\bwhatever\b|\bfine\b", re.I)
for task, path, ukey in (("cei", CEI, "utterance"), ("csc", CSC, "reply")):
    cases = sc.cases(task, path)
    both = Counter(); req = Counter(); bh = Counter(); maj = Counter()
    for c in cases:
        f = c.views["full"]
        r = bool(REQ.search(f["situation"]))
        a = bool(AGREE.search(f[ukey]))
        h = bool(HEDGE.search(f[ukey]))
        req[c.group] += r
        both[c.group] += r and a
        bh[c.group] += r and a and h
        if task == "cei" and r and a:
            top = max(range(len(c.options)), key=lambda i: c.counts[i])
            maj[c.options[top] if c.counts[top] >= 2 else "split"] += 1
    print(task, "request situations by group", dict(req))
    print(task, "request situation + agreement-form reply", dict(both), "total", sum(both.values()))
    print(task, "  ...of which hedged (i guess/i suppose/whatever/fine)", dict(bh), "total", sum(bh.values()))
    if task == "cei":
        print("cei request+agree reader majority emotion", dict(maj))
