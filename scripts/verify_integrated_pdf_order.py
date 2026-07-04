"""Verify integrated PDF entry visibility/order against integrated TeX.

This check compares the generated integrated dictionary TeX entry IDs with IDs
recoverable from the integrated PDF via `pdftotext -bbox-layout`.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

DEFAULT_TEX_PATH = "build/generated_integrated_dictionary.tex"
DEFAULT_PDF_PATH = "build/generated_integrated_dictionary.pdf"
DEFAULT_JSON_OUT = "data/derived/integrated_pdf_order_verification.json"
DEFAULT_REPORT_OUT = "reports/integrated_pdf_order_verification.md"
SECTION_01_REQUIRED_IDS = [
    "01-01",
    "01-02",
    "01-03",
    "01-04",
    "01-05",
    "01-06",
    "01-07",
    "01-09",
]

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


def parse_tex_entry_ids(tex_path: Path) -> list[str]:
    text = tex_path.read_text(encoding="utf-8")
    return collapse_consecutive_duplicates(TEX_ENTRY_ID_RE.findall(text))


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


def compare_orders(
    tex_ids: list[str],
    pdf_ids: list[str],
) -> dict[str, Any]:
    tex_set = set(tex_ids)
    pdf_set = set(pdf_ids)
    expected_subsequence = [entry_id for entry_id in tex_ids if entry_id in pdf_set]
    order_matches = pdf_ids == expected_subsequence
    tex_missing = [entry_id for entry_id in tex_ids if entry_id not in pdf_set]
    pdf_only = [entry_id for entry_id in pdf_ids if entry_id not in tex_set]

    mismatch_samples: list[dict[str, Any]] = []
    if not order_matches:
        max_len = min(len(pdf_ids), len(expected_subsequence))
        for index in range(max_len):
            observed = pdf_ids[index]
            expected = expected_subsequence[index]
            if observed != expected:
                mismatch_samples.append(
                    {
                        "index": index,
                        "observed_pdf_id": observed,
                        "expected_tex_id": expected,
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


def render_report(
    *,
    tex_path: Path,
    pdf_path: Path,
    tex_ids: list[str],
    pdf_ids: list[str],
    first_page_by_id: dict[str, int],
    per_page_rows: list[dict[str, Any]],
    comparison: dict[str, Any],
) -> str:
    section_01_present = [entry_id for entry_id in SECTION_01_REQUIRED_IDS if entry_id in set(pdf_ids)]
    section_01_missing = [entry_id for entry_id in SECTION_01_REQUIRED_IDS if entry_id not in set(pdf_ids)]
    first_page_01_01 = first_page_by_id.get("01-01")

    lines: list[str] = []
    lines.extend(
        [
            "# Integrated PDF order verification",
            "",
            f"- Integrated TeX: `{tex_path}`",
            f"- Integrated PDF: `{pdf_path}`",
            f"- TeX entry IDs: {len(tex_ids)}",
            f"- PDF-extracted entry IDs: {len(pdf_ids)}",
            f"- PDF order matches TeX visible subsequence: {comparison['pdf_order_matches_tex_visible_subsequence']}",
            f"- TeX IDs missing from PDF extraction: {len(comparison['tex_ids_missing_from_pdf_extraction'])}",
            f"- PDF-only IDs not in TeX: {len(comparison['pdf_only_ids_not_in_tex'])}",
            "",
            "## Section 01 extraction check",
            "",
            f"- Required IDs: {', '.join(f'`{entry_id}`' for entry_id in SECTION_01_REQUIRED_IDS)}",
            f"- Extracted present IDs: {', '.join(f'`{entry_id}`' for entry_id in section_01_present) if section_01_present else 'None'}",
            f"- Missing from extraction: {', '.join(f'`{entry_id}`' for entry_id in section_01_missing) if section_01_missing else 'None'}",
            f"- First page containing `01-01` by extraction: {first_page_01_01 if first_page_01_01 is not None else 'not found'}",
            "",
        ]
    )

    if section_01_missing:
        lines.extend(
            [
                "> Note: Missing IDs here indicate PDF text-extraction gaps, not automatically",
                "> rendering omissions. Confirm with page-image inspection before concluding",
                "> that a rendered entry is absent visually.",
                "",
            ]
        )

    if comparison["order_mismatch_samples"]:
        lines.extend(
            [
                "## Local order mismatch samples",
                "",
                "| Index | Observed PDF ID | Expected TeX ID |",
                "| ---: | --- | --- |",
            ]
        )
        for item in comparison["order_mismatch_samples"]:
            lines.append(
                f"| {item['index']} | `{item['observed_pdf_id']}` | `{item['expected_tex_id']}` |"
            )
        lines.append("")

    if comparison["tex_ids_missing_from_pdf_extraction"]:
        missing = comparison["tex_ids_missing_from_pdf_extraction"]
        lines.extend(
            [
                "## TeX IDs missing from PDF extraction",
                "",
                ", ".join(f"`{entry_id}`" for entry_id in missing),
                "",
            ]
        )

    lines.extend(
        [
            "## First pages with extracted IDs (preview)",
            "",
            "| Page | Extracted IDs (left-to-right column order) |",
            "| ---: | --- |",
        ]
    )
    for row in per_page_rows[:12]:
        ids = row["entry_ids_left_then_right"]
        lines.append(
            f"| {row['page_number']} | {', '.join(f'`{entry_id}`' for entry_id in ids) if ids else '—'} |"
        )
    lines.append("")

    lines.extend(
        [
            "---",
            "Generated by `scripts/verify_integrated_pdf_order.py`.",
            "",
        ]
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Verify integrated PDF ID order/visibility against integrated TeX.")
    parser.add_argument("--tex", default=DEFAULT_TEX_PATH)
    parser.add_argument("--pdf", default=DEFAULT_PDF_PATH)
    parser.add_argument("--json-out", default=DEFAULT_JSON_OUT)
    parser.add_argument("--report-out", default=DEFAULT_REPORT_OUT)
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Return non-zero if section 01 required IDs are missing from PDF extraction or order mismatch exists.",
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

    tex_ids = parse_tex_entry_ids(tex_path)
    pdf_ids, first_page_by_id, per_page_rows = parse_pdf_entry_ids(pdf_path)
    comparison = compare_orders(tex_ids, pdf_ids)

    section_01_missing = [
        entry_id for entry_id in SECTION_01_REQUIRED_IDS if entry_id not in set(pdf_ids)
    ]
    payload = {
        "tex_path": str(tex_path.relative_to(repo_root)),
        "pdf_path": str(pdf_path.relative_to(repo_root)),
        "tex_ids": tex_ids,
        "pdf_visible_ids": pdf_ids,
        "first_page_by_id": first_page_by_id,
        "per_page_rows": per_page_rows,
        "section_01_required_ids": SECTION_01_REQUIRED_IDS,
        "section_01_missing_from_pdf_extraction": section_01_missing,
        **comparison,
    }

    json_out = repo_root / args.json_out
    json_out.parent.mkdir(parents=True, exist_ok=True)
    json_out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote JSON: {json_out}")

    report_out = repo_root / args.report_out
    report_out.parent.mkdir(parents=True, exist_ok=True)
    report_out.write_text(
        render_report(
            tex_path=tex_path.relative_to(repo_root),
            pdf_path=pdf_path.relative_to(repo_root),
            tex_ids=tex_ids,
            pdf_ids=pdf_ids,
            first_page_by_id=first_page_by_id,
            per_page_rows=per_page_rows,
            comparison=comparison,
        ),
        encoding="utf-8",
    )
    print(f"Wrote report: {report_out}")

    if args.strict and (
        section_01_missing or not comparison["pdf_order_matches_tex_visible_subsequence"]
    ):
        print("ERROR: Integrated PDF verification failed strict checks.", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
