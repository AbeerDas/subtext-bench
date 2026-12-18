"""Aggregate-only checks for N26. Prints no rows."""
import re, sys
from statistics import fmean
from collections import Counter
REPO = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench"
sys.path.insert(0, REPO)
sys.dont_write_bytecode = True
import study_cases as sc

TSV = "/Users/abeerdas/Downloads/circa-data.tsv"
CSC = "/Users/abeerdas/Downloads/data_part2.csv"
CEI = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work/cei"
QUOTE = re.compile(r"[\"“”]|'[^']{3,}'")
SPEECH = re.compile(r"\b(said|says|asked|asks|told|tells|texted|texts|messaged|wrote|replied|mentioned|commented|posted|announced)\b", re.I)
PRIOR = re.compile(r"\b(earlier|yesterday|last (week|time|night|month)|before|previously|again|already|after)\b", re.I)

for task in ("pairs", "contrast"):
    cs = sc.cases(task, TSV)
    views = set(cs[0].views)
    y = [len(c.views["full"]["Y"].split()) for c in cs]
    x = [len(c.views["full"]["X"].split()) for c in cs]
    ctx = [c.views["full"]["context"] for c in cs]
    cl = [len(t.split()) for t in ctx]
    print(task, "n", len(cs), "views", sorted(views), "fields in full", sorted(cs[0].views["full"]))
    print(f"  reply words mean {fmean(y):.2f} max {max(y)}; question words mean {fmean(x):.2f}; distinct settings {len(set(ctx))}; setting words mean {fmean(cl):.1f} max {max(cl)}")
    print(f"  settings with quote {sum(bool(QUOTE.search(t)) for t in set(ctx))}, with speech verb {sum(bool(SPEECH.search(t)) for t in set(ctx))}, with prior-time word {sum(bool(PRIOR.search(t)) for t in set(ctx))}")

cei = list(sc.cei_cases(CEI))
sit = [c.views["full"]["situation"] for c in cei]
utt = [c.views["full"]["utterance"] for c in cei]
print("cei n", len(cei), "full fields", sorted(cei[0].views["full"]))
print(f"  situation words mean {fmean(len(s.split()) for s in sit):.1f}; utterance words mean {fmean(len(u.split()) for u in utt):.1f}")
print(f"  situations with quote mark {sum(bool(QUOTE.search(s)) for s in sit)}, with speech verb {sum(bool(SPEECH.search(s)) for s in sit)}, with prior-time word {sum(bool(PRIOR.search(s)) for s in sit)}")
csc = list(sc.csc_cases(CSC))
sit = [c.views["full"]["situation"] for c in csc]
print("csc n", len(csc), "full fields", sorted(csc[0].views["full"]), "distinct situations", len(set(sit)))
us = set(sit)
print(f"  situation words mean {fmean(len(s.split()) for s in us):.1f}; replies words mean {fmean(len(c.views['full']['reply'].split()) for c in csc):.1f}")
print(f"  distinct situations with quote mark {sum(bool(QUOTE.search(s)) for s in us)}, with speech verb {sum(bool(SPEECH.search(s)) for s in us)}, with prior-time word {sum(bool(PRIOR.search(s)) for s in us)}")
