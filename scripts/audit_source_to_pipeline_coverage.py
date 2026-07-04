"""Audit source-to-pipeline coverage for corrected Schuessler source IDs.

This audit is source-anchored: its universe is the corrected Schuessler
numeric source inventory returned by:

    build_coverage_model.parse_schuessler_headers(..., apply_overrides=True)

It does not infer source completeness from rendering or curation artifacts.
Instead it asks: for each corrected source ID, where is it represented in the
current project pipeline?
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

_SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_SCRIPT_DIR))

import build_coverage_model
import extract_tex_entries

DEFAULT_SCHUESSLER_PDF = "key references/Schuessler, Axel 2009/Schuessler 2009.pdf"
DEFAULT_OVERRIDES = "data/source_verification/schuessler_series_sequence_overrides.json"
DEFAULT_CURRENT_TEX_ENTRIES = "data/current_tex_entries.json"
DEFAULT_EARLIER_PILOT_TEX = "key references/My_Chinese_dictionary/main.tex"
DEFAULT_SERIES_PACKETS_DIR = "data/series_packets"
DEFAULT_CURATION_DIR = "data/entries/curation"
DEFAULT_GENERATED_CURATED_TEX = "build/generated_curated_series_sample.tex"
DEFAULT_GENERATED_INTEGRATED_TEX = "build/generated_integrated_dictionary.tex"
DEFAULT_INTEGRATED_SERIES_DIR = "data/entries/integrated_series"
DEFAULT_INTEGRATED_PDF_VERIFICATION_JSON = "data/derived/integrated_pdf_order_verification.json"
DEFAULT_JSON_OUT = "data/derived/source_to_pipeline_coverage.json"
DEFAULT_CSV_OUT = "data/derived/source_to_pipeline_coverage.csv"
DEFAULT_REPORT_OUT = "reports/source_to_pipeline_coverage.md"
DEFAULT_SECTION_01_REPORT_OUT = "reports/section_01_pipeline_status.md"


BOOL_COLUMNS = (
    "is_cross_reference_only",
    "has_k_reference",
    "present_in_current_main_tex",
    "present_in_earlier_pilot_tex",
    "packet_json_present",
    "curation_json_present",
    "in_promote_default_ids",
    "in_render_default_ids",
    "rendered_in_generated_curated_tex",
    "rendered_in_generated_integrated_tex",
    "rendered_in_any_generated_tex",
    "present_in_integrated_series_json",
)


def parse_gsc_id(gsc_id: str) -> tuple[int, int]:
    left, right = gsc_id.split("-", 1)
    return int(left), int(right)


def sort_gsc_ids(ids: set[str] | list[str]) -> list[str]:
    return sorted(ids, key=parse_gsc_id)


def bool_text(flag: bool) -> str:
    return "yes" if flag else "no"


def collect_main_tex_ids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    payload = json.loads(path.read_text(encoding="utf-8"))
    return {
        entry["id"]
        for entry in payload.get("entries", [])
        if re.fullmatch(r"\d{2}-\d{2}", str(entry.get("id", "")))
    }


def collect_pilot_tex_ids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    source_text = path.read_text(encoding="utf-8")
    parsed = extract_tex_entries.extract_entries(source_text, source_path=str(path))
    return {
        entry["id"]
        for entry in parsed.get("entries", [])
        if re.fullmatch(r"\d{2}-\d{2}", str(entry.get("id", "")))
    }


def collect_file_stem_ids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    return {p.stem for p in path.glob("*.json") if re.fullmatch(r"\d{2}-\d{2}", p.stem)}


def collect_generated_tex_ids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    text = path.read_text(encoding="utf-8", errors="replace")
    ids = set(re.findall(r"\\gsctarget\{(\d{2}-\d{2})\}", text))
    ids.update(re.findall(r"\\paragraph\{\\textoversetlarge\{(\d{2}-\d{2})\}", text))
    return ids


def collect_render_default_ids() -> set[str]:
    try:
        import render_curated_series

        return set(render_curated_series.DEFAULT_IDS)
    except Exception:
        return set()


def collect_promote_default_ids() -> set[str]:
    try:
        import promote_series_packets

        return set(getattr(promote_series_packets, "DEFAULT_IDS", []))
    except Exception:
        return set()


def collect_integrated_records(integrated_dir: Path) -> dict[str, dict[str, Any]]:
    records: dict[str, dict[str, Any]] = {}
    if not integrated_dir.exists():
        return records
    for path in integrated_dir.glob("*.json"):
        if not re.fullmatch(r"\d{2}-\d{2}\.json", path.name):
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        gsc_id = payload.get("id") or path.stem
        if not re.fullmatch(r"\d{2}-\d{2}", str(gsc_id)):
            continue
        records[gsc_id] = payload
    return records


def load_integrated_pdf_visibility(
    verification_json_path: Path,
) -> tuple[set[str], set[str], bool]:
    if not verification_json_path.exists():
        return set(), set(), False
    try:
        payload = json.loads(verification_json_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return set(), set(), False

    visible = {
        str(gsc_id)
        for gsc_id in payload.get("pdf_visible_ids", [])
        if re.fullmatch(r"\d{2}-\d{2}", str(gsc_id))
    }
    missing = {
        str(gsc_id)
        for gsc_id in payload.get("tex_ids_missing_from_pdf_extraction", [])
        if re.fullmatch(r"\d{2}-\d{2}", str(gsc_id))
    }
    return visible, missing, True


def collect_verification_methods(overrides: dict[str, Any]) -> dict[str, str]:
    methods: dict[str, str] = {}
    for section_name in (
        "verified_source_ids",
        "verified_true_source_gaps",
        "parser_repairs",
        "split_line_headers",
        "cf_k_headers",
        "no_k_number_headers",
    ):
        for gsc_id, info in (overrides.get(section_name) or {}).items():
            if not isinstance(info, dict):
                continue
            method = str(info.get("verification_method", "")).strip()
            if method:
                methods[gsc_id] = method
    return methods


def determine_source_capture_method(header: dict[str, Any], verification_method: str) -> str:
    parse_note = str(header.get("parse_note", "")).strip()
    if parse_note.startswith("override:"):
        return verification_method or "source-verification-override"
    if parse_note in ("", "standard"):
        return "standard parser"
    return "parser-pattern"


def determine_verification_method(header: dict[str, Any], verification_method: str) -> str:
    if verification_method:
        return verification_method
    parse_note = str(header.get("parse_note", "")).strip()
    if parse_note in ("", "standard"):
        return "standard parser"
    return "parser-pattern"


def classify_pipeline_status(
    *,
    is_cross_reference_only: bool,
    has_k_reference: bool,
    in_main: bool,
    in_pilot: bool,
    in_packet: bool,
    in_curation: bool,
    in_promote_default: bool,
    in_render_default: bool,
    rendered_any: bool,
    in_integrated: bool,
    integrated_render_mode: str,
) -> str:
    if in_integrated:
        if integrated_render_mode == "hand_only":
            return "hand_only"
        if integrated_render_mode == "hand_with_generated_additions":
            return "hand_with_generated_addenda"
        if integrated_render_mode == "generated_missing_series":
            return "generated_missing_series"
        return "stale_or_inconsistent_report_state"

    if is_cross_reference_only and not rendered_any and not in_curation and not in_main and not in_pilot:
        return "cross_reference_only_unrendered"

    if (not has_k_reference) and not rendered_any and not in_curation and not in_main and not in_pilot:
        return "no_k_source_id_unrendered"

    if in_packet and not in_curation:
        return "packet_exists_not_curated"

    if in_curation and not rendered_any:
        return "curation_exists_not_rendered"

    if in_curation and rendered_any:
        if in_render_default or in_promote_default:
            return "stale_or_inconsistent_report_state"
        return "generated_candidate_rendered"

    if in_main or in_pilot:
        return "stale_or_inconsistent_report_state"

    if not in_packet and not in_curation:
        return "source_only_no_packet"

    return "source_only_needs_triage"


def determine_proposed_action(
    *,
    status: str,
    in_main: bool,
    in_pilot: bool,
    in_curation: bool,
    rendered_any: bool,
) -> str:
    if status == "cross_reference_only_unrendered":
        return "Keep as source cross-reference unless editorial policy chooses an explicit reference stub."
    if status == "no_k_source_id_unrendered":
        return "No-K source ID is unrendered; decide whether to add a stub entry or mark intentionally unrendered."
    if status == "generated_missing_series":
        return "Generated candidate exists; review curation output and decide hand-checked acceptance."
    if status == "generated_candidate_rendered":
        return "Rendered candidate exists without integrated-row sync; verify intent and regenerate integration model."
    if status == "hand_only":
        return "Hand-authored coverage is present; decide whether curation JSON parity is required."
    if status == "hand_with_generated_addenda":
        return "Keep hand baseline authoritative; review generated addenda before acceptance."
    if status == "packet_exists_not_curated":
        return "Packet exists but curation JSON is missing; curate/promote this packet or mark deferred."
    if status == "curation_exists_not_rendered":
        return "Curation exists but is not rendered; check default-ID inclusion and rendering pipeline."
    if status == "source_only_no_packet":
        return "Source-only ID has no packet/curation artifact; triage for packet creation or intentional omission."
    if status == "stale_or_inconsistent_report_state":
        return "Pipeline artifacts are inconsistent; regenerate integrated series and refresh reports."
    if status == "source_only_needs_triage":
        return "Source ID is not yet fully represented in pipeline artifacts; triage manually."
    if in_main or in_pilot or in_curation or rendered_any:
        return "Review representation path and ensure integrated status is explicit."
    return "Triage this source-only ID."


def row_id_list(rows: list[dict[str, Any]]) -> list[str]:
    return [row["gsc_id"] for row in rows]


def group_ids_by_section(ids: list[str]) -> list[tuple[int, list[str]]]:
    grouped: dict[int, list[str]] = defaultdict(list)
    for gsc_id in ids:
        section, _ = parse_gsc_id(gsc_id)
        grouped[section].append(gsc_id)
    return [(section, sort_gsc_ids(set(grouped[section]))) for section in sorted(grouped)]


def render_id_groups(grouped: list[tuple[int, list[str]]]) -> list[str]:
    lines = [
        "| Section | Count | IDs |",
        "| ---: | ---: | --- |",
    ]
    for section, ids in grouped:
        lines.append(f"| {section:02d} | {len(ids)} | {', '.join(f'`{g}`' for g in ids)} |")
    return lines


def build_rows(
    corrected_headers: list[dict[str, Any]],
    verification_methods: dict[str, str],
    main_ids: set[str],
    pilot_ids: set[str],
    packet_ids: set[str],
    curation_ids: set[str],
    promote_default_ids: set[str],
    render_default_ids: set[str],
    generated_curated_tex_ids: set[str],
    generated_integrated_tex_ids: set[str],
    integrated_pdf_visible_ids: set[str],
    integrated_pdf_available: bool,
    integrated_records: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for header in corrected_headers:
        gsc_id = header["gsc_id"]
        integrated_record = integrated_records.get(gsc_id)
        integrated_mode = (
            str(integrated_record.get("render_mode", "")).strip()
            if isinstance(integrated_record, dict)
            else ""
        )
        in_main = gsc_id in main_ids
        in_pilot = gsc_id in pilot_ids
        in_packet = gsc_id in packet_ids
        in_curation = gsc_id in curation_ids
        in_promote_default = gsc_id in promote_default_ids
        in_render_default = gsc_id in render_default_ids
        rendered_curated = gsc_id in generated_curated_tex_ids
        rendered_integrated = gsc_id in generated_integrated_tex_ids
        rendered_any = rendered_curated or rendered_integrated
        in_integrated = integrated_record is not None
        is_cross_reference_only = bool(header.get("is_cross_reference_only"))
        has_k_reference = bool(header.get("has_k_reference"))
        if not integrated_pdf_available:
            integrated_pdf_verified = "unknown"
        elif not rendered_integrated:
            integrated_pdf_verified = "n/a"
        elif gsc_id in integrated_pdf_visible_ids:
            integrated_pdf_verified = "yes"
        else:
            integrated_pdf_verified = "no"

        verification_method = determine_verification_method(
            header,
            verification_methods.get(gsc_id, ""),
        )
        source_capture_method = determine_source_capture_method(
            header,
            verification_methods.get(gsc_id, ""),
        )

        status = classify_pipeline_status(
            is_cross_reference_only=is_cross_reference_only,
            has_k_reference=has_k_reference,
            in_main=in_main,
            in_pilot=in_pilot,
            in_packet=in_packet,
            in_curation=in_curation,
            in_promote_default=in_promote_default,
            in_render_default=in_render_default,
            rendered_any=rendered_any,
            in_integrated=in_integrated,
            integrated_render_mode=integrated_mode,
        )
        proposed_action = determine_proposed_action(
            status=status,
            in_main=in_main,
            in_pilot=in_pilot,
            in_curation=in_curation,
            rendered_any=rendered_any,
        )

        rows.append(
            {
                "gsc_id": gsc_id,
                "rhyme_section": header["rhyme_section"],
                "series_number": header["series_number"],
                "k_tokens": "; ".join(header.get("k_tokens", [])),
                "source_page_number": header.get("source_page_number", ""),
                "is_cross_reference_only": bool_text(is_cross_reference_only),
                "has_k_reference": bool_text(has_k_reference),
                "source_capture_method": source_capture_method,
                "verification_method": verification_method,
                "present_in_current_main_tex": bool_text(in_main),
                "present_in_earlier_pilot_tex": bool_text(in_pilot),
                "packet_json_present": bool_text(in_packet),
                "curation_json_present": bool_text(in_curation),
                "in_promote_default_ids": bool_text(in_promote_default),
                "in_render_default_ids": bool_text(in_render_default),
                "rendered_in_generated_curated_tex": bool_text(rendered_curated),
                "rendered_in_generated_integrated_tex": bool_text(rendered_integrated),
                "rendered_in_any_generated_tex": bool_text(rendered_any),
                "integrated_pdf_verified": integrated_pdf_verified,
                "present_in_integrated_series_json": bool_text(in_integrated),
                "integrated_render_mode": integrated_mode,
                "current_pipeline_status": status,
                "proposed_action": proposed_action,
            }
        )
    rows.sort(key=lambda row: (row["rhyme_section"], row["series_number"]))
    return rows


def render_main_report(rows: list[dict[str, Any]]) -> str:
    total = len(rows)
    status_counts = Counter(row["current_pipeline_status"] for row in rows)
    section_counts: dict[int, dict[str, int]] = defaultdict(
        lambda: {
            "source": 0,
            "integrated_model": 0,
            "curated_tex": 0,
            "integrated_tex": 0,
            "any_generated_tex": 0,
            "integrated_pdf_verified_yes": 0,
            "main": 0,
            "curation": 0,
        }
    )
    for row in rows:
        section = int(row["rhyme_section"])
        section_counts[section]["source"] += 1
        if row["present_in_integrated_series_json"] == "yes":
            section_counts[section]["integrated_model"] += 1
        if row["rendered_in_generated_curated_tex"] == "yes":
            section_counts[section]["curated_tex"] += 1
        if row["rendered_in_generated_integrated_tex"] == "yes":
            section_counts[section]["integrated_tex"] += 1
        if row["rendered_in_any_generated_tex"] == "yes":
            section_counts[section]["any_generated_tex"] += 1
        if row["integrated_pdf_verified"] == "yes":
            section_counts[section]["integrated_pdf_verified_yes"] += 1
        if row["present_in_current_main_tex"] == "yes":
            section_counts[section]["main"] += 1
        if row["curation_json_present"] == "yes":
            section_counts[section]["curation"] += 1

    section_01_rows = [row for row in rows if int(row["rhyme_section"]) == 1]
    absent_integrated = [row for row in rows if row["present_in_integrated_series_json"] == "no"]
    main_not_curation = [
        row
        for row in rows
        if row["present_in_current_main_tex"] == "yes" and row["curation_json_present"] == "no"
    ]
    curation_not_main = [
        row
        for row in rows
        if row["curation_json_present"] == "yes" and row["present_in_current_main_tex"] == "no"
    ]
    rendered_not_integrated = [
        row
        for row in rows
        if row["rendered_in_any_generated_tex"] == "yes"
        and row["present_in_integrated_series_json"] == "no"
    ]
    cross_reference_unrendered = [
        row for row in rows if row["current_pipeline_status"] == "cross_reference_only_unrendered"
    ]
    no_k_needs_decision = [
        row
        for row in rows
        if row["has_k_reference"] == "no"
        and row["rendered_in_any_generated_tex"] == "no"
        and row["present_in_current_main_tex"] == "no"
        and row["present_in_earlier_pilot_tex"] == "no"
    ]
    integrated_tex_missing_from_pdf = [
        row
        for row in rows
        if row["rendered_in_generated_integrated_tex"] == "yes" and row["integrated_pdf_verified"] == "no"
    ]

    lines: list[str] = []
    lines.extend(
        [
            "# Source-to-pipeline coverage audit",
            "",
            "> This report is source-anchored: every row comes from the corrected Schuessler",
            "> numeric source inventory (`parse_schuessler_headers(..., apply_overrides=True)`).",
            "",
            "## Summary",
            "",
            f"- Total corrected Schuessler source IDs: {total}",
            f"- IDs absent from integrated model: {len(absent_integrated)}",
            f"- IDs rendered in generated curated TeX: {sum(1 for r in rows if r['rendered_in_generated_curated_tex'] == 'yes')}",
            f"- IDs rendered in generated integrated TeX: {sum(1 for r in rows if r['rendered_in_generated_integrated_tex'] == 'yes')}",
            f"- IDs rendered in any generated TeX: {sum(1 for r in rows if r['rendered_in_any_generated_tex'] == 'yes')}",
            f"- IDs integrated-PDF-verified by extraction: {sum(1 for r in rows if r['integrated_pdf_verified'] == 'yes')}",
            f"- IDs represented in current `main.tex`: {sum(1 for r in rows if r['present_in_current_main_tex'] == 'yes')}",
            "",
            "### Done-criteria framing",
            "",
            "- **A. Source inventory complete**: every Schuessler source ID exists and is classified.",
            "- **B. Pipeline coverage complete**: every source ID has integrated/pipeline status.",
            "- **C. Render coverage complete**: every source ID intended for display is rendered.",
            "- **D. Editorial completion**: rendered/generated entries are reviewed and accepted.",
            "",
            "Current report supports A and measures progress toward B/C; it does not claim D.",
            "",
            "## Count by pipeline status",
            "",
            "| Pipeline status | Count |",
            "| --- | ---: |",
        ]
    )
    for status in sorted(status_counts):
        lines.append(f"| `{status}` | {status_counts[status]} |")
    lines.append("")

    lines.extend(
        [
            "## Count by rhyme section",
            "",
            "| Section | Corrected source IDs | In integrated model | Curated TeX | Integrated TeX | Any generated TeX | Integrated PDF verified | In current `main.tex` | In curation JSON |",
            "| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for section in sorted(section_counts):
        stats = section_counts[section]
        lines.append(
            f"| {section:02d} | {stats['source']} | {stats['integrated_model']} | {stats['curated_tex']} | "
            f"{stats['integrated_tex']} | {stats['any_generated_tex']} | {stats['integrated_pdf_verified_yes']} | "
            f"{stats['main']} | {stats['curation']} |"
        )
    lines.append("")

    lines.extend(
        [
            "## Section 01 detailed table",
            "",
            "| GSC ID | K tokens | Source page | Cross-ref only | Main | Pilot | Curation | Curated TeX | Integrated TeX | Any generated TeX | Integrated PDF verified | Integrated mode | Pipeline status |",
            "| --- | --- | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in section_01_rows:
        lines.append(
            f"| `{row['gsc_id']}` | `{row['k_tokens'] or '—'}` | {row['source_page_number']} | {row['is_cross_reference_only']} | "
            f"{row['present_in_current_main_tex']} | {row['present_in_earlier_pilot_tex']} | {row['curation_json_present']} | "
            f"{row['rendered_in_generated_curated_tex']} | {row['rendered_in_generated_integrated_tex']} | "
            f"{row['rendered_in_any_generated_tex']} | {row['integrated_pdf_verified']} | "
            f"`{row['integrated_render_mode'] or '—'}` | `{row['current_pipeline_status']}` |"
        )
    lines.append("")

    def add_grouped_ids_section(title: str, ids: list[str]) -> None:
        lines.extend([title, ""])
        if not ids:
            lines.extend(["None.", ""])
            return
        grouped = group_ids_by_section(ids)
        lines.extend(render_id_groups(grouped))
        lines.append("")

    add_grouped_ids_section(
        f"## IDs present in corrected source but absent from integrated model ({len(absent_integrated)})",
        row_id_list(absent_integrated),
    )
    add_grouped_ids_section(
        f"## IDs present in main.tex but not in generated curation ({len(main_not_curation)})",
        row_id_list(main_not_curation),
    )
    add_grouped_ids_section(
        f"## IDs present in generated curation but not in main.tex ({len(curation_not_main)})",
        row_id_list(curation_not_main),
    )
    add_grouped_ids_section(
        f"## IDs rendered in generated TeX but absent from integrated model ({len(rendered_not_integrated)})",
        row_id_list(rendered_not_integrated),
    )
    add_grouped_ids_section(
        f"## IDs in integrated TeX missing from integrated PDF extraction ({len(integrated_tex_missing_from_pdf)})",
        row_id_list(integrated_tex_missing_from_pdf),
    )
    add_grouped_ids_section(
        f"## Cross-reference-only IDs intentionally unrendered ({len(cross_reference_unrendered)})",
        row_id_list(cross_reference_unrendered),
    )
    add_grouped_ids_section(
        f"## No-K entries still needing editorial decision ({len(no_k_needs_decision)})",
        row_id_list(no_k_needs_decision),
    )

    lines.extend(
        [
            "## Full per-ID status index",
            "",
            "| GSC ID | Source page | Verification method | Curated TeX | Integrated TeX | Any generated TeX | Integrated PDF verified | Pipeline status | Integrated mode |",
            "| --- | ---: | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in rows:
        lines.append(
            f"| `{row['gsc_id']}` | {row['source_page_number']} | `{row['verification_method']}` | "
            f"{row['rendered_in_generated_curated_tex']} | {row['rendered_in_generated_integrated_tex']} | "
            f"{row['rendered_in_any_generated_tex']} | {row['integrated_pdf_verified']} | "
            f"`{row['current_pipeline_status']}` | `{row['integrated_render_mode'] or '—'}` |"
        )
    lines.append("")

    lines.extend(
        [
            "---",
            "Generated by `scripts/audit_source_to_pipeline_coverage.py`.",
            "This report is distinct from source-sequence integrity and Wikiversity cross-check reports.",
            "",
        ]
    )
    return "\n".join(lines)


def render_section_01_report(rows: list[dict[str, Any]]) -> str:
    section_rows = [row for row in rows if int(row["rhyme_section"]) == 1]
    status_counts = Counter(row["current_pipeline_status"] for row in section_rows)

    lines: list[str] = []
    lines.extend(
        [
            "# Section 01 pipeline status",
            "",
            f"- Corrected source IDs in section 01: {len(section_rows)}",
            "",
            "## Status counts",
            "",
            "| Status | Count |",
            "| --- | ---: |",
        ]
    )
    for status in sorted(status_counts):
        lines.append(f"| `{status}` | {status_counts[status]} |")
    lines.append("")

    lines.extend(
        [
            "## Per-ID table",
            "",
            "| Source ID | K tokens | Source page | Main status | Pilot status | Curation status | Curated TeX | Integrated TeX | Any generated TeX | Integrated PDF verified | Integrated render mode | Proposed action |",
            "| --- | --- | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in section_rows:
        main_status = "present" if row["present_in_current_main_tex"] == "yes" else "absent"
        pilot_status = "present" if row["present_in_earlier_pilot_tex"] == "yes" else "absent"
        curation_status = "present" if row["curation_json_present"] == "yes" else "absent"
        lines.append(
            f"| `{row['gsc_id']}` | `{row['k_tokens'] or '—'}` | {row['source_page_number']} | {main_status} | {pilot_status} | "
            f"{curation_status} | {row['rendered_in_generated_curated_tex']} | {row['rendered_in_generated_integrated_tex']} | "
            f"{row['rendered_in_any_generated_tex']} | {row['integrated_pdf_verified']} | "
            f"`{row['integrated_render_mode'] or '—'}` / `{row['current_pipeline_status']}` | {row['proposed_action']} |"
        )
    lines.append("")

    highlighted = {row["gsc_id"]: row for row in section_rows}
    lines.extend(
        [
            "## Focused notes for highlighted IDs",
            "",
            f"- `01-08`: `{highlighted.get('01-08', {}).get('current_pipeline_status', 'missing')}` — cross-reference-only source ID; editorial decision needed on keeping it unrendered versus adding a reference stub.",
            f"- `01-09`, `01-20`, `01-40`, `01-41`, `01-46`, `01-47`, `01-51`: currently represented as generated candidates because they are absent from hand/pilot `main.tex` but present in curation/render artifacts.",
            "- `01-02` through `01-07` are hand-authored baselines (`hand_only`) and render in the integrated dictionary even though they do not appear in the curated sample.",
            "",
            "---",
            "Generated by `scripts/audit_source_to_pipeline_coverage.py`.",
            "",
        ]
    )
    return "\n".join(lines)


def write_csv(rows: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Audit source-to-pipeline coverage.")
    parser.add_argument("--schuessler-pdf", default=DEFAULT_SCHUESSLER_PDF)
    parser.add_argument("--overrides", default=DEFAULT_OVERRIDES)
    parser.add_argument("--current-tex-entries", default=DEFAULT_CURRENT_TEX_ENTRIES)
    parser.add_argument("--earlier-pilot-tex", default=DEFAULT_EARLIER_PILOT_TEX)
    parser.add_argument("--series-packets-dir", default=DEFAULT_SERIES_PACKETS_DIR)
    parser.add_argument("--curation-dir", default=DEFAULT_CURATION_DIR)
    parser.add_argument("--generated-curated-tex", default=DEFAULT_GENERATED_CURATED_TEX)
    parser.add_argument("--generated-integrated-tex", default=DEFAULT_GENERATED_INTEGRATED_TEX)
    parser.add_argument("--integrated-series-dir", default=DEFAULT_INTEGRATED_SERIES_DIR)
    parser.add_argument(
        "--integrated-pdf-verification-json",
        default=DEFAULT_INTEGRATED_PDF_VERIFICATION_JSON,
    )
    parser.add_argument("--json-out", default=DEFAULT_JSON_OUT)
    parser.add_argument("--csv-out", default=DEFAULT_CSV_OUT)
    parser.add_argument("--report-out", default=DEFAULT_REPORT_OUT)
    parser.add_argument("--section-01-report-out", default=DEFAULT_SECTION_01_REPORT_OUT)
    return parser


def main() -> int:
    args = build_parser().parse_args()

    pdf_path = Path(args.schuessler_pdf)
    if not pdf_path.exists():
        print(f"ERROR: Schuessler PDF not found: {pdf_path}", file=sys.stderr)
        return 1

    overrides_path = Path(args.overrides)
    overrides = build_coverage_model.load_source_overrides(overrides_path)
    corrected_headers = build_coverage_model.parse_schuessler_headers(
        pdf_path,
        overrides_path=overrides_path,
        apply_overrides=True,
    )

    verification_methods = collect_verification_methods(overrides)
    main_ids = collect_main_tex_ids(Path(args.current_tex_entries))
    pilot_ids = collect_pilot_tex_ids(Path(args.earlier_pilot_tex))
    packet_ids = collect_file_stem_ids(Path(args.series_packets_dir))
    curation_ids = collect_file_stem_ids(Path(args.curation_dir))
    promote_default_ids = collect_promote_default_ids()
    render_default_ids = collect_render_default_ids()
    generated_curated_tex_ids = collect_generated_tex_ids(Path(args.generated_curated_tex))
    generated_integrated_tex_ids = collect_generated_tex_ids(Path(args.generated_integrated_tex))
    integrated_pdf_visible_ids, integrated_pdf_missing_ids, integrated_pdf_available = (
        load_integrated_pdf_visibility(Path(args.integrated_pdf_verification_json))
    )
    integrated_records = collect_integrated_records(Path(args.integrated_series_dir))

    rows = build_rows(
        corrected_headers,
        verification_methods,
        main_ids,
        pilot_ids,
        packet_ids,
        curation_ids,
        promote_default_ids,
        render_default_ids,
        generated_curated_tex_ids,
        generated_integrated_tex_ids,
        integrated_pdf_visible_ids,
        integrated_pdf_available,
        integrated_records,
    )
    if not rows:
        print("ERROR: no corrected source rows produced.", file=sys.stderr)
        return 1

    metadata = {
        "corrected_source_id_count": len(rows),
        "status_counts": dict(Counter(row["current_pipeline_status"] for row in rows)),
        "section_counts": {
            f"{section:02d}": count
            for section, count in sorted(Counter(int(row["rhyme_section"]) for row in rows).items())
        },
        "absent_from_integrated_count": sum(
            1 for row in rows if row["present_in_integrated_series_json"] == "no"
        ),
        "rendered_curated_tex_count": sum(
            1 for row in rows if row["rendered_in_generated_curated_tex"] == "yes"
        ),
        "rendered_integrated_tex_count": sum(
            1 for row in rows if row["rendered_in_generated_integrated_tex"] == "yes"
        ),
        "rendered_any_generated_tex_count": sum(
            1 for row in rows if row["rendered_in_any_generated_tex"] == "yes"
        ),
        "integrated_pdf_verification_available": integrated_pdf_available,
        "integrated_pdf_verified_count": sum(
            1 for row in rows if row["integrated_pdf_verified"] == "yes"
        ),
        "integrated_pdf_missing_count": len(integrated_pdf_missing_ids),
        "integrated_pdf_missing_ids": sort_gsc_ids(integrated_pdf_missing_ids),
    }

    csv_path = Path(args.csv_out)
    write_csv(rows, csv_path)
    print(f"Wrote CSV: {csv_path} ({len(rows)} rows)")

    json_path = Path(args.json_out)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(
        json.dumps({"metadata": metadata, "rows": rows}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote JSON: {json_path}")

    report_path = Path(args.report_out)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(render_main_report(rows), encoding="utf-8")
    print(f"Wrote report: {report_path}")

    section_report_path = Path(args.section_01_report_out)
    section_report_path.parent.mkdir(parents=True, exist_ok=True)
    section_report_path.write_text(render_section_01_report(rows), encoding="utf-8")
    print(f"Wrote section report: {section_report_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
