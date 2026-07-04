from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import resolve_series_roots  # noqa: E402


class ResolveSeriesRootsTests(unittest.TestCase):
    def resolve_entries_with_live_component_index(self) -> list[dict[str, object]]:
        entries = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in sorted((ROOT / "data/entries/curation").glob("*.json"))
        ]
        for _ in range(3):
            changed = False
            component_root_index = resolve_series_roots.build_component_root_index(entries)
            next_entries: list[dict[str, object]] = []
            for entry in entries:
                before = json.dumps(
                    {
                        "series_root_candidates": entry.get("series_root_candidates"),
                        "resolved_series_root": entry.get("resolved_series_root"),
                    },
                    ensure_ascii=False,
                    sort_keys=True,
                )
                updated = resolve_series_roots.apply_root_resolution(
                    entry,
                    component_root_index=component_root_index,
                )
                after = json.dumps(
                    {
                        "series_root_candidates": updated.get("series_root_candidates"),
                        "resolved_series_root": updated.get("resolved_series_root"),
                    },
                    ensure_ascii=False,
                    sort_keys=True,
                )
                if before != after:
                    changed = True
                next_entries.append(updated)
                component_root_index.update(resolve_series_roots.build_component_root_index([updated]))
            entries = next_entries
            if not changed:
                break
        return entries

    def resolve_with_live_component_index(self, entry_id: str) -> dict[str, object]:
        entries = self.resolve_entries_with_live_component_index()
        return next(entry for entry in entries if entry.get("id") == entry_id)

    def test_derive_oc_root_examples(self) -> None:
        self.assertEqual(resolve_series_roots.derive_oc_root("*kˤak"), "kak")
        self.assertEqual(resolve_series_roots.derive_oc_root("*krəm {*[k]r[ə]m}"), "kym")
        self.assertEqual(resolve_series_roots.derive_oc_root("*ləʔ"), "ly")
        self.assertEqual(resolve_series_roots.derive_oc_root("*ŋrar", mode="node"), "ŋrar")
        self.assertEqual(resolve_series_roots.derive_oc_root("*kap {*k(r)ap}"), "kap")
        self.assertEqual(resolve_series_roots.derive_oc_root("*qʷʰo̠ɡʷ"), "quok")
        self.assertEqual(resolve_series_roots.derive_oc_root("*tsraŋ {*[ts]raŋ}", mode="node"), "tsraṅ")
        self.assertEqual(resolve_series_roots.derive_oc_root("*s.tʰˤiwk", mode="node"), "tsik")
        self.assertEqual(resolve_series_roots.derive_oc_root("*ɡ‧laɡ"), "lak")
        self.assertEqual(resolve_series_roots.derive_oc_root("*ɡ‧leb"), "lep")

    def test_shengfu_final_l_maps_to_bs_style_y(self) -> None:
        for source_form in (
            "*ɡlumʔ",
            "*ɡlu̠m",
            "*ɢlʲums",
            "*qʰlum",
            "*qʰlums",
            "*ɡ‧lums",
            "*ɢ‧lums",
        ):
            root = resolve_series_roots.derive_oc_root(source_form, source="shengfu")
            self.assertIsNotNone(root, msg=f"{source_form} did not resolve")
            self.assertNotEqual(root, "ɡlum", msg=f"{source_form} incorrectly resolved to ɡlum")
            self.assertTrue(str(root).startswith("l"), msg=f"{source_form} should stay L-type, got {root}")
        self.assertEqual(
            resolve_series_roots.derive_oc_root("*ɡu̠l", source="shengfu"),
            "ɡuy",
        )
        self.assertEqual(
            resolve_series_roots.derive_oc_root("*k‧rel", source="shengfu"),
            "rey",
        )
        # Generic OC normalization remains unchanged for non-shengfu contexts.
        self.assertEqual(resolve_series_roots.derive_oc_root("*k‧rel"), "re")
        self.assertEqual(
            resolve_series_roots.derive_oc_root("*p.rəŋ (dial. > *prəŋ)", source="bs"),
            "pyṅ",
        )

    def test_resolve_root_single_oc_candidate(self) -> None:
        entry = {
            "packet_kind": "missing_series",
            "schuessler": {"k_tokens": ["766"]},
            "proposed_additions": [
                {
                    "character": "各",
                    "mand2mc_rows": [],
                    "bs_gsr_rows": [{"gsr": "0766a", "oc_bs": "*kˤak"}],
                }
            ],
        }
        resolved = resolve_series_roots.resolve_root(entry)
        self.assertEqual(resolved["root"], "kak")
        self.assertEqual(resolved["character"], "各")
        self.assertEqual(resolved["source"], "head_graph_oc_bs")

    def test_current_missing_series_roots_are_oc_driven(self) -> None:
        expectations = {
            "02-01": "kak",
            "04-30": "ly",
            "38-03": "kym",
            "06-21": "pyṅ",
        }
        for entry_id, expected_root in expectations.items():
            entry = json.loads((ROOT / "data/entries/curation" / f"{entry_id}.json").read_text(encoding="utf-8"))
            resolved = resolve_series_roots.apply_root_resolution(entry)["resolved_series_root"]
            self.assertEqual(resolved["root"], expected_root)
            self.assertEqual(resolved["source"], "head_graph_oc_bs")

    def test_06_21_preserves_source_graph_rows_and_public_head_override(self) -> None:
        entry = self.resolve_with_live_component_index("06-21")
        resolved = entry.get("resolved_series_root") or {}
        candidate = entry["proposed_additions"][0]

        self.assertEqual(resolved.get("root"), "pyṅ")
        self.assertEqual(resolved.get("source_head_graph"), "冫")
        self.assertEqual(resolved.get("display_head_graph"), "仌")
        self.assertEqual(
            resolved.get("source_graph_note"),
            "Source rows give 冫; this edition displays 仌 as the unabbreviated phonetic graph.",
        )
        self.assertEqual(candidate["character"], "冫")
        self.assertTrue(any(row.get("character") == "冫" for row in candidate.get("bs_gsr_rows", [])))
        self.assertTrue(any(row.get("character") == "冫" for row in candidate.get("mand2mc_rows", [])))

    def test_packet_root_majority_fallback(self) -> None:
        entry = {
            "packet_kind": "missing_series",
            "proposed_additions": [
                {"character": "A", "bs_gsr_rows": [{"oc_bs": "*kap"}]},
                {"character": "B", "bs_gsr_rows": [{"oc_bs": "*kap"}]},
                {"character": "C", "bs_gsr_rows": [{"oc_bs": "*pap"}]},
            ],
        }
        resolved = resolve_series_roots.derive_packet_root_consensus(entry)
        self.assertEqual(resolved["root"], "kap")
        self.assertEqual(resolved["source"], "packet_bs_majority")

    def test_resolve_root_shengfu_head_fallback(self) -> None:
        entry = {
            "packet_kind": "missing_series",
            "schuessler": {"k_tokens": ["1182"]},
            "proposed_additions": [
                {
                    "character": "廾",
                    "mand2mc_rows": [{"gsr": "1182a"}],
                    "bs_gsr_rows": [],
                    "shengfu_character_rows": [{"oc_syllable": "koŋ"}],
                }
            ],
        }
        resolved = resolve_series_roots.resolve_root(entry)
        self.assertEqual(resolved["root"], "koṅ")
        self.assertEqual(resolved["character"], "廾")
        self.assertEqual(resolved["source"], "head_graph_oc_shengfu")

    def test_packet_shengfu_majority_fallback(self) -> None:
        entry = {
            "packet_kind": "missing_series",
            "schuessler": {"k_tokens": ["226"]},
            "proposed_additions": [
                {"character": "卷", "shengfu_character_rows": [{"oc_syllable": "ɡon"}, {"oc_syllable": "kʳonʔ"}]},
                {"character": "眷", "shengfu_character_rows": [{"oc_syllable": "kʳonʔ"}]},
                {"character": "拳", "shengfu_character_rows": [{"oc_syllable": "kʳonʔ"}]},
            ],
        }
        resolved = resolve_series_roots.resolve_root(entry)
        self.assertEqual(resolved["root"], "kon")
        self.assertEqual(resolved["source"], "packet_shengfu_majority")

    def test_26_28_head_supplement_supplies_resolved_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/26-28.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "𠂔")
        self.assertEqual(resolved.get("root"), "sy")
        self.assertEqual(resolved.get("source"), "head_graph_supplement")

    def test_01_47_head_shengfu_support_breaks_tied_head_roots(self) -> None:
        entry = json.loads((ROOT / "data/entries/curation/01-47.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "邪")
        self.assertEqual(resolved.get("root"), "qa")
        self.assertEqual(resolved.get("source"), "head_graph_supported_root")
        self.assertGreaterEqual(resolved.get("support_count", 0), 2)

    def test_02_11_component_series_root_breaks_conflicting_shengfu_tie(self) -> None:
        component_entry = json.loads((ROOT / "data/entries/curation/02-05.json").read_text(encoding="utf-8"))
        component_root_index = resolve_series_roots.build_component_root_index([component_entry])
        entry = json.loads((ROOT / "data/entries/curation/02-11.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, component_root_index=component_root_index)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "覤")
        self.assertEqual(resolved.get("root"), "kak")
        self.assertEqual(resolved.get("source"), "head_graph_supported_root")
        self.assertGreaterEqual(resolved.get("support_count", 0), 2)

    def test_component_root_index_covers_resolved_candidates_and_phonetic_components(self) -> None:
        candidate_entry = json.loads((ROOT / "data/entries/curation/03-49.json").read_text(encoding="utf-8"))
        component_entry = json.loads((ROOT / "data/entries/curation/04-07.json").read_text(encoding="utf-8"))
        index = resolve_series_roots.build_component_root_index([candidate_entry, component_entry])

        self.assertEqual(index["廧"]["root"], "saṅ")
        self.assertEqual(index["𣪘"]["root"], "kuu")

    def test_component_root_index_prefers_dominant_root_when_minor_conflict_exists(self) -> None:
        dominant_entry = json.loads((ROOT / "data/entries/curation/22-01.json").read_text(encoding="utf-8"))
        conflicting_entry = json.loads((ROOT / "data/entries/curation/20-10.json").read_text(encoding="utf-8"))
        index = resolve_series_roots.build_component_root_index([dominant_entry, conflicting_entry])

        self.assertEqual(index["𠯑"]["root"], "kot")
        self.assertGreaterEqual(index["𠯑"]["support_count"], 2)

    def test_07_18_reuses_dominant_phonetic_component_root(self) -> None:
        dominant_entry = json.loads((ROOT / "data/entries/curation/22-01.json").read_text(encoding="utf-8"))
        conflicting_entry = json.loads((ROOT / "data/entries/curation/20-10.json").read_text(encoding="utf-8"))
        component_root_index = resolve_series_roots.build_component_root_index(
            [dominant_entry, conflicting_entry]
        )
        entry = json.loads((ROOT / "data/entries/curation/07-18.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, component_root_index=component_root_index)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "咶")
        self.assertEqual(resolved.get("root"), "kot")
        self.assertEqual(resolved.get("source"), "head_graph_supported_root")
        self.assertIn("phonetic_component_series_root", resolved.get("supporting_sources", []))

    def test_03_50_reuses_same_character_root_from_resolved_packet(self) -> None:
        hint_entry = json.loads((ROOT / "data/entries/curation/03-49.json").read_text(encoding="utf-8"))
        component_root_index = resolve_series_roots.build_component_root_index([hint_entry])
        entry = json.loads((ROOT / "data/entries/curation/03-50.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, component_root_index=component_root_index)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "廧")
        self.assertEqual(resolved.get("root"), "saṅ")
        self.assertEqual(resolved.get("source"), "same_character_series_root")

    def test_03_56_head_supplement_variant_of_shuang_supplies_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/03-56.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "𡙁")
        self.assertEqual(resolved.get("root"), "saṅ")
        self.assertEqual(resolved.get("source"), "head_graph_supplement")

    def test_04_39_head_supplement_variant_of_nai_supplies_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/04-39.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "迺")
        self.assertEqual(resolved.get("root"), "ny")
        self.assertEqual(resolved.get("source"), "head_graph_supplement")

    def test_07_15_head_supplement_supplies_tje_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/07-15.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "卮")
        self.assertEqual(resolved.get("root"), "te")
        self.assertEqual(resolved.get("source"), "head_graph_supplement")

    def test_16_18_head_supplement_supplies_zhao_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/16-18.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "肇")
        self.assertEqual(resolved.get("root"), "law")
        self.assertEqual(resolved.get("source"), "head_graph_supplement")

    def test_16_22_head_supplement_supplies_shao_family_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/16-22.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "少")
        self.assertEqual(resolved.get("root"), "sew")
        self.assertEqual(resolved.get("source"), "head_graph_supplement")

    def test_16_38_head_supplement_supplies_biao_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/16-38.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "驫")
        self.assertEqual(resolved.get("root"), "piw")
        self.assertEqual(resolved.get("source"), "head_graph_supported_root")
        self.assertIn("head_graph_supplement", resolved.get("supporting_sources", []))

    def test_19_03_head_supplement_supplies_gua_variant_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/19-03.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "𩰬")
        self.assertEqual(resolved.get("root"), "kuay")
        self.assertEqual(resolved.get("source"), "head_graph_supplement")

    def test_20_06_head_supplement_supplies_yi_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/20-06.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "帠")
        self.assertEqual(resolved.get("root"), "ṅy")
        self.assertEqual(resolved.get("source"), "head_graph_supplement")

    def test_21_03_head_supplement_supplies_ga_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/21-03.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "舝")
        self.assertEqual(resolved.get("root"), "ɡat")
        self.assertEqual(resolved.get("source"), "head_graph_supplement")

    def test_28_16_head_supplement_supplies_lei_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/28-16.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "磊")
        self.assertEqual(resolved.get("root"), "ruy")
        self.assertEqual(resolved.get("source"), "head_graph_supplement")

    def test_29_27_head_supplement_supplies_zhi_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/29-27.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "臸")
        self.assertEqual(resolved.get("root"), "tit")
        self.assertEqual(resolved.get("source"), "head_graph_supplement")

    def test_29_44_head_supplement_supplies_gong_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/29-44.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "弜")
        self.assertEqual(resolved.get("root"), "pit")
        self.assertEqual(resolved.get("source"), "head_graph_supplement")

    def test_32_21_head_supplement_supplies_zhen_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/32-21.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "絼")
        self.assertEqual(resolved.get("root"), "lin")
        self.assertEqual(resolved.get("source"), "head_graph_supplement")

    def test_33_04_head_supplement_supplies_non_bmp_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/33-04.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "𢀷")
        self.assertEqual(resolved.get("root"), "kyn")
        self.assertEqual(resolved.get("source"), "head_graph_supplement")

    def test_35_04_head_supplement_supplies_xie_family_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/35-04.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "劦")
        self.assertEqual(resolved.get("root"), "ɡyp")
        self.assertEqual(resolved.get("source"), "head_graph_supported_root")
        self.assertIn("head_graph_supplement", resolved.get("supporting_sources") or [])

    def test_36_13_head_supplement_supplies_yan_variant_root(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/36-13.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, head_supplement=supplement)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "豓")
        self.assertEqual(resolved.get("root"), "lim")
        self.assertEqual(resolved.get("source"), "head_graph_supplement")

    def test_04_08_reuses_resolved_phonetic_component_family_root(self) -> None:
        component_entry = json.loads((ROOT / "data/entries/curation/04-07.json").read_text(encoding="utf-8"))
        component_root_index = resolve_series_roots.build_component_root_index([component_entry])
        entry = json.loads((ROOT / "data/entries/curation/04-08.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, component_root_index=component_root_index)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "𣪘")
        self.assertEqual(resolved.get("root"), "kuu")
        self.assertEqual(resolved.get("source"), "same_character_series_root")

    def test_25_21_wiktionary_variant_reuses_referenced_root(self) -> None:
        referenced_entry = json.loads((ROOT / "data/entries/curation/25-20.json").read_text(encoding="utf-8"))
        component_root_index = resolve_series_roots.build_component_root_index([referenced_entry])
        entry = json.loads((ROOT / "data/entries/curation/25-21.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, component_root_index=component_root_index)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "邍")
        self.assertEqual(resolved.get("root"), "ṅar")
        self.assertEqual(resolved.get("source"), "wiktionary_variant_series_root")

    def test_01_40_explicit_b_header_uses_head_shengfu(self) -> None:
        entry = json.loads((ROOT / "data/entries/curation/01-40.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "樗")
        self.assertEqual(resolved.get("root"), "kua")
        self.assertEqual(resolved.get("source"), "head_graph_oc_shengfu")

    def test_03_64_mc_coda_breaks_shengfu_only_tie(self) -> None:
        entry = json.loads((ROOT / "data/entries/curation/03-64.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "莽")
        self.assertEqual(resolved.get("root"), "maṅ")
        self.assertEqual(resolved.get("source"), "head_graph_mc_coda")

    def test_02_12_labialized_oc_coda_is_preserved(self) -> None:
        entry = json.loads((ROOT / "data/entries/curation/02-12.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "霍")
        self.assertEqual(resolved.get("root"), "quok")

    def test_07_16_explicit_head_bs_beats_conflicting_shengfu(self) -> None:
        entry = json.loads((ROOT / "data/entries/curation/07-16.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "豸")
        self.assertEqual(resolved.get("root"), "te")
        self.assertEqual(resolved.get("source"), "head_graph_bs_head")

    def test_10_14_direct_head_shengfu_beats_component_root_hint(self) -> None:
        component_entry = json.loads((ROOT / "data/entries/curation/11-13.json").read_text(encoding="utf-8"))
        component_root_index = resolve_series_roots.build_component_root_index([component_entry])
        entry = json.loads((ROOT / "data/entries/curation/10-14.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry, component_root_index=component_root_index)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "𧱓")
        self.assertEqual(resolved.get("root"), "to")
        self.assertEqual(resolved.get("source"), "head_graph_shengfu_head")

    def test_02_03_falls_back_to_b_suffix_when_a_lacks_oc_evidence(self) -> None:
        entry = json.loads((ROOT / "data/entries/curation/02-03.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "戟")
        self.assertEqual(resolved.get("root"), "kak")
        self.assertEqual(resolved.get("source"), "head_graph_oc_bs")
        self.assertGreaterEqual(resolved.get("support_count", 0), 2)

    def test_26_28_supplemental_shengfu_rows_cover_variant_and_combined_forms(self) -> None:
        supplement = resolve_series_roots.load_head_supplement(
            ROOT / "data/series_root_head_supplement.json"
        )
        entry = json.loads((ROOT / "data/entries/curation/26-28.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.merge_supplemental_shengfu_rows(entry, supplement)
        by_character = {candidate["character"]: candidate for candidate in entry["proposed_additions"]}

        self.assertTrue(by_character["姉"]["shengfu_character_rows"])
        self.assertTrue(by_character["柿"]["shengfu_character_rows"])
        self.assertTrue(by_character["柹"]["shengfu_character_rows"])
        self.assertEqual(
            by_character["姉"]["shengfu_character_rows"][0]["phonetic_component"],
            "𠂔",
        )
        self.assertEqual(
            by_character["柿"]["shengfu_character_rows"][0]["oc_syllable"],
            "zrɯʔ",
        )

    def test_26_30_mc_onset_breaks_single_head_root_tie(self) -> None:
        entry = json.loads((ROOT / "data/entries/curation/26-30.json").read_text(encoding="utf-8"))
        entry = resolve_series_roots.apply_root_resolution(entry)

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "自")
        self.assertEqual(resolved.get("root"), "tsit")
        self.assertEqual(resolved.get("source"), "head_graph_mc_onset")

    def test_14_14_prefers_packet_family_consensus_over_head_lexical_root(self) -> None:
        entry = self.resolve_with_live_component_index("14-14")

        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("root"), "lok")
        self.assertNotEqual(resolved.get("root"), "me")
        self.assertNotEqual(resolved.get("source"), "head_graph_shengfu_head")
        self.assertEqual(
            resolved.get("source"),
            "head_graph_lexical_root_conflicts_with_family_root",
        )
        self.assertEqual(resolved.get("dominant_mc_coda"), "k")
        self.assertIn(
            resolved.get("family_root_source"),
            {"head_candidate_node_root_consensus", "packet_bs_consensus", "packet_bs_majority"},
        )

    def test_07_09_uses_shengfu_l_to_y_mapping(self) -> None:
        entry = self.resolve_with_live_component_index("07-09")
        resolved = entry.get("resolved_series_root") or {}
        self.assertNotEqual(resolved.get("root"), "ɡu")
        self.assertEqual(resolved.get("root"), "ɡuy")
        self.assertEqual(resolved.get("source"), "packet_shengfu_majority")

    def test_07_22_prefers_local_shengfu_y_root_over_cross_series_component(self) -> None:
        entry = self.resolve_with_live_component_index("07-22")
        resolved = entry.get("resolved_series_root") or {}
        self.assertNotEqual(resolved.get("root"), "lon")
        self.assertEqual(resolved.get("root"), "rey")
        self.assertEqual(
            resolved.get("source"),
            "head_graph_supported_root",
        )
        self.assertEqual(resolved.get("cross_series_component_root"), "lon")
        self.assertIn(
            "phonetic_component_series_root",
            resolved.get("cross_series_component_sources") or [],
        )

    def test_06_13_marks_mixed_shengfu_l_cluster_as_human_choice(self) -> None:
        entry = self.resolve_with_live_component_index("06-13")
        resolved = entry.get("resolved_series_root") or {}
        self.assertNotEqual(resolved.get("root"), "ɡlum")
        self.assertEqual(resolved.get("source"), "needs_human_root_choice")
        self.assertTrue(str(resolved.get("root") or "").startswith("l"))
        self.assertIn("needs-human-root-choice", str(resolved.get("selection_note") or "").lower())

    def test_head_graph_shengfu_tie_does_not_survive_coda_conflict_with_family_consensus(self) -> None:
        failures: list[str] = []
        for path in sorted((ROOT / "data/entries/curation").glob("*.json")):
            entry = json.loads(path.read_text(encoding="utf-8"))
            if entry.get("packet_kind") != "missing_series":
                continue
            updated = resolve_series_roots.apply_root_resolution(entry)
            resolved = updated.get("resolved_series_root") or {}
            if resolved.get("source") != "head_graph_shengfu_head":
                continue

            dominant_coda = resolve_series_roots.derive_packet_dominant_mc_coda(updated)
            if not dominant_coda:
                continue
            resolved_root = resolved.get("root")
            if not resolved_root:
                continue

            competing = []
            for consensus in (
                resolve_series_roots.derive_packet_node_root_consensus(updated),
                resolve_series_roots.derive_packet_root_consensus(updated),
                resolve_series_roots.derive_packet_shengfu_consensus(updated),
            ):
                if not consensus:
                    continue
                consensus_root = consensus.get("root")
                if not consensus_root or consensus_root == resolved_root:
                    continue
                if resolve_series_roots.extract_root_coda(consensus_root) != dominant_coda:
                    continue
                competing.append(f"{consensus.get('source')}:{consensus_root}")

            if competing and resolve_series_roots.extract_root_coda(resolved_root) != dominant_coda:
                failures.append(
                    f"{updated.get('id')}: resolved={resolved_root} source={resolved.get('source')} "
                    f"dominant_coda={dominant_coda} competing={competing}"
                )

        self.assertFalse(
            failures,
            msg="Found head_graph_shengfu_head outcomes with incompatible dominant coda and competing family consensus:\n"
            + "\n".join(failures),
        )

    def test_conflict_audit_report_records_14_14_as_auto_corrected(self) -> None:
        entries = self.resolve_entries_with_live_component_index()
        report_text = resolve_series_roots.render_conflict_audit_report(entries)
        self.assertIn(
            "Shengfu final -l is mapped to BS-style -y in display roots.",
            report_text,
        )
        self.assertIn("`06-13`", report_text)
        self.assertIn("needs-human-root-choice", report_text)
        self.assertIn("g/ɢ/q + l clusters as L-type", report_text)
        self.assertIn("`07-09`", report_text)
        self.assertIn("Shengfu cue is usable", report_text)
        self.assertIn("`07-22`", report_text)
        self.assertIn("local Shengfu evidence points to a -y root", report_text)
        self.assertIn("`14-14`", report_text)
        line_1414 = next(line for line in report_text.splitlines() if "`14-14`" in line)
        self.assertIn("Auto-corrected to packet family root", line_1414)
        self.assertTrue(line_1414.rstrip().endswith("| yes |"), msg=f"Unexpected 14-14 audit row: {line_1414}")

    def test_suspicious_cases_audit_records_06_13_human_choice(self) -> None:
        entries = self.resolve_entries_with_live_component_index()
        report_text = resolve_series_roots.render_suspicious_cases_audit_report(entries)
        self.assertIn("`06-13`", report_text)
        self.assertIn("needs_human_root_choice", report_text)
        self.assertIn("The rejected 06-13 g- came from undotted Shengfu ɡl rows", report_text)

    def test_suspicious_cases_audit_records_06_21_display_override(self) -> None:
        entries = self.resolve_entries_with_live_component_index()
        report_text = resolve_series_roots.render_suspicious_cases_audit_report(entries)
        self.assertIn("`06-21`", report_text)
        self.assertIn(
            "Source rows give 冫; this edition displays 仌 as the unabbreviated phonetic graph.",
            report_text,
        )


if __name__ == "__main__":
    unittest.main()
