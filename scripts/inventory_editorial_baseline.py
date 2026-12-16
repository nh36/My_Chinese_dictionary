"""Freeze the effective edition and cross-check its reading-level inventory."""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from audit_retrospective_editions import extract_surface, graph_expression, without_tex_notes
from inventory_tex import parse_braced, split_latex_comment


ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = (
    "build/book.tex",
    "build/book.pdf",
    "build/book.manifest.json",
    "main.tex",
    "data/entries/integrated_series_manifest.json",
    "data/editorial/series_scholarly_review.csv",
    "data/derived/hand_source_preservation.json",
    "data/derived/public_transliteration_surface_audit.json",
)
TARGET = re.compile(r"^\\gsctarget\{(\d\d-\d\d)\}")
ITALIC = re.compile(r"(?<!\\)\\textit\s*(?=\{)")
DISPLAY_PREFIX = re.compile(r"^(?:\\item\b|\{*(?:\\large\b|\\Large\b))")
GLOSS_OPEN = re.compile(r"^\s*‘")
PLURAL_POSSESSIVE_TAIL = re.compile(r"\s+[A-Za-z]+[^‘’\\]*’(?=[ ,;.!?:]|$)")


def gloss_argument(text: str) -> tuple[str | None, int]:
    opening = GLOSS_OPEN.match(text)
    if not opening:
        return None, 0
    depth = 1
    for pos in range(opening.end(), len(text)):
        if text[pos] == "‘":
            depth += 1
        elif text[pos] == "’" and not (pos + 1 < len(text) and re.match(r"\w", text[pos + 1])):
            if depth == 1 and text[pos - 1:pos].lower() == "s" and PLURAL_POSSESSIVE_TAIL.match(text, pos + 1):
                continue
            depth -= 1
            if not depth:
                return text[opening.end():pos], pos + 1
    return None, 0


def reading_candidates(text: str):
    """Scan balanced italic arguments without inferring which graph owns them."""
    raw_lines = text.split("\n")
    visible = without_tex_notes("\n".join(split_latex_comment(line)[0] for line in raw_lines))
    series = None
    for number, (raw, line) in enumerate(zip(raw_lines, visible.split("\n"), strict=True), 1):
        code = line.strip()
        if target := TARGET.match(code):
            series = target[1]
            code = code[target.end():].lstrip()
        if code.startswith((r"\end{spacing}", r"\printbibliography", r"\section")):
            series = None
        if not series or not (first := ITALIC.search(code)):
            continue
        prefix = code[:first.start()].strip()
        if prefix and not (DISPLAY_PREFIX.match(prefix) or graph_expression(prefix)):
            continue
        end = first.start()
        while match := ITALIC.match(code, end):
            begin = match.start()
            start = match.end()
            try:
                argument, end = parse_braced(code, start)
            except ValueError:
                yield {"series": series, "line": number, "raw": raw, "disposition": "unbalanced_italic"}
                break
            italic = code[begin:end]
            gloss, length = gloss_argument(code[end:])
            end += length
            yield {
                "series": series, "line": number, "raw": raw,
                "italic_argument": argument, "gloss": gloss,
                "italic_markup": italic, "display_markup": code[begin:end],
                "position": "inline" if prefix else "leading",
            }
            end += len(separator[0]) if (separator := re.match(r"[ ,;.]+", code[end:])) else 0


def build_inventory(root: Path, effective_records: Path | None = None) -> tuple[dict, dict]:
    fingerprints = {p: sha256((root / p).read_bytes()).hexdigest() for p in ARTIFACTS}
    text = (root / "build/book.tex").read_text(encoding="utf-8")
    manifest = json.loads((root / "build/book.manifest.json").read_text(encoding="utf-8"))
    plan = json.loads((root / "data/entries/integrated_series_manifest.json").read_text(encoding="utf-8"))
    with (root / "data/editorial/series_scholarly_review.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    targets = [m[1] for line in text.splitlines() if (m := TARGET.match(line))]
    manifest_ids = [r["gsc_id"] for r in manifest["entries"] if r["kind"] == "integrated_entry"]
    ledger_active = {row["series_id"] for row in rows if row["active_document_plan"] == "yes"}
    if targets != manifest_ids or set(targets) != ledger_active or set(plan["records"]) != ledger_active:
        raise ValueError("Book, rendered manifest, plan and review ledger disagree on active series")
    if len(set(targets)) != len(targets) or len({row["series_id"] for row in rows}) != len(rows):
        raise ValueError("Duplicate series in book or historical review ledger")
    occurrences, diagnostics = extract_surface(text)
    owners = defaultdict(set)
    for entry in occurrences:
        for line, _ in entry.evidence:
            owners[line].add((entry.series, entry.line))
    candidates = list(reading_candidates(text))
    for record in candidates:
        if "disposition" not in record:
            choices = {line for series, line in owners[record["line"]] if series == record["series"]}
            if len(choices) == 1 and record["italic_argument"].strip():
                record["graph_line"] = next(iter(choices))
                record["disposition"] = "graph_line_matched"
            else:
                record["disposition"] = "requires_context_review"
    crossrefs = sorted(set(targets) - {entry.series for entry in occurrences})
    for entry in manifest["entries"]:
        if entry["gsc_id"] in crossrefs and "Retained as a Schuessler cross-reference." not in entry["rendered_latex"]:
            raise ValueError(f"No graph occurrences or explicit cross-reference for {entry['gsc_id']}")
    source = json.loads((root / "data/derived/hand_source_preservation.json").read_text(encoding="utf-8"))
    chapters = defaultdict(Counter)
    pairs = set()
    for entry in occurrences:
        stats = chapters[entry.series[:2]]
        stats["graph_occurrences"] += 1
        stats["parsed_reading_occurrences"] += len(entry.readings)
        pairs.update((entry.graphs, reading) for reading in entry.readings)
    for record in candidates:
        chapters[record["series"][:2]]["reading_display_candidates"] += 1
    summary = {
        "format_version": 1,
        "sha256": fingerprints,
        "historical_series": len(rows),
        "active_series": len(targets),
        "ordinary_tables": len(targets) - len(crossrefs),
        "active_cross_references": crossrefs,
        "inactive_series": {row["series_id"]: row["notes"] for row in rows
                            if row["active_document_plan"] != "yes"},
        "hand_source_blocks": len(source["records"]),
        "unmatched_hand_source_blocks": len(manifest["unresolved_source_blocks"]),
        "graph_occurrences": len(occurrences),
        "distinct_graph_expressions": len({entry.graphs for entry in occurrences}),
        "distinct_unicode_graphs": len({g for entry in occurrences for g in entry.graphs
                                       if not g.startswith("image:")}),
        "parsed_reading_occurrences": sum(len(entry.readings) for entry in occurrences),
        "distinct_graph_expression_reading_pairs": len(pairs),
        "reading_display_candidates": len(candidates),
        "reading_candidate_dispositions": dict(Counter(r["disposition"] for r in candidates)),
        "leading_reading_candidate_lines": len({r["line"] for r in candidates
                                               if r.get("position") == "leading"}),
        "parser_diagnostics": dict(diagnostics),
        "chapters": {chapter: dict(stats) for chapter, stats in sorted(chapters.items())},
    }
    if effective_records is not None:
        summary["effective_records_sha256"] = sha256(effective_records.read_bytes()).hexdigest()
    return summary, {
        "summary": summary,
        "graphs": [{"series": r.series, "line": r.line, "graphs": r.graphs,
                    "readings": r.readings, **r.presentation()} for r in occurrences],
        "reading_candidates": candidates,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--effective-records", type=Path)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--inventory", type=Path)
    args = parser.parse_args()
    summary, inventory = build_inventory(args.root, args.effective_records)
    for path, data in ((args.summary, summary), (args.inventory, inventory)):
        if path is not None:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
