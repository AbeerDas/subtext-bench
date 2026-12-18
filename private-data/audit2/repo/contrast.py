"""Enriched Circa challenge. Two votes select each row. Three others score it."""
import argparse
import hashlib
from itertools import combinations
from pathlib import Path

import circa_pairs as cp
import circa_task as ct
from circa_baseline import tokenize
from public_circa import iter_circa
from study_cases import CIRCA_SHA, Case, check

VERSION = "contrast-v1"
QUESTION = "How will X interpret Y's answer to X's question?"


def vote_order(cid):
    """Use the original zero-based vote positions, independent of their labels."""
    return sorted(range(5), key=lambda j: cp.digest([VERSION, cid.strip(), j]))


def screen(cid, votes):
    if len(votes) != 5:
        return None
    i, j = vote_order(cid)[:2]
    return votes[i] if votes[i] == votes[j] and votes[i] in ("Yes", "No") else None


def select(rows, panels, exclude_ids):
    """Return shift pairs first, then their matched stable controls. No scoring."""
    ids = [r["id"].strip() for r in rows]
    blocked = set(exclude_ids)
    if (len(rows) != len(panels) or len(set(ids)) != len(ids)
            or "" in ids or not blocked <= set(ids)):
        raise ValueError("Inconsistent row IDs, exclusions or panel count")
    components = cp.components(rows)
    answers = [tokenize(r["answer-Y"]) for r in rows]
    used_q = {components[i] for i, cid in enumerate(ids) if cid in blocked}
    used_a = {answers[i] for i, cid in enumerate(ids) if cid in blocked}

    def available(i, j):
        return (components[i] != components[j] and components[i] not in used_q
                and components[j] not in used_q and answers[i] and answers[i] not in used_a)

    def reserve(i, j):
        used_q.update((components[i], components[j]))
        used_a.add(answers[i])

    shifts, controls = [], []
    for (setting, _), indices in cp.pool(rows).items():
        for i, j in combinations(sorted(indices, key=ids.__getitem__), 2):
            if not available(i, j):
                continue
            left, right = screen(ids[i], panels[i]), screen(ids[j], panels[j])
            if left is None or right is None:
                continue
            tie = cp.digest([VERSION, ids[i], ids[j]])
            bucket = shifts if left != right else controls
            bucket.append((tie, setting, i, j))

    picked = []
    for _, setting, i, j in sorted(shifts):
        if available(i, j):
            reserve(i, j)
            picked.append((setting, i, j))
    if not picked:
        raise ValueError("No eligible contrast pairs")
    matched = []
    for setting, source, _ in picked:
        candidates = [(abs(len(answers[i]) - len(answers[source])), tie, i, j)
                      for tie, context, i, j in controls if context == setting and available(i, j)]
        if not candidates:
            raise ValueError("Missing same-setting control. Refusing to drop a shift.")
        _, _, i, j = min(candidates)
        reserve(i, j)
        matched.append(("stable", i, j))
    return [("shift", i, j) for _, i, j in picked] + matched


def materialize(rows, panels, pairs):
    """Use only held-out judgments, even if they contradict both screening votes."""
    result = []
    for unit, (group, i, j) in enumerate(pairs):
        for index in (i, j):
            row = rows[index]
            held = [panels[index][k] for k in vote_order(row["id"])[2:]]
            item = ct.make_item(row, held)
            if sum(item.counts) != 3:
                raise ValueError("Missing or unknown scoring vote")
            result.append(Case(item.case_id, group, str(unit), {"full": ct.body(item)},
                               QUESTION, ct.ORDER, item.counts))
    return result


def contrast_cases(path):
    """Load the pinned TSV. Keep groups and paired IDs out of model inputs."""
    source = Path(path).expanduser()
    check(source, CIRCA_SHA)
    with source.open(encoding="utf-8-sig", newline="") as stream:
        rows, panels = zip(*iter_circa(stream))
    excluded = {x.case_id.removeprefix("circa-") for split in ("smoke", "pairs")
                for x in ct.load_items(source, split)}
    selection = select(rows, panels, excluded)
    if len(excluded) != 300 or len(selection) != 100:
        raise ValueError("Unexpected development or challenge size")
    return materialize(rows, panels, selection)


def id_digest(items):
    return hashlib.sha256("".join(x.key + "\n" for x in items).encode()).hexdigest()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("tsv", type=Path)
    rows = contrast_cases(cli.parse_args().tsv)
    print(f"{len(rows)} rows, {len(set(r.unit for r in rows))} pairs, ID SHA-256 {id_digest(rows)}")
