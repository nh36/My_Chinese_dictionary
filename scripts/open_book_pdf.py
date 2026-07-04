from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


DEFAULT_BOOK_TEX = "build/book.tex"
DEFAULT_BOOK_PDF = "build/book.pdf"


def resolve_book_paths(repo_root: Path) -> tuple[Path, Path]:
    return repo_root / DEFAULT_BOOK_TEX, repo_root / DEFAULT_BOOK_PDF


def book_pdf_is_stale(tex_path: Path, pdf_path: Path) -> bool:
    if not tex_path.exists() or not pdf_path.exists():
        return True
    return pdf_path.stat().st_mtime < tex_path.stat().st_mtime


def refresh_book(repo_root: Path) -> None:
    subprocess.run(
        [
            sys.executable,
            str(repo_root / "scripts" / "build_book.py"),
        ],
        cwd=repo_root,
        check=True,
    )


def open_pdf(pdf_path: Path) -> None:
    if sys.platform == "darwin":
        subprocess.run(["open", str(pdf_path)], check=True)
        return

    opener = shutil.which("xdg-open")
    if opener:
        subprocess.run([opener, str(pdf_path)], check=True)
        return

    raise RuntimeError(f"No PDF opener found for {pdf_path}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Open the canonical book PDF (build/book.pdf)."
    )
    parser.add_argument(
        "--no-refresh",
        action="store_true",
        help="Skip rebuilding book.pdf even if it is missing or stale.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the canonical book PDF path and exit.",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    repo_root = Path(__file__).resolve().parents[1]
    tex_path, pdf_path = resolve_book_paths(repo_root)

    if args.dry_run:
        print(str(pdf_path))
        return 0

    if not args.no_refresh and book_pdf_is_stale(tex_path, pdf_path):
        refresh_book(repo_root)

    if not pdf_path.exists():
        print(
            f"ERROR: Canonical book PDF not found: {pdf_path}. "
            "Run python3 scripts/build_book.py first.",
            file=sys.stderr,
        )
        return 1

    print(f"Opening book PDF: {pdf_path}")
    open_pdf(pdf_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
