from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import spreadsheet_import


DEFAULT_TEX_ENTRIES = "data/current_tex_entries.json"
DEFAULT_MAND2MC = "data/derived/mand2mc.csv"
DEFAULT_SHENGFU = "data/derived/shengfu.csv"
DEFAULT_BS_GSR = "data/derived/bs_gsr.csv"
DEFAULT_SCHUESSLER_PDF = "key references/Schuessler, Axel 2009/Schuessler 2009.pdf"
DEFAULT_CHARACTER_COVERAGE = "data/derived/character_coverage.csv"
DEFAULT_GSC_COVERAGE = "data/derived/gsc_series_coverage.csv"
DEFAULT_REPORTS_DIR = "reports"
DEFAULT_SOURCE_OVERRIDES = "data/source_verification/schuessler_series_sequence_overrides.json"

SCHUESSLER_HEADER_RE = re.compile(
    r"^\s*(?P<gsc_id>\d{1,2}-[0-9Il]{1,2})-?\s*=\s*K\.\s*(?P<rest>.+)$"
)
# Parenthesized K number: "= K. (1237m)"
SCHUESSLER_HEADER_PAREN_K_RE = re.compile(
    r"^\s*(?P<gsc_id>\d{1,2}-[0-9Il]{1,2})-?\s*=\s*K\.\s*\((?P<token>[^)]+)\)"
)
# cf. K. variant: "13-63 (cf. K. 647)"
SCHUESSLER_CF_K_RE = re.compile(
    r"^\s*(?P<gsc_id>\d{1,2}-[0-9Il]{1,2})-?\s*\(cf\.\s*K\.\s*(?P<rest>[^)]+)\)",
    re.IGNORECASE,
)
# No-K header: "dd-dd    Man d.   MC   LHan   OCM" (no = K.)
# Requires the column header "LHan" or "OCM" on the same line to discriminate from
# cross-references and index entries.
SCHUESSLER_NO_K_HEADER_RE = re.compile(
    r"^\s*(?P<gsc_id>\d{1,2}-[0-9Il]{1,2})-?\s+(?P<rest>(?:Man\s*d\.|Mand\.)[\s\S]*?(?:LHan|OCM).*)$"
)
# GSC ID alone on a line (potential split-line header or no-K ID-only header)
SCHUESSLER_ID_ALONE_RE = re.compile(r"^\s*(?P<gsc_id>\d{1,2}-[0-9Il]{1,2})\s*$")
# Following "= K." line for split-line headers
SCHUESSLER_EQ_K_CONT_RE = re.compile(r"^\s*=\s*K\.\s*(?P<rest>.+)$")

K_TOKEN_BLOB_RE = re.compile(r"^\s*(?P<blob>(?:\d+[a-z]{0,2}(?:-[a-z])?(?:')?(?:\s*,\s*|\s+)?)*)")
K_TOKEN_RANGE_RE = re.compile(r"^(?P<digits>\d+)(?P<start>[a-z])-(?P<end>[a-z])$", re.IGNORECASE)
# Compact two-consecutive-letter suffix like '1238jk' (= 1238j + 1238k)
K_TOKEN_COMPACT_RANGE_RE = re.compile(
    r"^(?P<digits>\d+)(?P<first>[a-z])(?P<second>[a-z])$", re.IGNORECASE
)
GSR_TOKEN_RE = re.compile(r"^(?P<digits>\d+)(?P<suffix>[a-z]?(?:')?)?$", re.IGNORECASE)

# Only repair l→1 substitution within K-token context (first character of a token blob).
# We do NOT globally replace all 'l' with '1' in arbitrary text.
_K_BLOB_OCR_L_RE = re.compile(r"^ll(?=\d)")   # 'll' at start → '11'
_K_BLOB_OCR_L2_RE = re.compile(r"^l(?=[\d\s]|$)")  # 'l' at start before digit, space, or end → '1'


def _normalize_k_blob_ocr(blob: str) -> str:
    """Fix OCR l-for-1 errors in K-token blobs.

    Handles:
    - Leading ll→11 (e.g. 'll23' → '1123')
    - Leading l→1 before a digit (e.g. 'l25f' → '125f')
    - Mid-token l→1 between a digit and a letter suffix (e.g. '125lf' → '1251f',
      '125lij' → '1251ij'). This specifically targets the OCR error where the digit
      '1' before a letter suffix is misread as 'l'.
    """
    blob = _K_BLOB_OCR_L_RE.sub("11", blob, count=1)
    blob = _K_BLOB_OCR_L2_RE.sub("1", blob, count=1)
    # Fix mid-token l between digits and a letter suffix: "125lf" → "1251f"
    blob = re.sub(r'(?<=\d)l(?=[a-z])', '1', blob)
    return blob


def expand_k_token_blob(blob: str) -> tuple[list[str], bool]:
    tokens: list[str] = []
    has_explicit_range = False
    for raw_token in re.split(r"[\s,]+", blob.strip()):
        if not raw_token:
            continue
        range_match = K_TOKEN_RANGE_RE.match(raw_token)
        if range_match:
            digits = range_match.group("digits")
            start = range_match.group("start").lower()
            end = range_match.group("end").lower()
            has_explicit_range = True
            for codepoint in range(ord(start), ord(end) + 1):
                tokens.append(f"{digits}{chr(codepoint)}")
            continue
        # Compact two-consecutive-letter suffix: "1238jk" → "1238j", "1238k"
        compact_match = K_TOKEN_COMPACT_RANGE_RE.match(raw_token)
        if compact_match:
            digits = compact_match.group("digits")
            first = compact_match.group("first").lower()
            second = compact_match.group("second").lower()
            if ord(second) == ord(first) + 1:
                # Consecutive letters: treat as a two-entry range
                tokens.append(f"{digits}{first}")
                tokens.append(f"{digits}{second}")
                has_explicit_range = True
                continue
        token_match = re.match(r"\d+[a-z]?(?:')?", raw_token, flags=re.IGNORECASE)
        if token_match:
            tokens.append(token_match.group(0).lower())
    return tokens, has_explicit_range


def extract_schuessler_text(pdf_path: Path) -> str:
    if shutil.which("pdftotext") is None:
        raise RuntimeError("pdftotext is required to extract the Schuessler PDF.")
    completed = subprocess.run(
        ["pdftotext", "-layout", str(pdf_path), "-"],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return completed.stdout


def normalize_schuessler_gsc_id(raw_gsc_id: str) -> str:
    # Handle OCR confusions: I→1, l→1 (letter ell), O→0 (letter O)
    translation = str.maketrans({"I": "1", "l": "1", "O": "0"})
    left_raw, right_raw = raw_gsc_id.split("-", 1)
    left = int(left_raw.translate(translation))
    right = int(right_raw.translate(translation))
    return f"{left:02d}-{right:02d}"


def _make_header_record(
    gsc_id: str,
    k_tokens: list[str],
    *,
    has_explicit_k_range: bool = False,
    source_remainder_raw: str = "",
    is_cross_reference_only: bool = False,
    source_page_number: int,
    source_line_number: int,
    source_line_raw: str,
    has_k_reference: bool = True,
    k_relation: str = "eq",  # "eq" | "cf" | "none"
    parse_note: str = "",
) -> dict[str, Any]:
    rhyme_section, series_number = [int(part) for part in gsc_id.split("-", 1)]
    return {
        "gsc_id": gsc_id,
        "rhyme_section": rhyme_section,
        "series_number": series_number,
        "k_tokens": k_tokens,
        "has_explicit_k_range": has_explicit_k_range,
        "source_remainder_raw": source_remainder_raw,
        "is_cross_reference_only": is_cross_reference_only,
        "source_page_number": source_page_number,
        "source_line_number": source_line_number,
        "source_line_raw": source_line_raw,
        "has_k_reference": has_k_reference,
        "k_relation": k_relation,
        "parse_note": parse_note,
    }


def load_source_overrides(overrides_path: Path | None = None) -> dict[str, Any]:
    """Load the source-verification overrides JSON."""
    if overrides_path is None:
        overrides_path = Path(DEFAULT_SOURCE_OVERRIDES)
    if not overrides_path.exists():
        return {}
    try:
        return json.loads(overrides_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def parse_schuessler_headers_from_text(text: str) -> list[dict[str, Any]]:
    """Parse all Schuessler source headers from pre-extracted PDF text.

    This version handles:
    - Standard ``dd-dd = K. nnn`` headers
    - OCR l-for-1 repair in K numbers (e.g. ``K.l203`` → K.1203)
    - Parenthesized K numbers (e.g. ``= K. (1237m)``)
    - ``cf. K.`` variant headers
    - No-K headers with ``Man d. / Mand.`` column labels on the same line
    - Split-line headers where the GSC ID is alone on one line and
      ``= K.`` appears on a line within 5 lines below
    """
    headers: list[dict[str, Any]] = []
    # Track GSC IDs seen so far for split-line lookback
    seen_ids: set[str] = set()
    # Maximum dictionary page (pages after this are index/appendix)
    MAX_DICT_PAGE = 420

    for page_number, page_text in enumerate(text.split("\f"), start=1):
        lines = page_text.splitlines()
        used_as_continuation: set[int] = set()  # line indexes already consumed as split-line continuations

        for line_number, line in enumerate(lines, start=1):
            stripped = line.rstrip()
            line_idx = line_number - 1  # 0-indexed

            if line_idx in used_as_continuation:
                continue

            # ------------------------------------------------------------------
            # Pattern A: Standard "dd-dd = K. nnn" header (with OCR repair)
            # ------------------------------------------------------------------
            m = SCHUESSLER_HEADER_RE.match(stripped)
            if m:
                raw_gsc_id = m.group("gsc_id")
                gsc_id = normalize_schuessler_gsc_id(raw_gsc_id)
                rest = m.group("rest")
                # Repair OCR l-for-1 in the rest string BEFORE blob extraction.
                # This handles cases like "K.l203" where rest starts with "l203".
                rest_repaired = _normalize_k_blob_ocr(rest)
                blob_match = K_TOKEN_BLOB_RE.match(rest_repaired)
                blob_raw = blob_match.group("blob").strip() if blob_match else ""
                # blob_raw was extracted from rest_repaired, so no second repair needed
                k_tokens, has_range = expand_k_token_blob(blob_raw)
                if k_tokens:
                    remainder = rest_repaired[blob_match.end():].strip() if blob_match else ""
                    seen_ids.add(gsc_id)
                    parse_note = "ocr-l-repaired" if rest_repaired != rest else "standard"
                    headers.append(_make_header_record(
                        gsc_id, k_tokens,
                        has_explicit_k_range=has_range,
                        source_remainder_raw=remainder,
                        is_cross_reference_only=remainder.lower().startswith("for "),
                        source_page_number=page_number,
                        source_line_number=line_number,
                        source_line_raw=stripped,
                        parse_note=parse_note,
                    ))
                    continue
                # blob empty after repair: fall through to check other patterns
                # (e.g. parenthesized K or cf-K)

            # ------------------------------------------------------------------
            # Pattern B: Parenthesized K number "= K. (nnn)"
            # ------------------------------------------------------------------
            m_paren = SCHUESSLER_HEADER_PAREN_K_RE.match(stripped)
            if m_paren:
                raw_gsc_id = m_paren.group("gsc_id")
                gsc_id = normalize_schuessler_gsc_id(raw_gsc_id)
                raw_token = m_paren.group("token").strip()
                k_tokens, _ = expand_k_token_blob(raw_token)
                if k_tokens:
                    seen_ids.add(gsc_id)
                    headers.append(_make_header_record(
                        gsc_id, k_tokens,
                        source_page_number=page_number,
                        source_line_number=line_number,
                        source_line_raw=stripped,
                        parse_note="parenthesized-k",
                    ))
                    continue

            # ------------------------------------------------------------------
            # Pattern C: cf. K. variant
            # ------------------------------------------------------------------
            m_cf = SCHUESSLER_CF_K_RE.match(stripped)
            if m_cf:
                raw_gsc_id = m_cf.group("gsc_id")
                gsc_id = normalize_schuessler_gsc_id(raw_gsc_id)
                rest = m_cf.group("rest").strip()
                k_tokens, has_range = expand_k_token_blob(rest)
                if k_tokens:
                    seen_ids.add(gsc_id)
                    headers.append(_make_header_record(
                        gsc_id, k_tokens,
                        has_explicit_k_range=has_range,
                        source_page_number=page_number,
                        source_line_number=line_number,
                        source_line_raw=stripped,
                        has_k_reference=True,
                        k_relation="cf",
                        parse_note="cf-k-variant",
                    ))
                    continue

            # ------------------------------------------------------------------
            # Pattern D: No-K header with column labels on same line
            # e.g. "1-55    Man d.   MC   LHan   OCM"
            # ------------------------------------------------------------------
            m_nok = SCHUESSLER_NO_K_HEADER_RE.match(stripped)
            if m_nok:
                raw_gsc_id = m_nok.group("gsc_id")
                try:
                    gsc_id = normalize_schuessler_gsc_id(raw_gsc_id)
                except (ValueError, AttributeError):
                    continue
                if gsc_id not in seen_ids:
                    seen_ids.add(gsc_id)
                    headers.append(_make_header_record(
                        gsc_id, [],
                        source_page_number=page_number,
                        source_line_number=line_number,
                        source_line_raw=stripped,
                        has_k_reference=False,
                        k_relation="none",
                        parse_note="no-k-header",
                    ))
                    continue

            # ------------------------------------------------------------------
            # Pattern E: Split-line (GSC ID alone, "= K." on a nearby line)
            # Only apply on dictionary pages; skip if ID already seen
            # ------------------------------------------------------------------
            if page_number <= MAX_DICT_PAGE:
                m_alone = SCHUESSLER_ID_ALONE_RE.match(stripped)
                if m_alone:
                    raw_gsc_id = m_alone.group("gsc_id")
                    try:
                        gsc_id = normalize_schuessler_gsc_id(raw_gsc_id)
                    except (ValueError, AttributeError):
                        pass
                    else:
                        if gsc_id not in seen_ids:
                            # Look for "= K." continuation within 5 lines
                            for j in range(line_idx + 1, min(line_idx + 6, len(lines))):
                                m_cont = SCHUESSLER_EQ_K_CONT_RE.match(lines[j].rstrip())
                                if m_cont:
                                    rest = m_cont.group("rest")
                                    blob_match = K_TOKEN_BLOB_RE.match(rest)
                                    blob_raw = blob_match.group("blob").strip() if blob_match else ""
                                    blob = _normalize_k_blob_ocr(blob_raw)
                                    k_tokens, has_range = expand_k_token_blob(blob)
                                    if k_tokens:
                                        remainder = rest[blob_match.end():].strip() if blob_match else ""
                                        used_as_continuation.add(j)
                                        seen_ids.add(gsc_id)
                                        combined_raw = stripped + " ↵ " + lines[j].rstrip()
                                        headers.append(_make_header_record(
                                            gsc_id, k_tokens,
                                            has_explicit_k_range=has_range,
                                            source_remainder_raw=remainder,
                                            is_cross_reference_only=remainder.lower().startswith("for "),
                                            source_page_number=page_number,
                                            source_line_number=line_number,
                                            source_line_raw=combined_raw,
                                            parse_note="split-line",
                                        ))
                                    break  # stop looking after first non-blank continuation

    return headers


# Lettered source ID regex: "dd-ddA = K. nnn Man d. MC LHan OCM" or "dd-ddA   Man d.   MC   LHan   OCM"
# Lettered source ID pattern: "dd-ddA = K. nnn Mand. MC LHan OCM"
# The base_id uses [0-9Il]{1,2} to handle OCR l-for-1 and O-for-0 in the series number.
# k_rest uses a permissive capture (stops at Man/Mand/MC/LHan/OCM column headers) so that
# multi-character K suffixes like '1070mn' or '1240fg' are not truncated.
SCHUESSLER_LETTERED_ID_RE = re.compile(
    r"^\s*(?P<base_id>\d{1,2}-[0-9IlO]{1,2})(?P<suffix>[A-Z])\s*"
    r"(?:=\s*K\.\s*(?P<k_rest>[^\n]+?))?(?:\s+(?:Man\s*d\.|Mand\.|MC\b|LHan\b|OCM\b)|\s*$)",
    re.IGNORECASE,
)


def parse_lettered_source_ids_from_text(text: str) -> list[dict[str, Any]]:
    """Parse lettered Schuessler source IDs (e.g. 01-45A, 02-07A, 21-05B).

    These are distinct from the numeric sequence and are NOT counted in the
    contiguity audit. They appear in the PDF as supplementary entries under a
    base series ID with an appended capital letter.

    Returns a list of dicts with:
      base_gsc_id, suffix, lettered_source_id, k_tokens, has_k_reference,
      source_page_number, source_line_number, source_line_raw
    """
    results: list[dict[str, Any]] = []
    seen_lettered: set[str] = set()
    MAX_DICT_PAGE = 420

    for page_number, page_text in enumerate(text.split("\f"), start=1):
        if page_number > MAX_DICT_PAGE:
            break
        lines = page_text.splitlines()
        for line_number, line in enumerate(lines, start=1):
            stripped = line.rstrip()
            m = SCHUESSLER_LETTERED_ID_RE.match(stripped)
            if not m:
                continue
            raw_base = m.group("base_id")
            suffix = m.group("suffix").upper()
            k_rest = (m.group("k_rest") or "").strip()
            try:
                base_gsc_id = normalize_schuessler_gsc_id(raw_base)
            except (ValueError, AttributeError):
                continue
            lettered_id = f"{base_gsc_id}{suffix}"
            if lettered_id in seen_lettered:
                continue
            seen_lettered.add(lettered_id)
            k_tokens: list[str] = []
            has_k = False
            if k_rest:
                k_rest_repaired = _normalize_k_blob_ocr(k_rest)
                blob_match = K_TOKEN_BLOB_RE.match(k_rest_repaired)
                blob = blob_match.group("blob").strip() if blob_match else ""
                k_tokens, _ = expand_k_token_blob(blob)
                has_k = bool(k_tokens)
            results.append({
                "base_gsc_id": base_gsc_id,
                "suffix": suffix,
                "lettered_source_id": lettered_id,
                "k_tokens": k_tokens,
                "has_k_reference": has_k,
                "source_page_number": page_number,
                "source_line_number": line_number,
                "source_line_raw": stripped,
            })

    return results


def parse_lettered_source_ids(pdf_path: Path) -> list[dict[str, Any]]:
    """Parse all lettered Schuessler source IDs from the PDF."""
    text = extract_schuessler_text(pdf_path)
    return parse_lettered_source_ids_from_text(text)


def dedupe_schuessler_headers(headers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Deduplicate headers by GSC ID, keeping the first occurrence."""
    deduped: dict[str, dict[str, Any]] = {}
    for header in headers:
        deduped.setdefault(header["gsc_id"], header)
    return [
        deduped[key]
        for key in sorted(deduped, key=lambda item: tuple(int(part) for part in item.split("-")))
    ]


def apply_k_token_corrections(
    headers: list[dict[str, Any]],
    overrides: dict[str, Any],
) -> list[dict[str, Any]]:
    """Apply explicit K-token corrections to already-parsed entries.

    The parser captures these IDs correctly but extracts wrong K tokens due to
    OCR artefacts that cannot be fixed with a general regex rule (e.g. trailing
    l→1 where '1251l' becomes '12511' — indistinguishable from a 5-digit number).
    The overrides JSON ``k_token_corrections`` section provides the authoritative
    corrected values, verified from the PDF page image.
    """
    corrections = overrides.get("k_token_corrections") or {}
    if not corrections:
        return headers
    id_to_index = {h["gsc_id"]: i for i, h in enumerate(headers)}
    for gsc_id, correction in corrections.items():
        idx = id_to_index.get(gsc_id)
        if idx is None:
            continue
        fixed_tokens = correction.get("k_tokens")
        if not fixed_tokens:
            continue
        headers[idx] = dict(headers[idx])
        headers[idx]["k_tokens"] = fixed_tokens
        headers[idx]["has_k_reference"] = True
        existing_note = headers[idx].get("parse_note", "")
        headers[idx]["parse_note"] = (existing_note + ";k-token-corrected").lstrip(";")
    return headers


def apply_source_overrides(
    headers: list[dict[str, Any]],
    overrides: dict[str, Any],
) -> list[dict[str, Any]]:
    """Add any verified source IDs from the overrides file that were not
    captured by the parser (e.g. bare-eq-K, dropped headers, one-liners)."""
    existing_ids = {h["gsc_id"] for h in headers}
    extra: list[dict[str, Any]] = []

    for gsc_id, info in (overrides.get("verified_source_ids") or {}).items():
        if gsc_id in existing_ids:
            continue
        if info.get("status") != "verified-source-id":
            continue
        try:
            rhyme_section, series_number = [int(p) for p in gsc_id.split("-", 1)]
        except (ValueError, AttributeError):
            continue
        extra.append({
            "gsc_id": gsc_id,
            "rhyme_section": rhyme_section,
            "series_number": series_number,
            "k_tokens": info.get("k_tokens", []),
            "has_explicit_k_range": False,
            "source_remainder_raw": "",
            "is_cross_reference_only": bool(info.get("is_cross_reference_only")),
            "source_page_number": info.get("pdf_page", 0),
            "source_line_number": 0,
            "source_line_raw": info.get("source_header_raw", ""),
            "has_k_reference": bool(info.get("k_tokens")),
            "k_relation": "none",
            "parse_note": "override:" + str(info.get("extraction_failure_type", "manual")),
        })

    if not extra:
        return headers
    return dedupe_schuessler_headers(headers + extra)


def parse_schuessler_headers(
    pdf_path: Path,
    *,
    overrides_path: Path | None = None,
    apply_overrides: bool = True,
) -> list[dict[str, Any]]:
    """Parse Schuessler source headers, with OCR repair and override support.

    This is the primary public API. It returns a deduplicated, sorted list of
    source headers covering all extraction patterns.
    """
    text = extract_schuessler_text(pdf_path)
    raw = parse_schuessler_headers_from_text(text)
    deduped = dedupe_schuessler_headers(raw)
    if apply_overrides:
        overrides = load_source_overrides(overrides_path)
        deduped = apply_k_token_corrections(deduped, overrides)
        deduped = apply_source_overrides(deduped, overrides)
    return deduped


def load_entries(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return payload["entries"]


def load_csv_records(path: Path) -> list[dict[str, Any]]:
    pd = spreadsheet_import.import_pandas()
    frame = pd.read_csv(path, dtype=object).where(lambda table: table.notna(), None)
    return frame.to_dict("records")


def split_gsr_token(token: str | None) -> tuple[int, str] | None:
    if token is None:
        return None
    cleaned = str(token).strip()
    if not cleaned or cleaned == "--":
        return None
    match = GSR_TOKEN_RE.match(cleaned)
    if not match:
        return None
    return int(match.group("digits")), (match.group("suffix") or "").lower()


def gsr_matches(source_token: str | None, target_token: str) -> bool:
    source_parts = split_gsr_token(source_token)
    target_parts = split_gsr_token(target_token)
    if source_parts is None or target_parts is None:
        return False

    source_digits, source_suffix = source_parts
    target_digits, target_suffix = target_parts
    if source_digits != target_digits:
        return False
    if not target_suffix:
        return True
    return source_suffix.startswith(target_suffix)


def explicit_range_exclusions(header: dict[str, Any], schuessler_headers: list[dict[str, Any]]) -> list[str]:
    if header.get("has_explicit_k_range"):
        return []
    bare_bases = {
        parts[0]
        for token in header.get("k_tokens", [])
        if (parts := split_gsr_token(token)) is not None and parts[1] == ""
    }
    exclusions: list[str] = []
    for other in schuessler_headers:
        if other["gsc_id"] == header["gsc_id"] or not other.get("has_explicit_k_range"):
            continue
        for token in other.get("k_tokens", []):
            parts = split_gsr_token(token)
            if parts is not None and parts[0] in bare_bases:
                exclusions.append(token)
    return dedupe_preserve(exclusions)


def rows_for_header_tokens(
    header: dict[str, Any],
    schuessler_headers: list[dict[str, Any]],
    index: dict[int, list[dict[str, Any]]],
    field_name: str,
) -> list[dict[str, Any]]:
    rows = rows_for_gsr_tokens(header["k_tokens"], index, field_name)
    exclusions = explicit_range_exclusions(header, schuessler_headers)
    if not exclusions:
        return rows
    return [
        row
        for row in rows
        if not any(gsr_matches(token, row.get(field_name)) for token in exclusions)
    ]


def dedupe_preserve(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        if value not in seen:
            seen.add(value)
            result.append(value)
    return result


def index_rows_by_gsr(rows: list[dict[str, Any]], field_name: str) -> dict[int, list[dict[str, Any]]]:
    index: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for row_index, row in enumerate(rows):
        row["_row_id"] = row_index
        parts = split_gsr_token(row.get(field_name))
        if parts is None:
            continue
        digits, _ = parts
        index[digits].append(row)
    return index


def rows_for_gsr_tokens(tokens: list[str], index: dict[int, list[dict[str, Any]]], field_name: str) -> list[dict[str, Any]]:
    collected: list[dict[str, Any]] = []
    seen_row_ids: set[int] = set()
    for token in tokens:
        parts = split_gsr_token(token)
        if parts is None:
            continue
        digits, _ = parts
        for row in index.get(digits, []):
            if row["_row_id"] in seen_row_ids:
                continue
            if gsr_matches(row.get(field_name), token):
                seen_row_ids.add(row["_row_id"])
                collected.append(row)
    return collected


def build_character_coverage(
    entries: list[dict[str, Any]],
    mand_rows: list[dict[str, Any]],
    shengfu_rows: list[dict[str, Any]],
    bs_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    coverage: dict[str, dict[str, Any]] = {}

    def ensure(character: str) -> dict[str, Any]:
        if character not in coverage:
            coverage[character] = {
                "character": character,
                "tex_entry_ids": [],
                "tex_gsc_ids": [],
                "tex_gsr_markers": [],
                "tex_mc_forms": [],
                "mand2mc_row_numbers": [],
                "mand2mc_gsr_values": [],
                "mand2mc_pinyin_values": [],
                "mand2mc_mc_nwh_values": [],
                "shengfu_row_numbers": [],
                "shengfu_phonetic_components": [],
                "shengfu_component_levels": [],
                "bs_row_pages": [],
                "bs_gsr_values": [],
                "bs_pinyin_values": [],
                "bs_mc_values": [],
                "bs_oc_values": [],
            }
        return coverage[character]

    for entry in entries:
        for character in entry.get("chinese_characters", []):
            row = ensure(character)
            row["tex_entry_ids"].append(entry["id"])
            row["tex_gsc_ids"].append(entry["id"])
            row["tex_gsr_markers"].extend(entry.get("gsr_markers", []))
            row["tex_mc_forms"].extend(entry.get("mc_forms", []))

    for row_data in mand_rows:
        character = row_data.get("normalized_character")
        if not character:
            continue
        row = ensure(character)
        row["mand2mc_row_numbers"].append(str(row_data.get("source_row_number")))
        if row_data.get("normalized_gsr"):
            row["mand2mc_gsr_values"].append(str(row_data.get("normalized_gsr")))
        if row_data.get("normalized_pinyin"):
            row["mand2mc_pinyin_values"].append(str(row_data.get("normalized_pinyin")))
        if row_data.get("normalized_mc_nwh"):
            row["mand2mc_mc_nwh_values"].append(str(row_data.get("normalized_mc_nwh")))

    for row_data in shengfu_rows:
        character = row_data.get("normalized_character")
        if not character:
            continue
        row = ensure(character)
        row["shengfu_row_numbers"].append(str(row_data.get("source_row_number")))
        if row_data.get("normalized_phonetic_component"):
            row["shengfu_phonetic_components"].append(str(row_data.get("normalized_phonetic_component")))
        if row_data.get("normalized_component_level"):
            row["shengfu_component_levels"].append(str(row_data.get("normalized_component_level")))

    for row_data in bs_rows:
        character = row_data.get("character")
        if not character:
            continue
        row = ensure(character)
        row["bs_row_pages"].append(str(row_data.get("source_page_number")))
        if row_data.get("normalized_gsr"):
            row["bs_gsr_values"].append(str(row_data.get("normalized_gsr")))
        if row_data.get("pinyin"):
            row["bs_pinyin_values"].append(str(row_data.get("pinyin")))
        if row_data.get("mc_bs"):
            row["bs_mc_values"].append(str(row_data.get("mc_bs")))
        if row_data.get("oc_bs"):
            row["bs_oc_values"].append(str(row_data.get("oc_bs")))

    rows: list[dict[str, Any]] = []
    for character, row in coverage.items():
        rows.append(
            {
                "character": character,
                "in_tex": "yes" if row["tex_entry_ids"] else "no",
                "tex_entry_count": len(set(row["tex_entry_ids"])),
                "tex_entry_ids": "; ".join(dedupe_preserve(row["tex_entry_ids"])),
                "tex_gsr_markers": "; ".join(dedupe_preserve(row["tex_gsr_markers"])),
                "tex_mc_forms": "; ".join(dedupe_preserve(row["tex_mc_forms"])),
                "in_mand2mc": "yes" if row["mand2mc_row_numbers"] else "no",
                "mand2mc_row_count": len(row["mand2mc_row_numbers"]),
                "mand2mc_gsr_values": "; ".join(dedupe_preserve(row["mand2mc_gsr_values"])),
                "mand2mc_pinyin_values": "; ".join(dedupe_preserve(row["mand2mc_pinyin_values"])),
                "mand2mc_mc_nwh_values": "; ".join(dedupe_preserve(row["mand2mc_mc_nwh_values"])),
                "in_shengfu": "yes" if row["shengfu_row_numbers"] else "no",
                "shengfu_row_count": len(row["shengfu_row_numbers"]),
                "shengfu_phonetic_components": "; ".join(dedupe_preserve(row["shengfu_phonetic_components"])),
                "shengfu_component_levels": "; ".join(dedupe_preserve(row["shengfu_component_levels"])),
                "in_bs_gsr": "yes" if row["bs_row_pages"] else "no",
                "bs_row_count": len(row["bs_row_pages"]),
                "bs_gsr_values": "; ".join(dedupe_preserve(row["bs_gsr_values"])),
                "bs_pinyin_values": "; ".join(dedupe_preserve(row["bs_pinyin_values"])),
                "bs_mc_values": "; ".join(dedupe_preserve(row["bs_mc_values"])),
                "bs_oc_values": "; ".join(dedupe_preserve(row["bs_oc_values"])),
            }
        )

    rows.sort(key=lambda item: item["character"])
    return rows


def build_gsc_series_coverage(
    entries: list[dict[str, Any]],
    schuessler_headers: list[dict[str, Any]],
    mand_rows: list[dict[str, Any]],
    bs_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    entry_by_id = {entry["id"]: entry for entry in entries}
    mand_index = index_rows_by_gsr(mand_rows, "normalized_gsr")
    bs_index = index_rows_by_gsr(bs_rows, "normalized_gsr")
    rows: list[dict[str, Any]] = []

    for header in schuessler_headers:
        entry = entry_by_id.get(header["gsc_id"])
        matched_mand = rows_for_header_tokens(header, schuessler_headers, mand_index, "normalized_gsr")
        matched_bs = rows_for_header_tokens(header, schuessler_headers, bs_index, "normalized_gsr")
        mand_characters = dedupe_preserve(
            [row["normalized_character"] for row in matched_mand if row.get("normalized_character")]
        )
        bs_characters = dedupe_preserve(
            [row["character"] for row in matched_bs if row.get("character")]
        )
        combined_characters = dedupe_preserve(mand_characters + bs_characters)

        rows.append(
            {
                "gsc_id": header["gsc_id"],
                "rhyme_section": header["rhyme_section"],
                "series_number": header["series_number"],
                "schuessler_k_tokens": "; ".join(header["k_tokens"]),
                "schuessler_source_page": header["source_page_number"],
                "schuessler_cross_reference_only": "yes" if header.get("is_cross_reference_only") else "no",
                "in_tex": "yes" if entry else "no",
                "tex_character_count": len(entry["chinese_characters"]) if entry else 0,
                "tex_characters_sample": "; ".join(entry["chinese_characters"][:10]) if entry else "",
                "mand2mc_row_count": len(matched_mand),
                "mand2mc_character_count": len(mand_characters),
                "mand2mc_characters_sample": "; ".join(mand_characters[:10]),
                "bs_gsr_row_count": len(matched_bs),
                "bs_gsr_character_count": len(bs_characters),
                "bs_gsr_characters_sample": "; ".join(bs_characters[:10]),
                "combined_source_character_count": len(combined_characters),
                "combined_source_characters_sample": "; ".join(combined_characters[:10]),
            }
        )

    rows.sort(key=lambda item: (item["rhyme_section"], item["series_number"]))
    return rows


def build_existing_series_expansion_candidates(
    entries: list[dict[str, Any]],
    mand_rows: list[dict[str, Any]],
    bs_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    mand_index = index_rows_by_gsr(mand_rows, "normalized_gsr")
    bs_index = index_rows_by_gsr(bs_rows, "normalized_gsr")
    candidates: list[dict[str, Any]] = []

    for entry in entries:
        tex_characters = set(entry.get("chinese_characters", []))
        entry_gsr_tokens = dedupe_preserve(entry.get("gsr_markers", []))
        gsr_prefix_tokens = dedupe_preserve(
            [
                str(parts[0])
                for token in entry_gsr_tokens
                if (parts := split_gsr_token(token)) is not None
            ]
        )
        matched_mand = rows_for_gsr_tokens(gsr_prefix_tokens, mand_index, "normalized_gsr")
        matched_bs = rows_for_gsr_tokens(gsr_prefix_tokens, bs_index, "normalized_gsr")
        missing_characters = dedupe_preserve(
            [
                row["normalized_character"]
                for row in matched_mand
                if row.get("normalized_character") and row["normalized_character"] not in tex_characters
            ]
            + [
                row["character"]
                for row in matched_bs
                if row.get("character") and row["character"] not in tex_characters
            ]
        )
        if not missing_characters:
            continue

        candidates.append(
            {
                "gsc_id": entry["id"],
                "subsection": entry["subsection"],
                "candidate_character_count": len(missing_characters),
                "candidate_characters_sample": "; ".join(missing_characters[:20]),
                "tex_character_count": len(tex_characters),
                "gsr_tokens": "; ".join(gsr_prefix_tokens),
            }
        )

    candidates.sort(key=lambda item: (-item["candidate_character_count"], item["gsc_id"]))
    return candidates


def build_missing_shengfu_components(
    shengfu_rows: list[dict[str, Any]],
    entries: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    tex_head_characters = {
        character
        for entry in entries
        for character in entry.get("head", {}).get("characters", [])
    }
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in shengfu_rows:
        component = row.get("normalized_phonetic_component")
        if not component:
            continue
        grouped[component].append(row)

    results = []
    for component, rows in grouped.items():
        if component in tex_head_characters:
            continue
        sample_characters = dedupe_preserve(
            [row["normalized_character"] for row in rows if row.get("normalized_character")]
        )[:10]
        results.append(
            {
                "component": component,
                "row_count": len(rows),
                "sample_characters": "; ".join(sample_characters),
            }
        )
    results.sort(key=lambda item: (-item["row_count"], item["component"]))
    return results


def write_csv_rows(rows: list[dict[str, Any]], output_path: Path) -> None:
    pd = spreadsheet_import.import_pandas()
    frame = pd.DataFrame(rows)
    spreadsheet_import.write_csv(frame, output_path)


def render_gsc_series_coverage_report(
    gsc_rows: list[dict[str, Any]],
    *,
    corrected_source_total: int | None = None,
) -> str:
    section_counter: dict[int, dict[str, int]] = defaultdict(lambda: {"total": 0, "represented": 0})
    for row in gsc_rows:
        section = int(row["rhyme_section"])
        section_counter[section]["total"] += 1
        if row["in_tex"] == "yes":
            section_counter[section]["represented"] += 1

    source_total = corrected_source_total if corrected_source_total is not None else len(gsc_rows)
    represented_total = sum(1 for row in gsc_rows if row["in_tex"] == "yes")
    missing_from_main_total = source_total - represented_total

    lines = [
        "# GSC series coverage (main.tex coverage only)",
        "",
        "> This report tracks representation in current `main.tex`.",
        "> It is not the authoritative Schuessler source-inventory audit.",
        "> For source-anchored pipeline accounting see `reports/source_to_pipeline_coverage.md`.",
        "",
        f"- Corrected Schuessler source inventory (`apply_overrides=True`): {source_total}",
        f"- Series represented in current `main.tex`: {represented_total}",
        f"- Source IDs missing from current `main.tex`: {missing_from_main_total}",
        "",
        "## Coverage by rhyme section",
        "",
        "| Rhyme section | Corrected source IDs | Represented in current main.tex | Missing from main.tex |",
        "| ---: | ---: | ---: | ---: |",
    ]

    for section in sorted(section_counter):
        total = section_counter[section]["total"]
        represented = section_counter[section]["represented"]
        lines.append(f"| {section:02d} | {total} | {represented} | {total - represented} |")

    return "\n".join(lines) + "\n"


def render_missing_gsc_report(gsc_rows: list[dict[str, Any]]) -> str:
    missing_rows = [row for row in gsc_rows if row["in_tex"] == "no"]
    section_counter: Counter[int] = Counter(int(row["rhyme_section"]) for row in missing_rows)
    sections_missing_entirely = [
        section
        for section in sorted({int(row["rhyme_section"]) for row in gsc_rows})
        if all(row["in_tex"] == "no" for row in gsc_rows if int(row["rhyme_section"]) == section)
    ]

    lines = [
        "# GSC source IDs missing from current main.tex",
        "",
        f"- Source IDs missing from current `main.tex`: {len(missing_rows)}",
        f"- Rhyme sections missing entirely from `main.tex`: {', '.join(f'{section:02d}' for section in sections_missing_entirely) if sections_missing_entirely else 'None'}",
        "",
        "## Source IDs missing from current main.tex with strongest imported-source evidence",
        "",
        "| GSC | K tokens | Mand2MC chars | BS/GSR chars | Combined source chars | Sample characters |",
        "| --- | --- | ---: | ---: | ---: | --- |",
    ]

    for row in sorted(
        missing_rows,
        key=lambda item: (-int(item["combined_source_character_count"]), item["gsc_id"]),
    )[:200]:
        lines.append(
            f"| `{row['gsc_id']}` | `{row['schuessler_k_tokens']}` | {row['mand2mc_character_count']} | "
            f"{row['bs_gsr_character_count']} | {row['combined_source_character_count']} | "
            f"{row['combined_source_characters_sample']} |"
        )

    lines.extend(
        [
            "",
            "## Missing-from-main.tex counts by rhyme section",
            "",
            "| Rhyme section | Source IDs missing from current main.tex |",
            "| ---: | ---: |",
        ]
    )
    for section in sorted(section_counter):
        lines.append(f"| {section:02d} | {section_counter[section]} |")

    return "\n".join(lines) + "\n"


def render_expansion_work_queue_report(
    gsc_rows: list[dict[str, Any]],
    existing_series_candidates: list[dict[str, Any]],
    missing_shengfu_components: list[dict[str, Any]],
) -> str:
    missing_series = [row for row in gsc_rows if row["in_tex"] == "no" and int(row["combined_source_character_count"]) > 0]
    lines = [
        "# Expansion work queue",
        "",
        "- This queue is aimed at expanding the project beyond the current hand-written LaTeX.",
        "- It distinguishes between source IDs missing from current main.tex, new characters for already represented series, and missing phonetic components from the Shengfu table.",
        "",
        "## A. GSC source IDs missing from current main.tex with source evidence",
        "",
        "| Priority | GSC | K tokens | Combined source chars | Sample characters |",
        "| ---: | --- | --- | ---: | --- |",
    ]

    for priority, row in enumerate(
        sorted(missing_series, key=lambda item: (-int(item["combined_source_character_count"]), item["gsc_id"]))[:150],
        start=1,
    ):
        lines.append(
            f"| {priority} | `{row['gsc_id']}` | `{row['schuessler_k_tokens']}` | "
            f"{row['combined_source_character_count']} | {row['combined_source_characters_sample']} |"
        )

    lines.extend(
        [
            "",
            "## B. Existing TeX series with additional source-backed characters",
            "",
            "| Priority | GSC | Subsection | Candidate chars | Sample characters |",
            "| ---: | --- | --- | ---: | --- |",
        ]
    )

    for priority, row in enumerate(existing_series_candidates[:150], start=1):
        lines.append(
            f"| {priority} | `{row['gsc_id']}` | `{row['subsection']}` | {row['candidate_character_count']} | "
            f"{row['candidate_characters_sample']} |"
        )

    lines.extend(
        [
            "",
            "## C. Shengfu phonetic components not yet represented as TeX heads",
            "",
            "| Priority | Component | Rows | Sample characters |",
            "| ---: | --- | ---: | --- |",
        ]
    )
    for priority, row in enumerate(missing_shengfu_components[:100], start=1):
        lines.append(
            f"| {priority} | {row['component']} | {row['row_count']} | {row['sample_characters']} |"
        )

    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build a combined expansion coverage model.")
    parser.add_argument("--tex-entries", default=DEFAULT_TEX_ENTRIES)
    parser.add_argument("--mand2mc", default=DEFAULT_MAND2MC)
    parser.add_argument("--shengfu", default=DEFAULT_SHENGFU)
    parser.add_argument("--bs-gsr", default=DEFAULT_BS_GSR)
    parser.add_argument("--schuessler-pdf", default=DEFAULT_SCHUESSLER_PDF)
    parser.add_argument("--source-overrides", default=DEFAULT_SOURCE_OVERRIDES)
    parser.add_argument("--character-coverage-out", default=DEFAULT_CHARACTER_COVERAGE)
    parser.add_argument("--gsc-coverage-out", default=DEFAULT_GSC_COVERAGE)
    parser.add_argument("--reports-dir", default=DEFAULT_REPORTS_DIR)
    return parser


def main() -> int:
    args = build_parser().parse_args()

    entries = load_entries(Path(args.tex_entries))
    mand_rows = load_csv_records(Path(args.mand2mc))
    shengfu_rows = load_csv_records(Path(args.shengfu))
    bs_rows = load_csv_records(Path(args.bs_gsr))
    schuessler_headers = parse_schuessler_headers(
        Path(args.schuessler_pdf),
        overrides_path=Path(args.source_overrides),
        apply_overrides=True,
    )

    character_rows = build_character_coverage(entries, mand_rows, shengfu_rows, bs_rows)
    gsc_rows = build_gsc_series_coverage(entries, schuessler_headers, mand_rows, bs_rows)
    existing_series_candidates = build_existing_series_expansion_candidates(entries, mand_rows, bs_rows)
    missing_shengfu_components = build_missing_shengfu_components(shengfu_rows, entries)

    write_csv_rows(character_rows, Path(args.character_coverage_out))
    write_csv_rows(gsc_rows, Path(args.gsc_coverage_out))
    reports_dir = Path(args.reports_dir)
    spreadsheet_import.write_markdown_report(
        render_gsc_series_coverage_report(
            gsc_rows,
            corrected_source_total=len(schuessler_headers),
        ),
        reports_dir / "gsc_series_coverage.md",
    )
    spreadsheet_import.write_markdown_report(
        render_missing_gsc_report(gsc_rows),
        reports_dir / "missing_gsc_rhymes_and_series.md",
    )
    spreadsheet_import.write_markdown_report(
        render_expansion_work_queue_report(
            gsc_rows,
            existing_series_candidates,
            missing_shengfu_components,
        ),
        reports_dir / "expansion_work_queue.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
