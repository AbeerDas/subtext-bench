"""Offline, leave-one-situation-out text baselines for Circa. Prints aggregates only."""
import argparse
import csv
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

from public_circa import LABELS, SITUATIONS, iter_circa

CLASSES = tuple(LABELS.values())
N = len(CLASSES)
METHODS = ("prior", "question", "answer", "both")


def tokenize(text):
    return tuple(re.findall(r"\w+", text.casefold()))


@dataclass(frozen=True)
class Example:
    context: str
    question: tuple
    canonical: tuple
    answer: tuple
    counts: tuple

    @property
    def keys(self):
        return {self.question, self.canonical} - {()}


def load(stream):
    rows = []
    for row, labels in iter_circa(stream):
        context = row["context"].strip()
        q, a = tokenize(row["question-X"]), tokenize(row["answer-Y"])
        if not context or not q or not a:
            raise ValueError("Missing situation, question or answer tokens")
        votes = Counter(labels)
        rows.append(Example(context, q, tokenize(row["canquestion-X"]), a,
                            tuple(votes[k] for k in CLASSES)))
    return rows


def folds(rows):
    """Exclude training questions matching either held-out question form."""
    groups = defaultdict(list)
    for row in rows:
        groups[row.context].append(row)
    if len(groups) < 2:
        raise ValueError("Need at least two situations")
    for test in groups.values():
        blocked = {k for row in test for k in row.keys}
        train = [row for row in rows if row.context != test[0].context
                 and blocked.isdisjoint(row.keys)]
        if not train:
            raise ValueError("No training examples remain after blocking repeated questions")
        yield train, test


def fit_field(train, field):
    """Add-one smoothed multinomial probabilities, with one unit of mass per row."""
    counts = defaultdict(lambda: [0.0] * N)
    totals = [0.0] * N
    for row in train:
        words = getattr(row, field)
        n = sum(row.counts)
        for i, count in enumerate(row.counts):
            if count:
                weight = count / n
                totals[i] += len(words) * weight
                for word in words:
                    counts[word][i] += weight
    return {word: tuple(math.log((1 + c) / (len(counts) + t))
                        for c, t in zip(vector, totals))
            for word, vector in counts.items()}


def predict(train, test):
    """Question and answer are conditionally independent given the vote label."""
    mass = [1.0] * N
    for row in train:
        n = sum(row.counts)
        for i, count in enumerate(row.counts):
            mass[i] += count / n
    log_prior = [math.log(x / sum(mass)) for x in mass]
    prior = softmax(log_prior)
    questions = fit_field(train, "question")
    answers = fit_field(train, "answer")

    def evidence(words, weights):
        scores = [0.0] * N
        for word in words:
            if word in weights:
                for i, value in enumerate(weights[word]):
                    scores[i] += value
        return scores

    for row in test:
        q = evidence(row.question, questions)
        a = evidence(row.answer, answers)
        yield (prior,
               softmax([p + x for p, x in zip(log_prior, q)]),
               softmax([p + y for p, y in zip(log_prior, a)]),
               softmax([p + x + y for p, x, y in zip(log_prior, q, a)]))


def softmax(logits):
    top = max(logits)
    weights = [math.exp(v - top) for v in logits]
    total = sum(weights)
    return [w / total for w in weights]


def brier(p, counts):
    """Unscaled multiclass loss against individual reader votes, averaged per pair."""
    return sum(n * sum((prob - (i == j)) ** 2 for j, prob in enumerate(p))
               for i, n in enumerate(counts) if n) / sum(counts)


def evaluate(rows):
    report = []
    for index, (train, test) in enumerate(folds(rows), 1):
        per_pair, pooled = Counter(), Counter()
        votes = 0
        for row, predictions in zip(test, predict(train, test)):
            n = sum(row.counts)
            votes += n
            for method, p in zip(METHODS, predictions):
                value = brier(p, row.counts)
                per_pair[method] += value
                pooled[method] += n * value
        topic = next((name for word, name in SITUATIONS.items()
                      if word in test[0].context.casefold()), "Unmapped")
        report.append(dict(fold=index, situation=topic, train=len(train), test=len(test), votes=votes,
                           excluded=len(rows) - len(train) - len(test),
                           by_pair={m: per_pair[m] / len(test) for m in METHODS},
                           by_vote={m: pooled[m] / votes for m in METHODS}))
    return report


def aggregate(report):
    return {key: {m: sum(r[key][m] * r[weight] for r in report) / sum(r[weight] for r in report)
                  for m in METHODS} for key, weight in (("by_pair", "test"), ("by_vote", "votes"))}


def display(report):
    print("Circa strict Brier loss (lower is better). Each fold averages reader votes.")
    print(f"{'Fold':>5} {'Situation':<18} {'Train':>7} {'Blocked':>8} {'Pairs':>6} {'Votes':>7}"
          + "".join(f"{m:>11}" for m in METHODS))
    for r in report:
        print(f"{r['fold']:5} {r['situation']:<18} {r['train']:7} {r['excluded']:8} {r['test']:6} {r['votes']:7}"
              + "".join(f"{r['by_vote'][m]:11.6f}" for m in METHODS))
    for key, scores in aggregate(report).items():
        print(f"{key:>56}" + "".join(f"{scores[m]:11.6f}" for m in METHODS))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("tsv", type=Path)
    args = cli.parse_args()
    try:
        with args.tsv.open(encoding="utf-8-sig", newline="") as source:
            display(evaluate(load(source)))
    except (OSError, ValueError, csv.Error) as error:
        cli.error(str(error))
