"""Prepare blind text-rating sheets from authored scenarios. No API calls."""
import argparse
import csv
import hashlib
import json
import random
from pathlib import Path

from subtext_demo import CASES, REQUEST, REPLY

AXES = {
    "commitment": ("yes", "conditional", "no", "unclear"),
    "willingness": ("comfortable", "reluctant", "unclear"),
    "irritation": ("signs", "no_sign", "unclear"),
}
EXAMPLE = {
    "family": "cake",
    "welcome": CASES[0].earlier,
    "competing": CASES[1].earlier,
    "request": REQUEST,
    "subtle": REPLY,
    "plain": "sam: oh i can do it",
}


def expand(families):
    """Return six versions per family and keep the condition out of the chat."""
    if not isinstance(families, list) or not families:
        raise ValueError("Expected a nonempty JSON list of family records")
    seen, rows = set(), []
    for row in families:
        if not isinstance(row, dict) or set(row) != set(EXAMPLE):
            raise ValueError(f"Use exactly these fields: {list(EXAMPLE)}")
        if not all(isinstance(v, str) and v.strip() for v in row.values()):
            raise ValueError("Every field needs a nonempty string")
        family = row["family"]
        if family != family.strip() or family in seen:
            raise ValueError("Duplicate family ID or ID with outer whitespace")
        seen.add(family)
        if (row["subtle"].strip() == row["plain"].strip()
                or row["welcome"].strip() == row["competing"].strip()):
            raise ValueError("Both histories and both replies must differ")
        for history in ("welcome", "competing", "short"):
            for variant in ("subtle", "plain"):
                messages = [row.get(history), row["request"], row[variant]]
                rows.append(dict(family=family, history=history, variant=variant,
                                 chat="\n".join(m for m in messages if m)))
    return rows


def assign(families, seed=42, votes=5):
    """Each reader gets one view per family. Each view gets exactly 'votes' readers."""
    if type(votes) is not int or votes < 1:
        raise ValueError("Choose a positive integer for votes")
    rows = expand(families)
    rng = random.Random(seed)
    # Changing any conversation invalidates the old round's model joins.
    # An opaque prefix also keeps spreadsheets from rounding long IDs.
    manifest = json.dumps([seed, rows], sort_keys=True, ensure_ascii=False).encode()
    digest = hashlib.sha256(manifest).digest()
    ids = ["c" + hashlib.sha256(digest + str(i).encode()).hexdigest()[:20]
           for i in range(len(rows))]
    if len(set(ids)) != len(rows):
        raise ValueError("ID collision, choose a different seed")
    rows = [dict(case_id=str(i), **row) for i, row in zip(ids, rows)]
    sheets = [[] for _ in range(6 * votes)]
    for start in range(0, len(rows), 6):
        batch = rows[start:start + 6] * votes
        rng.shuffle(batch)
        for sheet, item in zip(sheets, batch):
            sheet.append({"case_id": item["case_id"], "chat": item["chat"]})
    for sheet in sheets:
        rng.shuffle(sheet)
    return rows, sheets


def sheet_chat(chat):
    """Prevent spreadsheet formulas while preserving the original in the key."""
    return "'" + chat if chat.lstrip().startswith(("=", "+", "-", "@")) else chat


def write_sheets(families, destination, seed=42):
    rows, sheets = assign(families, seed=seed)
    if len({r["chat"] for r in rows}) != len(rows):
        raise ValueError("Repeated visible chat, review overlap before assignment")
    destination.mkdir(mode=0o700, parents=True, exist_ok=False)
    (destination / "facilitator-only.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    assignments = {f"reader-{i:02}.csv": [item["case_id"] for item in entries]
                   for i, entries in enumerate(sheets, 1)}
    (destination / "assignments.json").write_text(
        json.dumps(assignments, indent=2), encoding="utf-8")
    # Only the chat becomes prompt text. Keep metadata for local routing.
    model_rows = [{k: row[k] for k in ("case_id", "chat", "variant")} for row in rows]
    random.Random(seed + 1).shuffle(model_rows)
    with (destination / "model-input.jsonl").open("w", encoding="utf-8") as stream:
        for item in model_rows:
            stream.write(json.dumps(item, ensure_ascii=False) + "\n")
    for i, entries in enumerate(sheets, 1):
        with (destination / f"reader-{i:02}.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["case_id", "chat", *AXES])
            writer.writeheader()
            for item in entries:
                writer.writerow(dict(item, chat=sheet_chat(item["chat"])))
    print(f"{len(rows)} chats, {len(sheets)} reader sheets, {sum(map(len, sheets))} ratings planned.")
    print("Keep the key private. Give each reader only their assigned CSV and the rating guide.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--families", type=Path, help="JSON array of approved family records")
    parser.add_argument("--out", type=Path, help="New local directory for private sheets")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    families = json.loads(args.families.read_text(encoding="utf-8")) if args.families else [EXAMPLE]
    if args.out:
        write_sheets(families, args.out, args.seed)
    else:
        rows, sheets = assign(families, args.seed)
        if not args.families:
            print("Fictional example. Family record format:")
            print(json.dumps(EXAMPLE, indent=2))
        unit = "chat" if len(sheets[0]) == 1 else "chats"
        print(f"{len(rows)} chats. {len(sheets)} readers. {len(sheets[0])} {unit} per reader.")
