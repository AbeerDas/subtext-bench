"""Copy the owner's writer-game replies between the private folder the game writes to and the repo's saved copy.

python3.12 writer_sync.py save      copy the private file into private-data/writer/writer.jsonl, then commit it
python3.12 writer_sync.py restore   on a new machine, copy the saved copy out to the private folder the game uses

The game itself refuses to write inside a git checkout, so replies are always written outside the repo first.
Neither direction ever drops a reply. Each refuses to replace a file that holds lines the other lacks.
"""
import argparse
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SAVED = HERE / "private-data" / "writer" / "writer.jsonl"
PRIVATE = HERE.parent.parent / "work" / "human" / "writer.jsonl"


def lines(path):
    return path.read_text("utf-8").splitlines() if path.exists() else []


def copy(source, target):
    have, want = lines(target), lines(source)
    if want[:len(have)] != have:
        sys.exit(f"Refusing: {target} holds replies that {source} lacks. Merge them by hand first.")
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    shutil.copyfile(source, target)
    os.chmod(target, 0o600)
    print(f"Copied {len(want)} records to {target} ({len(want) - len(have)} new).")


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("direction", choices=("save", "restore"))
    cli.add_argument("--private", type=Path, default=PRIVATE, help="the file the game writes to")
    args = cli.parse_args()
    if args.direction == "save":
        copy(args.private, SAVED)
    else:
        copy(SAVED, args.private)


if __name__ == "__main__":
    main()
