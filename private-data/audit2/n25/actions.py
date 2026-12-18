"""Aggregate-only: rough cue counts for the twelve social actions in CEI and CSC. Prints counts only."""
import re
import sys
from collections import Counter
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
import study_cases as sc
CSC = "/Users/abeerdas/Downloads/data_part2.csv"
CEI = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work/cei"
U = {
    "no worries exact": r"\bno worries\b",
    "no problem": r"\bno problem\b",
    "don't worry": r"\bdon'?t worry\b",
    "k/ok/okay alone": r"^\W*(k|ok|okay)\W*$",
    "reply <=2 words": None,
    "request form (could/would/can you, would it be possible, mind)": r"\b(could|would|can|will) you\b|\bwould it be possible\b|\bwould you mind\b|\bdo you mind\b",
    "if you have time / when you get a chance / only if": r"\bif you have (the )?time\b|\bwhen you (get|have) a (chance|minute|moment)\b|\bonly if\b|\bno pressure\b",
    "apology/repair": r"\bsorry\b|\bapologi[sz]e\b|\bmy bad\b",
    "acceptance (sure, of course, happy to, i'll, i can)": r"^\W*(sure|of course|happy to|no problem|yeah|yes|ok|okay|fine)\b|\bi'?ll (do|take|cover|handle|help|get)\b|\bi can (do|take|help|cover|grab|handle)\b",
    "whatever/your call/up to you": r"\bwhatever\b|\byour call\b|\bup to you\b|\bif you say so\b|\bi don'?t care\b",
    "credit (we all, team effort, glad, thanks everyone)": r"\bwe all\b|\bteam effort\b|\bglad\b|\bcredit\b|\bthanks (everyone|all|team)\b",
    "tease (nice one, good one, smooth, genius)": r"\bnice one\b|\bgood one\b|\bsmooth\b|\bgenius\b|\bway to go\b",
}
S = {
    "situation mentions ask/favor/request/help": r"\bask(s|ed|ing)?\b|\bfavou?r\b|\brequest(s|ed)?\b|\bhelp\b",
    "situation mentions credit/praise/recogni": r"\bcredit\b|\bprais\w*\b|\brecogni\w*\b|\backnowledg\w*\b",
    "situation mentions joke/tease": r"\bjok\w*\b|\btease\w*\b|\bteasing\b",
    "situation mentions apolog/conflict/argument": r"\bapolog\w*\b|\bargument\b|\bconflict\b|\bfight\b",
}
U = {k: (re.compile(v, re.I) if v else None) for k, v in U.items()}
S = {k: re.compile(v, re.I) for k, v in S.items()}
for task, path, ukey in (("cei", CEI, "utterance"), ("csc", CSC, "reply")):
    cases = sc.cases(task, path)
    hu, hs = Counter(), Counter()
    sit = set()
    for c in cases:
        t = c.views["full"][ukey]
        for k, p in U.items():
            if p is None:
                if len(t.split()) <= 2:
                    hu[k] += 1
            elif p.search(t):
                hu[k] += 1
        s = c.views["full"]["situation"]
        for k, p in S.items():
            if p.search(s):
                hs[k] += 1
    print(task, len(cases))
    for k, v in hu.items():
        print("  utter", k, v)
    for k, v in hs.items():
        print("  situ", k, v)
