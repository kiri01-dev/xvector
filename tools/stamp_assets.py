"""Stamp each asset link in index.html with a fingerprint of the file it points to.

GitHub Pages lets browsers reuse a file for up to 10 minutes. When a card cover or the
link-preview image changes but keeps its name, visitors keep seeing the old one. This
script adds `?v=<first 10 hex of the file's sha256>` to every `assets/...` link in
index.html, so a changed file gets a new link and browsers fetch it fresh.

Usage (from the repo root, after changing anything in assets/):
    python tools/stamp_assets.py
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "index.html"
# assets/<path> inside a src="" or content="" attribute, with or without a stamp already
LINK_RE = re.compile(r'((?:src|content)="(?:https://kiri01-dev\.github\.io/xvector/)?)(assets/[A-Za-z0-9_./-]+?)(\?v=[0-9a-f]+)?(")')


def fingerprint(rel: str) -> str:
    path = (ROOT / rel).resolve()
    if ROOT not in path.parents or not path.is_file():
        raise FileNotFoundError(rel)
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10]


def main() -> int:
    page = PAGE.read_text(encoding="utf-8")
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
        print("error: index.html links to files that do not exist: " + ", ".join(missing), file=sys.stderr)
        return 1
    if new != page:
        PAGE.write_text(new, encoding="utf-8")
    print(f"stamped {len(LINK_RE.findall(new))} links; changed: {', '.join(changed) or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
