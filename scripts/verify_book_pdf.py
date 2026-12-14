from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import render_curated_series


DEFAULT_TEX_PATH = "build/book.tex"
DEFAULT_PDF_PATH = "build/book.pdf"
DEFAULT_JSON_OUT = "data/derived/book_pdf_verification.json"
DEFAULT_REPORT_OUT = "reports/book_pdf_verification.md"
SECTION_01_REQUIRED_IDS = [
    "01-01",
    "01-02",
    "01-03",
    "01-04",
    "01-05",
    "01-06",
    "01-07",
    "01-08",
    "01-09",
]
INTRO_MARK = r"\markright{Introduction}"
TEX_ENTRY_ID_RE = re.compile(r"\\paragraph\{\\textoversetlarge\{(\d{2}-\d{2})\}")
ENTRY_ID_RE = re.compile(r"^\d{2}-\d{2}$")
WORD_RE = re.compile(
    r'<word xMin="([0-9.]+)" yMin="([0-9.]+)" xMax="([0-9.]+)" yMax="([0-9.]+)">([^<]+)</word>'
)
PAGE_DIM_RE = re.compile(r'width="([0-9.]+)" height="([0-9.]+)"')


def collapse_consecutive_duplicates(values: list[str]) -> list[str]:
    collapsed: list[str] = []
    for value in values:
        if not collapsed or collapsed[-1] != value:
            collapsed.append(value)
    return collapsed


def parse_tex_entry_ids(tex_text: str) -> list[str]:
    return collapse_consecutive_duplicates(TEX_ENTRY_ID_RE.findall(tex_text))


def parse_pdf_entry_ids(pdf_path: Path) -> tuple[list[str], dict[str, int], list[dict[str, Any]]]:
    bbox_text = subprocess.run(
        ["pdftotext", "-bbox-layout", str(pdf_path), "-"],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    ).stdout

    observed: list[str] = []
    first_page_by_id: dict[str, int] = {}
    per_page_rows: list[dict[str, Any]] = []

    for page_number, chunk in enumerate(bbox_text.split("<page ")[1:], start=1):
        dims = PAGE_DIM_RE.search(chunk)
        if not dims:
            continue
        width = float(dims.group(1))
        words = WORD_RE.findall(chunk)
        left_ids: list[tuple[str, float]] = []
        right_ids: list[tuple[str, float]] = []
        for x_min, y_min, x_max, y_max, word in words:
            if not ENTRY_ID_RE.fullmatch(word):
                continue
            # Entry IDs above head graphs are scriptsize; prose also cites series IDs.
            if float(y_max) - float(y_min) > 9:
                continue
            x_center = (float(x_min) + float(x_max)) / 2
            if x_center < width / 2:
                left_ids.append((word, float(y_min)))
            else:
                right_ids.append((word, float(y_min)))
        left_ids.sort(key=lambda item: item[1])
        right_ids.sort(key=lambda item: item[1])
        page_ids = [entry_id for entry_id, _ in left_ids] + [entry_id for entry_id, _ in right_ids]
        for entry_id in page_ids:
            observed.append(entry_id)
            first_page_by_id.setdefault(entry_id, page_number)
        per_page_rows.append(
            {
                "page_number": page_number,
                "entry_ids_left_then_right": page_ids,
            }
        )

    observed = collapse_consecutive_duplicates(observed)
    return observed, first_page_by_id, per_page_rows


def extract_pdf_layout_text(pdf_path: Path) -> str:
    return subprocess.run(
        ["pdftotext", "-layout", str(pdf_path), "-"],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    ).stdout


def compare_orders(tex_ids: list[str], pdf_ids: list[str]) -> dict[str, Any]:
    tex_set = set(tex_ids)
    pdf_set = set(pdf_ids)
    first_index_by_pdf_id: dict[str, int] = {}
    for index, entry_id in enumerate(pdf_ids):
        first_index_by_pdf_id.setdefault(entry_id, index)
    expected_subsequence = [entry_id for entry_id in tex_ids if entry_id in first_index_by_pdf_id]
    first_indices = [first_index_by_pdf_id[entry_id] for entry_id in expected_subsequence]
    order_matches = all(left < right for left, right in zip(first_indices, first_indices[1:]))
    tex_missing = [entry_id for entry_id in tex_ids if entry_id not in pdf_set]
    pdf_only = [entry_id for entry_id in pdf_ids if entry_id not in tex_set]

    mismatch_samples: list[dict[str, Any]] = []
    if not order_matches:
        for index in range(len(first_indices) - 1):
            if first_indices[index] >= first_indices[index + 1]:
                mismatch_samples.append(
                    {
                        "tex_left_id": expected_subsequence[index],
                        "tex_right_id": expected_subsequence[index + 1],
                        "pdf_left_index": first_indices[index],
                        "pdf_right_index": first_indices[index + 1],
                    }
                )
            if len(mismatch_samples) >= 10:
                break

    return {
        "pdf_order_matches_tex_visible_subsequence": order_matches,
        "tex_ids_missing_from_pdf_extraction": tex_missing,
        "pdf_only_ids_not_in_tex": pdf_only,
        "order_mismatch_samples": mismatch_samples,
        "expected_visible_subsequence_length": len(expected_subsequence),
    }


def sequence_contains_in_order(sequence: list[str], required: list[str]) -> tuple[bool, list[str]]:
    missing: list[str] = []
    start_index = 0
    for entry_id in required:
        try:
            next_index = sequence.index(entry_id, start_index)
        except ValueError:
            missing.append(entry_id)
            continue
        start_index = next_index + 1
    return not missing, missing


def count_tex_heading(tex_text: str, title: str) -> int:
    pattern = re.compile(r"\{\\Large\\bfseries\s+" + re.escape(title) + r"\\par\}")
    return len(pattern.findall(tex_text))


def first_exact_line_index(text: str, line_text: str) -> int:
    for index, line in enumerate(text.splitlines()):
        if line.strip() == line_text:
            return index
    return -1


def first_tex_heading_index(tex_text: str, title: str) -> int:
    pattern = re.compile(r"\{\\Large\\bfseries\s+" + re.escape(title) + r"\\par\}")
    match = pattern.search(tex_text)
    if not match:
        return -1
    return match.start()


def render_report(payload: dict[str, Any]) -> str:
    lines: list[str] = [
        "# Canonical book PDF verification",
        "",
        f"- Canonical TeX: `{payload['tex_path']}`",
        f"- Canonical PDF: `{payload['pdf_path']}`",
        f"- TeX entry IDs: {len(payload['tex_entry_ids'])}",
        f"- PDF-extracted entry IDs: {len(payload['pdf_visible_ids'])}",
        f"- PDF order matches TeX visible subsequence: {payload['pdf_order_matches_tex_visible_subsequence']}",
        "",
        "## Front matter and section framing checks",
        "",
        f"- Introduction present in TeX: {payload['introduction_present_tex']}",
        f"- Duplicate introduction blocks in TeX: {payload['duplicate_introduction_blocks_tex']}",
        f"- Introduction before dictionary in TeX: {payload['introduction_before_dictionary_tex']}",
        f"- Introduction before dictionary in PDF extraction: {payload['introduction_before_dictionary_pdf']}",
        f"- Book starts directly at dictionary in PDF extraction: {payload['book_starts_with_dictionary_pdf']}",
        f"- Semantic section heading count in TeX: {payload['semantic_section_count_tex']}",
        f"- Dictionary section heading count in TeX: {payload['dictionary_section_count_tex']}",
        f"- Bibliography command present in TeX: {payload['bibliography_present_tex']}",
        "",
        "## Section 01 order check",
        "",
        f"- Required IDs: {', '.join(f'`{entry_id}`' for entry_id in payload['section_01_required_ids'])}",
        f"- Present in TeX order: {payload['section_01_order_in_tex']}",
        f"- Present in PDF extraction order: {payload['section_01_order_in_pdf_extraction']}",
        (
            "- Missing from PDF extraction: "
            + (
                ", ".join(f"`{entry_id}`" for entry_id in payload["section_01_missing_from_pdf_extraction"])
                if payload["section_01_missing_from_pdf_extraction"]
                else "None"
            )
        ),
        "",
        "## TeX IDs missing from PDF extraction",
        "",
    ]

    missing_tex = payload["tex_ids_missing_from_pdf_extraction"]
    if missing_tex:
        lines.append(", ".join(f"`{entry_id}`" for entry_id in missing_tex))
    else:
        lines.append("None")
    lines.extend(
        [
            "",
            "## First pages with extracted entry IDs (preview)",
            "",
            "| Page | Extracted IDs (left-to-right column order) |",
            "| ---: | --- |",
        ]
    )
    for row in payload["per_page_rows"][:12]:
        ids = row["entry_ids_left_then_right"]
        lines.append(
            f"| {row['page_number']} | {', '.join(f'`{entry_id}`' for entry_id in ids) if ids else '—'} |"
        )

    lines.extend(
        [
            "",
            "---",
            "Generated by `scripts/verify_book_pdf.py`.",
            "",
        ]
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Verify the canonical book PDF (build/book.pdf).")
    parser.add_argument("--tex", default=DEFAULT_TEX_PATH)
    parser.add_argument("--pdf", default=DEFAULT_PDF_PATH)
    parser.add_argument("--json-out", default=DEFAULT_JSON_OUT)
    parser.add_argument("--report-out", default=DEFAULT_REPORT_OUT)
    parser.add_argument(
        "--allow-failures",
        action="store_true",
        help="Exit with code 0 even if required checks fail.",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if shutil.which("pdftotext") is None:
        print("ERROR: pdftotext is required.", file=sys.stderr)
        return 1

    repo_root = Path(__file__).resolve().parents[1]
    tex_path = (repo_root / args.tex).resolve()
    pdf_path = (repo_root / args.pdf).resolve()
    if not tex_path.exists():
        print(f"ERROR: TeX file not found: {tex_path}", file=sys.stderr)
        return 1
    if not pdf_path.exists():
        print(f"ERROR: PDF file not found: {pdf_path}", file=sys.stderr)
        return 1

    tex_text = tex_path.read_text(encoding="utf-8")
    pdf_text = extract_pdf_layout_text(pdf_path)
    tex_ids = parse_tex_entry_ids(tex_text)
    pdf_ids, first_page_by_id, per_page_rows = parse_pdf_entry_ids(pdf_path)
    comparison = compare_orders(tex_ids, pdf_ids)

    intro_count_tex = tex_text.count(INTRO_MARK)
    introduction_present_tex = intro_count_tex > 0
    duplicate_introduction_blocks_tex = intro_count_tex > 1
    semantic_count_tex = count_tex_heading(tex_text, render_curated_series.SEMANTIC_COMPONENTS_TITLE)
    dictionary_count_tex = count_tex_heading(tex_text, render_curated_series.DICTIONARY_SECTION_TITLE)
    bibliography_present_tex = r"\printbibliography" in tex_text

    intro_index_tex = tex_text.find(INTRO_MARK)
    dictionary_index_tex = first_tex_heading_index(tex_text, render_curated_series.DICTIONARY_SECTION_TITLE)
    introduction_before_dictionary_tex = (
        intro_index_tex != -1 and dictionary_index_tex != -1 and intro_index_tex < dictionary_index_tex
    )

    intro_index_pdf = first_exact_line_index(pdf_text, "Introduction")
    semantic_index_pdf = first_exact_line_index(pdf_text, render_curated_series.SEMANTIC_COMPONENTS_TITLE)
    dictionary_index_pdf = first_exact_line_index(pdf_text, render_curated_series.DICTIONARY_SECTION_TITLE)
    introduction_before_dictionary_pdf = (
        intro_index_pdf != -1 and dictionary_index_pdf != -1 and intro_index_pdf < dictionary_index_pdf
    )

    visible_major_sections: list[tuple[int, str]] = []
    if intro_index_pdf != -1:
        visible_major_sections.append((intro_index_pdf, "introduction"))
    if semantic_index_pdf != -1:
        visible_major_sections.append((semantic_index_pdf, "semantic"))
    if dictionary_index_pdf != -1:
        visible_major_sections.append((dictionary_index_pdf, "dictionary"))
    first_visible_major_section = (
        min(visible_major_sections, key=lambda item: item[0])[1]
        if visible_major_sections
        else "unknown"
    )
    book_starts_with_dictionary_pdf = first_visible_major_section == "dictionary"

    section_01_order_in_tex, section_01_missing_in_tex = sequence_contains_in_order(
        tex_ids,
        SECTION_01_REQUIRED_IDS,
    )
    section_01_order_in_pdf, section_01_missing_in_pdf = sequence_contains_in_order(
        pdf_ids,
        SECTION_01_REQUIRED_IDS,
    )

    payload: dict[str, Any] = {
        "tex_path": str(tex_path.relative_to(repo_root)),
        "pdf_path": str(pdf_path.relative_to(repo_root)),
        "tex_entry_ids": tex_ids,
        "pdf_visible_ids": pdf_ids,
        "first_page_by_id": first_page_by_id,
        "per_page_rows": per_page_rows,
        "section_01_required_ids": SECTION_01_REQUIRED_IDS,
        "section_01_order_in_tex": section_01_order_in_tex,
        "section_01_missing_from_tex": section_01_missing_in_tex,
        "section_01_order_in_pdf_extraction": section_01_order_in_pdf,
        "section_01_missing_from_pdf_extraction": section_01_missing_in_pdf,
        "introduction_present_tex": introduction_present_tex,
        "duplicate_introduction_blocks_tex": duplicate_introduction_blocks_tex,
        "semantic_section_count_tex": semantic_count_tex,
        "dictionary_section_count_tex": dictionary_count_tex,
        "bibliography_present_tex": bibliography_present_tex,
        "introduction_before_dictionary_tex": introduction_before_dictionary_tex,
        "introduction_before_dictionary_pdf": introduction_before_dictionary_pdf,
        "book_starts_with_dictionary_pdf": book_starts_with_dictionary_pdf,
        "first_visible_major_section_pdf": first_visible_major_section,
        **comparison,
    }

    json_out = repo_root / args.json_out
    json_out.parent.mkdir(parents=True, exist_ok=True)
    json_out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote JSON: {json_out}")

    report_out = repo_root / args.report_out
    report_out.parent.mkdir(parents=True, exist_ok=True)
    report_out.write_text(render_report(payload), encoding="utf-8")
    print(f"Wrote report: {report_out}")

    failures: list[str] = []
    if not introduction_present_tex:
        failures.append("Introduction missing from canonical book TeX.")
    if duplicate_introduction_blocks_tex:
        failures.append("Duplicate introduction blocks detected in canonical book TeX.")
    if semantic_count_tex != 1:
        failures.append(
            f"Semantic section heading count is {semantic_count_tex}; expected exactly 1 in canonical book TeX."
        )
    if dictionary_count_tex != 1:
        failures.append(
            f"Dictionary section heading count is {dictionary_count_tex}; expected exactly 1 in canonical book TeX."
        )
    if not bibliography_present_tex:
        failures.append("Bibliography command missing from canonical book TeX.")
    if not section_01_order_in_tex:
        failures.append(
            "Section 01 required IDs are missing or out of order in canonical book TeX: "
            + ", ".join(section_01_missing_in_tex)
        )
    if not section_01_order_in_pdf:
        failures.append(
            "Section 01 required IDs are missing or out of order in canonical PDF extraction: "
            + ", ".join(section_01_missing_in_pdf)
        )
    if not introduction_before_dictionary_pdf:
        failures.append("PDF extraction does not show introduction before dictionary.")
    if book_starts_with_dictionary_pdf:
        failures.append("Canonical PDF appears to start directly at dictionary content.")
    if not comparison["pdf_order_matches_tex_visible_subsequence"]:
        failures.append("PDF entry order does not match TeX visible subsequence.")

    if failures:
        print("Verification issues:", file=sys.stderr)
        for issue in failures:
            print(f"- {issue}", file=sys.stderr)
        if not args.allow_failures:
            return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
