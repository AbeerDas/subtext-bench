"""Leakage and shortcut checks on the word-count result. Aggregates only."""
import os, re
from collections import Counter, defaultdict
from statistics import fmean

import circa_baseline as cb
import grade
from public_circa import iter_circa
from study_cases import cases

TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
with open(TSV, encoding="utf-8-sig", newline="") as f:
    recs = list(iter_circa(f))
ex = {}
for row, labels in recs:
    v = Counter(labels)
    ex[row["id"].strip()] = cb.Example(row["context"].strip(), cb.tokenize(row["question-X"]),
                                      cb.tokenize(row["canquestion-X"]), cb.tokenize(row["answer-Y"]),
                                      tuple(v[k] for k in cb.CLASSES))
by_answer_ctx = defaultdict(set)
for i, e in ex.items():
    by_answer_ctx[e.answer].add(e.context)

YESNO = re.compile(r"\b(yes|yeah|yep|yup|sure|no|nope|nah|not|never|n't|dont|don't|definitely|absolutely|love)\b")
for task in ("pairs", "contrast"):
    rows = cases(task, TSV)
    ids = [r.key.removeprefix("circa-") for r in rows]
    dup = [len(by_answer_ctx[ex[i].answer] - {ex[i].context}) > 0 for i in ids]
    lens = [len(ex[i].answer) for i in ids]
    explicit = [bool(set(ex[i].answer) & {"yes", "no", "yeah", "nope", "nah", "yep", "yup"}) for i in ids]
    neg = [bool(set(ex[i].answer) & {"not", "never", "no", "don", "t", "can", "won"}) for i in ids]
    print(task, "rows", len(rows), "reply text also in another situation", sum(dup),
          "median reply tokens", sorted(lens)[len(lens)//2], "mean", round(fmean(lens), 1),
          "replies with yes/no/yeah/nope/nah/yep/yup", sum(explicit))
    # all-Circa reference for length and explicit share
    allx = list(ex.values())
    print("   all Circa median reply tokens", sorted(len(e.answer) for e in allx)[len(allx)//2],
          "share with explicit yes/no word", round(fmean(bool(set(e.answer) & {"yes","no","yeah","nope","nah","yep","yup"}) for e in allx), 3),
          "this sample share", round(fmean(explicit), 3))
