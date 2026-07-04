from __future__ import annotations

import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_review_pdfs  # noqa: E402
import open_book_pdf  # noqa: E402


class OpenBookPdfTests(unittest.TestCase):
    def test_resolve_book_paths_uses_canonical_locations(self) -> None:
        tex_path, pdf_path = open_book_pdf.resolve_book_paths(ROOT)
        self.assertEqual(tex_path, ROOT / "build" / "book.tex")
        self.assertEqual(pdf_path, ROOT / "build" / "book.pdf")

    def test_book_pdf_is_stale_when_pdf_missing_or_older(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            tex_path = tmp_path / "book.tex"
            pdf_path = tmp_path / "book.pdf"

            tex_path.write_text("tex", encoding="utf-8")
            now = time.time()
            os.utime(tex_path, (now, now))
            self.assertTrue(open_book_pdf.book_pdf_is_stale(tex_path, pdf_path))

            pdf_path.write_text("pdf", encoding="utf-8")
            os.utime(pdf_path, (now + 10, now + 10))
            self.assertFalse(open_book_pdf.book_pdf_is_stale(tex_path, pdf_path))

            os.utime(tex_path, (now + 20, now + 20))
            self.assertTrue(open_book_pdf.book_pdf_is_stale(tex_path, pdf_path))

    @patch("open_book_pdf.subprocess.run")
    def test_refresh_book_invokes_build_book_script(self, run_mock: object) -> None:
        open_book_pdf.refresh_book(ROOT)
        run_mock.assert_called_once_with(
            [
                sys.executable,
                str(ROOT / "scripts" / "build_book.py"),
            ],
            cwd=ROOT,
            check=True,
        )

    @patch("open_book_pdf.open_pdf")
    @patch("open_book_pdf.book_pdf_is_stale", return_value=False)
    def test_dry_run_prints_canonical_pdf_path(
        self,
        stale_mock: object,
        open_mock: object,
    ) -> None:
        with patch.object(sys, "argv", ["open_book_pdf.py", "--dry-run"]):
            with patch("builtins.print") as print_mock:
                rc = open_book_pdf.main()
        self.assertEqual(rc, 0)
        print_mock.assert_called_once_with(str(ROOT / "build" / "book.pdf"))
        open_mock.assert_not_called()

    def test_canonical_book_path_is_not_review_pdf(self) -> None:
        _, canonical_pdf = open_book_pdf.resolve_book_paths(ROOT)
        self.assertNotEqual(
            canonical_pdf,
            ROOT / "build" / "generated_integrated_dictionary.pdf",
        )
        self.assertNotEqual(
            canonical_pdf,
            ROOT / "build" / "generated_curated_series_sample.pdf",
        )

    def test_review_targets_do_not_contain_canonical_book(self) -> None:
        targets = build_review_pdfs.REVIEW_PDF_TARGETS
        all_tex = {tex for tex, _ in targets.values()}
        all_pdf = {pdf for _, pdf in targets.values()}
        self.assertNotIn("build/book.tex", all_tex)
        self.assertNotIn("build/book.pdf", all_pdf)


if __name__ == "__main__":
    unittest.main()
