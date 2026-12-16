import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from export_editorial_publication import export_publication, load_publication, publication_payload
from render_editorial_book import main as render_main


class EditorialPublicationTests(unittest.TestCase):
    def test_export_requires_review_of_exact_surface_and_excludes_private_data(self):
        private = "PRIVATE-NOT-FOR-PRINT"
        model = {
            "series": {"01-01": {"kind": "table", "private": private}, "01-02": {"kind": "inactive"}},
            "notes": {
                "note": {"text": "old wording", "disposition": "public", "clauses": [
                    {"start": 0, "end": 11, "kind": "editorial_instruction_with_public_explanation",
                     "public": "new wording", "original": private},
                ]},
                "internal": {"text": private, "disposition": "internal"},
            },
            "layout": [
                {"literal": "\\begin{document}\nPrinted\\% sign %" + private + "\n"},
                {"series_note": "note"},
                {"series_note": "internal"},
                {"literal": "\n\\end{document}\n"},
            ],
            "attestations": {"a": {"locator": private}},
        }
        with patch("export_editorial_publication.validate_inventory"):
            tex, metadata = publication_payload(model, {"works": {}})
        self.assertIn(b"Printed\\% sign %\nnew wording", tex)
        self.assertNotIn(b"old wording", tex)
        self.assertNotIn(private, tex.decode() + json.dumps(metadata))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "publication"
            with self.assertRaisesRegex(ValueError, "approval does not match"):
                export_publication(tex + b"changed", metadata, path, metadata["tex_sha256"])
            self.assertFalse(path.exists())
            export_publication(tex, metadata, path, metadata["tex_sha256"])
            self.assertEqual(load_publication(path), (tex.decode(), metadata))
            self.assertEqual(metadata["active_series"], ["01-01"])
            release = Path(tmp) / "release"
            with patch.object(sys, "argv", ["render_editorial_book.py", "--publication", str(path),
                                             "--release-dir", str(release)]), \
                 patch("render_editorial_book.load_inventory", side_effect=AssertionError("private input")), \
                 patch("render_editorial_book.package_semantic_release") as package:
                render_main()
            package.assert_called_once_with(tex.decode(), {"01-01": {"kind": "table"}}, release, {
                "publication_format_version": 1, "publication_tex_sha256": metadata["tex_sha256"],
                "semantic_surface_counts": {},
            })
            (path / "book.tex").write_bytes(tex + b"changed")
            with self.assertRaisesRegex(ValueError, "TeX digest"):
                load_publication(path)
