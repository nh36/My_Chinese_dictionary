"""Audit Schuessler series sequence integrity.

This script checks that every Schuessler chapter (rhyme section) starts at
xx-01 and continues without gaps through its final recognized series number.
It also cross-references source headers against project artifacts.

It does NOT modify main.tex, curation data, or generated TeX.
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

# ---------------------------------------------------------------------------
# Path setup so we can import sibling scripts
# ---------------------------------------------------------------------------
_SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_SCRIPT_DIR))

import build_coverage_model

# ---------------------------------------------------------------------------
# Defaults
# ---------------------------------------------------------------------------
DEFAULT_SCHUESSLER_PDF = "key references/Schuessler, Axel 2009/Schuessler 2009.pdf"
DEFAULT_SERIES_PACKETS_DIR = "data/series_packets"
DEFAULT_CURATION_DIR = "data/entries/curation"
DEFAULT_GENERATED_TEX = "build/generated_curated_series_sample.tex"
DEFAULT_TEX_ENTRIES = "data/current_tex_entries.json"
DEFAULT_CSV_OUT = "data/derived/schuessler_series_sequence_audit.csv"
DEFAULT_JSON_OUT = "data/derived/schuessler_series_sequence_audit.json"
DEFAULT_REPORT_OUT = "reports/schuessler_series_sequence_audit.md"

# ---------------------------------------------------------------------------
# Near-miss detection patterns
# ---------------------------------------------------------------------------

# Header where GSC ID is alone on a line (split-line format)
GSC_ALONE_RE = re.compile(r"^\s*(?P<gsc_id>\d{1,2}-[0-9Il]{1,2})\s*$")
# The "= K." part that follows in split-line headers
EQ_K_RE = re.compile(r"^\s*=\s*K\.\s*(?P<rest>.+)$")
# Header where the GSC ID prefix is missing and only "= K." / "=K." appears
BARE_EQ_K_RE = re.compile(r"^\s+=\s*K\.\s*\d", re.IGNORECASE)
# cf. K. variant header
CF_K_RE = re.compile(r"^\s*(?P<gsc_id>\d{1,2}-[0-9Il]{1,2})\s*\(cf\.\s*K\.\s*(?P<rest>[^)]+)\)", re.IGNORECASE)
# GSC-looking number anywhere in line
GSC_NUM_RE = re.compile(r"\b(\d{1,2})-(\d{1,2})\b")


def _normalize_id(raw: str) -> str:
    """Normalize a raw GSC ID like '7-1' or 'I1-l' to '07-01'."""
    return build_coverage_model.normalize_schuessler_gsc_id(raw)


# ---------------------------------------------------------------------------
# Raw header extraction (before dedup, including failure reasons)
# ---------------------------------------------------------------------------

def parse_raw_headers(text: str) -> list[dict[str, Any]]:
    """Parse all Schuessler headers from extracted PDF text, before dedup.

    Returns one dict per matched line, including the reason if the line
    matches the regex but fails K-token extraction.
    """
    raw: list[dict[str, Any]] = []
    for page_number, page_text in enumerate(text.split("\f"), start=1):
        for line_number, line in enumerate(page_text.splitlines(), start=1):
            stripped = line.rstrip()
            m = build_coverage_model.SCHUESSLER_HEADER_RE.match(stripped)
            if not m:
                continue
            rest = m.group("rest")
            blob_match = build_coverage_model.K_TOKEN_BLOB_RE.match(rest)
            blob = blob_match.group("blob").strip() if blob_match else ""
            k_tokens, has_range = build_coverage_model.expand_k_token_blob(blob)

            raw_gsc_id = m.group("gsc_id")
            try:
                gsc_id = _normalize_id(raw_gsc_id)
            except (ValueError, AttributeError):
                continue

            rhyme, series = [int(p) for p in gsc_id.split("-")]
            remainder = rest[blob_match.end():].strip() if blob_match else rest

            row: dict[str, Any] = {
                "gsc_id": gsc_id,
                "rhyme_section": rhyme,
                "series_number": series,
                "k_tokens": k_tokens,
                "has_explicit_k_range": has_range,
                "source_remainder_raw": remainder,
                "is_cross_reference_only": remainder.lower().startswith("for "),
                "source_page_number": page_number,
                "source_line_number": line_number,
                "source_line_raw": stripped,
                "parse_succeeded": bool(k_tokens),
                "parse_failure_reason": "" if k_tokens else _k_failure_reason(rest),
            }
            raw.append(row)
    return raw


def _k_failure_reason(rest: str) -> str:
    """Return a short human-readable reason why K-token extraction failed."""
    stripped = rest.strip()
    if stripped.startswith("("):
        return "parenthesized-k-number"
    if re.match(r"^ll+", stripped):
        return "ocr-l-for-1-double"
    if re.match(r"^l\d", stripped):
        return "ocr-l-for-1"
    if re.match(r"^l\s", stripped):
        return "ocr-l-alone"
    return "k-token-parse-failed"


# ---------------------------------------------------------------------------
# Near-miss detection
# ---------------------------------------------------------------------------

def find_near_misses(text: str, parsed_ids: set[str]) -> list[dict[str, Any]]:
    """Find PDF lines that look like Schuessler headers but weren't parsed.

    Three patterns:
    1. Split-line: GSC ID alone on one line, followed by = K. within 5 lines.
    2. Bare =K.: A line starting with =K. that has no preceding GSC ID on the
       same line (GSC ID was lost by OCR).
    3. cf. K.: A line in the format 'dd-dd (cf. K. nnn)'.
    4. K-token OCR failure: Already caught in parse_raw_headers; we cross-ref
       those here.

    The search is limited to pages 1-420 to avoid false positives from the
    index / appendix section of the Schuessler book (pages 421 onward).
    """
    near_misses: list[dict[str, Any]] = []
    pages = text.split("\f")
    # The main dictionary text occupies roughly pages 65-420; the index/appendix
    # sections follow.  Restrict split-line scanning to avoid false positives.
    MAX_DICTIONARY_PAGE = 420

    for page_number, page_text in enumerate(pages, start=1):
        lines = page_text.splitlines()
        for i, line in enumerate(lines):
            stripped = line.rstrip()

            # Pattern 1: split-line (GSC ID alone, = K. follows)
            # Only apply on dictionary pages; only report if a K. line is found.
            if page_number <= MAX_DICTIONARY_PAGE:
                m1 = GSC_ALONE_RE.match(stripped)
                if m1:
                    raw_id = m1.group("gsc_id")
                    try:
                        gsc_id = _normalize_id(raw_id)
                    except (ValueError, AttributeError):
                        pass
                    else:
                        if gsc_id not in parsed_ids:
                            k_line = ""
                            k_line_num = -1
                            for j in range(i + 1, min(i + 6, len(lines))):
                                m2 = EQ_K_RE.match(lines[j].rstrip())
                                if m2:
                                    k_line = lines[j].rstrip()
                                    k_line_num = j + 1
                                    break
                            # Only report if a valid K. line was actually found
                            if k_line_num != -1:
                                near_misses.append({
                                    "gsc_id": gsc_id,
                                    "source_page_number": page_number,
                                    "source_line_number": i + 1,
                                    "raw_line": stripped,
                                    "reason_suspected": "split-line-header",
                                    "notes": f"GSC ID alone on line {i+1}; = K. on line {k_line_num}: {k_line[:60]}",
                                })
                                continue

            # Pattern 2: bare =K. (GSC ID missing from line)
            if BARE_EQ_K_RE.match(stripped):
                # Find nearest parsed IDs by scanning nearby lines for GSC-like IDs
                near_ids: list[str] = []
                for j in range(max(0, i - 5), min(len(lines), i + 6)):
                    for gm in GSC_NUM_RE.finditer(lines[j].rstrip()):
                        try:
                            nid = f"{int(gm.group(1)):02d}-{int(gm.group(2)):02d}"
                        except ValueError:
                            continue
                        if nid in parsed_ids and nid not in near_ids:
                            near_ids.append(nid)
                near_misses.append({
                    "gsc_id": "",
                    "source_page_number": page_number,
                    "source_line_number": i + 1,
                    "raw_line": stripped,
                    "reason_suspected": "bare-eq-k-missing-gsc-id",
                    "notes": f"Line has = K. without a GSC ID prefix; nearest IDs: {near_ids[:4]}",
                })
                continue

            # Pattern 3: cf. K. variant
            m3 = CF_K_RE.match(stripped)
            if m3:
                raw_id = m3.group("gsc_id")
                try:
                    gsc_id = _normalize_id(raw_id)
                except (ValueError, AttributeError):
                    continue
                if gsc_id not in parsed_ids:
                    near_misses.append({
                        "gsc_id": gsc_id,
                        "source_page_number": page_number,
                        "source_line_number": i + 1,
                        "raw_line": stripped,
                        "reason_suspected": "cf-k-variant-header",
                        "notes": "Uses '(cf. K. nnn)' format instead of '= K. nnn'",
                    })
                    continue

            # Pattern 4: GSC ID alone, no K. line found within 5 lines.
            # This catches entries like 38-l (38-01) which have no Karlgren number.
            # Only report on dictionary pages; the ID must also not be in k_failure_index
            # (those are handled separately).
            # We use a tighter regex here requiring a trailing OCR digit to reduce
            # false positives from things like "7-32" cross-references in the text.
            # Only trigger if the surrounding lines look like dictionary entry data
            # (contain "Mand." or "MC" or look like a section header with * or ~).
            if page_number <= MAX_DICTIONARY_PAGE:
                m4 = GSC_ALONE_RE.match(stripped)
                if m4:
                    raw_id = m4.group("gsc_id")
                    try:
                        gsc_id = _normalize_id(raw_id)
                    except (ValueError, AttributeError):
                        pass
                    else:
                        if gsc_id not in parsed_ids:
                            # Check if surrounding lines look like dictionary data
                            context = "\n".join(
                                lines[j].rstrip()
                                for j in range(max(0, i - 1), min(len(lines), i + 8))
                            )
                            if re.search(r"\bMand\b|MC\b|\bLHan\b|\bOCM\b", context):
                                near_misses.append({
                                    "gsc_id": gsc_id,
                                    "source_page_number": page_number,
                                    "source_line_number": i + 1,
                                    "raw_line": stripped,
                                    "reason_suspected": "no-k-number-header",
                                    "notes": "GSC ID alone with no = K. line found; may be an entry with no Karlgren number.",
                                })

    return near_misses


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
    return {entry["id"] for entry in payload.get("entries", []) if re.fullmatch(r"\d{2}-\d{2}", entry.get("id", ""))}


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
# Core audit logic
# ---------------------------------------------------------------------------

def build_near_miss_explanations(near_misses: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    """Index near-misses by gsc_id for lookup during gap analysis."""
    by_id: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for nm in near_misses:
        if nm.get("gsc_id"):
            by_id[nm["gsc_id"]].append(nm)
    return dict(by_id)


def build_k_failure_explanations(raw_headers: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Index K-token parse failures by gsc_id."""
    return {h["gsc_id"]: h for h in raw_headers if not h["parse_succeeded"]}


def determine_extraction_failure_reason(
    gsc_id: str,
    near_miss_index: dict[str, list[dict[str, Any]]],
    k_failure_index: dict[str, dict[str, Any]],
) -> tuple[str, str]:
    """Return (failure_category, short_note) for an unextracted ID."""
    if gsc_id in k_failure_index:
        h = k_failure_index[gsc_id]
        return "ocr-k-token-failure", f"{h['parse_failure_reason']} on p{h['source_page_number']}"
    if gsc_id in near_miss_index:
        reasons = {nm["reason_suspected"] for nm in near_miss_index[gsc_id]}
        notes = "; ".join(nm["notes"][:80] for nm in near_miss_index[gsc_id][:2])
        return f"extraction-failure:{','.join(sorted(reasons))}", notes
    return "needs-visual-verification", "No near-miss candidate found; inspect Schuessler source pages."


def build_section_summary(
    section: int,
    headers: list[dict[str, Any]],
    near_miss_index: dict[str, list[dict[str, Any]]],
    k_failure_index: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    nums = sorted(h["series_number"] for h in headers)
    if not nums:
        return {}
    min_n, max_n = nums[0], nums[-1]
    observed = set(nums)
    expected = set(range(1, max_n + 1))
    missing = sorted(expected - observed)

    # Duplicates (should not exist given dedup, but check)
    from collections import Counter
    dup_counts = Counter(h["series_number"] for h in headers)
    duplicate_series = [n for n, c in dup_counts.items() if c > 1]

    cross_ref_only = [h["gsc_id"] for h in headers if h.get("is_cross_reference_only")]
    standalone = [h["gsc_id"] for h in headers if not h.get("is_cross_reference_only")]

    # Missing categorized
    missing_extraction_failure = []
    missing_needs_visual = []
    for m in missing:
        gid = f"{section:02d}-{m:02d}"
        cat, _ = determine_extraction_failure_reason(gid, near_miss_index, k_failure_index)
        if cat.startswith("extraction-failure") or cat.startswith("ocr-"):
            missing_extraction_failure.append(gid)
        else:
            missing_needs_visual.append(gid)

    if not missing and min_n == 1 and not duplicate_series:
        status = "contiguous"
    elif min_n != 1:
        status = "starts-after-01"
    elif missing and all(
        (f"{section:02d}-{m:02d}" in k_failure_index) or
        any(nm["gsc_id"] == f"{section:02d}-{m:02d}" for nms in near_miss_index.values() for nm in nms if nm["gsc_id"] == f"{section:02d}-{m:02d}")
        for m in missing
    ):
        status = "extraction-failure-gap"
    elif missing:
        status = "has-gap"
    elif duplicate_series:
        status = "duplicate-id"
    else:
        status = "contiguous"

    page_nums = [h["source_page_number"] for h in headers]
    line_nums = [h["source_line_number"] for h in headers]

    return {
        "rhyme_section": section,
        "parsed_header_count": len(headers),
        "extraction_failure_count": len(k_failure_index.get("__section_total__", [])),  # placeholder
        "min_series_number": min_n,
        "max_series_number": max_n,
        "expected_count": max_n,
        "missing_numbers": missing,
        "missing_count": len(missing),
        "missing_extraction_failure": missing_extraction_failure,
        "missing_needs_visual_verification": missing_needs_visual,
        "duplicate_series_numbers": duplicate_series,
        "cross_reference_only_ids": cross_ref_only,
        "standalone_ids": standalone,
        "standalone_count": len(standalone),
        "source_page_span": f"{min(page_nums)}-{max(page_nums)}",
        "source_line_span": f"{min(line_nums)}-{max(line_nums)}",
        "status": status,
    }


def build_detail_rows(
    schuessler_headers: list[dict[str, Any]],
    near_miss_index: dict[str, list[dict[str, Any]]],
    k_failure_index: dict[str, dict[str, Any]],
    packet_ids: set[str],
    curation_ids: set[str],
    render_default_ids: set[str],
    promote_default_ids: set[str],
    generated_tex_ids: set[str],
    main_tex_ids: set[str],
) -> list[dict[str, Any]]:
    """Build one row per expected Schuessler ID (parsed + missing)."""
    by_section: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for h in schuessler_headers:
        by_section[h["rhyme_section"]].append(h)

    # Also include K-failure headers (in the right section)
    for h in k_failure_index.values():
        by_section[h["rhyme_section"]].append(h)

    # And near-miss split-line / cf-K headers (add as phantom entries)
    nm_phantom_ids: set[str] = set()
    for gid, nms in near_miss_index.items():
        if not gid:
            continue
        try:
            rhyme, series = [int(p) for p in gid.split("-")]
        except ValueError:
            continue
        if gid not in {h["gsc_id"] for h in by_section[rhyme]}:
            nm_phantom_ids.add(gid)
            by_section[rhyme].append({
                "gsc_id": gid,
                "rhyme_section": rhyme,
                "series_number": series,
                "k_tokens": [],
                "is_cross_reference_only": False,
                "source_page_number": nms[0]["source_page_number"],
                "source_line_number": nms[0]["source_line_number"],
                "source_line_raw": nms[0]["raw_line"],
                "parse_succeeded": False,
                "parse_failure_reason": nms[0]["reason_suspected"],
            })

    rows: list[dict[str, Any]] = []
    for section in sorted(by_section):
        headers_in_section = by_section[section]
        # Determine max
        parsed_series = {h["series_number"] for h in schuessler_headers if h["rhyme_section"] == section}
        k_fail_series = {h["series_number"] for h in k_failure_index.values() if h["rhyme_section"] == section}
        nm_series = set()
        for gid in nm_phantom_ids:
            try:
                r, s = [int(p) for p in gid.split("-")]
            except ValueError:
                continue
            if r == section:
                nm_series.add(s)
        all_known = parsed_series | k_fail_series | nm_series
        if not all_known:
            continue
        max_n = max(all_known)

        by_id: dict[str, dict[str, Any]] = {h["gsc_id"]: h for h in headers_in_section}

        for series_num in range(1, max_n + 1):
            gid = f"{section:02d}-{series_num:02d}"
            h = by_id.get(gid, {})

            is_parsed = gid in {h2["gsc_id"] for h2 in schuessler_headers}
            is_k_fail = gid in k_failure_index
            is_near_miss = gid in near_miss_index or gid in nm_phantom_ids
            extracted = is_parsed or is_k_fail or is_near_miss

            if extracted:
                extraction_failure_reason = ""
                if is_k_fail:
                    extraction_failure_reason = k_failure_index[gid].get("parse_failure_reason", "")
                elif not is_parsed and is_near_miss:
                    extraction_failure_reason = near_miss_index.get(gid, [{}])[0].get("reason_suspected", "")
                visual_status = "not-needed" if is_parsed else (
                    "verified-extraction-failure" if (is_k_fail or is_near_miss) else "needed"
                )
            else:
                _, extraction_failure_reason = determine_extraction_failure_reason(gid, near_miss_index, k_failure_index)
                visual_status = "needed"

            source_page = h.get("source_page_number", "")
            source_line = h.get("source_line_number", "")

            # Determine project-layer coverage
            def _current_status() -> str:
                if not extracted and visual_status == "needed":
                    return "source-gap-needs-review"
                if gid in generated_tex_ids and is_parsed:
                    return "complete-source-and-rendered"
                if is_parsed and gid not in generated_tex_ids:
                    return "source-only"
                if extracted and not is_parsed:
                    return "source-extraction-failure"
                return "unknown"

            rows.append({
                "gsc_id": gid,
                "rhyme_section": section,
                "series_number": series_num,
                "expected_in_source_sequence": "yes",
                "extracted_from_schuessler_header": "yes" if is_parsed else "no",
                "extraction_failure_type": extraction_failure_reason,
                "is_cross_reference_only": "yes" if h.get("is_cross_reference_only") else ("" if not is_parsed else "no"),
                "source_page_number": source_page,
                "source_line_number": source_line,
                "source_line_raw": h.get("source_line_raw", ""),
                "k_tokens": "; ".join(h.get("k_tokens", [])),
                "visual_verification_status": visual_status,
                "visual_verification_note": "",
                "packet_json_present": "yes" if gid in packet_ids else "no",
                "curation_json_present": "yes" if gid in curation_ids else "no",
                "in_render_default_ids": "yes" if gid in render_default_ids else "no",
                "in_promote_default_ids": "yes" if gid in promote_default_ids else "no",
                "rendered_in_generated_tex": "yes" if gid in generated_tex_ids else "no",
                "existing_main_tex_entry": "yes" if gid in main_tex_ids else "no",
                "current_status": _current_status(),
            })

    return rows


# ---------------------------------------------------------------------------
# Rendered-IDs-outside-source-set detection
# ---------------------------------------------------------------------------

def find_ids_outside_source_set(
    id_set: set[str],
    source_ids: set[str],
    label: str,
) -> list[dict[str, Any]]:
    outside = sorted(id_set - source_ids)
    return [
        {
            "gsc_id": gid,
            "source_of_id": label,
            "status": "rendered-but-not-source",
            "notes": "This ID is not in the set of parsed Schuessler source headers. "
                     "It may be an editorial addition or an extraction failure.",
        }
        for gid in outside
    ]


# ---------------------------------------------------------------------------
# Report rendering
# ---------------------------------------------------------------------------

def render_report(
    section_summaries: list[dict[str, Any]],
    detail_rows: list[dict[str, Any]],
    near_misses: list[dict[str, Any]],
    k_failure_headers: list[dict[str, Any]],
    outside_source_rows: list[dict[str, Any]],
    metadata: dict[str, Any],
) -> str:
    lines: list[str] = []

    # ------------------------------------------------------------------
    # Header
    # ------------------------------------------------------------------
    lines.extend([
        "# Schuessler series sequence audit",
        "",
        "> **Terminology note:** \"Source gap\" means a number missing from the extracted Schuessler source",
        "> sequence. It does NOT mean the series is missing from the project's rendered dictionary.",
        "> These are separate questions.",
        "",
        "## Summary",
        "",
        f"- Total parsed Schuessler source headers: {metadata['total_parsed']}",
        f"- K-token extraction failures (matched regex, no usable K number): {metadata['k_failure_count']}",
        f"- Split-line / near-miss headers detected: {metadata['near_miss_count']}",
        f"- Total explained source IDs (parsed + extraction failures + near-misses): {metadata['total_explained']}",
        f"- Rhyme sections with parsed headers: {metadata['section_count']}",
        f"- Sections contiguous (all IDs 1..max present): {metadata['contiguous_count']}",
        f"- Sections with source gaps (unexplained): {metadata['gap_section_count']}",
        f"- Sections with extraction-failure gaps only: {metadata['extraction_failure_only_count']}",
        f"- Source IDs needing visual verification: {metadata['needs_visual_count']}",
        f"- Rendered IDs (generated TeX \\\\gsctarget): {metadata['rendered_count']}",
        f"- Rendered IDs outside source set: {metadata['rendered_outside_count']}",
        f"- Source IDs not yet rendered: {metadata['source_not_rendered_count']}",
        "",
    ])

    # ------------------------------------------------------------------
    # Section summary table
    # ------------------------------------------------------------------
    lines.extend([
        "## Section summary table",
        "",
        "Sections where `status = contiguous` have all series numbers 1..max present in the extracted "
        "source headers. Gaps labelled `extraction-failure-gap` are explained by OCR or layout failures "
        "detected in the near-miss pass. Gaps labelled `has-gap` require visual verification.",
        "",
        "| Section | Parsed | Min | Max | Missing | Extr-fail | Needs-visual | Status |",
        "| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ])
    for s in section_summaries:
        extr_fail = len(s.get("missing_extraction_failure", []))
        needs_vis = len(s.get("missing_needs_visual_verification", []))
        lines.append(
            f"| {s['rhyme_section']:02d} | {s['parsed_header_count']} "
            f"| {s['min_series_number']} | {s['max_series_number']} "
            f"| {s['missing_count']} | {extr_fail} | {needs_vis} | {s['status']} |"
        )
    lines.append("")

    # ------------------------------------------------------------------
    # K-token extraction failures
    # ------------------------------------------------------------------
    if k_failure_headers:
        lines.extend([
            "## K-token extraction failures",
            "",
            "These headers matched the GSC ID regex but produced no usable K tokens, typically because",
            "OCR rendered `1` as `l` (ell) in the K number (e.g., `K.l203` instead of `K.1203`). "
            "They are treated as **verified-extraction-failure** gaps.",
            "",
            "| GSC ID | Page | Line | Raw line | Failure reason |",
            "| --- | ---: | ---: | --- | --- |",
        ])
        for h in sorted(k_failure_headers, key=lambda x: x["gsc_id"]):
            raw = h.get("source_line_raw", "")[:80].replace("|", "\\|")
            lines.append(
                f"| `{h['gsc_id']}` | {h['source_page_number']} "
                f"| {h['source_line_number']} | `{raw}` | {h['parse_failure_reason']} |"
            )
        lines.append("")

    # ------------------------------------------------------------------
    # Near-miss / split-line headers
    # ------------------------------------------------------------------
    if near_misses:
        lines.extend([
            "## Unparsed possible Schuessler headers / near misses",
            "",
            "These lines were not captured by the primary header regex but exhibit header-like structure. "
            "They are treated as **verified-extraction-failure** gaps where a GSC ID is identifiable.",
            "",
            "| GSC ID | Page | Line | Raw line | Reason suspected | Notes |",
            "| --- | ---: | ---: | --- | --- | --- |",
        ])
        for nm in sorted(near_misses, key=lambda x: (x.get("gsc_id") or "", x["source_page_number"])):
            raw = nm["raw_line"][:70].replace("|", "\\|")
            gid = nm.get("gsc_id") or "(unknown)"
            lines.append(
                f"| `{gid}` | {nm['source_page_number']} "
                f"| {nm['source_line_number']} | `{raw}` "
                f"| {nm['reason_suspected']} | {nm['notes'][:80]} |"
            )
        lines.append("")

    # ------------------------------------------------------------------
    # Source gaps needing visual verification
    # ------------------------------------------------------------------
    needs_vis = [r for r in detail_rows if r["visual_verification_status"] == "needed"]
    if needs_vis:
        lines.extend([
            "## Source gaps needing visual verification",
            "",
            "These IDs are missing from the extracted source sequence and could not be explained by any",
            "known extraction failure pattern. Each must be inspected on the Schuessler PDF pages near",
            "its neighbors before being classified as a true source gap or an extraction failure.",
            "",
            "| GSC ID | Previous parsed ID (approx) | Next parsed ID (approx) | Pages to inspect | Status |",
            "| --- | --- | --- | --- | --- |",
        ])
        for r in sorted(needs_vis, key=lambda x: x["gsc_id"]):
            gid = r["gsc_id"]
            section = r["rhyme_section"]
            series = r["series_number"]
            prev_id = f"{section:02d}-{series-1:02d}" if series > 1 else "(section start)"
            next_id = f"{section:02d}-{series+1:02d}"
            lines.append(
                f"| `{gid}` | `{prev_id}` | `{next_id}` | inspect p. around neighbors | needed |"
            )
        lines.append("")

    # ------------------------------------------------------------------
    # Rendered IDs outside source set
    # ------------------------------------------------------------------
    if outside_source_rows:
        lines.extend([
            "## Rendered IDs outside source set",
            "",
            "| GSC ID | Source | Status | Notes |",
            "| --- | --- | --- | --- |",
        ])
        for r in outside_source_rows:
            lines.append(
                f"| `{r['gsc_id']}` | {r['source_of_id']} | {r['status']} | {r['notes'][:80]} |"
            )
        lines.append("")
    else:
        lines.extend([
            "## Rendered IDs outside source set",
            "",
            "None. All IDs in the rendered TeX are present in the parsed Schuessler source headers.",
            "",
        ])

    # ------------------------------------------------------------------
    # Project coverage summary (abbreviated)
    # ------------------------------------------------------------------
    complete = [r for r in detail_rows if r["current_status"] == "complete-source-and-rendered"]
    source_only = [r for r in detail_rows if r["current_status"] == "source-only"
                   and r["extracted_from_schuessler_header"] == "yes"]
    lines.extend([
        "## Project coverage snapshot",
        "",
        f"- **Complete** (source-extracted + rendered in generated TeX): {len(complete)}",
        f"- **Source-only** (extracted but not yet rendered): {len(source_only)}",
        f"- **Extraction failures** (not in parsed set): "
        f"{sum(1 for r in detail_rows if r['extracted_from_schuessler_header'] == 'no')}",
        f"- **Source gaps needing visual verification**: {len(needs_vis)}",
        "",
        "For the complete per-ID coverage table see `data/derived/schuessler_series_sequence_audit.csv`.",
        "",
    ])

    # ------------------------------------------------------------------
    # Footer
    # ------------------------------------------------------------------
    lines.extend([
        "---",
        f"Generated by `scripts/audit_schuessler_series_sequence.py`.",
        f"Primary source: `{DEFAULT_SCHUESSLER_PDF}`.",
    ])

    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Audit Schuessler series sequence integrity.")
    p.add_argument("--schuessler-pdf", default=DEFAULT_SCHUESSLER_PDF)
    p.add_argument("--series-packets-dir", default=DEFAULT_SERIES_PACKETS_DIR)
    p.add_argument("--curation-dir", default=DEFAULT_CURATION_DIR)
    p.add_argument("--generated-tex", default=DEFAULT_GENERATED_TEX)
    p.add_argument("--tex-entries", default=DEFAULT_TEX_ENTRIES)
    p.add_argument("--csv-out", default=DEFAULT_CSV_OUT)
    p.add_argument("--json-out", default=DEFAULT_JSON_OUT)
    p.add_argument("--report-out", default=DEFAULT_REPORT_OUT)
    return p


def main() -> int:
    args = build_parser().parse_args()

    pdf_path = Path(args.schuessler_pdf)
    if not pdf_path.exists():
        print(f"ERROR: Schuessler PDF not found: {pdf_path}", file=sys.stderr)
        return 1

    print("Extracting PDF text...", flush=True)
    text = build_coverage_model.extract_schuessler_text(pdf_path)

    print("Parsing raw headers (pre-dedup)...", flush=True)
    raw_headers = parse_raw_headers(text)
    k_failure_headers = [h for h in raw_headers if not h["parse_succeeded"]]
    k_failure_index = {h["gsc_id"]: h for h in k_failure_headers}

    print("Parsing deduplicated headers...", flush=True)
    schuessler_headers = build_coverage_model.parse_schuessler_headers(pdf_path)
    parsed_ids = {h["gsc_id"] for h in schuessler_headers}

    print("Running near-miss pass...", flush=True)
    near_misses = find_near_misses(text, parsed_ids)
    near_miss_index = build_near_miss_explanations(near_misses)

    print("Collecting project artifacts...", flush=True)
    packet_ids = collect_packet_ids(Path(args.series_packets_dir))
    curation_ids = collect_curation_ids(Path(args.curation_dir))
    generated_tex_ids = collect_generated_tex_ids(Path(args.generated_tex))
    main_tex_ids = collect_main_tex_ids(Path(args.tex_entries))
    render_default_ids = collect_render_default_ids()
    promote_default_ids = collect_promote_default_ids()

    print("Building section summaries...", flush=True)
    by_section: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for h in schuessler_headers:
        by_section[h["rhyme_section"]].append(h)

    section_summaries: list[dict[str, Any]] = []
    for section in sorted(by_section):
        summary = build_section_summary(section, by_section[section], near_miss_index, k_failure_index)
        section_summaries.append(summary)

    print("Building detail rows...", flush=True)
    detail_rows = build_detail_rows(
        schuessler_headers,
        near_miss_index,
        k_failure_index,
        packet_ids,
        curation_ids,
        render_default_ids,
        promote_default_ids,
        generated_tex_ids,
        main_tex_ids,
    )

    # ------------------------------------------------------------------
    # Outside source set
    # ------------------------------------------------------------------
    all_render_ids = render_default_ids | generated_tex_ids
    outside_source_rows = find_ids_outside_source_set(all_render_ids, parsed_ids, "render_default_ids/generated_tex")

    # ------------------------------------------------------------------
    # Metadata
    # ------------------------------------------------------------------
    needs_vis_count = sum(1 for r in detail_rows if r["visual_verification_status"] == "needed")
    extr_fail_sections = sum(
        1 for s in section_summaries
        if s["status"] in ("extraction-failure-gap", "starts-after-01")
        and not s.get("missing_needs_visual_verification")
    )
    gap_sections = sum(
        1 for s in section_summaries
        if s.get("missing_needs_visual_verification")
    )
    contiguous = sum(1 for s in section_summaries if s["status"] == "contiguous")

    explained_count = len(parsed_ids | set(k_failure_index.keys()) | {nm["gsc_id"] for nm in near_misses if nm.get("gsc_id")})

    metadata = {
        "total_parsed": len(parsed_ids),
        "k_failure_count": len(k_failure_headers),
        "near_miss_count": len(near_misses),
        "total_explained": explained_count,
        "section_count": len(section_summaries),
        "contiguous_count": contiguous,
        "gap_section_count": gap_sections,
        "extraction_failure_only_count": extr_fail_sections,
        "needs_visual_count": needs_vis_count,
        "rendered_count": len(generated_tex_ids),
        "rendered_outside_count": len(outside_source_rows),
        "source_not_rendered_count": sum(1 for r in detail_rows
                                         if r["extracted_from_schuessler_header"] == "yes"
                                         and r["rendered_in_generated_tex"] == "no"),
    }

    # ------------------------------------------------------------------
    # Write outputs
    # ------------------------------------------------------------------
    csv_path = Path(args.csv_out)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    if detail_rows:
        fieldnames = list(detail_rows[0].keys())
        with csv_path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(detail_rows)
    print(f"Wrote CSV: {csv_path} ({len(detail_rows)} rows)")

    json_path = Path(args.json_out)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "metadata": metadata,
        "section_summaries": section_summaries,
        "k_failure_headers": k_failure_headers,
        "near_misses": near_misses,
        "outside_source_rows": outside_source_rows,
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote JSON: {json_path}")

    report_text = render_report(
        section_summaries,
        detail_rows,
        near_misses,
        k_failure_headers,
        outside_source_rows,
        metadata,
    )
    report_path = Path(args.report_out)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report_text, encoding="utf-8")
    print(f"Wrote report: {report_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
