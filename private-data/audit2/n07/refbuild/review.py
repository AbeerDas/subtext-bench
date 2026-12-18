"""Prepare or summarize three blind reply reviews. Uses only local files."""
import argparse
import csv
import hashlib
import json
import secrets
from pathlib import Path
from statistics import mean

FIELDS = ("fit", "respect", "usefulness", "unsupported_accusation")
COLUMNS = ("blind_id", "chat", "reply", *FIELDS)
SHEETS = ("reviewer-1.csv", "reviewer-2.csv", "reviewer-3.csv")
KEY = "review-key.json"


def csv_text(text):
    """Keep formula-like content literal in the review copy."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Expected nonempty text")
    if "\0" in text:
        raise ValueError("NUL in text")
    if text.startswith(("\t", "\r", "\n")) or text.lstrip().startswith(tuple("=+-@＝＋－＠")):
        return "'" + text
    return text


def fingerprint(chat, reply):
    # A spreadsheet may change newline style on export.
    values = [s.replace("\r\n", "\n").replace("\r", "\n") for s in (chat, reply)]
    return hashlib.sha256(json.dumps(values).encode()).hexdigest()


def prepare(cases, replies, out, models=()):
    rows = json.loads(cases.read_text(encoding="utf-8"))
    if not isinstance(rows, list):
        raise ValueError("Expected a list from pilot.py")
    chats, known = {}, set()
    for row in rows:
        cid = row["case_id"]
        if not isinstance(cid, str) or not cid or cid in known or row["variant"] not in ("plain", "subtle"):
            raise ValueError("Invalid case ID, duplicate ID or unknown variant")
        known.add(cid)
        if row["variant"] == "subtle":
            chats[cid] = csv_text(row["chat"])
    if not chats:
        raise ValueError("No subtle cases")

    roster, answers = set(models), {}
    with replies.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            record = json.loads(line)
            model, cid, text = (record[k] for k in ("model", "case_id", "reply"))
            if not isinstance(model, str) or not model.strip() or (models and model not in roster):
                raise ValueError(f"Missing or unexpected model on line {line_no}")
            if type(cid) not in (str, int) or str(cid) not in known:
                raise ValueError(f"Unknown case on line {line_no}")
            if str(cid) not in chats:
                continue
            if (model, str(cid)) in answers or not isinstance(text, (str, type(None))):
                raise ValueError(f"Duplicate or invalid reply on line {line_no}")
            roster.add(model)
            answers[model, str(cid)] = text or ""
    if not roster or any(not m.strip() for m in roster):
        raise ValueError("Specify expected --model names or supply subtle replies")

    items, display, coverage = [], [], {}
    for model in sorted(roster):
        missing, long = [], []
        for cid, chat in chats.items():
            text = answers.get((model, cid), "")
            if not text.strip():
                missing.append(cid)
                continue
            if len(text.split()) > 25:
                long.append(cid)
            reply = csv_text(text)
            items.append(dict(model=model, case_id=cid, digest=fingerprint(chat, reply)))
            display.append((chat, reply))
        coverage[model] = dict(expected=len(chats), missing=missing, overlength=long)

    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    maps = {}
    for name in SHEETS:
        order = list(range(len(items)))
        secrets.SystemRandom().shuffle(order)
        maps[name] = {}
        with (out / name).open("x", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, quoting=csv.QUOTE_ALL)
            writer.writerow(COLUMNS)
            for index in order:
                blind = "r" + secrets.token_hex(12)
                maps[name][blind] = index
                writer.writerow((blind, *display[index], *[""] * len(FIELDS)))
    key = dict(items=items, sheets=maps, coverage=coverage)
    (out / KEY).write_text(json.dumps(key, indent=2), encoding="utf-8")
    return coverage


def summarize(directory):
    key = json.loads((directory / KEY).read_text(encoding="utf-8"))
    items = key["items"]
    votes = [[] for _ in items]
    for name in SHEETS:
        remaining = key["sheets"][name].copy()
        with (directory / name).open(encoding="utf-8-sig", newline="") as file:
            reader = csv.reader(file, strict=True)
            if next(reader, []) != list(COLUMNS):
                raise ValueError(f"Bad header in {name}")
            for row in reader:
                if len(row) != len(COLUMNS) or row[0] not in remaining:
                    raise ValueError(f"Malformed row or unknown/duplicate ID in {name}")
                index = remaining.pop(row[0])
                if fingerprint(*row[1:3]) != items[index]["digest"]:
                    raise ValueError(f"Edited text in {name} at {row[0]}")
                scores = [s.strip() for s in row[3:]]
                if not any(scores):
                    continue
                if any(s not in ("0", "1", "2") for s in scores[:3]) or scores[3] not in ("0", "1"):
                    raise ValueError(f"Invalid or partial scores in {name} at {row[0]}")
                votes[index].append(list(map(int, scores)))
        if remaining:
            raise ValueError(f"Missing rows in {name}. Keep skipped rows blank.")

    report = key["coverage"]
    shared = {item["case_id"] for item in items}
    for model in report:
        shared.intersection_update(item["case_id"] for item, group in zip(items, votes)
                                   if item["model"] == model and len(group) == 3)
    for model, result in report.items():
        groups = [v for item, v in zip(items, votes) if item["model"] == model]
        matched = [v for item, v in zip(items, votes)
                   if item["model"] == model and item["case_id"] in shared]
        result["matched_replies"] = len(matched)
        result["matched_means"] = {
            field: mean(v[i] for g in matched for v in g) if matched else None
            for i, field in enumerate(FIELDS)}
        complete = [v for v in groups if len(v) == 3]
        result["complete_replies"] = len(complete)
        result["skipped_reviews"] = sum(3 - len(v) for v in groups)
        result["means"] = {}
        result["unanimous_fraction"] = {}
        for i, field in enumerate(FIELDS):
            result["means"][field] = mean(v[i] for g in complete for v in g) if complete else None
            result["unanimous_fraction"][field] = (
                mean(len({v[i] for v in g}) == 1 for g in complete) if complete else None)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    prep = actions.add_parser("prepare", help="Create a new review directory")
    for flag in ("cases", "replies", "out"):
        prep.add_argument("--" + flag, type=Path, required=True)
    prep.add_argument("--model", action="append", default=[], help="Expected model ID. Repeat for each.")
    actions.add_parser("summarize").add_argument("--dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.action == "prepare":
            result = prepare(args.cases, args.replies, args.out, args.model)
        else:
            result = summarize(args.dir)
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
