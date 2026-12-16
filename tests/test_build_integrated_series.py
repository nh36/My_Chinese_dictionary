from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_integrated_series  # noqa: E402
import build_book  # noqa: E402


class BuildIntegratedSeriesTests(unittest.TestCase):
    def test_polyphonic_readings_and_glosses_survive_fresh_generation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'book.tex'
            subprocess.run([sys.executable, str(ROOT / 'scripts/build_book.py'),
                            '--output-tex', str(output), '--report-out', str(Path(tmp) / 'report.md'),
                            '--introduction-output', str(Path(tmp) / 'introduction.tex'),
                            '--no-compile'], cwd=ROOT, check=True, capture_output=True, text=True)
            book = output.read_text(encoding='utf-8')
            self.assertRegex(book, r'教[^\n]*\n[^\n]*\n\\textit\{kaewH\} ‘teach; instruct’;[^\n]*\n\\textit\{kaew\} ‘imitate’;' )
            self.assertIn('涸\n{\\large{\\textsuperscript{aq·}k\\textoverset{a}{a}}},\n\\textit{ḫak};', book)
            for text in (r'\textit{ḫaeṅ} ‘walk, go or depart; also a surname’;', r'\textit{ḫaṅ} ‘a rank or row’;',
                         r'\textit{ḍiəwṅX} ‘thick; weighty’;', r'\textit{ḍiəwṅH} ‘do again’;',
                         r'\textit{hiwaṅ} ‘a king or ruler; also great and a surname’;',
                         r'\textit{hiwaṅH} ‘rule as king; also flourish’;',
                         r'\textit{ḍiaṅ} ‘long in time or distance; also constant’;',
                         r'\textit{ḍiaṅH} ‘many or much’;',
                         r'\textit{ṭiaṅX} ‘great or senior; also in a compound surname’;',
                         r'\textit{ṣiX} ‘employ; command’;',
                         r'\textit{ṣiH} ‘envoy, in the classical comparison; the received head refers to the rising cut’;',
                         r'\textit{miun} ‘hear’;', r'\textit{miunH} ‘renown’;',
                         r'\textit{lieṅ} ‘send or cause’;', r'\textit{lieṅH} ‘good; also command, decree or law’;',
                         r'\textit{liaṅ} ‘measure or gauge’;', r'\textit{liaṅH} ‘capacity measured by 斗 and 斛’;',
                         r'\textit{nanH} ‘calamity’;', r'\textit{nan} ‘difficult’;',
                         r'\textit{kaewH} ‘in 睡覺, sleep’;', r'\textit{kaewk} ‘perceive, understand or awaken’;'):
                self.assertIn(text, book)

    def test_duplicate_source_blocks_keep_distinct_identity(self) -> None:
        blocks = [{"id": "01-18", "raw_block": "first"}, {"id": "01-18", "raw_block": "second"}]
        grouped = build_integrated_series.group_source_entries(blocks, "source")
        self.assertEqual([x["raw_block"] for x in grouped["01-18"]], ["first", "second"])
        self.assertEqual(len({x["source_block_id"] for x in grouped["01-18"]}), 2)

    def test_recovered_source_blocks_reach_canonical_tex(self) -> None:
        book = (ROOT / "build/book.tex").read_text(encoding="utf-8")
        for ident in ("01-18", "01-22", "01-26", "01-34"):
            record = json.loads((ROOT / f"data/entries/integrated_series/{ident}.json").read_text(encoding="utf-8"))
            packet = ROOT / f"data/entries/canonical_curation/{ident}.json"
            decisions = json.loads(packet.read_text(encoding="utf-8")).get(
                'inherited_reading_decisions', []) if packet.exists() else []
            self.assertTrue(any(c["kind"] == "multiple_current_source_blocks" for c in record["conflicts"]))
            for block in record["additional_hand_entries"]:
                raw = build_book.sanitize_hand_entry(block["raw_block"])
                approved = [d for d in decisions if d['status'] == 'approved'
                            and d['source_block_id'] == block['source_block_id']]
                self.assertIn(build_book.render_curated_series.revise_inherited_readings(raw, approved), book)
        self.assertIn(r"\includegraphics[width=8mm]{U+271A8.png}", book)
        self.assertIn("鴉\t%ya1\n{\\large{qr\\textoverset{a}{a}{\\textsuperscript{·av}}}},\n\\textit{・ae}", book)

    def test_all_hand_source_blocks_are_rendered(self) -> None:
        import audit_source_preservation
        result = audit_source_preservation.audit()
        self.assertEqual(len(result['records']), 126)
        revised = {
            r['source_block_id']: len(r['inherited_reading_decision_ids'])
            for r in result['records'] if r['disposition'] == 'raw_block_rendered_with_reading_decisions'
        }
        previously_revised = {
            'main.tex:01-01:1': 16,
            'main.tex:01-43:1': 10,
            'main.tex:01-57:1': 34,
            'main.tex:10-10:1': 15,
            'main.tex:10-11:1': 13,
            'main.tex:18-01:1': 31,
            'main.tex:18-04:1': 7,
            'main.tex:18-09:1': 31,
            'main.tex:18-15:1': 5,
            'main.tex:19-01:1': 3,
            'main.tex:19-22:1': 2,
        }
        self.assertEqual({k: revised[k] for k in previously_revised}, previously_revised)
        self.assertEqual(
            sum(r['disposition'] == 'raw_block_rendered' for r in result['records']), 126 - len(revised)
        )

    def test_inherited_reading_decisions_render_with_their_graphs(self) -> None:
        curation = json.loads((ROOT / 'data/entries/canonical_curation/01-01.json').read_text(encoding='utf-8'))
        book = (ROOT / 'build/book.tex').read_text(encoding='utf-8')
        series = book.split(r'\paragraph{\textoversetlarge{01-01}', 1)[1].split(r'\paragraph{', 1)[0]
        decisions = curation['inherited_reading_decisions']
        for decision in decisions:
            with self.subTest(graph=decision['character']):
                self.assertIn(decision['after'], series)
                self.assertNotIn(decision['before'], series)
                for reading in decision['readings']:
                    self.assertIn(rf"\textit{{{reading['reading']}}} ‘{reading['english_gloss']}’;", decision['after'])

    def test_inherited_reading_revisions_require_one_unchanged_anchor(self) -> None:
        decision = {'id': 'test', 'before': '㐀\nreading', 'after': '㐀\nrevised'}
        revise = build_book.render_curated_series.revise_inherited_readings
        self.assertEqual(revise('㐀\nreading\n㐁\nreading', [decision]), '㐀\nrevised\n㐁\nreading')
        for block in ('㐁\nreading', '㐀\nreading extra', '㐀\nreading\n㐀\nreading'):
            with self.subTest(block=block), self.assertRaisesRegex(ValueError, 'changed or ambiguous anchor'):
                revise(block, [decision])

    def test_additional_hand_block_gets_its_own_approved_reading(self) -> None:
        ident = '01-18'
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            plan = directory / 'plan.json'
            plan.write_text(json.dumps({'records': [ident], 'curated_records': [ident]}), encoding='utf-8')
            packet_path = directory / f'{ident}.json'
            packet = json.loads((ROOT / f'data/entries/canonical_curation/{ident}.json').read_text(encoding='utf-8'))
            decision = {'id': 'test-tiger', 'status': 'approved', 'source_block_id': 'main.tex:01-18:1',
                        'before': '\\textit{huX};\t%xuX\t0057b',
                        'after': '\\textit{huX} ‘a tiger’;\t%xuX\t0057b'}
            packet['inherited_reading_decisions'] = [decision]
            packet_path.write_text(json.dumps(packet), encoding='utf-8')
            output = directory / 'book.tex'
            command = [sys.executable, str(ROOT / 'scripts/build_book.py'),
                       '--document-plan', str(plan), '--curation-dir', str(directory),
                       '--introduction-output', str(directory / 'introduction.tex'),
                       '--output-tex', str(output), '--report-out', str(directory / 'report.md'),
                       '--no-compile']
            subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True)
            manifest = json.loads(output.with_suffix('.manifest.json').read_text(encoding='utf-8'))
            entries = manifest['entries']
            revised = [e for e in entries if decision['after'] in e['rendered_latex']]
            self.assertEqual(len(revised), 1)
            self.assertEqual(revised[0]['kind'], 'additional_hand_source_block')
            self.assertEqual(revised[0]['source_blocks'][0]['inherited_reading_decision_ids'], [decision['id']])
            self.assertTrue(any('\\textit{huX};\t%xuX\t0057f' in e['rendered_latex'] for e in entries))
            decision['source_block_id'] = 'main.tex:01-18:5'
            packet_path.write_text(json.dumps(packet), encoding='utf-8')
            rejected = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
            self.assertNotEqual(rejected.returncode, 0)
            self.assertIn('changed source block', rejected.stderr)

    def test_source_preservation_audits_current_main_tex(self) -> None:
        import audit_source_preservation
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            source = (ROOT / 'main.tex').read_text(encoding='utf-8')
            original = "\\end{spacing}\n\\end{itemize}\n\n" + r"\paragraph{\textoversetlarge{18-03}"
            self.assertEqual(source.count(original), 1)
            modified = source.replace(original, "% additional source comment\n" + original)
            (directory / 'main.tex').write_text(modified, encoding='utf-8')
            (directory / 'build').mkdir()
            (directory / 'build/book.tex').write_text((ROOT / 'build/book.tex').read_text(encoding='utf-8'), encoding='utf-8')
            curation = Path('data/entries/canonical_curation')
            (directory / curation).mkdir(parents=True)
            for path in (ROOT / curation).glob('*.json'):
                (directory / curation / path.name).write_bytes(path.read_bytes())
            with patch.object(audit_source_preservation, 'ROOT', directory):
                records = audit_source_preservation.audit()['records']
            self.assertEqual(len(records), 126)
            self.assertEqual(
                [r['source_block_id'] for r in records if r['disposition'] == 'unresolved_requires_content_comparison'],
                ['main.tex:18-01:1'],
            )

    def test_rendered_manifest_accounts_for_every_hand_source_block(self) -> None:
        manifest = json.loads((ROOT / 'build/book.manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['unresolved_source_blocks'], [])
        blocks = [block for entry in manifest['entries'] for block in entry.get('source_blocks', [])]
        self.assertEqual(len(blocks), 126)
        self.assertEqual(len({block['source_block_id'] for block in blocks}), 126)

    def test_build_manifest_checks_the_actual_main_tex_input(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            source = (ROOT / 'main.tex').read_text(encoding='utf-8')
            original = "\\end{spacing}\n\\end{itemize}\n\n" + r"\paragraph{\textoversetlarge{18-03}"
            self.assertEqual(source.count(original), 1)
            altered = directory / 'main.tex'
            comment = "% additional source comment"
            altered.write_text(source.replace(original, comment + "\n" + original), encoding='utf-8')
            output = directory / 'book.tex'
            subprocess.run([sys.executable, str(ROOT / 'scripts/build_book.py'),
                            '--main-tex', str(altered), '--output-tex', str(output),
                            '--report-out', str(directory / 'report.md'), '--no-compile'],
                           cwd=ROOT, check=True, capture_output=True, text=True)
            manifest = json.loads(output.with_suffix('.manifest.json').read_text(encoding='utf-8'))
            self.assertEqual(manifest['unresolved_source_blocks'], [])
            self.assertIn(comment, output.read_text(encoding='utf-8'))

    def test_source_manifest_does_not_guess_at_missing_or_duplicate_matches(self) -> None:
        grouped = build_integrated_series.group_source_entries([{'id': '01-18', 'raw_block': 'abc'}], 'main.tex')
        for entries in ([], [{'gsc_id': '01-18', 'rendered_latex': 'abc'}] * 2):
            unresolved = build_book.attach_source_provenance(entries, grouped)
            self.assertEqual(len(unresolved), 1)
            self.assertEqual(unresolved[0]['matching_rendered_entries'], len(entries))

    def test_manifest_excludes_unlisted_integrated_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            directory = root / "integrated_series"
            directory.mkdir()
            manifest = {"records": ["01-01", "01-03"], "post_snapshot_records": ["01-03"]}
            (root / "integrated_series_manifest.json").write_text(json.dumps(manifest))
            for ident in ("01-01", "01-02"):
                (directory / f"{ident}.json").write_text(json.dumps({"id": ident}))
            self.assertEqual([r["id"] for r in build_book.load_integrated_records(directory)], ["01-01"])

    def test_scoped_decision_preserves_unapproved_fields(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            record = {"id": "01-01", "render_mode": "generated_missing_series", "curated_entry": {"resolved_series_root": {"root": "old", "evidence": "original"}}}
            path = directory / "01-01.json"
            entry = {"id": "01-01", "root": "new"}
            path.write_text(json.dumps(entry))
            build_book.apply_approved_curation([record], directory)
            self.assertEqual(record["curated_entry"]["resolved_series_root"]["root"], "old")
            entry["canonical_scoped_decisions"] = [{"status": "approved", "target": {"kind": "series_root"}, "fields": {"root": {"before": "old", "after": "new"}}}]
            path.write_text(json.dumps(entry))
            build_book.apply_approved_curation([record], directory)
            self.assertEqual(record["curated_entry"]["resolved_series_root"], {"root": "new", "evidence": "original"})
            build_book.apply_approved_curation([record], directory)
            record["curated_entry"]["resolved_series_root"]["root"] = "unexpected"
            with self.assertRaises(ValueError):
                build_book.apply_approved_curation([record], directory)

    def test_reading_gloss_is_attached_only_to_its_target_reading(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            candidate = {'character': '樂', 'mand2mc_rows': [{'source_row_number': '8122'}], 'bs_gsr_rows': [],
                         'mc_resolution': {'display_forms': ['lak', 'ṅaewk']}}
            record = {'id': '17-08', 'render_mode': 'generated_missing_series',
                      'curated_entry': {'proposed_additions': [candidate]}}
            gloss = {'id': 'joy', 'status': 'approved', 'reading': 'lak', 'english': 'joy',
                     'target': {'character': '樂', 'source_anchor': {'source_field': 'mand2mc_rows', 'source_row_number': '8122'}}}
            path = directory / '17-08.json'
            path.write_text(json.dumps({'id': '17-08', 'canonical_reading_glosses': [gloss]}), encoding='utf-8')
            build_book.apply_approved_curation([record], directory)
            build_book.apply_approved_curation([record], directory)
            self.assertEqual(candidate['reading_glosses'], [gloss])
            import render_curated_series
            rendered = render_curated_series.render_head_mc_lines(candidate)
            self.assertEqual(rendered, [r'\textit{lak} ‘joy’;', r'\textit{ṅaewk};'])
            gloss['reading'] = 'unattested'
            path.write_text(json.dumps({'id': '17-08', 'canonical_reading_glosses': [gloss]}), encoding='utf-8')
            with self.assertRaises(ValueError):
                build_book.apply_approved_curation([record], directory)

    def test_published_series_commentary_reaches_rendered_entry(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            commentary = {'status': 'published', 'text': 'Graphic evidence supports this placement.'}
            (directory / '01-01.json').write_text(
                json.dumps({'id': '01-01', 'published_series_commentary': commentary}), encoding='utf-8')
            record = {'id': '01-01', 'render_mode': 'generated_missing_series',
                      'curated_entry': {'packet_kind': 'existing_series', 'id': '01-01',
                                        'tex_entry': {'raw_block': r'\paragraph{古}'},
                                        'proposed_additions': []}}
            build_book.apply_approved_curation([record], directory)
            import render_curated_series
            rendered = render_curated_series.render_curated_entry_baseline(record['curated_entry'])
            self.assertIn(r'\par Graphic evidence supports this placement.', rendered)

    def test_scoped_reading_decision_preserves_unrelated_snapshot_fields(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            record = {'id': '05-20', 'render_mode': 'generated_missing_series',
                      'curated_entry': {'root': 'qak', 'proposed_additions': [
                          {'character': '奭', 'mand2mc_rows': [{'source_row_number': '123'}], 'mc_resolution': {'display_forms': ['hik', 'other']}}]}}
            entry = {'id': '05-20', 'root': 'not approved',
                     'published_series_note': {'status': 'published', 'text': 'A note.'},
                     'canonical_reading_decisions': [{'status': 'approved',
                                                       'target': {'source_anchor': {'source_field': 'mand2mc_rows', 'source_row_number': '123'}, 'character': '奭'},
                                                       'add_display_forms': ['śiek']}]}
            (directory / '05-20.json').write_text(json.dumps(entry), encoding='utf-8')
            build_book.apply_approved_curation([record], directory)
            self.assertEqual(record['curated_entry']['root'], 'qak')
            self.assertEqual(record['curated_entry']['proposed_additions'][0]['mc_resolution']['display_forms'], ['hik', 'other', 'śiek'])
            build_book.apply_approved_curation([record], directory)
            self.assertEqual(record['curated_entry']['proposed_additions'][0]['mc_resolution']['display_forms'], ['hik', 'other', 'śiek'])
            self.assertEqual(record['curated_entry']['published_series_note']['text'], 'A note.')
            record['curated_entry']['proposed_additions'].insert(0, {'character': '別', 'mand2mc_rows': []})
            build_book.apply_approved_curation([record], directory)
            self.assertEqual(record['curated_entry']['proposed_additions'][1]['mc_resolution']['display_forms'], ['hik', 'other', 'śiek'])
            record['curated_entry']['proposed_additions'][0]['mand2mc_rows'].append({'source_row_number': '123'})
            with self.assertRaises(ValueError):
                build_book.apply_approved_curation([record], directory)
            record['curated_entry']['proposed_additions'][0]['mand2mc_rows'].clear()
            entry['canonical_reading_decisions'][0]['target']['character'] = '不存在'
            (directory / '05-20.json').write_text(json.dumps(entry), encoding='utf-8')
            with self.assertRaises(ValueError):
                build_book.apply_approved_curation([record], directory)

    def test_scoped_transliteration_derives_rendered_candidate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            candidate = {'character': '宕', 'mand2mc_rows': [{'source_row_number': '1'}],
                         'transliteration_latex': 'old', 'render_latex': '宕 old reading'}
            record = {'id': '03-30', 'curated_entry': {'proposed_additions': [candidate]}}
            entry = {'id': '03-30', 'canonical_scoped_decisions': [{
                'status': 'approved', 'target': {'kind': 'candidate', 'character': '宕',
                    'source_anchor': {'source_field': 'mand2mc_rows', 'source_row_number': '1'}},
                'fields': {'transliteration_latex': {'before': 'old', 'after': 'new'}}}]}
            (directory / '03-30.json').write_text(json.dumps(entry), encoding='utf-8')
            build_book.apply_approved_curation([record], directory)
            self.assertEqual(candidate['render_latex'], '宕 new reading')
            build_book.apply_approved_curation([record], directory)
            candidate.update(transliteration_latex='old', render_latex='unexpected')
            with self.assertRaises(ValueError):
                build_book.apply_approved_curation([record], directory)

    def test_retained_root_decisions_apply_to_both_accepted_and_upstream_values(self) -> None:
        directory = ROOT / 'data/entries/curation'
        for ident in ('03-18', '05-20', '13-14', '17-08', '28-15'):
            decision = json.loads((directory / f'{ident}.json').read_text(encoding='utf-8'))['canonical_scoped_decisions'][0]
            change = decision['fields']['root']
            for value in (change['before'], change['after']):
                with self.subTest(series=ident, root=value):
                    record = json.loads((ROOT / f'data/entries/integrated_series/{ident}.json').read_text(encoding='utf-8'))
                    record['curated_entry']['resolved_series_root']['root'] = value
                    record['curated_entry']['unrelated_test_field'] = 'preserved'
                    build_book.apply_approved_curation([record], directory)
                    self.assertEqual(record['curated_entry']['resolved_series_root']['root'], change['after'])
                    self.assertEqual(record['curated_entry']['unrelated_test_field'], 'preserved')

    def unprocessed_graph_identity_record(self):
        records = build_book.build_authoritative_records(
            ROOT / 'main.tex', ROOT / 'data/entries/integrated_series_manifest.json',
            ROOT / 'data/entries/canonical_curation', ROOT / build_integrated_series.DEFAULT_PILOT_SOURCE,
        )
        return next(r for r in records if r['id'] == '14-14')

    def test_graph_identity_decision_preserves_source_evidence(self) -> None:
        record = self.unprocessed_graph_identity_record()
        build_book.apply_approved_curation([record], ROOT / 'data/entries/canonical_curation')
        entry = record['curated_entry']
        head = entry['proposed_additions'][0]
        self.assertEqual(head['character'], '𧶠')
        self.assertEqual(head['source_graph'], '賣')
        self.assertEqual(head['source_semantic_assignment']['semantic_component'], '出')
        self.assertIsNone(head['semantic_assignment'])
        self.assertFalse(any((item.get('hierarchy_assignment') or {}).get('parent_character') == '賣'
                             for item in entry['proposed_additions']))

    def test_graph_identity_rejects_changed_semantic_rendering(self) -> None:
        record = self.unprocessed_graph_identity_record()
        entry = json.loads((ROOT / 'data/entries/canonical_curation/14-14.json').read_text(encoding='utf-8'))
        entry['canonical_graph_decisions'][0]['source_semantic_render_fragment'] = 'unexpected fragment'
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / '14-14.json').write_text(json.dumps(entry, ensure_ascii=False), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'semantic rendering changed'):
                build_book.apply_approved_curation([record], directory)

    def test_curated_gu_additions_reach_the_integrated_book(self) -> None:
        curated = json.loads((ROOT / "data/entries/curation/01-01.json").read_text(encoding="utf-8"))
        integrated = json.loads((ROOT / "data/entries/integrated_series/01-01.json").read_text(encoding="utf-8"))
        self.assertEqual(integrated["curated_entry"], curated)
        additions = {item["character"]: item for item in curated["proposed_additions"]}
        book = (ROOT / "build/book.tex").read_text(encoding="utf-8")
        for graph in ("詁", "估", "牯", "鈷"):
            self.assertEqual(additions[graph]["editorial_decision"]["status"], "independently-verified-and-incorporated")
            self.assertIn(additions[graph]["render_latex"].removesuffix(";"), book)

    def test_normalize_raw_block_ignores_trailing_space(self) -> None:
        self.assertEqual(
            build_integrated_series.normalize_raw_block("a  \n b\t\n"),
            "a\n b",
        )

    def test_build_record_marks_generated_missing_series(self) -> None:
        record = build_integrated_series.build_record(
            "02-01",
            None,
            None,
            {"id": "02-01", "packet_kind": "missing_series", "status": "machine-curated-pilot"},
            ROOT / "key references/My_Chinese_dictionary/main.tex",
        )
        self.assertEqual(record["render_mode"], "generated_missing_series")
        self.assertIn("generated_candidate", record["status_flags"])
        self.assertIn("normalized_notes", record)
        self.assertIn("note_summary", record)


if __name__ == "__main__":
    unittest.main()
