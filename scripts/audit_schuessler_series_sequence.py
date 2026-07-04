"""Audit Schuessler series sequence integrity.

This script verifies that every Schuessler chapter starts at xx-01 and continues
without gaps through its final recognized series number.

Terminology used throughout:
  parsed_source_id         - captured by the standard header parser
  corrected_source_id      - parsed + parser-repaired + source-verified overrides
                             (via pdftotext-extracted text)
  verified_true_source_gap - confirmed absent from Schuessler via pdftotext-extracted text
  unresolved               - still requires human/source-text review

The corrected source ID set is what parse_schuessler_headers() returns when
apply_overrides=True. True source gaps are listed in the overrides JSON under
verified_true_source_gaps and are NOT counted as corrected source IDs.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

_SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_SCRIPT_DIR))

import build_coverage_model

DEFAULT_SCHUESSLER_PDF = "key references/Schuessler, Axel 2009/Schuessler 2009.pdf"
DEFAULT_OVERRIDES = "data/source_verification/schuessler_series_sequence_overrides.json"
DEFAULT_SERIES_PACKETS_DIR = "data/series_packets"
DEFAULT_CURATION_DIR = "data/entries/curation"
DEFAULT_GENERATED_TEX = "build/generated_curated_series_sample.tex"
DEFAULT_TEX_ENTRIES = "data/current_tex_entries.json"
DEFAULT_CSV_OUT = "data/derived/schuessler_series_sequence_audit.csv"
DEFAULT_JSON_OUT = "data/derived/schuessler_series_sequence_audit.json"
DEFAULT_REPORT_OUT = "reports/schuessler_series_sequence_audit.md"
DEFAULT_LETTERED_JSON_OUT = "data/derived/schuessler_lettered_additions.json"
DEFAULT_LETTERED_CSV_OUT = "data/derived/schuessler_lettered_additions.csv"


# ---------------------------------------------------------------------------
# Project artifact collection
# ---------------------------------------------------------------------------

def collect_packet_ids(packets_dir: Path) -> set[str]:
    if not packets_dir.exists():
        return set()
    return {p.stem for p in packets_dir.glob("*.json") if re.fullmatch(r"\d{2}-\d{2}", p.stem)}


def collect_curation_ids(curation_dir: Path) -> set[str]:
    if not curation_dir.exists():
        return set()
    return {p.stem for p in curation_dir.glob("*.json") if re.fullmatch(r"\d{2}-\d{2}", p.stem)}


def collect_generated_tex_ids(tex_path: Path) -> set[str]:
    if not tex_path.exists():
        return set()
    text = tex_path.read_text(encoding="utf-8", errors="replace")
    return set(re.findall(r"\\gsctarget\{(\d{2}-\d{2})\}", text))


def collect_main_tex_ids(tex_entries_path: Path) -> set[str]:
    if not tex_entries_path.exists():
        return set()
    payload = json.loads(tex_entries_path.read_text(encoding="utf-8"))
    return {e["id"] for e in payload.get("entries", []) if re.fullmatch(r"\d{2}-\d{2}", e.get("id", ""))}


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


# ---------------------------------------------------------------------------
# Section analysis
# ---------------------------------------------------------------------------

def _section_status(
    section: int,
    corrected_nums: set[int],
    true_gaps: set[int],
    *,
    max_n: int,
) -> str:
    missing_all = sorted(n for n in range(1, max_n + 1) if n not in corrected_nums)
    if not missing_all:
        return "corrected-contiguous"
    missing_non_true_gap = [n for n in missing_all if n not in true_gaps]
    if not missing_non_true_gap:
        return "verified-true-source-gap"
    return "unresolved-source-gap"


def build_section_summaries(
    corrected_headers: list[dict[str, Any]],
    parsed_headers: list[dict[str, Any]],
    true_gap_ids: set[str],
    overrides: dict[str, Any],
) -> list[dict[str, Any]]:
    by_section: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for h in corrected_headers:
        by_section[h["rhyme_section"]].append(h)

    parsed_by_section: dict[int, set[int]] = defaultdict(set)
    for h in parsed_headers:
        parsed_by_section[h["rhyme_section"]].add(h["series_number"])

    summaries = []
    for section in sorted(by_section):
        headers = by_section[section]
        corrected_nums = {h["series_number"] for h in headers}
        max_n = max(corrected_nums) if corrected_nums else 0
        true_gap_nums = {
            int(gid.split("-")[1]) for gid in true_gap_ids
            if int(gid.split("-")[0]) == section
        }
        missing_all = sorted(n for n in range(1, max_n + 1) if n not in corrected_nums)
        missing_non_gap = [n for n in missing_all if n not in true_gap_nums]

        # Count repairs by type
        parse_notes = [h.get("parse_note", "") for h in headers]
        parser_repaired = sum(1 for n in parse_notes if n not in ("standard", ""))
        raw_parsed = len(parsed_by_section.get(section, set()))

        status = _section_status(section, corrected_nums, true_gap_nums, max_n=max_n)

        summaries.append({
            "rhyme_section": section,
            "raw_parsed_count": raw_parsed,
            "corrected_source_id_count": len(corrected_nums),
            "parser_repaired_count": parser_repaired,
            "corrected_min_series_number": min(corrected_nums) if corrected_nums else 0,
            "corrected_max_series_number": max_n,
            "corrected_missing_numbers": missing_all,
            "corrected_missing_count": len(missing_all),
            "verified_true_source_gaps": sorted(true_gap_nums),
            "unresolved_count": len(missing_non_gap),
            "corrected_sequence_status": status,
        })

    return summaries


# ---------------------------------------------------------------------------
# Detail rows (one per expected ID in each section)
# ---------------------------------------------------------------------------

def build_detail_rows(
    corrected_headers: list[dict[str, Any]],
    true_gap_ids: set[str],
    overrides: dict[str, Any],
    packet_ids: set[str],
    curation_ids: set[str],
    render_default_ids: set[str],
    promote_default_ids: set[str],
    generated_tex_ids: set[str],
    main_tex_ids: set[str],
) -> list[dict[str, Any]]:
    by_section: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for h in corrected_headers:
        by_section[h["rhyme_section"]].append(h)

    verified_source_ids = set((overrides.get("verified_source_ids") or {}).keys())
    parser_repairs = set((overrides.get("parser_repairs") or {}).keys())
    split_line = set((overrides.get("split_line_headers") or {}).keys())
    cf_k = set((overrides.get("cf_k_headers") or {}).keys())
    no_k = set((overrides.get("no_k_number_headers") or {}).keys())
    verification_lookup: dict[str, str] = {}
    for section_name in (
        "verified_source_ids",
        "verified_true_source_gaps",
        "parser_repairs",
        "split_line_headers",
        "cf_k_headers",
        "no_k_number_headers",
    ):
        for gid, info in (overrides.get(section_name) or {}).items():
            method = str(info.get("verification_method", "")).strip()
            if method:
                verification_lookup[gid] = method

    rows = []
    for section in sorted(by_section):
        headers = by_section[section]
        max_n = max(h["series_number"] for h in headers) if headers else 0
        by_id = {h["gsc_id"]: h for h in headers}

        for num in range(1, max_n + 1):
            gid = f"{section:02d}-{num:02d}"
            h = by_id.get(gid, {})
            is_true_gap = gid in true_gap_ids
            is_corrected = bool(h)

            # Determine how this ID was captured
            parse_note = h.get("parse_note", "") if h else ""
            if "ocr-l-repaired" in parse_note:
                capture_method = "ocr-l-repaired"
            elif "parenthesized-k" in parse_note:
                capture_method = "parenthesized-k"
            elif "cf-k-variant" in parse_note:
                capture_method = "cf-k-variant"
            elif "no-k-header" in parse_note:
                capture_method = "no-k-header"
            elif "split-line" in parse_note:
                capture_method = "split-line"
            elif "override" in parse_note:
                if gid in parser_repairs:
                    capture_method = "parser-repair-override"
                else:
                    method = verification_lookup.get(gid, "source-verification")
                    capture_method = f"{method}-override"
            elif parse_note == "standard":
                capture_method = "standard"
            elif is_true_gap:
                capture_method = "verified-true-source-gap"
            else:
                capture_method = "unresolved" if not is_corrected else "standard"

            if is_true_gap:
                verification_status = verification_lookup.get(gid, "verified-true-source-gap")
            elif gid in verification_lookup:
                verification_status = verification_lookup[gid]
            elif gid in parser_repairs or gid in split_line or gid in cf_k or gid in no_k:
                verification_status = "parser-pattern"
            else:
                verification_status = "corrected" if is_corrected else "unresolved"

            # Determine project coverage status
            if is_true_gap:
                coverage_status = "verified-true-source-gap"
            elif not is_corrected:
                coverage_status = "unresolved-source-gap"
            elif gid in generated_tex_ids:
                coverage_status = "complete-source-and-rendered"
            else:
                coverage_status = "source-only"

            rows.append({
                "gsc_id": gid,
                "rhyme_section": section,
                "series_number": num,
                "corrected_source_id": "yes" if is_corrected else "no",
                "capture_method": capture_method,
                "visual_verification_status": verification_status,
                "source_page_number": h.get("source_page_number", ""),
                "source_line_number": h.get("source_line_number", ""),
                "source_line_raw": h.get("source_line_raw", "")[:120],
                "k_tokens": "; ".join(h.get("k_tokens", [])) if h else "",
                "has_k_reference": str(h.get("has_k_reference", "")).lower() if h else "",
                "k_relation": h.get("k_relation", "") if h else "",
                "is_cross_reference_only": "yes" if h.get("is_cross_reference_only") else ("no" if h else ""),
                "packet_json_present": "yes" if gid in packet_ids else "no",
                "curation_json_present": "yes" if gid in curation_ids else "no",
                "in_render_default_ids": "yes" if gid in render_default_ids else "no",
                "in_promote_default_ids": "yes" if gid in promote_default_ids else "no",
                "rendered_in_generated_tex": "yes" if gid in generated_tex_ids else "no",
                "existing_main_tex_entry": "yes" if gid in main_tex_ids else "no",
                "current_status": coverage_status,
            })

    return rows


# ---------------------------------------------------------------------------
# Report rendering
# ---------------------------------------------------------------------------

def render_report(
    section_summaries: list[dict[str, Any]],
    detail_rows: list[dict[str, Any]],
    overrides: dict[str, Any],
    metadata: dict[str, Any],
    lettered_additions: list[dict[str, Any]],
) -> str:
    lines: list[str] = []

    lines.extend([
        "# Schuessler series sequence audit",
        "",
        "> **Terminology note:**",
        "> *Source gap* = a number missing from the extracted Schuessler source sequence.",
        "> *Corrected source ID* = parsed + parser-repaired + source-verified extraction failures.",
        "> *Verified true source gap* = confirmed absent from Schuessler via pdftotext-extracted text.",
        "> Project render coverage is a separate question from source sequence integrity.",
        "",
        "## Summary",
        "",
        f"- Raw parsed Schuessler source headers: {metadata['raw_parsed_count']}",
        f"- Parser-repaired headers (OCR fixes, split-line, cf-K, no-K): {metadata['parser_repaired_count']}",
        f"- Source-verification overrides applied: {metadata['visual_override_count']}",
        f"- Total corrected source IDs: {metadata['corrected_source_id_count']}",
        f"- Verified true source gaps: {metadata['true_gap_count']} ({metadata['true_gap_ids']})",
        f"- Lettered source additions: {metadata['lettered_addition_count']}",
        f"- Rhyme sections with corrected headers: {metadata['section_count']}",
        f"- Sections corrected-contiguous: {metadata['contiguous_count']}",
        f"- Sections with verified true source gaps: {metadata['true_gap_section_count']}",
        f"- Sections with unresolved source gaps: {metadata['unresolved_section_count']}",
        f"- Rendered IDs (generated TeX \\\\gsctarget): {metadata['rendered_count']}",
        f"- Rendered IDs outside corrected source set: {metadata['rendered_outside_count']}",
        f"- Source IDs not yet rendered: {metadata['source_not_rendered_count']}",
        "",
    ])

    # Section summary table
    lines.extend([
        "## Section summary table",
        "",
        "| Section | Raw parsed | Corrected IDs | Parser repairs | Corrected missing | True gaps | Unresolved | Corrected status |",
        "| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ])
    for s in section_summaries:
        lines.append(
            f"| {s['rhyme_section']:02d} | {s['raw_parsed_count']} | {s['corrected_source_id_count']}"
            f" | {s['parser_repaired_count']} | {s['corrected_missing_count']}"
            f" | {len(s['verified_true_source_gaps'])} | {s['unresolved_count']}"
            f" | {s['corrected_sequence_status']} |"
        )
    lines.append("")

    # Source verification decisions
    verified = overrides.get("verified_source_ids") or {}
    true_gaps = overrides.get("verified_true_source_gaps") or {}
    if verified or true_gaps:
        lines.extend([
            "## Source verification decisions (via pdftotext-extracted text)",
            "",
            "| GSC ID | Verified status | Confidence | Needs image check | PDF page | Extraction failure type | Verification note |",
            "| --- | --- | --- | --- | ---: | --- | --- |",
        ])
        for gid, info in sorted(verified.items()):
            note = (info.get("verification_note") or "")[:80]
            lines.append(
                f"| `{gid}` | {info.get('verification_method', 'verified-source-id')} | {info.get('confidence', '')}"
                f" | {str(info.get('needs_image_check', ''))} | {info.get('pdf_page', '?')}"
                f" | {info.get('extraction_failure_type', '')} | {note} |"
            )
        for gid, info in sorted(true_gaps.items()):
            note = (info.get("verification_note") or "")[:80]
            lines.append(
                f"| `{gid}` | {info.get('verification_method', 'verified-true-source-gap')} | {info.get('confidence', '')}"
                f" | {str(info.get('needs_image_check', ''))} | {','.join(str(p) for p in info.get('pdf_pages', []))}"
                f" | — | {note} |"
            )
        lines.append("")

    # Parser repairs table
    repairs = overrides.get("parser_repairs") or {}
    split_line = overrides.get("split_line_headers") or {}
    if repairs or split_line:
        lines.extend([
            "## Parser repairs now integrated",
            "",
            "| GSC ID | Repair type | Raw | Corrected | PDF page |",
            "| --- | --- | --- | --- | ---: |",
        ])
        for gid, info in sorted(repairs.items()):
            lines.append(
                f"| `{gid}` | {info.get('repair_type', '')} | `{info.get('raw_k', '')}` | `{info.get('normalized_k', '')}` | {info.get('pdf_page', '?')} |"
            )
        for gid, info in sorted(split_line.items()):
            lines.append(
                f"| `{gid}` | split-line | {info.get('id_line', '')} | {info.get('k_line', '')[:50]} | {info.get('pdf_page', '?')} |"
            )
        lines.append("")

    if lettered_additions:
        lines.extend([
            "## Lettered source additions",
            "",
            f"Schuessler contains {len(lettered_additions)} lettered entries of the form dd-ddA, dd-ddB, etc.",
            "These are distinct from the main numeric sequence and are not counted",
            "in the contiguity audit.",
            "",
            "| Lettered ID | Base ID | K tokens | PDF page | Relation to numeric sequence |",
            "| --- | --- | --- | ---: | --- |",
        ])
        for item in lettered_additions:
            relation = f"supplement to `{item['base_gsc_id']}`"
            k_tokens = "; ".join(item.get("k_tokens", [])) or "—"
            lines.append(
                f"| `{item['lettered_source_id']}` | `{item['base_gsc_id']}` | {k_tokens} | "
                f"{item.get('source_page_number', '')} | {relation} |"
            )
        lines.append("")

    # Rendered IDs outside source set
    outside_rows = [r for r in detail_rows if r["rendered_in_generated_tex"] == "yes" and r["corrected_source_id"] == "no" and r["visual_verification_status"] != "verified-true-source-gap"]
    if outside_rows:
        lines.extend([
            "## Rendered IDs outside corrected source set",
            "",
            "| GSC ID | Status |",
            "| --- | --- |",
        ])
        for r in outside_rows:
            lines.append(f"| `{r['gsc_id']}` | {r['current_status']} |")
        lines.append("")
    else:
        lines.extend([
            "## Rendered IDs outside corrected source set",
            "",
            "None. All IDs in the rendered TeX are present in the corrected Schuessler source set.",
            "",
        ])

    # Unresolved gaps
    unresolved = [r for r in detail_rows if r["visual_verification_status"] == "unresolved"]
    if unresolved:
        lines.extend([
            "## Remaining unresolved source gaps",
            "",
            "| GSC ID | Previous ID | Next ID | Notes |",
            "| --- | --- | --- | --- |",
        ])
        for r in sorted(unresolved, key=lambda x: x["gsc_id"]):
            gid = r["gsc_id"]
            section = r["rhyme_section"]
            num = r["series_number"]
            prev = f"{section:02d}-{num-1:02d}" if num > 1 else "—"
            nxt = f"{section:02d}-{num+1:02d}"
            lines.append(f"| `{gid}` | `{prev}` | `{nxt}` | Needs Schuessler source-text review |")
        lines.append("")
    else:
        lines.extend([
            "## Remaining unresolved source gaps",
            "",
            "None.",
            "",
        ])

    # Project coverage
    complete = sum(1 for r in detail_rows if r["current_status"] == "complete-source-and-rendered")
    source_only = sum(1 for r in detail_rows if r["current_status"] == "source-only")
    lines.extend([
        "## Project coverage snapshot",
        "",
        f"- **Complete** (corrected source + rendered): {complete}",
        f"- **Source-only** (corrected source, not yet rendered): {source_only}",
        f"- **Verified true source gaps**: {metadata['true_gap_count']}",
        f"- **Unresolved source gaps**: {metadata['unresolved_count_total']}",
        "",
        "For the complete per-ID coverage table see `data/derived/schuessler_series_sequence_audit.csv`.",
        "",
        "---",
        f"Generated by `scripts/audit_schuessler_series_sequence.py`.",
        f"Primary source: `{DEFAULT_SCHUESSLER_PDF}`.",
        f"Overrides: `{DEFAULT_OVERRIDES}`.",
    ])

    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Audit Schuessler series sequence integrity.")
    p.add_argument("--schuessler-pdf", default=DEFAULT_SCHUESSLER_PDF)
    p.add_argument("--overrides", default=DEFAULT_OVERRIDES)
    p.add_argument("--series-packets-dir", default=DEFAULT_SERIES_PACKETS_DIR)
    p.add_argument("--curation-dir", default=DEFAULT_CURATION_DIR)
    p.add_argument("--generated-tex", default=DEFAULT_GENERATED_TEX)
    p.add_argument("--tex-entries", default=DEFAULT_TEX_ENTRIES)
    p.add_argument("--csv-out", default=DEFAULT_CSV_OUT)
    p.add_argument("--json-out", default=DEFAULT_JSON_OUT)
    p.add_argument("--report-out", default=DEFAULT_REPORT_OUT)
    p.add_argument("--lettered-json-out", default=DEFAULT_LETTERED_JSON_OUT)
    p.add_argument("--lettered-csv-out", default=DEFAULT_LETTERED_CSV_OUT)
    return p


def main() -> int:
    args = build_parser().parse_args()

    pdf_path = Path(args.schuessler_pdf)
    if not pdf_path.exists():
        print(f"ERROR: Schuessler PDF not found: {pdf_path}", file=sys.stderr)
        return 1

    overrides_path = Path(args.overrides)
    overrides = build_coverage_model.load_source_overrides(overrides_path)
    true_gap_ids = set((overrides.get("verified_true_source_gaps") or {}).keys())
    verified_source_ids = set((overrides.get("verified_source_ids") or {}).keys())
    parser_repairs = set((overrides.get("parser_repairs") or {}).keys())

    print("Parsing corrected source headers...", flush=True)
    corrected_headers = build_coverage_model.parse_schuessler_headers(
        pdf_path, overrides_path=overrides_path, apply_overrides=True
    )
    print("Parsing lettered source additions...", flush=True)
    lettered_additions = build_coverage_model.parse_lettered_source_ids(pdf_path)
    # Also get raw-parsed headers for comparison
    raw_text = build_coverage_model.extract_schuessler_text(pdf_path)
    raw_headers = build_coverage_model.parse_schuessler_headers_from_text(raw_text)
    raw_deduped = build_coverage_model.dedupe_schuessler_headers(raw_headers)
    raw_parsed_ids = {h["gsc_id"] for h in raw_deduped if h.get("parse_note") == "standard"}

    print("Collecting project artifacts...", flush=True)
    packet_ids = collect_packet_ids(Path(args.series_packets_dir))
    curation_ids = collect_curation_ids(Path(args.curation_dir))
    generated_tex_ids = collect_generated_tex_ids(Path(args.generated_tex))
    main_tex_ids = collect_main_tex_ids(Path(args.tex_entries))
    render_default_ids = collect_render_default_ids()
    promote_default_ids = collect_promote_default_ids()

    corrected_ids = {h["gsc_id"] for h in corrected_headers}

    print("Building section summaries...", flush=True)
    section_summaries = build_section_summaries(
        corrected_headers, raw_deduped, true_gap_ids, overrides
    )

    print("Building detail rows...", flush=True)
    detail_rows = build_detail_rows(
        corrected_headers, true_gap_ids, overrides,
        packet_ids, curation_ids, render_default_ids, promote_default_ids,
        generated_tex_ids, main_tex_ids,
    )

    # Outside-source checks against CORRECTED source IDs
    all_render_ids = render_default_ids | generated_tex_ids
    outside_source = sorted(all_render_ids - corrected_ids - true_gap_ids)
    outside_promote = sorted(promote_default_ids - corrected_ids - true_gap_ids)
    outside_curation = sorted(curation_ids - corrected_ids - true_gap_ids)
    outside_packets = sorted(packet_ids - corrected_ids - true_gap_ids)

    # Count parser repairs (all entries that weren't captured by the raw standard parser)
    repair_count = sum(
        1 for h in corrected_headers
        if h.get("parse_note", "standard") not in ("standard", "")
    )
    visual_override_count = len(verified_source_ids)

    # Section-level counts
    contiguous_count = sum(1 for s in section_summaries if s["corrected_sequence_status"] == "corrected-contiguous")
    true_gap_section_count = sum(1 for s in section_summaries if s["corrected_sequence_status"] == "verified-true-source-gap")
    unresolved_section_count = sum(1 for s in section_summaries if s["corrected_sequence_status"] == "unresolved-source-gap")
    unresolved_total = sum(s["unresolved_count"] for s in section_summaries)

    metadata = {
        "raw_parsed_count": len(raw_parsed_ids),
        "parser_repaired_count": repair_count,
        "visual_override_count": visual_override_count,
        "corrected_source_id_count": len(corrected_ids),
        "true_gap_count": len(true_gap_ids),
        "true_gap_ids": ", ".join(sorted(true_gap_ids)),
        "lettered_addition_count": len(lettered_additions),
        "section_count": len(section_summaries),
        "contiguous_count": contiguous_count,
        "true_gap_section_count": true_gap_section_count,
        "unresolved_section_count": unresolved_section_count,
        "unresolved_count_total": unresolved_total,
        "rendered_count": len(generated_tex_ids),
        "rendered_outside_count": len(outside_source),
        "source_not_rendered_count": sum(
            1 for r in detail_rows
            if r["corrected_source_id"] == "yes" and r["rendered_in_generated_tex"] == "no"
        ),
        "outside_render_ids": outside_source,
        "outside_promote_ids": outside_promote,
        "outside_curation_ids": outside_curation,
        "outside_packet_ids": outside_packets,
    }

    # Write CSV
    csv_path = Path(args.csv_out)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    if detail_rows:
        with csv_path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(detail_rows[0].keys()))
            writer.writeheader()
            writer.writerows(detail_rows)
    print(f"Wrote CSV: {csv_path} ({len(detail_rows)} rows)")

    # Write JSON
    json_path = Path(args.json_out)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps({
        "metadata": metadata,
        "section_summaries": section_summaries,
        "lettered_additions": lettered_additions,
        "outside_source_rows": [
            {"gsc_id": gid, "source": "render_default_ids/generated_tex"} for gid in outside_source
        ],
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote JSON: {json_path}")

    lettered_json_path = Path(args.lettered_json_out)
    lettered_json_path.parent.mkdir(parents=True, exist_ok=True)
    lettered_json_path.write_text(
        json.dumps(lettered_additions, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Wrote JSON: {lettered_json_path}")

    lettered_csv_path = Path(args.lettered_csv_out)
    lettered_csv_path.parent.mkdir(parents=True, exist_ok=True)
    if lettered_additions:
        with lettered_csv_path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(
                fh,
                fieldnames=[
                    "lettered_source_id",
                    "base_gsc_id",
                    "suffix",
                    "k_tokens",
                    "has_k_reference",
                    "source_page_number",
                    "source_line_number",
                    "source_line_raw",
                ],
            )
            writer.writeheader()
            for item in lettered_additions:
                writer.writerow({
                    **item,
                    "k_tokens": "; ".join(item.get("k_tokens", [])),
                })
    print(f"Wrote CSV: {lettered_csv_path} ({len(lettered_additions)} rows)")

    # Write report
    report_text = render_report(section_summaries, detail_rows, overrides, metadata, lettered_additions)
    report_path = Path(args.report_out)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report_text, encoding="utf-8")
    print(f"Wrote report: {report_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
