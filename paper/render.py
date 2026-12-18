"""Fill the paper draft's {{key}} placeholders from paper/numbers.json.

python3.12 paper/render.py             write paper/paper.rendered.md and list what is still pending
python3.12 paper/render.py --check     render in memory and fail if the draft names a key numbers.json lacks

Build the number file first with python3.12 analysis_v3.py. Each placeholder becomes its number's display text. A
STUB number, or a key the number file doesn't hold, renders as **[PENDING]** in bold. A STUB that carries a value
is refused outright, so a placeholder can never reach the paper as a result.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLACEHOLDER = re.compile(r"\{\{\s*([A-Za-z0-9_.+/-]+)\s*\}\}")
PENDING = "**[PENDING]**"
NOTICE = ("> **Rendered draft.** Built by paper/render.py from paper/paper.md and paper/numbers.json. Bold "
          "[PENDING] marks a number that waits on a run, a gate or a missing key, never a result. Edit "
          "paper.md, not this file. {filled} numbers filled, {pending} pending, {missing} missing.\n\n")


def check(numbers):
    """Refuse a number file in which a STUB carries a value or a real number has nothing to print."""
    if not isinstance(numbers, dict):
        raise ValueError("Expected a mapping of keys to numbers")
    for key, entry in numbers.items():
        if not isinstance(entry, dict) or not isinstance(entry.get("stub"), bool):
            raise ValueError(f"{key} must say whether it is a stub")
        if entry["stub"] and (entry.get("value") is not None or entry.get("display") is not None):
            raise ValueError(f"Refusing to render {key}, a STUB that carries a value")
        if not entry["stub"] and not isinstance(entry.get("display"), str):
            raise ValueError(f"{key} has no display text")
    return numbers


def load_numbers(path):
    document = json.loads(Path(path).read_text("utf-8"))
    return check(document.get("numbers") if isinstance(document, dict) else None)


def render(text, numbers):
    """The draft with every placeholder filled, and which keys were filled, pending or missing, in order."""
    report = dict(filled=[], pending=[], missing=[])

    def fill(match):
        key = match[1]
        entry = numbers.get(key)
        if entry is None:
            report["missing"].append(key)
            return PENDING
        if entry["stub"]:
            report["pending"].append(key)
            return PENDING
        report["filled"].append(key)
        return entry["display"]

    rendered = PLACEHOLDER.sub(fill, text)
    if "{{" in rendered or "}}" in rendered:
        broken = re.search(r"\{\{[^}]*\}?\}?", rendered)
        raise ValueError(f"Malformed placeholder {broken[0] if broken else '}}'}")
    return rendered, report


def main(argv=None, here=HERE):
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--check", action="store_true", help="render in memory, failing on a missing key")
    args = cli.parse_args(argv)
    numbers = load_numbers(here / "numbers.json")
    rendered, report = render((here / "paper.md").read_text("utf-8"), numbers)
    counts = {name: len(keys) for name, keys in report.items()}
    if not args.check:
        (here / "paper.rendered.md").write_text(NOTICE.format(**counts) + rendered, encoding="utf-8")
    print(f"{counts['filled']} numbers filled, {counts['pending']} pending, {counts['missing']} missing")
    for name in ("pending", "missing"):
        if report[name]:
            print(f"{name.capitalize()} keys: " + ", ".join(sorted(set(report[name]))))
    return 1 if args.check and report["missing"] else 0


if __name__ == "__main__":
    sys.exit(main())
