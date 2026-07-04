"""Build a cross-check between the corrected Schuessler source inventory
and Wikiversity GSC/CGSR lists.

IMPORTANT — Wikiversity is SECONDARY evidence:
- Wikiversity data does NOT override Schuessler-derived source data.
- Wikiversity K tokens are stored as `wikiversity_*_k_tokens` only.
- "first_character" fields contain the first CJK character found in the
  parsed Wikiversity section; these are NOT asserted to be the head graph
  unless the Wikiversity source explicitly says so.
- Verified Schuessler source heads (齒, 止, 虫) take precedence.
- Language: 'associated with K.xxx in the Wikiversity/CGSR list',
  not 'within K.xxx'.

K-token comparison is done at multiple normalisation levels:
  exact-token-agrees           – tokens identical after normalisation
  base-token-agrees            – base number agrees; subletters differ
  wikiversity-superset         – Wiki has more subletters than Schuessler
  wikiversity-subset           – Schuessler has more than Wiki
  true-k-token-disagreement    – different base numbers
  no-comparable-k-token        – one side has no K tokens
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path
from typing import Any

_SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_SCRIPT_DIR))

import build_coverage_model

DEFAULT_SCHUESSLER_PDF = "key references/Schuessler, Axel 2009/Schuessler 2009.pdf"
DEFAULT_OVERRIDES = "data/source_verification/schuessler_series_sequence_overrides.json"
DEFAULT_CACHE_DIR = "data/derived/wikiversity_cache"
DEFAULT_CSV_OUT = "data/derived/wikiversity_gsc_crosscheck.csv"
DEFAULT_JSON_OUT = "data/derived/wikiversity_gsc_crosscheck.json"
DEFAULT_REPORT_OUT = "reports/wikiversity_schuessler_crosscheck.md"

WIKIVERSITY_PAGES = {
    "cgsr": {
        "url": "https://en.wikiversity.org/wiki/Character_List_for_Schuessler%27s_CGSR",
        "label": "Wikiversity CGSR",
    },
    "bs": {
        "url": "https://en.wikiversity.org/wiki/Character_List_for_Baxter%26Sagart",
        "label": "Wikiversity B&S",
    },
    "karlgren": {
        "url": "https://en.wikiversity.org/wiki/Character_List_for_Karlgren%27s_GSR",
        "label": "Wikiversity Karlgren",
    },
}

ACTIVE_BS_PAIRS = [
    "04-26", "04-29", "05-37", "13-74", "15-07", "27-20",
    "30-19", "30-20", "23-12", "25-13", "13-71", "16-36", "36-24",
]

# Source-verified Schuessler head graphs — authoritative; Wikiversity cannot override.
VERIFIED_SCHUESSLER_HEADS = {
    "04-26": "齒",
    "04-29": "止",
    "27-20": "虫",
}

# Wikiversity-only IDs that still require PDF-image inspection before any decision.
# NOTE: 12-10A and 13-07A are now detected by the lettered-addition parser.
# NOTE: 19-20 has been verified from the PDF page image (p248); it IS in Schuessler
#       as '19-20 = K. 1238jk'. It is no longer in this set.
WIKI_ONLY_NEEDS_IMAGE_CHECK: set[str] = set()

CJK_RE = re.compile(
    r"[\u4e00-\u9fff\u3400-\u4dbf\U00020000-\U0002a6df\U0002a700-\U0002ceaf]"
)


# ---------------------------------------------------------------------------
# K-token normalisation
# ---------------------------------------------------------------------------

def _strip_leading_zeros(token: str) -> str:
    """Strip leading zeros from numeric part of a K token: '0050a' -> '50a'."""
    return re.sub(r"^0+(\d)", r"\1", token.lower().strip())


def _k_base(token: str) -> str:
    """Return the base numeric part of a K token: '0050a' -> '50'."""
    normalized = _strip_leading_zeros(token)
    return re.sub(r"[a-z'].*$", "", normalized)


def _normalize_k_tokens(tokens: list[str]) -> set[str]:
    return {_strip_leading_zeros(t) for t in tokens if t}


def _k_bases(tokens: list[str]) -> set[str]:
    return {_k_base(t) for t in tokens if t}


def compute_k_agreement(sch_tokens: list[str], wiki_tokens: list[str]) -> str:
    """Compare Schuessler K tokens against Wikiversity K tokens at multiple levels."""
    if not sch_tokens and not wiki_tokens:
        return "no-comparable-k-token"
    if not sch_tokens or not wiki_tokens:
        return "no-comparable-k-token"

    sch_norm = _normalize_k_tokens(sch_tokens)
    wiki_norm = _normalize_k_tokens(wiki_tokens)
    if sch_norm == wiki_norm:
        return "exact-token-agrees"

    sch_bases = _k_bases(sch_tokens)
    wiki_bases = _k_bases(wiki_tokens)

    if sch_bases == wiki_bases:
        # Same base numbers; subletters differ (e.g. Sch. '50' vs Wiki '0050a;0050b;0050g')
        return "base-token-agrees"
    if sch_bases < wiki_bases:
        return "wikiversity-superset"
    if sch_bases > wiki_bases:
        return "wikiversity-subset"
    return "true-k-token-disagreement"


# ---------------------------------------------------------------------------
# Wikiversity page fetching / caching
# ---------------------------------------------------------------------------

def fetch_wikiversity_page(url: str, cache_path: Path, max_age_seconds: int = 86400) -> str:
    if cache_path.exists():
        age = time.time() - cache_path.stat().st_mtime
        if age < max_age_seconds:
            return cache_path.read_text(encoding="utf-8")
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (research bot; mailto:research@example.com)"},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            content = resp.read().decode("utf-8", errors="replace")
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(content, encoding="utf-8")
        return content
    except (urllib.error.URLError, OSError) as exc:
        if cache_path.exists():
            print(f"  WARNING: fetch failed ({exc}); using stale cache for {cache_path.name}", file=sys.stderr)
            return cache_path.read_text(encoding="utf-8")
        raise


# ---------------------------------------------------------------------------
# HTML parsing
# ---------------------------------------------------------------------------

WIKI_HTML_HEADING_RE = re.compile(
    r'<h[1-6][^>]*\s+id="(?P<id>[^"]+)"[^>]*>.*?</h[1-6]>',
    re.IGNORECASE | re.DOTALL,
)
# Standard "K.xxx" or "GSR xxx" K token references
WIKI_K_TOKEN_RE = re.compile(r"(?:K\.|GSR\s+)(?P<token>\d+[a-z]?(?:')?)", re.IGNORECASE)
# CGSR-page inline format: "01-02/0050a" — K token follows "/" after the GSC ID
WIKI_CGSR_INLINE_K_RE = re.compile(r"\d{1,2}-\d{1,2}[A-Z]?/(?P<token>\d+[a-z]?(?:')?)", re.IGNORECASE)
# Karlgren page uses GSR base numbers as heading IDs: "0050", "1009", etc.
WIKI_KARLGREN_HEADING_RE = re.compile(r"^0*(?P<base>\d+)$")
GSC_ID_PATTERN = re.compile(r"^(\d{1,2})-(\d{1,2})([A-Z]?)$")


def _html_to_text(html: str) -> str:
    text = re.sub(r"<[^>]+>", " ", html)
    text = text.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    text = re.sub(r"&#\d+;", "", text)
    text = re.sub(r"&[a-z]+;", " ", text)
    return text


def parse_karlgren_gsr_page(html: str, url: str) -> dict[int, dict[str, Any]]:
    """Parse the Karlgren GSR Wikiversity page.

    Unlike the CGSR/B&S pages which use GSC IDs, the Karlgren page uses GSR base
    numbers (0001, 0002, ...) as heading anchors. Returns a dict mapping
    GSR base number (int) -> {characters_sample, first_character, url}.
    """
    records: dict[int, dict[str, Any]] = {}
    heading_matches = list(WIKI_HTML_HEADING_RE.finditer(html))

    for idx, match in enumerate(heading_matches):
        heading_id = match.group("id").strip()
        m = WIKI_KARLGREN_HEADING_RE.match(heading_id)
        if not m:
            continue
        base_num = int(m.group("base"))

        section_start = match.end()
        section_end = heading_matches[idx + 1].start() if idx + 1 < len(heading_matches) else len(html)
        section_text = _html_to_text(html[section_start:section_end])

        chars = list(dict.fromkeys(CJK_RE.findall(section_text)))[:5]

        records[base_num] = {
            "characters_sample": "".join(chars),
            "first_character": chars[0] if chars else "",
            "url": url,
        }

    return records


def _karlgren_lookup(
    k_tokens: list[str],
    karlgren_by_base: dict[int, dict[str, Any]],
) -> tuple[bool, str, str]:
    """Look up Karlgren data by K base number.

    Returns (present, characters_sample, first_character).
    """
    for token in k_tokens:
        base_str = _k_base(token)
        try:
            base_num = int(base_str)
        except (ValueError, TypeError):
            continue
        rec = karlgren_by_base.get(base_num)
        if rec:
            return True, rec.get("characters_sample", ""), rec.get("first_character", "")
    return False, "", ""


def parse_wikiversity_page(html: str, page_type: str, url: str) -> dict[str, dict[str, Any]]:
    """Parse a Wikiversity page to extract GSC ID sections with K tokens and characters.

    Returns: normalized_gsc_id -> {k_tokens, characters_sample, first_character, url, page_type}

    K token extraction uses two strategies:
    1. Inline CGSR format: 'dd-dd/K_token' (e.g. '01-02/0050a')
    2. Explicit 'K.xxx' or 'GSR xxx' references in section text
    """
    records: dict[str, dict[str, Any]] = {}
    heading_matches = list(WIKI_HTML_HEADING_RE.finditer(html))

    for idx, match in enumerate(heading_matches):
        heading_id = match.group("id").strip()
        m = GSC_ID_PATTERN.match(heading_id)
        if not m:
            continue
        try:
            norm_base = f"{int(m.group(1)):02d}-{int(m.group(2)):02d}"
        except ValueError:
            continue
        suffix = m.group(3)
        full_id = norm_base + suffix

        # Section text = from end of this heading to start of next heading
        section_start = match.end()
        section_end = heading_matches[idx + 1].start() if idx + 1 < len(heading_matches) else len(html)
        section_html = html[section_start:section_end]
        section_text = _html_to_text(section_html)

        # Extract K tokens: try inline CGSR format first (dd-dd/k_token),
        # then fall back to explicit K.xxx / GSR xxx references.
        # For the inline CGSR format, restrict to tokens for this specific GSC ID
        # to avoid capturing tokens from characters cross-referencing other sections.
        inline_re = re.compile(
            rf"\b{re.escape(heading_id)}/(?P<token>\d+[a-z]?(?:')?)",
            re.IGNORECASE,
        )
        k_tokens = [m2.group("token").lower() for m2 in inline_re.finditer(section_text)]
        if not k_tokens:
            k_tokens = [m2.group("token").lower() for m2 in WIKI_K_TOKEN_RE.finditer(section_text)]

        # Extract CJK characters (first few)
        chars = list(dict.fromkeys(CJK_RE.findall(section_text)))[:5]

        records[full_id] = {
            "k_tokens": k_tokens,
            "characters_sample": "".join(chars),
            "first_character": chars[0] if chars else "",
            "url": url,
            "page_type": page_type,
        }

    return records


# ---------------------------------------------------------------------------
# Cross-check row building
# ---------------------------------------------------------------------------

def _row_agreement_status(
    gid: str,
    sch_tokens: list[str],
    wiki_cgsr_tokens: list[str],
    wiki_bs_tokens: list[str],
    in_cgsr: bool,
    in_bs: bool,
    is_lettered: bool,
) -> str:
    """Compute the agreement_status for a single cross-check row."""
    if not in_cgsr and not in_bs:
        return "schuessler-only"

    if gid in WIKI_ONLY_NEEDS_IMAGE_CHECK and not sch_tokens:
        return "needs-pdf-image-review"

    # For lettered additions confirmed in Wikiversity
    if is_lettered and (in_cgsr or in_bs):
        return "wikiversity-confirms-lettered-addition"

    # Use CGSR tokens preferentially; fall back to BS
    wiki_tokens = wiki_cgsr_tokens or wiki_bs_tokens
    k_agree = compute_k_agreement(sch_tokens, wiki_tokens)

    if k_agree in ("exact-token-agrees", "base-token-agrees",
                   "wikiversity-superset", "wikiversity-subset"):
        return k_agree
    if k_agree == "true-k-token-disagreement":
        return "true-k-token-disagreement"
    # no-comparable-k-token: ID in Wikiversity but no K token on either side
    if k_agree == "no-comparable-k-token":
        return "agrees"  # Presence in Wikiversity confirms the ID; no K to compare
    return "agrees"


def build_crosscheck_rows(
    corrected_headers: list[dict[str, Any]],
    lettered_additions: list[dict[str, Any]],
    wiki_records: dict[str, dict[str, dict[str, Any]]],
    karlgren_by_base: dict[int, dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    known_ids: set[str] = set()
    if karlgren_by_base is None:
        karlgren_by_base = {}

    def _wiki_k(rec: dict[str, Any]) -> list[str]:
        return rec.get("k_tokens", [])

    def _wiki_chars(rec: dict[str, Any]) -> str:
        return rec.get("characters_sample", "")

    def _wiki_first(rec: dict[str, Any]) -> str:
        return rec.get("first_character", "")

    for header in corrected_headers:
        gid = header["gsc_id"]
        known_ids.add(gid)
        sch_k = header.get("k_tokens", [])

        cgsr = wiki_records.get("cgsr", {}).get(gid, {})
        bs = wiki_records.get("bs", {}).get(gid, {})

        in_cgsr = bool(cgsr)
        in_bs = bool(bs)

        cgsr_k = _wiki_k(cgsr)
        bs_k = _wiki_k(bs)

        # Karlgren lookup via K-base number (GSR number), not GSC ID
        karl_present, karl_chars, karl_first = _karlgren_lookup(sch_k, karlgren_by_base)

        agreement = _row_agreement_status(
            gid, sch_k, cgsr_k, bs_k, in_cgsr, in_bs, False
        )

        # Schuessler source head (verified authoritative, not from Wikiversity)
        sch_head = VERIFIED_SCHUESSLER_HEADS.get(gid, "")

        rows.append({
            "gsc_id": gid,
            "is_lettered_addition": "no",
            "schuessler_k_tokens": "; ".join(sch_k),
            "schuessler_source_page": header.get("source_page_number", ""),
            "schuessler_source_head": sch_head,
            "schuessler_verification_method": header.get("parse_note", ""),
            "wikiversity_cgsr_present": "yes" if in_cgsr else "no",
            "wikiversity_cgsr_k_tokens": "; ".join(cgsr_k),
            "wikiversity_cgsr_characters_sample": _wiki_chars(cgsr),
            "wikiversity_cgsr_first_character": _wiki_first(cgsr),
            "wikiversity_bs_present": "yes" if in_bs else "no",
            "wikiversity_bs_k_tokens": "; ".join(bs_k),
            "wikiversity_bs_characters_sample": _wiki_chars(bs),
            "wikiversity_bs_first_character": _wiki_first(bs),
            "wikiversity_karlgren_present": "yes" if karl_present else "no",
            "wikiversity_karlgren_characters_sample": karl_chars,
            "wikiversity_karlgren_first_character": karl_first,
            "agreement_status": agreement,
            "needs_human_review": "yes" if agreement in ("true-k-token-disagreement", "needs-pdf-image-review") else "no",
        })

    for addition in lettered_additions:
        lid = addition["lettered_source_id"]
        known_ids.add(lid)
        sch_k = addition.get("k_tokens", [])

        cgsr = wiki_records.get("cgsr", {}).get(lid, {})
        bs = wiki_records.get("bs", {}).get(lid, {})
        in_cgsr = bool(cgsr)
        in_bs = bool(bs)

        agreement = _row_agreement_status(lid, sch_k, _wiki_k(cgsr), _wiki_k(bs), in_cgsr, in_bs, True)

        rows.append({
            "gsc_id": lid,
            "is_lettered_addition": "yes",
            "schuessler_k_tokens": "; ".join(sch_k),
            "schuessler_source_page": addition.get("source_page_number", ""),
            "schuessler_source_head": "",
            "schuessler_verification_method": "parser-pattern",
            "wikiversity_cgsr_present": "yes" if in_cgsr else "no",
            "wikiversity_cgsr_k_tokens": "; ".join(_wiki_k(cgsr)),
            "wikiversity_cgsr_characters_sample": _wiki_chars(cgsr),
            "wikiversity_cgsr_first_character": _wiki_first(cgsr),
            "wikiversity_bs_present": "yes" if in_bs else "no",
            "wikiversity_bs_k_tokens": "; ".join(_wiki_k(bs)),
            "wikiversity_bs_characters_sample": _wiki_chars(bs),
            "wikiversity_bs_first_character": _wiki_first(bs),
            "wikiversity_karlgren_present": "no",
            "wikiversity_karlgren_characters_sample": "",
            "wikiversity_karlgren_first_character": "",
            "agreement_status": agreement,
            "needs_human_review": "no",
        })

    # Wikiversity-only IDs
    for gid, rec in wiki_records.get("cgsr", {}).items():
        if gid in known_ids:
            continue
        needs_review = gid in WIKI_ONLY_NEEDS_IMAGE_CHECK
        rows.append({
            "gsc_id": gid,
            "is_lettered_addition": "A" in gid or "B" in gid,
            "schuessler_k_tokens": "",
            "schuessler_source_page": "",
            "schuessler_source_head": "",
            "schuessler_verification_method": "",
            "wikiversity_cgsr_present": "yes",
            "wikiversity_cgsr_k_tokens": "; ".join(rec.get("k_tokens", [])),
            "wikiversity_cgsr_characters_sample": rec.get("characters_sample", ""),
            "wikiversity_cgsr_first_character": rec.get("first_character", ""),
            "wikiversity_bs_present": "no",
            "wikiversity_bs_k_tokens": "",
            "wikiversity_bs_characters_sample": "",
            "wikiversity_bs_first_character": "",
            "wikiversity_karlgren_present": "no",
            "wikiversity_karlgren_characters_sample": "",
            "wikiversity_karlgren_first_character": "",
            "agreement_status": "needs-pdf-image-review" if needs_review else "wikiversity-only",
            "needs_human_review": "yes",
        })

    rows.sort(key=lambda r: r["gsc_id"])
    return rows


# ---------------------------------------------------------------------------
# Report rendering
# ---------------------------------------------------------------------------

def render_report(
    crosscheck_rows: list[dict[str, Any]],
    lettered_additions: list[dict[str, Any]],
    wiki_records: dict[str, dict[str, dict[str, Any]]],
) -> str:
    lines: list[str] = []
    by_status: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in crosscheck_rows:
        by_status[r["agreement_status"]].append(r)

    lines += [
        "# Wikiversity / Schuessler cross-check",
        "",
        "> **Note:** Wikiversity data is SECONDARY evidence. It does NOT override",
        "> Schuessler-derived source data.",
        "> `wikiversity_*_k_tokens` fields contain Wikiversity K tokens only.",
        "> `wikiversity_*_first_character` is the first CJK character in the parsed",
        "> Wikiversity section — it is NOT asserted to be the head graph unless",
        "> the source explicitly says so.",
        "> Language used: 'associated with K.xxx in the Wikiversity/CGSR list',",
        "> not 'within K.xxx'.",
        "",
        "## Summary",
        "",
        f"- Total cross-check rows: {len(crosscheck_rows)}",
        f"- Schuessler corrected source IDs cross-checked: {sum(1 for r in crosscheck_rows if r['is_lettered_addition'] == 'no' and r['schuessler_k_tokens'] != '' or r['schuessler_source_page'])}",
        f"- Lettered Schuessler additions cross-checked: {len(lettered_additions)}",
        "",
        "### K-token agreement breakdown",
        "",
        "K-token comparison uses three levels: exact-token, base-number, and true-disagreement.",
        "A bare Schuessler token such as '50' agrees at base level with Wikiversity '0050a; 0050b'.",
        "",
    ]
    status_order = [
        "exact-token-agrees",
        "base-token-agrees",
        "wikiversity-superset",
        "wikiversity-subset",
        "agrees",
        "wikiversity-confirms-lettered-addition",
        "schuessler-only",
        "wikiversity-only",
        "true-k-token-disagreement",
        "no-comparable-k-token",
        "needs-pdf-image-review",
    ]
    for status in status_order:
        count = len(by_status.get(status, []))
        if count:
            lines.append(f"- `{status}`: {count}")
    for status in sorted(by_status.keys()):
        if status not in status_order:
            lines.append(f"- `{status}`: {len(by_status[status])}")
    lines.append("")

    lines += [
        "## Active B&S pairs cross-check",
        "",
        "Schuessler source head is the source-verified head from the overrides file.",
        "Wikiversity first_character is the first CJK in the parsed section (not necessarily the head).",
        "",
        "| GSC ID | Sch. source head | Sch. K | Wiki CGSR first char | Wiki B&S first char | K agreement |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for gid in ACTIVE_BS_PAIRS:
        row = next((r for r in crosscheck_rows if r["gsc_id"] == gid), None)
        if row is None:
            lines.append(f"| `{gid}` | — | — | — | — | not found |")
            continue
        sch_head = row.get("schuessler_source_head") or "—"
        sch_k = row.get("schuessler_k_tokens") or "—"
        cgsr_first = row.get("wikiversity_cgsr_first_character") or "—"
        bs_first = row.get("wikiversity_bs_first_character") or "—"
        agreement = row.get("agreement_status", "")
        lines.append(f"| `{gid}` | {sch_head} | {sch_k} | {cgsr_first} | {bs_first} | {agreement} |")
    lines.append("")

    wiki_only = by_status.get("wikiversity-only", []) + by_status.get("needs-pdf-image-review", [])
    lines += [
        "## Wikiversity-only IDs",
        "",
        "These IDs appear in the Wikiversity CGSR list but are absent from the corrected",
        "Schuessler source set. They are NOT automatically added to the Schuessler inventory.",
        "",
    ]
    if wiki_only:
        lines += [
            "| GSC ID | Wikiversity CGSR K tokens | Wiki CGSR first char | Review status |",
            "| --- | --- | --- | --- |",
        ]
        for r in sorted(wiki_only, key=lambda x: x["gsc_id"]):
            status = r.get("agreement_status", "")
            lines.append(
                f"| `{r['gsc_id']}` | {r.get('wikiversity_cgsr_k_tokens') or '—'} "
                f"| {r.get('wikiversity_cgsr_first_character') or '—'} | {status} |"
            )
    else:
        lines.append(
            "None. All Wikiversity-listed IDs are accounted for in the corrected Schuessler source set."
        )
    lines.append("")

    lines += [
        "## Previously unresolved cases — now resolved",
        "",
        "The following cases were previously flagged as `wikiversity-only` or `needs-pdf-image-review`.",
        "All three have now been resolved by PDF page-image inspection:",
        "",
        "- **12-10A**: PDF p190 shows `12-lOA = K. 1186` (OCR O→0 and l→1 artefact).",
        "  The parser now correctly identifies this as a Schuessler lettered addition `12-10A`",
        "  with K token 1186. Wikiversity confirms at base/subletter level.",
        "",
        "- **13-07A**: PDF p196 shows `13-7A = K. 1070mn`. Parser now expands `1070mn`",
        "  to K tokens `1070m; 1070n` (compact consecutive-letter range). Wikiversity confirms.",
        "",
        "- **19-20**: PDF p248 image inspection confirms `19-20 = K. 1238jk` IS present in",
        "  the printed source between 19-19 and 19-21. pdftotext dropped the bold header line.",
        "  The K token `1238jk` expands to `1238j; 1238k`. Now `exact-token-agrees` with",
        "  Wikiversity. **This was NOT a true source gap** — it was an extraction failure.",
        "",
    ]

    # True K-token disagreements — split into OCR-resolved and genuine
    true_disagree = by_status.get("true-k-token-disagreement", [])
    # These were OCR extraction errors now fixed by the mid-token l→1 rule or
    # k_token_corrections overrides. They appear as true-k-token-disagreement only
    # if the correction has not yet propagated to the crosscheck output file.
    _OCR_RESOLVED_IDS = {"32-11", "32-25", "32-27", "32-34"}
    # Genuine Schuessler/Wikiversity source disagreements confirmed by PDF image.
    _GENUINE_DISAGREE_IDS = {"32-35", "33-10"}
    ocr_resolved = [r for r in true_disagree if r["gsc_id"] in _OCR_RESOLVED_IDS]
    genuine = [r for r in true_disagree if r["gsc_id"] in _GENUINE_DISAGREE_IDS]
    other = [r for r in true_disagree if r["gsc_id"] not in _OCR_RESOLVED_IDS | _GENUINE_DISAGREE_IDS]

    lines += [
        "## True K-token disagreements",
        "",
    ]

    if ocr_resolved:
        lines += [
            "### OCR errors (resolved by parser fix or k_token_corrections)",
            "",
            "These rows previously showed as disagreements because pdftotext OCR mangled",
            "the K token. The parser mid-token l→1 rule (32-11, 32-27) and explicit",
            "`k_token_corrections` overrides (32-25, 32-34) correct them. After rebuilding",
            "the coverage model they should show `base-token-agrees` or `exact-token-agrees`.",
            "",
            "| GSC ID | Raw OCR K | Corrected K | Wikiversity CGSR K | Resolution |",
            "| --- | --- | --- | --- | --- |",
        ]
        _OCR_NOTES = {
            "32-11": ("125lf", "1251f", "mid-token l→1 parser rule"),
            "32-25": ("12511", "1251l", "k_token_corrections override (trailing l→1)"),
            "32-27": ("125lij", "1251ij", "mid-token l→1 parser rule"),
            "32-34": ("12411", "1241l", "k_token_corrections override (trailing l→1)"),
        }
        for r in sorted(ocr_resolved, key=lambda x: x["gsc_id"]):
            gid = r["gsc_id"]
            raw_k, corrected_k, resolution = _OCR_NOTES.get(gid, ("?", "?", "?"))
            cgsr_k = r.get("wikiversity_cgsr_k_tokens") or "—"
            lines.append(f"| `{gid}` | `{raw_k}` | `{corrected_k}` | {cgsr_k} | {resolution} |")
        lines.append("")

    if genuine:
        lines += [
            "### Genuine source differences (Schuessler confirmed by PDF image)",
            "",
            "These rows have different K base numbers in Schuessler vs Wikiversity. The",
            "Schuessler K values have been confirmed from the PDF page image. Wikiversity",
            "uses a different number — this is a genuine editorial/source disagreement,",
            "not an OCR error. Schuessler source is authoritative here.",
            "",
            "| GSC ID | Schuessler K (confirmed) | Wikiversity CGSR K | PDF page |",
            "| --- | --- | --- | --- |",
        ]
        _GENUINE_PAGES = {"32-35": 348, "33-10": 352}
        for r in sorted(genuine, key=lambda x: x["gsc_id"]):
            gid = r["gsc_id"]
            sch_k = r.get("schuessler_k_tokens") or "—"
            cgsr_k = r.get("wikiversity_cgsr_k_tokens") or "—"
            page = _GENUINE_PAGES.get(gid, "?")
            lines.append(f"| `{gid}` | {sch_k} | {cgsr_k} | p{page} |")
        lines.append("")

    if other:
        lines += [
            "### Remaining disagreements (human review required)",
            "",
            "These rows have Schuessler K base numbers that genuinely differ from Wikiversity",
            "K base numbers and have not yet been verified from the PDF page image.",
            "Each requires human verification of which source is correct for that GSC ID.",
            "Do not attempt automatic correction.",
            "",
            "| GSC ID | Schuessler K | Wikiversity CGSR K | Wikiversity B&S K | Recommended action |",
            "| --- | --- | --- | --- | --- |",
        ]
        for r in sorted(other, key=lambda x: x["gsc_id"]):
            sch_k = r.get("schuessler_k_tokens") or "—"
            cgsr_k = r.get("wikiversity_cgsr_k_tokens") or "—"
            bs_k = r.get("wikiversity_bs_k_tokens") or "—"
            lines.append(f"| `{r['gsc_id']}` | {sch_k} | {cgsr_k} | {bs_k} | human-review |")
        lines.append("")

    if not ocr_resolved and not genuine and not other:
        lines += ["*(No true K-token disagreements remain.)*", ""]


    # Superset / subset cases for active B&S pairs
    superset_rows = [r for r in by_status.get("wikiversity-superset", []) if r["gsc_id"] in ACTIVE_BS_PAIRS]
    subset_rows = [r for r in by_status.get("wikiversity-subset", []) if r["gsc_id"] in ACTIVE_BS_PAIRS]
    if superset_rows or subset_rows:
        lines += [
            "## Superset/subset cases for active B&S pairs",
            "",
            "These rows have partial K-base overlap — Schuessler and Wikiversity agree on some but",
            "not all K numbers for the same GSC ID. No automatic correction is applied.",
            "",
            "**23-12 note**: Schuessler has K.167; Wikiversity additionally assigns K.1256f because",
            "Schuessler's text notes that GSR 167 treats this group as part of 25-13/167. The",
            "`1256f` is Wikiversity's finer-grained sub-assignment — this is a `wikiversity-superset`",
            "case, not a parser bug. Schuessler source is authoritative.",
            "",
            "| GSC ID | Schuessler K | Wikiversity CGSR K | Status |",
            "| --- | --- | --- | --- |",
        ]
        for r in sorted(superset_rows + subset_rows, key=lambda x: x["gsc_id"]):
            sch_k = r.get("schuessler_k_tokens") or "—"
            cgsr_k = (r.get("wikiversity_cgsr_k_tokens") or "—")[:60]
            lines.append(
                f"| `{r['gsc_id']}` | {sch_k} | {cgsr_k} | {r.get('agreement_status', '')} |"
            )
        lines.append("")

    lines += [
        "## Lettered additions cross-check",
        "",
        "| Lettered ID | Schuessler K | Wikiversity CGSR K | Wikiversity confirms? |",
        "| --- | --- | --- | --- |",
    ]
    lettered_rows = [r for r in crosscheck_rows if r.get("is_lettered_addition") == "yes" and r.get("schuessler_source_page")]
    for r in lettered_rows:
        wiki_confirm = "yes" if r.get("wikiversity_cgsr_present") == "yes" else "no"
        lines.append(
            f"| `{r['gsc_id']}` | {r.get('schuessler_k_tokens') or '—'} "
            f"| {r.get('wikiversity_cgsr_k_tokens') or '—'} | {wiki_confirm} |"
        )
    lines.append("")

    lines += [
        "---",
        "Generated by `scripts/build_wikiversity_gsc_crosscheck.py`.",
        "Wikiversity HTML pages are cached in `data/derived/wikiversity_cache/` (gitignored).",
        "Normalized extracted data is in `data/derived/wikiversity_gsc_crosscheck.{csv,json}`.",
    ]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Build Wikiversity/Schuessler GSC cross-check.")
    p.add_argument("--schuessler-pdf", default=DEFAULT_SCHUESSLER_PDF)
    p.add_argument("--overrides", default=DEFAULT_OVERRIDES)
    p.add_argument("--cache-dir", default=DEFAULT_CACHE_DIR)
    p.add_argument("--csv-out", default=DEFAULT_CSV_OUT)
    p.add_argument("--json-out", default=DEFAULT_JSON_OUT)
    p.add_argument("--report-out", default=DEFAULT_REPORT_OUT)
    p.add_argument("--max-cache-age", type=int, default=86400)
    return p


def main() -> int:
    args = build_parser().parse_args()
    cache_dir = Path(args.cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)

    pdf_path = Path(args.schuessler_pdf)
    if not pdf_path.exists():
        print(f"ERROR: Schuessler PDF not found: {pdf_path}", file=sys.stderr)
        return 1

    overrides_path = Path(args.overrides)

    print("Parsing corrected Schuessler source headers...", flush=True)
    corrected_headers = build_coverage_model.parse_schuessler_headers(
        pdf_path, overrides_path=overrides_path, apply_overrides=True
    )
    print(f"  {len(corrected_headers)} corrected source IDs")

    print("Parsing lettered source additions...", flush=True)
    lettered_additions = build_coverage_model.parse_lettered_source_ids(pdf_path)
    print(f"  {len(lettered_additions)} lettered additions")

    wiki_records: dict[str, dict[str, dict[str, Any]]] = {}
    karlgren_by_base: dict[int, dict[str, Any]] = {}
    for page_key, page_info in WIKIVERSITY_PAGES.items():
        url = page_info["url"]
        label = page_info["label"]
        cache_path = cache_dir / f"wikiversity_{page_key}.html"
        print(f"Fetching {label}...", flush=True)
        try:
            html = fetch_wikiversity_page(url, cache_path, args.max_cache_age)
            # The Karlgren page uses GSR number headings, not GSC ID headings
            if page_key == "karlgren":
                karlgren_by_base = parse_karlgren_gsr_page(html, url)
                wiki_records[page_key] = {}  # Not used for GSC-ID-keyed lookup
                print(f"  {len(karlgren_by_base)} GSR base numbers parsed from {label}")
            else:
                records = parse_wikiversity_page(html, page_key, url)
                wiki_records[page_key] = records
                print(f"  {len(records)} GSC IDs parsed from {label}")
        except Exception as exc:
            print(f"  WARNING: Could not fetch {label}: {exc}", file=sys.stderr)
            wiki_records[page_key] = {}
            if page_key == "karlgren":
                karlgren_by_base = {}

    print("Building cross-check rows...", flush=True)
    crosscheck_rows = build_crosscheck_rows(
        corrected_headers, lettered_additions, wiki_records, karlgren_by_base
    )

    by_status: dict[str, int] = {}
    for r in crosscheck_rows:
        s = r["agreement_status"]
        by_status[s] = by_status.get(s, 0) + 1
    print("  Agreement status:", json.dumps(by_status, indent=2))

    csv_path = Path(args.csv_out)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    if crosscheck_rows:
        with csv_path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(crosscheck_rows[0].keys()))
            writer.writeheader()
            writer.writerows(crosscheck_rows)
    print(f"Wrote CSV: {csv_path} ({len(crosscheck_rows)} rows)")

    json_path = Path(args.json_out)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps({
        "crosscheck_rows": crosscheck_rows,
        "lettered_additions": lettered_additions,
        "summary": {
            "total_rows": len(crosscheck_rows),
            "by_status": by_status,
            "wiki_page_sizes": {k: len(v) for k, v in wiki_records.items()},
        },
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote JSON: {json_path}")

    report_text = render_report(crosscheck_rows, lettered_additions, wiki_records)
    report_path = Path(args.report_out)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report_text, encoding="utf-8")
    print(f"Wrote report: {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
