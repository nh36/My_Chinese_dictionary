"""Build a cross-check between the corrected Schuessler source inventory
and Wikiversity GSC/CGSR lists.

This script treats Wikiversity data as SECONDARY evidence only.
Wikiversity data does NOT override Schuessler-derived source data.

Usage:
    python3 scripts/build_wikiversity_gsc_crosscheck.py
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

VERIFIED_SCHUESSLER_HEADS = {
    "04-26": "齒",
    "04-29": "止",
    "27-20": "虫",
}


def first_or_blank(values: list[str] | None) -> str:
    """Return the first value if present, else an empty string."""
    if values:
        return values[0]
    return ""


def fetch_wikiversity_page(url: str, cache_path: Path, max_age_seconds: int = 86400) -> str:
    """Fetch a Wikiversity page, using a local cache if fresh enough."""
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


WIKI_HEADING_RE = re.compile(r"={1,4}\s*(?P<id>\d{1,2}-\d{1,2}[A-Z]?)\s*={1,4}")
WIKI_HTML_HEADING_RE = re.compile(
    r"<h[1-6][^>]*\sid=\"(?P<id>\d{1,2}-\d{1,2}[A-Z]?)\"[^>]*>\s*(?P<label>\d{1,2}-\d{1,2}[A-Z]?)\s*</h[1-6]>",
    re.IGNORECASE,
)
WIKI_K_TOKEN_RE = re.compile(r"(?:K\.|GSR\s+)(?P<token>\d+[a-z]?(?:')?)", re.IGNORECASE)
CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf\U00020000-\U0002a6df\U0002a700-\U0002ceaf]")


def parse_wikiversity_page(html: str, page_type: str, url: str) -> dict[str, dict[str, Any]]:
    """Parse a Wikiversity page to extract GSC IDs, K tokens, and characters.

    Returns a dict: normalized_gsc_id -> {characters, k_tokens, url, page_type, raw_heading}
    """
    records: dict[str, dict[str, Any]] = {}

    def html_to_text(value: str) -> str:
        value = re.sub(r"<[^>]+>", " ", value)
        value = re.sub(r"&amp;", "&", value)
        value = re.sub(r"&lt;", "<", value)
        value = re.sub(r"&gt;", ">", value)
        value = re.sub(r"&#\d+;", "", value)
        value = re.sub(r"&[a-z]+;", " ", value)
        return value

    heading_matches = list(WIKI_HTML_HEADING_RE.finditer(html))
    if heading_matches:
        for idx, match in enumerate(heading_matches):
            candidate = match.group("label").strip()
            m = re.fullmatch(r"(\d{1,2}-\d{1,2})([A-Z]?)", candidate)
            if not m:
                continue
            raw_base = m.group(1)
            letter = m.group(2)
            try:
                section_str, num_str = raw_base.split("-", 1)
                norm_id = f"{int(section_str):02d}-{int(num_str):02d}"
            except (ValueError, AttributeError):
                continue
            full_id = norm_id + letter
            section_html = html[match.end(): heading_matches[idx + 1].start()] if idx + 1 < len(heading_matches) else html[match.end():]
            section_text = html_to_text(section_html)
            inline_token_re = re.compile(rf"{re.escape(full_id)}/(?P<token>\d+[a-z]?(?:')?)", re.IGNORECASE)
            k_tokens = [m2.group("token").lower() for m2 in inline_token_re.finditer(section_text)]
            if not k_tokens:
                k_tokens = [m2.group("token").lower() for m2 in WIKI_K_TOKEN_RE.finditer(section_text)]
            chars = list(dict.fromkeys(CJK_RE.findall(section_text)))
            records[full_id] = {
                "wikiversity_gsc_id": full_id,
                "k_tokens": k_tokens,
                "characters": chars,
                "url": url,
                "page_type": page_type,
                "raw_heading": candidate,
            }
        return records

    text = html_to_text(html)
    parts = WIKI_HEADING_RE.split(text)
    i = 0
    while i < len(parts):
        if i == 0:
            i += 1
            continue
        candidate = parts[i].strip()
        m = re.fullmatch(r"(\d{1,2}-\d{1,2})([A-Z]?)", candidate)
        if m and i + 1 < len(parts):
            raw_base = m.group(1)
            letter = m.group(2)
            try:
                section_str, num_str = raw_base.split("-", 1)
                norm_id = f"{int(section_str):02d}-{int(num_str):02d}"
            except (ValueError, AttributeError):
                i += 1
                continue
            full_id = norm_id + letter
            section_text = parts[i + 1] if i + 1 < len(parts) else ""
            k_tokens = [m2.group("token").lower() for m2 in WIKI_K_TOKEN_RE.finditer(section_text)]
            inline_token_re = re.compile(rf"{re.escape(full_id)}/(?P<token>\d+[a-z]?(?:')?)", re.IGNORECASE)
            if not k_tokens:
                k_tokens = [m2.group("token").lower() for m2 in inline_token_re.finditer(section_text)]
            chars = list(dict.fromkeys(CJK_RE.findall(section_text)))
            if full_id not in records:
                records[full_id] = {
                    "wikiversity_gsc_id": full_id,
                    "k_tokens": k_tokens,
                    "characters": chars,
                    "url": url,
                    "page_type": page_type,
                    "raw_heading": candidate,
                }
            i += 2
        else:
            i += 1

    return records


def build_crosscheck_rows(
    corrected_headers: list[dict[str, Any]],
    lettered_additions: list[dict[str, Any]],
    wiki_records: dict[str, dict[str, dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Build cross-check rows merging Schuessler source data with Wikiversity data."""
    rows: list[dict[str, Any]] = []

    for header in corrected_headers:
        gid = header["gsc_id"]
        cgsr_rec = wiki_records.get("cgsr", {}).get(gid, {})
        bs_rec = wiki_records.get("bs", {}).get(gid, {})

        schuessler_k = set(header.get("k_tokens", []))
        wiki_k_cgsr = set(cgsr_rec.get("k_tokens", []))
        wiki_k_bs = set(bs_rec.get("k_tokens", []))
        wiki_k_all = wiki_k_cgsr | wiki_k_bs

        in_cgsr = bool(cgsr_rec)
        in_bs = bool(bs_rec)
        in_wikiversity = in_cgsr or in_bs

        if not in_wikiversity:
            agreement_status = "schuessler-only"
        elif schuessler_k and wiki_k_all and schuessler_k != wiki_k_all:
            agreement_status = "k-token-disagreement"
        else:
            agreement_status = "agrees"

        verified_head = VERIFIED_SCHUESSLER_HEADS.get(gid, "")

        rows.append({
            "gsc_id": gid,
            "is_lettered_addition": "no",
            "schuessler_k_tokens": "; ".join(header.get("k_tokens", [])),
            "schuessler_source_page": header.get("source_page_number", ""),
            "schuessler_head_graph": verified_head,
            "wikiversity_cgsr_present": "yes" if in_cgsr else "no",
            "wikiversity_cgsr_k_tokens": "; ".join(cgsr_rec.get("k_tokens", [])),
            "wikiversity_cgsr_head_graph": first_or_blank(cgsr_rec.get("characters")) if in_cgsr else "",
            "wikiversity_bs_present": "yes" if in_bs else "no",
            "wikiversity_bs_k_tokens": "; ".join(bs_rec.get("k_tokens", [])),
            "wikiversity_bs_head_graph": first_or_blank(bs_rec.get("characters")) if in_bs else "",
            "agreement_status": agreement_status,
            "needs_human_review": "yes" if agreement_status in ("k-token-disagreement", "needs-human-review") else "no",
        })

    for addition in lettered_additions:
        lid = addition["lettered_source_id"]
        cgsr_rec = wiki_records.get("cgsr", {}).get(lid, {})
        in_cgsr = bool(cgsr_rec)

        rows.append({
            "gsc_id": lid,
            "is_lettered_addition": "yes",
            "schuessler_k_tokens": "; ".join(addition.get("k_tokens", [])),
            "schuessler_source_page": addition.get("source_page_number", ""),
            "schuessler_head_graph": "",
            "wikiversity_cgsr_present": "yes" if in_cgsr else "no",
            "wikiversity_cgsr_k_tokens": "; ".join(cgsr_rec.get("k_tokens", [])) if in_cgsr else "",
            "wikiversity_cgsr_head_graph": first_or_blank(cgsr_rec.get("characters")) if in_cgsr else "",
            "wikiversity_bs_present": "no",
            "wikiversity_bs_k_tokens": "",
            "wikiversity_bs_head_graph": "",
            "agreement_status": "wikiversity-confirms-lettered-addition" if in_cgsr else "schuessler-only",
            "needs_human_review": "no",
        })

    known_ids = {r["gsc_id"] for r in rows}
    for gid, rec in wiki_records.get("cgsr", {}).items():
        if gid not in known_ids:
            rows.append({
                "gsc_id": gid,
                "is_lettered_addition": "no",
                "schuessler_k_tokens": "",
                "schuessler_source_page": "",
                "schuessler_head_graph": "",
                "wikiversity_cgsr_present": "yes",
                "wikiversity_cgsr_k_tokens": "; ".join(rec.get("k_tokens", [])),
                "wikiversity_cgsr_head_graph": first_or_blank(rec.get("characters")),
                "wikiversity_bs_present": "no",
                "wikiversity_bs_k_tokens": "",
                "wikiversity_bs_head_graph": "",
                "agreement_status": "wikiversity-only",
                "needs_human_review": "yes",
            })

    rows.sort(key=lambda r: r["gsc_id"])
    return rows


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
        "> Schuessler-derived source data. Wikiversity K tokens are recorded as",
        "> `wikiversity_k_tokens` only and not merged into the corrected Schuessler set.",
        "> Language: 'associated with K.xxx in the Wikiversity/CGSR list'",
        "> not 'within K.xxx'.",
        "",
        "## Summary",
        "",
        f"- Total cross-check rows: {len(crosscheck_rows)}",
        f"- Lettered Schuessler additions cross-checked: {len(lettered_additions)}",
    ]
    for status, status_rows in sorted(by_status.items()):
        lines.append(f"- `{status}`: {len(status_rows)}")
    lines.append("")

    lines += [
        "## Active B&S pairs",
        "",
        "| GSC ID | Schuessler source head | Schuessler K tokens | Wikiversity CGSR head | Wikiversity B&S head | Agreement |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for gid in ACTIVE_BS_PAIRS:
        row = next((r for r in crosscheck_rows if r["gsc_id"] == gid), None)
        if row is None:
            lines.append(f"| `{gid}` | — | — | — | — | not found |")
            continue
        sch_head = row.get("schuessler_head_graph") or "—"
        sch_k = row.get("schuessler_k_tokens") or "—"
        cgsr_head = row.get("wikiversity_cgsr_head_graph") or "—"
        bs_head = row.get("wikiversity_bs_head_graph") or "—"
        agreement = row.get("agreement_status", "")
        lines.append(f"| `{gid}` | {sch_head} | {sch_k} | {cgsr_head} | {bs_head} | {agreement} |")
    lines.append("")

    wiki_only = by_status.get("wikiversity-only", [])
    lines += [
        "## Wikiversity-only IDs (potential missing Schuessler entries)",
        "",
        "These IDs appear in the Wikiversity CGSR list but are NOT in the corrected",
        "Schuessler source set. They are flagged for human review and are NOT",
        "automatically added to the project source inventory.",
        "",
    ]
    if wiki_only:
        lines += [
            "| GSC ID | Wikiversity CGSR K tokens | Wikiversity CGSR head | Review status |",
            "| --- | --- | --- | --- |",
        ]
        for r in wiki_only:
            lines.append(
                f"| `{r['gsc_id']}` | {r.get('wikiversity_cgsr_k_tokens', '—')} "
                f"| {r.get('wikiversity_cgsr_head_graph', '—')} | needs-human-review |"
            )
    else:
        lines.append("None.")
    lines.append("")

    lines += [
        "## Agreement table (sample — first 50 rows)",
        "",
        "| GSC ID | Lettered? | Sch. K tokens | Wikiv. CGSR present | Agreement |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in crosscheck_rows[:50]:
        lines.append(
            f"| `{r['gsc_id']}` | {r.get('is_lettered_addition', 'no')} "
            f"| {r.get('schuessler_k_tokens') or '—'} "
            f"| {r.get('wikiversity_cgsr_present', 'no')} "
            f"| {r.get('agreement_status', '')} |"
        )
    lines.append("")
    lines += [
        "---",
        "Generated by `scripts/build_wikiversity_gsc_crosscheck.py`.",
        "Wikiversity data is cached in `data/derived/wikiversity_cache/`.",
    ]
    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Build Wikiversity/Schuessler GSC cross-check.")
    p.add_argument("--schuessler-pdf", default=DEFAULT_SCHUESSLER_PDF)
    p.add_argument("--overrides", default=DEFAULT_OVERRIDES)
    p.add_argument("--cache-dir", default=DEFAULT_CACHE_DIR)
    p.add_argument("--csv-out", default=DEFAULT_CSV_OUT)
    p.add_argument("--json-out", default=DEFAULT_JSON_OUT)
    p.add_argument("--report-out", default=DEFAULT_REPORT_OUT)
    p.add_argument(
        "--max-cache-age",
        type=int,
        default=86400,
        help="Maximum age of cached pages in seconds (default: 86400 = 1 day)",
    )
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
    for page_key, page_info in WIKIVERSITY_PAGES.items():
        url = page_info["url"]
        label = page_info["label"]
        cache_path = cache_dir / f"wikiversity_{page_key}.html"
        print(f"Fetching {label}...", flush=True)
        try:
            html = fetch_wikiversity_page(url, cache_path, args.max_cache_age)
            records = parse_wikiversity_page(html, page_key, url)
            wiki_records[page_key] = records
            print(f"  {len(records)} GSC IDs found on {label}")
        except Exception as exc:
            print(f"  WARNING: Could not fetch {label}: {exc}", file=sys.stderr)
            wiki_records[page_key] = {}

    print("Building cross-check rows...", flush=True)
    crosscheck_rows = build_crosscheck_rows(corrected_headers, lettered_additions, wiki_records)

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
            page_key: len(recs) for page_key, recs in wiki_records.items()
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
