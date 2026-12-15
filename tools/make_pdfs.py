"""Print deck pages to PDF (one 1920x1080 slide per page, no controls) into their deck folders.

    python tools/make_pdfs.py introduction vision --archive "version 1797354326"
    python tools/make_pdfs.py vision --out <dir>          # write to <dir> instead, to check first

--archive moves the PDF it replaces into that folder's archive/ as
"<name> (<today> <TAG>).pdf". Without it, an existing PDF is only replaced with --replace.
The Technology PDF is normally made by the deck-sync hook when the deck is published in
claude.ai; print it here only if that hook is not running.
Check the result with tools/check_pdf.py.
"""

from __future__ import annotations

import argparse
import datetime
import shutil
import tempfile
from pathlib import Path

from decks import DECKS, REPO, pick, run_chrome


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("decks", nargs="+", help="introduction, technology and/or vision")
    ap.add_argument("--archive", metavar="TAG", help='move the old PDF to archive/, tagged e.g. "version 1797354326"')
    ap.add_argument("--replace", action="store_true", help="overwrite the old PDF without archiving it")
    ap.add_argument("--out", type=Path, help="write the PDFs to this folder instead")
    args = ap.parse_args()
    today = datetime.date.today().isoformat()
    for name in pick(args.decks, list(DECKS)):
        d = DECKS[name]
        target = (args.out / d["pdf"].name) if args.out else d["pdf"]
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "deck.pdf"
            run_chrome((REPO / d["page"]).as_uri(), "--no-pdf-header-footer", f"--print-to-pdf={pdf}")
            if not pdf.is_file() or pdf.stat().st_size < 10_000:
                raise SystemExit(f"{name}: Chrome produced no PDF")
            if target.exists() and not args.out:
                if args.archive:
                    old = target.parent / "archive" / f"{target.stem} ({today} {args.archive}){target.suffix}"
                    if old.exists():
                        raise SystemExit(f"{old} already exists; pick another --archive tag")
                    old.parent.mkdir(exist_ok=True)
                    shutil.move(target, old)
                    print(f"{name}: old PDF moved to {old}")
                elif not args.replace:
                    raise SystemExit(f"{target} exists: pass --archive TAG to keep it, or --replace")
            shutil.copyfile(pdf, target)
        print(f"{name}: wrote {target} ({target.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
