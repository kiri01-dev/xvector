"""Stamp each asset link in the site's pages with a fingerprint of the file it points to.

GitHub Pages lets browsers reuse a file for up to 10 minutes. When a card cover or the
link-preview image changes but keeps its name, visitors keep seeing the old one. This
script adds `?v=<first 10 hex of the file's sha256>` to every `assets/...` link in
index.html and the deck pages, so a changed file gets a new link and browsers fetch it fresh.

Usage (from the repo root, after changing anything in assets/ or re-exporting a deck):
    python tools/stamp_assets.py
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / p for p in ("index.html", "introduction/index.html", "technology/index.html", "vision/index.html")]
# assets/<path> inside a src="" or content="" attribute, with or without a stamp already
LINK_RE = re.compile(r'((?:src|content)="(?:https://kiri01-dev\.github\.io/xvector/)?)(assets/[A-Za-z0-9_./-]+?)(\?v=[0-9a-f]+)?(")')


def fingerprint(rel: str) -> str:
    path = (ROOT / rel).resolve()
    if ROOT not in path.parents or not path.is_file():
        raise FileNotFoundError(rel)
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10]


def stamp(page_path: Path) -> int:
    page = page_path.read_text(encoding="utf-8")
    missing: list[str] = []
    changed: list[str] = []

    def repl(m: re.Match) -> str:
        rel = m.group(2)
        try:
            stamp = "?v=" + fingerprint(rel)
        except FileNotFoundError:
            missing.append(rel)
            return m.group(0)
        if m.group(3) != stamp:
            changed.append(rel)
        return m.group(1) + rel + stamp + m.group(4)

    new = LINK_RE.sub(repl, page)
    if missing:
        print(f"error: {page_path.relative_to(ROOT)} links to files that do not exist: " + ", ".join(missing), file=sys.stderr)
        return 1
    if new != page:
        page_path.write_text(new, encoding="utf-8")
    print(f"{page_path.relative_to(ROOT)}: stamped {len(LINK_RE.findall(new))} links; changed: {', '.join(changed) or 'none'}")
    return 0


def main() -> int:
    return max(stamp(p) for p in PAGES if p.is_file())


if __name__ == "__main__":
    sys.exit(main())
