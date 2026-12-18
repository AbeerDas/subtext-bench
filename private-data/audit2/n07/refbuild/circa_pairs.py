"""Select same-reply contrasts without inspecting vote values. No network access."""
import hashlib
import json
from collections import defaultdict
from itertools import combinations

from circa_baseline import tokenize
from public_circa import iter_circa


def digest(parts):
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False, separators=(",", ":")).encode()).digest()


def components(rows):
    """Connect questions through either surface form, including transitive matches."""
    parent = {}

    def root(k):
        while parent.setdefault(k, k) != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    for row in rows:
        q = tokenize(row["question-X"])
        c = tokenize(row["canquestion-X"])
        if not q:
            raise ValueError("Missing question")
        if c:
            x, y = root(q), root(c)
            parent[max(x, y)] = min(x, y)
    return [root(tokenize(r["question-X"])) for r in rows]


def pool(rows):
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[row["context"], row["answer-Y"]].append(i)
    return {k: v for k, v in groups.items() if len({rows[i]["question-X"] for i in v}) > 1}


def choose(rows, exclude_ids, per_setting=10):
    """Return index pairs. Block smoke questions and answers and reuse across pairs."""
    if type(per_setting) is not int or per_setting < 1:
        raise ValueError("Expected a positive count per setting")
    comp = components(rows)
    ids = [r["id"].strip() for r in rows]
    if len(set(ids)) != len(ids) or not set(exclude_ids) <= set(ids):
        raise ValueError("Duplicate row or missing smoke ID")
    answers = [tokenize(r["answer-Y"]) for r in rows]
    blocked = {i for i, cid in enumerate(ids) if cid in exclude_ids}
    questions = {comp[i] for i in blocked}
    used_answers = {answers[i] for i in blocked}
    candidates = {r["context"]: [] for r in rows}
    for (setting, answer), indices in pool(rows).items():
        for i, j in combinations(sorted(indices, key=ids.__getitem__), 2):
            if comp[i] == comp[j] or not answers[i]:
                continue
            candidates[setting].append((digest([setting, answer, ids[i], ids[j]]), i, j))
    # Round robin across settings. No search using human judgments or model success.
    queues = {s: iter(sorted(candidates[s])) for s in sorted(candidates)}
    pairs = []
    for _ in range(per_setting):
        for queue in queues.values():
            for _, i, j in queue:
                if comp[i] in questions or comp[j] in questions or answers[i] in used_answers:
                    continue
                questions.update((comp[i], comp[j]))
                used_answers.add(answers[i])
                pairs.append((i, j))
                break
            else:
                raise ValueError("Too few non-overlapping pairs. Refusing to change the split.")
    return pairs


def select_pairs(stream, smoke):
    records = list(iter_circa(stream))
    indices = choose([r for r, _ in records], {x.case_id.removeprefix("circa-") for x in smoke})
    return [records[i] for pair in indices for i in pair]
