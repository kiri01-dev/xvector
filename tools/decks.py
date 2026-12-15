"""Shared settings for the deck tools: where each deck's files live, and how to reach Chrome.

Paths outside the repo follow the local folder layout: the repo sits in
0_DECKS/1_Sales Decks/github repo, beside the other deck folders.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DECKS_ROOT = REPO.parent.parent  # 0_DECKS
SITE = "https://kiri01-dev.github.io/xvector"

DECKS = {
    "introduction": {
        "page": "introduction/index.html",
        "pdf": DECKS_ROOT / "1_Sales Decks" / "xVector Introduction Deck.pdf",
    },
    "technology": {
        "page": "technology/index.html",
        "source": DECKS_ROOT / "1_Technology (IT) Decks" / "Enabling an agentic enterprise - source",
        "pdf": DECKS_ROOT / "1_Technology (IT) Decks" / "Enabling an agentic enterprise.pdf",
        "title": "xVector Labs – Technology",
        "description": "Your data, the platform, governance and cost, and jobs that learn.",
    },
    "vision": {
        "page": "vision/index.html",
        "source": DECKS_ROOT / "1_Investor Decks" / "xVector Vision Deck - source",
        "pdf": DECKS_ROOT / "1_Investor Decks" / "xVector Vision Deck.pdf",
        "title": "xVector Labs – Vision",
        "description": "How value compounds from one app to an agentic enterprise.",
    },
}

CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def chrome() -> str:
    """Path to Chrome: $CHROME, a standard install, or chrome/chromium on PATH."""
    for c in [os.environ.get("CHROME", "")] + CHROME_PATHS:
        if c and Path(c).is_file():
            return c
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        found = shutil.which(name)
        if found:
            return found
    raise SystemExit("Chrome not found: install it or set CHROME to its path")


def run_chrome(url: str, *flags: str, budget_ms: int = 8000) -> None:
    """Run headless Chrome once on url. The virtual-time budget lets fonts load and the
    deck's control bar fade out (it hides after 2.5 s without input)."""
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
             f"--user-data-dir={Path(tmp) / 'profile'}", f"--virtual-time-budget={budget_ms}", *flags, url],
            check=True, capture_output=True, timeout=120,
        )


def pick(names: list[str], allowed: list[str]) -> list[str]:
    """Validate deck names from the command line; none given means all allowed."""
    bad = [n for n in names if n not in allowed]
    if bad:
        raise SystemExit(f"unknown deck {', '.join(bad)}; choose from {', '.join(allowed)}")
    return names or allowed
