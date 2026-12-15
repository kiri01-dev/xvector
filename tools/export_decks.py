"""Re-export the Technology and Vision deck pages from their Slides source, then stamp asset links.

Usage (from the repo root):
    python tools/export_decks.py                      # both decks, from their "- source" folders
    python tools/export_decks.py vision               # one deck
    python tools/export_decks.py technology --src technology=<project dir>   # from a working copy

The Introduction page is not exported: it is a hand-kept copy of its claude.ai deck
(see tools/intro_edit.py).
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from decks import DECKS, REPO, SITE, pick

EXPORTABLE = ["technology", "vision"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("decks", nargs="*", help="technology and/or vision (default both)")
    ap.add_argument("--src", action="append", default=[], metavar="DECK=DIR",
                    help="export DECK from DIR instead of its source folder")
    args = ap.parse_args()
    src = dict(s.split("=", 1) for s in args.src)
    for name in pick(args.decks, EXPORTABLE):
        d = DECKS[name]
        project = Path(src.get(name, d["source"]))
        if not (project / "deck.json").is_file():
            raise SystemExit(f"{project} has no deck.json")
        subprocess.run(
            [sys.executable, str(REPO / "tools/export_slides.py"), str(project), d["page"],
             "--title", d["title"], "--description", d["description"],
             "--image", f"{SITE}/assets/og-{name}.jpg", "--url", f"{SITE}/{name}/"],
            cwd=REPO, check=True,
        )
    subprocess.run([sys.executable, str(REPO / "tools/stamp_assets.py")], cwd=REPO, check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
