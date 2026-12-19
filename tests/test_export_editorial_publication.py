from hashlib import sha256
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from export_editorial_publication import export_publication, load_publication, publication_payload
from audit_editorial_inventory import verify_publication_projection
from migrate_editorial_inventory import replay
from render_editorial_book import main as render_main


class EditorialPublicationTests(unittest.TestCase):
    def test_reviewed_footnote_omits_private_wording_from_projection(self):
        body = "Unreleased editorial correspondence."
        model = {
            "series": {},
            "notes": {"note": {"number": 1, "text": body, "clauses": [
                {"start": 0, "end": len(body), "kind": "reviewed_scholarly_clarification",
                 "public": "The Shuowen explains the graph."},
            ]}, "archived": {"kind": "printed_character_footnote", "text": "Editorial reminder."}},
            "layout": [
                {"literal": "\\begin{document}\n"},
                {"footnote": "note"},
                {"archived_note": "archived"},
                {"sense_display": "sense"},
                {"literal": "\n\\end{document}\n"},
            ],
            "senses": {"sense": {"english": "a variant in the Shuowen",
                                 "gloss_prefix": ""}},
        }
        with patch("export_editorial_publication.validate_inventory"):
            tex, metadata = publication_payload(model, {"works": {
                "shuowen": {"title": "說文解字", "pinyin": "Shuōwén jiězì", "aliases": ["Shuowen"]},
            }})
        self.assertIn(r"\dictcharfootnote{a}{The \dictwork{Shuōwén jiězì} explains the graph.}".encode(), tex)
        self.assertIn(r"\dictgloss{a variant in the \dictwork{Shuōwén jiězì}}".encode(), tex)
        self.assertNotIn(body.encode(), tex)
        self.assertNotIn(b"Editorial reminder.", tex)
        self.assertIn(r"\footnote{Editorial reminder.}", replay(model))
        self.assertEqual(metadata["semantic_surface_counts"], {"charfootnote": 1, "gloss": 1})

    def test_export_requires_review_of_exact_surface_and_excludes_private_data(self):
        private = "PRIVATE-NOT-FOR-PRINT"
        archived = "FROZEN-REPLAY-ONLY"
        model = {
            "series": {"01-01": {"kind": "table", "private": private}, "01-02": {"kind": "inactive"}},
            "notes": {
                "note": {"kind": "published_series_commentary", "text": "old wording",
                         "disposition": "public", "clauses": [
                    {"start": 0, "end": 11, "kind": "editorial_instruction_with_public_explanation",
                     "public": "new wording", "original": private},
                ]},
                "internal": {"text": private, "disposition": "internal"},
                "archived": {"text": archived, "disposition": "internal"},
            },
            "layout": [
                {"literal": "\\begin{document}\nPrinted\\% sign %" + private + "\n"},
                {"series_note": "note"},
                {"series_note": "internal"},
                {"archived_note": "archived"},
                {"literal": "\n\\end{document}\n"},
            ],
            "attestations": {"a": {"reading": "not-rendered", "locator": private}},
        }
        with patch("export_editorial_publication.validate_inventory"):
            tex, metadata = publication_payload(model, {"works": {}})
        self.assertIn(b"Printed\\% sign %\n\\dictcommentary{new wording}", tex)
        self.assertNotIn(b"old wording", tex)
        self.assertNotIn(private, tex.decode() + json.dumps(metadata))
        self.assertNotIn(archived, tex.decode() + json.dumps(metadata))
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
            with patch("export_editorial_publication.validate_inventory"):
                self.assertEqual(verify_publication_projection(model, {"works": {}}, path),
                                 (tex.decode(), metadata))
            (path / "book.tex").write_bytes(tex + b"changed")
            with self.assertRaisesRegex(ValueError, "TeX digest"):
                load_publication(path)
            changed = tex.replace(b"new wording", b"changed wording")
            independently_rehashed = Path(tmp) / "changed"
            changed_metadata = {**metadata, "tex_sha256": sha256(changed).hexdigest()}
            export_publication(changed, changed_metadata, independently_rehashed, changed_metadata["tex_sha256"])
            with patch("export_editorial_publication.validate_inventory"):
                with self.assertRaisesRegex(ValueError, "differs from the declared editorial inventory"):
                    verify_publication_projection(model, {"works": {}}, independently_rehashed)
