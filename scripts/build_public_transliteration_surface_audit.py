from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_BOOK_TEX = "build/book.tex"
DEFAULT_REPORT_OUT = "reports/public_transliteration_surface_audit.md"
DEFAULT_JSON_OUT = "data/derived/public_transliteration_surface_audit.json"
TARGET_ENTRY_IDS = ["21-10", "28-01", "29-12", "29-13"]
CATEGORY_ORDER = [
    "headword_root",
    "subentry_headword_root",
    "ordinary_member_transliteration",
    "mc_display",
    "source_quotation_or_note",
    "diagnostic_or_source_field",
]
CATEGORY_LABELS = {
    "headword_root": "headword root",
    "subentry_headword_root": "subentry-headword root",
    "ordinary_member_transliteration": "ordinary member transliteration",
    "mc_display": "MC display",
    "source_quotation_or_note": "source quotation / note",
    "diagnostic_or_source_field": "diagnostic/source field",
}
SUBSCRIPT_RE = re.compile(r"[₀₁₂₃₄₅₆₇₈₉]")
ENTRY_HEADING_RE = re.compile(r"\\paragraph\{\\textoversetlarge\{(\d{2}-\d{2})\}")
SECONDARY_HEADING_RE = re.compile(r"\\paragraph\{\\textbf\{(\d{2}-\d{2})\.\}\}")
def empty_category_stats() -> dict[str, int]:
    return {"count": 0, "engma_count": 0, "subscript_count": 0}


def count_subscripts(value: str) -> int:
    return len(SUBSCRIPT_RE.findall(value))


def first_tex_comment(line: str) -> str | None:
    escaped = False
    for index, char in enumerate(line):
        if escaped:
            escaped = False
            continue
        if char == "\\":
            escaped = True
            continue
        if char == "%":
            return line[index + 1 :].strip()
    return None


def extract_large_surface(line: str) -> str | None:
    marker = r"{\large{"
    start = line.find(marker)
    if start == -1:
        return None
    content_start = start + len(marker)
    depth = 1
    index = content_start
    while index < len(line):
        char = line[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return line[content_start:index]
        index += 1
    return None


def extract_mc_surface(line: str) -> str:
    match = re.search(r"\\textit\{([^}]*)\}", line)
    if match is not None:
        return match.group(1)
    return line.strip()


def resolve_git_head(repo_root: Path) -> str:
    try:
        completed = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=repo_root,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except (FileNotFoundError, subprocess.CalledProcessError):
        return "unknown"
    return completed.stdout.strip() or "unknown"


def build_entry_surface_checks(book_text: str) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []
    for entry_id in TARGET_ENTRY_IDS:
        block_re = (
            rf"\\gsctarget\{{{re.escape(entry_id)}\}}"
            rf".*?(?=\\pilotentry\{{%|\\end\{{spacing\}})"
        )
        block_match = re.search(
            block_re,
            book_text,
            re.DOTALL,
        )
        if block_match is None:
            checks.append(
                {
                    "entry_id": entry_id,
                    "present_in_book": False,
                    "headword_surface_line": None,
                    "first_member_surface_line": None,
                }
            )
            continue

        block = block_match.group(0)
        lines = [line.rstrip() for line in block.splitlines() if line.strip()]
        heading_seen = False
        headword_line: str | None = None
        member_line: str | None = None
        for line in lines:
            stripped = line.strip()
            if ENTRY_HEADING_RE.search(stripped):
                heading_seen = True
                continue
            if r"{\large{" not in stripped:
                continue
            if headword_line is None and heading_seen:
                headword_line = stripped
                continue
            if stripped.startswith("= "):
                continue
            if member_line is None:
                member_line = stripped
                break

        checks.append(
            {
                "entry_id": entry_id,
                "present_in_book": True,
                "headword_surface_line": headword_line,
                "first_member_surface_line": member_line,
            }
        )
    return checks


def analyze_book_text(book_text: str) -> dict[str, Any]:
    category_counts = {category: empty_category_stats() for category in CATEGORY_ORDER}
    public_raw_engma_occurrences: list[dict[str, Any]] = []
    ordinary_member_subscript_occurrences: list[dict[str, Any]] = []
    suspicious_glottal_roots: list[dict[str, Any]] = []
    source_reconstruction_in_public_roots: list[dict[str, Any]] = []

    current_entry_id: str | None = None
    expecting_headword_root = False

    for line_number, line in enumerate(book_text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue

        heading_match = ENTRY_HEADING_RE.search(stripped)
        if heading_match is not None:
            current_entry_id = heading_match.group(1)
            expecting_headword_root = True
            continue

        secondary_match = SECONDARY_HEADING_RE.search(stripped)
        if secondary_match is not None:
            current_entry_id = secondary_match.group(1)
            expecting_headword_root = False
            continue

        if current_entry_id is None:
            continue

        comment = first_tex_comment(line)
        if comment:
            category_counts["diagnostic_or_source_field"]["count"] += 1
            category_counts["diagnostic_or_source_field"]["engma_count"] += comment.count("ŋ")
            category_counts["diagnostic_or_source_field"]["subscript_count"] += count_subscripts(comment)

        if r"\footnote{" in line or stripped.startswith(r"\baxtersagartnote{"):
            note_surface = stripped
            category_counts["source_quotation_or_note"]["count"] += 1
            category_counts["source_quotation_or_note"]["engma_count"] += note_surface.count("ŋ")
            category_counts["source_quotation_or_note"]["subscript_count"] += count_subscripts(note_surface)

        if stripped.startswith(r"\textit{"):
            mc_surface = extract_mc_surface(stripped)
            category_counts["mc_display"]["count"] += 1
            category_counts["mc_display"]["engma_count"] += mc_surface.count("ŋ")
            category_counts["mc_display"]["subscript_count"] += count_subscripts(mc_surface)
            continue

        large_surface = extract_large_surface(line)
        if large_surface is None:
            continue

        if stripped.startswith("= "):
            category = "subentry_headword_root"
        elif expecting_headword_root:
            category = "headword_root"
            expecting_headword_root = False
        else:
            category = "ordinary_member_transliteration"

        category_counts[category]["count"] += 1
        category_counts[category]["engma_count"] += large_surface.count("ŋ")
        category_counts[category]["subscript_count"] += count_subscripts(large_surface)

        occurrence = {
            "entry_id": current_entry_id,
            "line_number": line_number,
            "line": stripped,
            "surface": large_surface,
            "category": category,
        }
        if large_surface.count("ŋ") > 0:
            public_raw_engma_occurrences.append(occurrence)
        if category == "ordinary_member_transliteration" and count_subscripts(large_surface) > 0:
            ordinary_member_subscript_occurrences.append(occurrence)
        if "ʔ" in large_surface:
            suspicious_glottal_roots.append(occurrence)
        if "*" in large_surface:
            source_reconstruction_in_public_roots.append(occurrence)

    return {
        "category_counts": category_counts,
        "public_raw_engma_occurrences": public_raw_engma_occurrences,
        "ordinary_member_subscript_occurrences": ordinary_member_subscript_occurrences,
        "suspicious_glottal_roots": suspicious_glottal_roots,
        "source_reconstruction_in_public_roots": source_reconstruction_in_public_roots,
        "entry_surface_checks": build_entry_surface_checks(book_text),
    }


def build_payload(*, repo_root: Path, book_tex_path: Path) -> dict[str, Any]:
    book_text = book_tex_path.read_text(encoding="utf-8")
    analysis = analyze_book_text(book_text)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_commit": resolve_git_head(repo_root),
        "book_tex_path": str(book_tex_path.relative_to(repo_root)),
        "book_tex_line_count": len(book_text.splitlines()),
        "book_tex_sha256": hashlib.sha256(book_text.encode("utf-8")).hexdigest(),
        **analysis,
    }


def render_counts_row(category: str, payload: dict[str, Any]) -> str:
    counts = payload["category_counts"][category]
    return (
        f"| {CATEGORY_LABELS[category]} | {counts['count']} | "
        f"{counts['engma_count']} | {counts['subscript_count']} |"
    )


def render_occurrence_table(
    occurrences: list[dict[str, Any]],
    *,
    title: str,
    empty_message: str,
    max_rows: int = 20,
) -> list[str]:
    lines = [f"### {title}", "", "| Entry | Line | Surface |", "| --- | ---: | --- |"]
    if not occurrences:
        lines.append(f"| — | — | {empty_message} |")
        lines.append("")
        return lines

    for occurrence in occurrences[:max_rows]:
        surface = occurrence["line"].replace("|", "\\|")
        lines.append(f"| `{occurrence['entry_id']}` | {occurrence['line_number']} | `{surface}` |")
    if len(occurrences) > max_rows:
        lines.append(f"| — | — | … {len(occurrences) - max_rows} more rows omitted |")
    lines.append("")
    return lines


def render_entry_surface_check_table(payload: dict[str, Any]) -> list[str]:
    lines = [
        "### Canonical-book surface checks (`build/book.tex`)",
        "",
        "| Entry | Present | Headword surface line | First member surface line |",
        "| --- | --- | --- | --- |",
    ]
    for row in payload["entry_surface_checks"]:
        headword = (row.get("headword_surface_line") or "").replace("|", "\\|")
        member = (row.get("first_member_surface_line") or "").replace("|", "\\|")
        lines.append(
            f"| `{row['entry_id']}` | {'yes' if row['present_in_book'] else 'no'} | "
            f"`{headword}` | `{member}` |"
        )
    lines.append("")
    return lines


def render_report(payload: dict[str, Any]) -> str:
    lines: list[str] = [
        "# Public transliteration surface audit",
        "",
        "## Before",
        "",
        "1. Before commit `060d8c43`, public transliteration surfaces showed raw engma leakage (`ŋ`) in rendered roots (notably 21-10).",
        "2. Ordinary member transliteration lines could carry inherited numeric root subscripts that should be limited to headword/subentry-headword contexts.",
        "3. `28-01` rendered `ʔuy` without an explicit editorial explanation tying that surface to Schuessler/Baxter--Sagart source treatment.",
        "",
        "## After commit `060d8c43`",
        "",
        f"- Generated at (UTC): `{payload['generated_at']}`",
        f"- Source commit at audit time: `{payload['source_commit']}`",
        f"- Canonical book TeX: `{payload['book_tex_path']}`",
        f"- Canonical book TeX line count: `{payload['book_tex_line_count']}`",
        f"- Canonical book TeX SHA-256: `{payload['book_tex_sha256']}`",
        "",
        "| Context category | Count | Raw `ŋ` count | Subscript count |",
        "| --- | ---: | ---: | ---: |",
    ]
    for category in CATEGORY_ORDER:
        lines.append(render_counts_row(category, payload))
    lines.extend(
        [
            "",
            (
                "- Remaining raw engma in public roots/transliterations "
                f"(headword/subentry/member): `{len(payload['public_raw_engma_occurrences'])}`"
            ),
            (
                "- Remaining ordinary-member numeric subscripts: "
                f"`{len(payload['ordinary_member_subscript_occurrences'])}`"
            ),
            (
                "- Public-root surfaces containing reconstruction marker `*`: "
                f"`{len(payload['source_reconstruction_in_public_roots'])}`"
            ),
            "",
        ]
    )
    lines.extend(render_entry_surface_check_table(payload))
    lines.extend(
        render_occurrence_table(
            payload["public_raw_engma_occurrences"],
            title="Public roots/transliterations still containing raw `ŋ`",
            empty_message="None in current canonical book.",
        )
    )
    lines.extend(
        render_occurrence_table(
            payload["ordinary_member_subscript_occurrences"],
            title="Ordinary member transliteration lines still carrying numeric subscripts",
            empty_message="None in current canonical book.",
        )
    )
    lines.extend(
        render_occurrence_table(
            payload["source_reconstruction_in_public_roots"],
            title="Public root lines containing source reconstruction marker `*`",
            empty_message="No source reconstruction markers are printed as public roots.",
        )
    )
    lines.extend(
        render_occurrence_table(
            payload["suspicious_glottal_roots"],
            title="Suspicious glottal-root public surfaces requiring editorial review",
            empty_message="No glottal-root public surfaces were detected.",
            max_rows=25,
        )
    )
    lines.extend(
        [
            "## Remaining issues",
            "",
            (
                "1. Continue philological review for glottal-root headword families; "
                "`28-01` remains explicitly tracked as an editorially annotated case."
            ),
            (
                "2. Keep source quotations and reconstruction strings in notes/comments as evidence layers; "
                "do not normalize them into public-root policy checks."
            ),
            "3. Regenerate this audit after any canonical-book render change to keep counts and surfaces synchronized.",
            "",
            "---",
            "Generated by `scripts/build_public_transliteration_surface_audit.py`.",
            "",
        ]
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Audit public transliteration surfaces in the canonical book TeX.")
    parser.add_argument("--book-tex", default=DEFAULT_BOOK_TEX)
    parser.add_argument("--report-out", default=DEFAULT_REPORT_OUT)
    parser.add_argument("--json-out", default=DEFAULT_JSON_OUT)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    repo_root = Path(__file__).resolve().parents[1]
    book_tex_path = (repo_root / args.book_tex).resolve()
    if not book_tex_path.exists():
        raise FileNotFoundError(f"Book TeX not found: {book_tex_path}")

    payload = build_payload(repo_root=repo_root, book_tex_path=book_tex_path)

    json_out = (repo_root / args.json_out).resolve()
    report_out = (repo_root / args.report_out).resolve()
    json_out.parent.mkdir(parents=True, exist_ok=True)
    report_out.parent.mkdir(parents=True, exist_ok=True)

    json_out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report_out.write_text(render_report(payload), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
