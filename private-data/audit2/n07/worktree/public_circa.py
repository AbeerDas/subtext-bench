"""Summarize reader agreement in a local Circa TSV. No network or model calls."""
import argparse
import csv
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path


COLUMNS = ("id", "context", "question-X", "canquestion-X", "answer-Y",
           "judgements", "goldstandard1", "goldstandard2")
LABELS = {
    "yes": "Yes",
    "no": "No",
    "probably yes / sometimes yes": "Probably yes / sometimes yes",
    "probably no": "Probably no",
    "yes, subject to some conditions": "Conditional yes",
    "in the middle, neither yes nor no": "In the middle",
    "i am not sure how x will interpret y's answer": "Unsure",
    "other": "Other",
}
RELAXED = {
    "Probably yes / sometimes yes": "Yes",
    "Probably no": "No",
    "Unsure": "In the middle",
}
CUES = {
    "i guess": re.compile(r"\bi\s+guess\b", re.I),
    "whatever": re.compile(r"\bwhatever\b", re.I),
    "maybe": re.compile(r"\bmaybe\b", re.I),
}
SITUATIONS = {
    "food": "Food preferences",
    "weekend": "Weekend plans",
    "books": "Reading",
    "new neighbour": "New neighbors",
    "colleagues": "Coworkers",
    "music": "Music",
    "travel": "Visiting",
    "childhood": "Old neighbors",
    "buying": "Buying a home",
    "switching": "Job change",
}
EXACT = ("i guess", "whatever", "maybe", "oh i can do it i guess", "oh whatever yeah")


def decode(value, line):
    key = value.strip().casefold().replace("’", "'")
    if key not in LABELS:
        raise ValueError(f"Line {line} has an unrecognized Circa label")
    return LABELS[key]


def read_votes(value, line):
    raw = value.split("#")
    if len(raw) not in (4, 5) or any(not part.strip() for part in raw):
        raise ValueError(f"Line {line} needs four or five nonempty votes separated by #")
    return [decode(part, line) for part in raw]


def winner(counts):
    label, count = counts.most_common(1)[0]
    return label if count >= 3 else "No majority"


def peer_loss(votes):
    """For each reader predict their vote with the other n-1, then average."""
    counts = Counter(votes)
    total = 0.0
    for held_out in votes:
        for label, count in counts.items():
            target = int(held_out == label)
            forecast = (count - target) / (len(votes) - 1)
            total += (forecast - target) ** 2
    return total / len(votes)


@dataclass
class Summary:
    rows: int = 0
    votes: Counter = field(default_factory=Counter)
    coverage: Counter = field(default_factory=Counter)
    majority: Counter = field(default_factory=Counter)
    relaxed: Counter = field(default_factory=Counter)
    unanimous: int = 0
    loss_sum: float = 0.0
    mismatches: Counter = field(default_factory=Counter)
    situations: dict = field(default_factory=dict)
    exact: Counter = field(default_factory=Counter)

    @property
    def relaxed_split(self):
        return self.relaxed["No majority"]

    def add(self, votes, gold):
        self.rows += 1
        self.votes.update(votes)
        self.coverage[len(votes)] += 1
        strict = winner(Counter(votes))
        relaxed = winner(Counter(RELAXED.get(v, v) for v in votes))
        self.majority[strict] += 1
        self.relaxed[relaxed] += 1
        self.mismatches["strict"] += strict != gold[0]
        self.mismatches["relaxed"] += relaxed != gold[1]
        self.unanimous += len(set(votes)) == 1
        self.loss_sum += len(votes) * peer_loss(votes)


def iter_circa(stream):
    """Yield original row and normalized votes. Keep raw rows local."""
    reader = csv.DictReader(stream, delimiter="\t")
    if tuple(reader.fieldnames or ()) != COLUMNS:
        raise ValueError("Expected the original Circa TSV header with these tab-separated fields: "
                         + ", ".join(COLUMNS))
    seen = set()
    for row in reader:
        line = reader.line_num
        if None in row or None in row.values():
            raise ValueError(f"Line {line} needs eight tab-separated fields")
        key = row["id"].strip()
        if not key or key in seen:
            raise ValueError(f"Line {line} needs a unique, nonempty ID")
        seen.add(key)
        yield row, read_votes(row["judgements"], line)
    if not seen:
        raise ValueError("The file contains a header but no data")


def analyze(stream):
    groups = {name: Summary() for name in ("All pairs", *CUES, "None of these")}
    overall = groups["All pairs"]
    for line, (row, votes) in enumerate(iter_circa(stream), 2):
        gold = ["No majority" if row[key].strip() in ("NA", "N/A") else decode(row[key], line)
                for key in ("goldstandard1", "goldstandard2")]
        overall.add(votes, gold)
        matches = [name for name, pattern in CUES.items() if pattern.search(row["answer-Y"])]
        for name in matches or ["None of these"]:
            groups[name].add(votes, gold)
        phrase = " ".join(re.findall(r"\w+", row["answer-Y"].casefold()))
        if phrase in EXACT:
            overall.exact[phrase] += 1
        context = row["context"].casefold()
        topic = next((name for word, name in SITUATIONS.items() if word in context), "Unmapped")
        counts = overall.situations.setdefault(topic, Counter())
        counts.update(matches)
        counts["pairs"] += 1
        counts["missing"] += gold[0] == "No majority"
    return groups


def report(groups):
    print("Circa reader agreement on indirect answers")
    print(f"{'Answer contains':<17}{'Pairs':>8}{'Votes':>9}{'Unanimous':>12}"
          f"{'No majority':>14}{'Peer Brier':>13}")
    for name, group in groups.items():
        n = group.rows
        votes = sum(group.votes.values())
        if n:
            print(f"{name:<17}{n:>8}{votes:>9}{group.unanimous / n:>12.1%}"
                  f"{group.majority['No majority'] / n:>14.1%}{group.loss_sum / votes:>13.4f}")
        else:
            print(f"{name:<17}{0:>8}{0:>9}{'--':>12}{'--':>14}{'--':>13}")
    print("Cues may overlap. Peer Brier predicts each vote from the rest (lower is better).")
    group = groups["All pairs"]
    print(f"Pairs with 4 votes: {group.coverage[4]}. With 5 votes: {group.coverage[5]}.")
    print(f"\n{'Interpretation':<32}{'Votes':>10}{'Strict pairs':>14}{'Relaxed pairs':>15}")
    for label in (*LABELS.values(), "No majority"):
        raw = group.votes[label] if label != "No majority" else "--"
        relaxed = group.relaxed[label] if label not in RELAXED else "--"
        print(f"{label:<32}{raw:>10}{group.majority[label]:>14}{relaxed:>15}")
    print(f"Disagreements with supplied gold out of {group.rows} pairs: "
          f"strict {group.mismatches['strict']}, relaxed {group.mismatches['relaxed']}.")
    print(f"\n{'Situation':<18}{'Pairs':>8}{'Strict NA':>12}{'i guess':>10}{'whatever':>10}{'maybe':>9}")
    for topic in (*SITUATIONS.values(), "Unmapped"):
        if topic in group.situations:
            c = group.situations[topic]
            print(f"{topic:<18}{c['pairs']:>8}{c['missing']:>12}{c['i guess']:>10}"
                  f"{c['whatever']:>10}{c['maybe']:>9}")
    print("\nWhole-answer counts ignoring case and punctuation:")
    for phrase in EXACT:
        print(f"{phrase:<24}{group.exact[phrase]:>6}")
    for cue in ("i guess", "whatever"):
        for kind, counts in (("strict", groups[cue].majority), ("relaxed", groups[cue].relaxed)):
            print(f"{cue} ({kind}): "
                  + (", ".join(f"{k} {v}" for k, v in counts.most_common()) or "--"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tsv", type=Path, help="path to the original circa-data.tsv")
    args = parser.parse_args()
    try:
        with args.tsv.open(encoding="utf-8-sig", newline="") as stream:
            report(analyze(stream))
    except (OSError, csv.Error, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
