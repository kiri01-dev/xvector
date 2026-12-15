"""Apply the same text edits to both copies of the Introduction deck.

The Introduction lives twice: the claude.ai deck "xVector Introduction" (one file,
project/xVector Sales Deck v2.0.dc.html) and the site page introduction/index.html, a
hand-kept copy with its own controls. Slide markup inside each <section> is the same in both,
so one list of replacements fits both files.

    python tools/intro_edit.py edits.json --dc "<working copy of the .dc.html>"           # check only
    python tools/intro_edit.py edits.json --dc "<working copy of the .dc.html>" --write   # apply

edits.json is a list of {"old": "...", "new": "..."} objects, applied in order. Each "old" must
appear exactly once in each file (add "count": N for text that repeats). Nothing is written
unless every edit fits both files. Line endings are kept as they are.
Afterwards publish the .dc.html to claude.ai and run a design pass on the site page.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from decks import DECKS, REPO


def apply(text: str, edits: list[dict], label: str) -> tuple[str, list[str]]:
    problems = []
    for k, e in enumerate(edits, 1):
        want, found = e.get("count", 1), text.count(e["old"])
        if found != want:
            problems.append(f"{label}: edit {k} found {found} times, expected {want}: {e['old'][:60]!r}")
            continue
        text = text.replace(e["old"], e["new"])
    return text, problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edits", type=Path)
    ap.add_argument("--dc", type=Path, required=True, help="working copy of the claude.ai deck's .dc.html")
    ap.add_argument("--write", action="store_true", help="write the files (default: check only)")
    args = ap.parse_args()
    edits = json.loads(args.edits.read_text(encoding="utf-8"))
    files = {"claude.ai copy": args.dc, "site page": REPO / DECKS["introduction"]["page"]}
    out, problems = {}, []
    for label, path in files.items():
        raw = path.read_bytes().decode("utf-8")
        out[path], p = apply(raw, edits, label)
        problems += p
    if problems:
        print("\n".join(problems))
        raise SystemExit("nothing written")
    for path, text in out.items():
        if args.write:
            path.write_bytes(text.encode("utf-8"))
        print(f"{'wrote' if args.write else 'ok (check only)'}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
