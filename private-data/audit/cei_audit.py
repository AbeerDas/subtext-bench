"""Aggregate-only CEI sampling audit: near duplicates, role templates, panels, gold on three-way splits."""
import csv, re, sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import fmean, median

CEI = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work/cei")
KINDS = ["deflection-misdirection", "mixed-signals", "passive-aggression", "sarcasm-irony", "strategic-politeness"]
EMO = ("anger", "anticipation", "disgust", "fear", "joy", "sadness", "surprise", "trust")
tok = lambda s: set(re.findall(r"\w+", s.casefold()))
STOP = set("the a an to of and in on at for is was your you i it that this with my me be are as".split())

data = []
names = []
for k in KINDS:
    with (CEI / f"data_{k}.csv").open(encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        cols = [c for c in rd.fieldnames if c.startswith("sl_plutchik_primary_")]
        names.append(frozenset(cols))
        for row in rd:
            votes = [row[c] for c in cols]
            data.append(dict(kind=k, id=row["id"].strip(), sit=row["sd_situation"], utt=row["sd_utterance"],
                             sp=row["sd_speaker_role"].strip().casefold(), li=row["sd_listener_role"].strip().casefold(),
                             votes=votes, gold=row["gold_standard"].strip().casefold()))
print(f"Scenarios {len(data)}; distinct annotator column sets {len(set(names))}; "
      f"distinct annotator names overall {len(set().union(*names))}; any shared across subtypes {len(set().union(*names)) < sum(map(len, names))}")

# Near duplicates by content-word Jaccard of situation + utterance
def cw(d):
    return tok(d["sit"] + " " + d["utt"]) - STOP
J = []
for a, b in combinations(range(len(data)), 2):
    x, y = cw(data[a]), cw(data[b])
    J.append((len(x & y) / len(x | y), data[a]["kind"] == data[b]["kind"], data[a]["id"] == data[b]["id"]))
for t in (0.3, 0.4, 0.5):
    print(f"Scenario pairs with content-word Jaccard >= {t}: {sum(j >= t for j, s, i in J)} "
          f"(same subtype {sum(j >= t and s for j, s, i in J)})")
same_id = [j for j, s, i in J if i and not s]
diff_id = [j for j, s, i in J if not i and not s]
print(f"Cross-subtype pairs sharing a numeric ID: {len(same_id)}, mean Jaccard {fmean(same_id):.3f} vs other cross-subtype pairs {fmean(diff_id):.3f}")

# Role templates
rp = Counter((d["sp"], d["li"]) for d in data)
print(f"Distinct speaker/listener role pairs {len(rp)}; top 5 counts {[n for _, n in rp.most_common(5)]}; "
      f"distinct speaker roles {len({d['sp'] for d in data})}")
ut = Counter(" ".join(re.findall(r'\w+', d['utt'].casefold())) for d in data)
print(f"Utterances repeating: {sum(n for n in ut.values() if n > 1)} rows")
print(f"Median situation words {median(len(d['sit'].split()) for d in data)}, utterance words {median(len(d['utt'].split()) for d in data)}")

# Subtype label base rates (panel-specific) and how much subtype alone predicts
for k in KINDS:
    c = Counter(v.casefold() for d in data if d["kind"] == k for v in d["votes"])
    top = c.most_common(2)
    print(f"{k}: top labels {[(l, f'{n/180:.0%}') for l, n in top]}, unanimous {sum(len(set(d['votes']))==1 for d in data if d['kind']==k)}/60, "
          f"three-way {sum(len(set(d['votes']))==3 for d in data if d['kind']==k)}/60")

# Gold on three-way splits: how predictable from a negativity rule
NEG_ORDER = ["anger", "disgust", "fear", "sadness", "surprise", "anticipation", "trust", "joy"]
three = [d for d in data if len(set(v.casefold() for v in d["votes"])) == 3]
in_votes = sum(d["gold"] in {v.casefold() for v in d["votes"]} for d in three)
rule = sum(min({v.casefold() for v in d["votes"]}, key=NEG_ORDER.index) == d["gold"] for d in three)
first = sum(d["votes"][0].casefold() == d["gold"] for d in three)
pos = Counter(next((k for k, v in enumerate(d["votes"]) if v.casefold() == d["gold"]), None) for d in three)
print(f"Three-way splits {len(three)}: gold among the three votes {in_votes}; matches a fixed negativity order {rule}; "
      f"gold position among annotator columns {dict(pos)}")
maj = [d for d in data if len(set(v.casefold() for v in d["votes"])) < 3]
agree = sum(Counter(v.casefold() for v in d["votes"]).most_common(1)[0][0] == d["gold"] for d in maj)
print(f"Majority cases {len(maj)}: gold equals majority {agree}")
