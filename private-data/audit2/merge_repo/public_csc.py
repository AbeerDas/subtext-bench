"""Describe CSC Part 2 locally. No model calls. Only aggregates leave memory."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import fmean

REFERENCE_SHA256 = "612f37785daf7968cfa7cb62302af51d22c2856bcce249477bd579bdfb8904d7"
ROLES = ("best_friend", "colleague")
FIELDS = ("global_speaker", "global_context_name", "global_evaluator",
          "interlocutor_relationship", "context_text", "response_text",
          "sarcasm_score_by_speaker", "sarcasm_score_by_evaluator")


@dataclass(frozen=True)
class Response:
    writer: str
    context_id: str
    role: str
    context: str
    reply: str
    score: int
    observers: tuple

    @property
    def high(self):
        return sum(score >= 4 for score in self.observers)

    @property
    def opposite(self):
        return self.high <= 1 if self.score >= 4 else self.high >= 3


def read_groups(stream):
    reader = csv.DictReader(stream, strict=True)
    fields = reader.fieldnames or []
    if len(fields) != len(set(fields)) or not set(FIELDS) <= set(fields):
        raise ValueError("Expected CSC Part 2 CSV with unique column names")
    metadata, ratings = {}, defaultdict(dict)
    context_ids, panels = {}, {}
    for row in reader:
        if None in row or None in row.values() or any(not row[k].strip() for k in FIELDS):
            raise ValueError(f"Missing field or malformed row at line {reader.line_num}")
        writer, cid, observer, role, context, reply, own, other = (row[k] for k in FIELDS)
        if role not in ROLES or any(s not in ("1", "2", "3", "4", "5", "6") for s in (own, other)):
            raise ValueError(f"Unknown relationship or invalid rating at line {reader.line_num}")
        key = (writer, cid)
        item = (role, context, reply, int(own))
        if (metadata.setdefault(key, item) != item or
                context_ids.setdefault(cid, (role, context)) != (role, context)):
            raise ValueError(f"Inconsistent response or context at line {reader.line_num}")
        if observer in ratings[key]:
            raise ValueError(f"Duplicate evaluator for one response at line {reader.line_num}")
        ratings[key][observer] = int(other)
    if not metadata or any(len(scores) != 4 for scores in ratings.values()):
        raise ValueError("Expected nonempty Part 2 data with four evaluators per response")
    for (writer, _), scores in ratings.items():
        if panels.setdefault(writer, set(scores)) != set(scores):
            raise ValueError("Expected a consistent evaluator panel for each writer")
    evaluators = {observer for ids in panels.values() for observer in ids}
    if len(evaluators) != 4 * len(panels):
        raise ValueError("Expected separate evaluator panels for each writer")
    rows = [Response(*key, *item, tuple(ratings[key].values())) for key, item in metadata.items()]
    return rows, len(evaluators)


def summary(rows):
    votes = Counter((r.score >= 4, r.high) for r in rows)
    return dict(n=len(rows), writer_high=sum(r.score >= 4 for r in rows),
                evaluator_high=sum(r.high for r in rows),
                writer_mean=fmean(r.score for r in rows),
                evaluator_mean=fmean(fmean(r.observers) for r in rows),
                split=votes[False, 2] + votes[True, 2],
                higher=votes[False, 3] + votes[False, 4],
                lower=votes[True, 0] + votes[True, 1],
                opposite=sum(r.opposite for r in rows))


def contrast(rows, key):
    """Friend minus colleague, weighting each shared writer or text equally."""
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows:
        groups[key(row)][row.role].append(row)
    pairs = [(g[ROLES[0]], g[ROLES[1]]) for g in groups.values() if len(g) == 2]
    result = dict(total=len(groups), paired=len(pairs))
    if pairs:
        def gap(measure):
            return fmean(fmean(map(measure, a)) - fmean(map(measure, b)) for a, b in pairs)
        result.update(writer_mean=gap(lambda r: r.score),
                      evaluator_mean=gap(lambda r: fmean(r.observers)),
                      opposite_rate=gap(lambda r: r.opposite))
    return result


def analyze(stream):
    rows, observers = read_groups(stream)
    by_role = {role: [r for r in rows if r.role == role] for role in ROLES}
    if not all(by_role.values()):
        raise ValueError("Expected responses for both relationships")
    roles = {role: summary(group) for role, group in by_role.items()}
    return dict(responses=len(rows), ratings=4 * len(rows), evaluators=observers,
                context_ids=len({r.context_id for r in rows}),
                roles=roles,
                pooled_gap=fmean(r.opposite for r in by_role[ROLES[0]]) -
                           fmean(r.opposite for r in by_role[ROLES[1]]),
                writer=contrast(rows, lambda r: r.writer),
                context=contrast(rows, lambda r: r.context),
                writer_context=contrast(rows, lambda r: (r.writer, r.context))["paired"],
                context_reply=contrast(rows, lambda r: (r.context, r.reply))["paired"])


def report(result):
    print(f"{result['ratings']} ratings, {result['responses']} responses, "
          f"{result['evaluators']} evaluators, {result['context_ids']} context IDs")
    print("Sarcasm scores 1-6. High = 4-6. Opposite = at least 3 of 4 opposite the writer.")
    for role, g in result["roles"].items():
        n = g["n"]
        print(f"{role}: {n} responses | mean writer {g['writer_mean']:.3f}, "
              f"evaluator {g['evaluator_mean']:.3f}")
        print(f"  High writer {g['writer_high']}/{n} ({g['writer_high']/n:.1%}), "
              f"evaluator {g['evaluator_high']}/{4*n} ({g['evaluator_high']/(4*n):.1%})")
        print(f"  Opposite {g['opposite']} ({g['opposite']/n:.1%}), "
              f"observers higher {g['higher']}, lower {g['lower']}, "
              f"tied {g['split']} ({g['split']/n:.1%})")
    print(f"Best friend minus colleague, pooled opposite: "
          f"{100*result['pooled_gap']:+.2f} percentage points")
    print("Best friend minus colleague, equal weight per shared unit")
    for unit in ("writer", "context"):
        g = result[unit]
        print(f"{unit}: {g['paired']}/{g['total']} in both conditions")
        if g["paired"]:
            print(f"  Writer {g['writer_mean']:+.3f}, evaluator {g['evaluator_mean']:+.3f}, "
                  f"opposite {100*g['opposite_rate']:+.2f} percentage points")
    print(f"Across both roles: {result['writer_context']} exact writer/context pairs, "
          f"{result['context_reply']} exact context/reply pairs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="CSC data_part2.csv without demographics")
    args = parser.parse_args()
    try:
        with args.csv.open("rb") as handle:
            digest = hashlib.sha256(handle.read()).hexdigest()
        print(f"SHA256 {digest}")
        if digest != REFERENCE_SHA256:
            print("Different bytes from the documented release. Check the file version.")
        with args.csv.open(encoding="utf-8-sig", newline="") as handle:
            report(analyze(handle))
    except (ValueError, csv.Error, OSError) as error:
        parser.error(str(error))
