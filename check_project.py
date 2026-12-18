"""Check local Markdown file links and keep a browsable URL directory current."""
import argparse
import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "SOURCES.md"
LINK = re.compile(r"\[([^\]\n]+)\]\(((?:[^\s()]+|\([^\s()]*\))+)\)")


def source_index():
    docs = [ROOT / "CONTEXT.md", ROOT / "README.md", ROOT / "AGENTS.md", ROOT / "HANDOFF.md",
            *sorted(ROOT.glob("docs/*.md")),
            *sorted(ROOT.glob(".agents/skills/*/SKILL.md"))]
    sources = defaultdict(dict)
    titles = {}
    errors = []
    for path in docs:
        rel = path.relative_to(ROOT).as_posix()
        body = path.read_text(encoding="utf-8")
        titles[rel] = re.search(r"^# (.+)$", body, flags=re.M)[1]
        for label, target in LINK.findall(body):
            url = urlsplit(target)
            if url.scheme in ("http", "https") and url.hostname:
                sources[target][rel] = label
            elif url.scheme or url.netloc:
                errors.append(f"{rel} unusual link {target}")
            elif url.path:
                dest = (path.parent / unquote(url.path)).resolve()
                if not dest.is_relative_to(ROOT) or (dest != INDEX and not dest.is_file()):
                    errors.append(f"{rel} missing file {target}")
    if errors:
        raise ValueError("\n".join(errors))

    # Prefer a specific note to a generic landing page. Keep distinct paper,
    # artifact and table links so the cited location stays accessible.
    grouped = defaultdict(list)
    for url, refs in sources.items():
        page = next((p for p in refs if p.startswith("docs/")), next(iter(refs)))
        label = max(refs.values(), key=len).replace("|", r"\|")
        also = ", ".join(f"[{Path(p).stem}]({p})" for p in refs if p != page)
        grouped[page].append((label, url, also))
    lines = ["# Source directory", "",
             f"{len(sources)} distinct linked web addresses in the research notes, guides "
             "and project instructions. Multiple links can cover the same study or different "
             "pages of a paper. This count includes code, standards and documentation. "
             "It is not a count of independent studies or a guarantee that every site is live.",
             "", "Follow a section heading for context, limitations and reuse notes. "
             "Entries are grouped by the first detailed note that cites the address. "
             "The script checks local file targets and regenerates this list offline. "
             "It does not download content or check HTTP status.", ""]
    for page in sorted(grouped, key=lambda p: titles[p].casefold()):
        lines.extend([f"## [{titles[page]}]({page})", "",
                      "| Source | Also cited in |", "| --- | --- |"])
        for label, url, also in sorted(grouped[page], key=lambda row: row[0].casefold()):
            lines.append(f"| [{label}]({url}) | {also or '—'} |")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="refresh SOURCES.md")
    args = parser.parse_args()
    content = source_index()
    if args.write:
        INDEX.write_text(content, encoding="utf-8")
    if not INDEX.is_file() or INDEX.read_text(encoding="utf-8") != content:
        parser.error("Refresh the source index with --write")
    print("Local Markdown file targets resolved. Source directory is current.")
    print(content.splitlines()[2])
