"""Compare the hand-authored and tracked generated editions with canonical TeX."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import tarfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path
from unicodedata import category

from inventory_tex import (
    extract_paragraph_metadata,
    parse_braced,
    split_latex_comment,
)

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = (
    "build/generated_main_sample.tex",
    "build/generated_curated_series_sample.tex",
    "build/generated_integrated_dictionary.tex",
)
ARCHIVES = ("data/entries/curation", "data/entries/integrated_series")
SERIES = r"\d{2}-\d{2}"
TARGET = re.compile(rf"^\\gsctarget\{{({SERIES})\}}")
SECONDARY = re.compile(rf"^\\item\s+\\textbf\{{Schuessler ({SERIES})\}}")
ADDITION = re.compile(rf"^% Proposed additions from imported sources for ({SERIES})\b")
GRAPH = r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002ee5f\U0002f800-\U0002fa1f\U00030000-\U000323af][\ufe00-\ufe0f\U000e0100-\U000e01ef]?"
GRAPH_TOKEN = re.compile(GRAPH)
GRAPH_EXPRESSION = re.compile(rf"(?:{GRAPH}|\s|[,，、/＝=~≈∼()（）\[\]·・:：*†?？])+")
CODEPOINT_IMAGE = re.compile(r"U\+([0-9A-Fa-f]{4,6})\.png")
READING = re.compile(r"\\textit\{([^{}]+)\}")
GLOSS_BEFORE_READING = re.compile(r"\s*‘(?:[^’]|’(?=\w))*’\s*[;,]\s*(?=\\textit\{)")
ROOT_LINE = re.compile(r"^(?:[=:]\s*)?(?:\{+(?:\\textsuperscript\{[^{}]+\}\}*)?)?\\large\{")
ROOT_PREFIX_LINE = re.compile(r"^\{+\\textsuperscript\{[^{}]+\}\}*$")
IMAGE = re.compile(r"\\includegraphics(?:\[[^]]*\])?\{([^{}]+)\}")
FOOTNOTE = re.compile(r"\\(?:footnote|baxtersagartnote)\s*\{")


def without_tex_notes(text: str) -> str:
    pieces = []
    end = 0
    while match := FOOTNOTE.search(text, end):
        try:
            _, note_end = parse_braced(text, match.end() - 1)
        except ValueError:
            break
        pieces.append(text[end:match.start()])
        pieces.append("\n" * text.count("\n", match.start(), note_end))
        end = note_end
    pieces.append(text[end:])
    return "".join(pieces)


def graph_expression(text: str) -> tuple[str, ...]:
    """Accept display syntax only, retaining explicit image identity."""
    text = re.sub(r"\\(?:huge|Large|textbf|textsuperscript)\b", "", text)
    images = tuple(f"image:{value}" for value in IMAGE.findall(text))
    text = IMAGE.sub("", text).replace("{", "").replace("}", "").strip()
    if text and not GRAPH_EXPRESSION.fullmatch(text):
        return ()
    return (*GRAPH_TOKEN.findall(text), *images)


def reading_forms(text: str) -> tuple[list[str], str]:
    """Read inline forms, including forms separated by quoted glosses."""
    text = text.replace(r"\textit{{\sil{ꞏ}}", r"\textit{・")
    forms = []
    gloss_tail = ""
    while match := READING.match(text):
        readings = [token.strip() for token in match[1].split(",")]
        if not all(
            value and any(category(char).startswith("L") for char in value)
            and all(category(char)[0] in "LM" or char in "ː'’" for char in value.removeprefix("・"))
            for value in readings
        ):
            break
        forms.extend(readings)
        text = text[match.end():].lstrip(" ,;.")
        if gloss := GLOSS_BEFORE_READING.match(text):
            gloss_tail = gloss_tail or text
            text = text[gloss.end():]
    return forms, gloss_tail or text


@dataclass
class Occurrence:
    series: str
    graphs: tuple[str, ...]
    parent_path: tuple[tuple[str, ...], ...]
    line: int
    context: str
    raw: str
    readings: list[str] = field(default_factory=list)
    roots: list[str] = field(default_factory=list)
    glosses: list[str] = field(default_factory=list)
    evidence: list[tuple[int, str]] = field(default_factory=list)

    def reading_key(self) -> tuple:
        return self.series, self.graphs, tuple(dict.fromkeys(self.readings))

    def presentation_key(self) -> tuple:
        display, _ = split_latex_comment(self.raw)
        return (
            self.reading_key(), self.parent_path, display.strip(),
            tuple(self.roots), tuple(self.glosses),
        )

    def presentation(self) -> dict:
        return {
            "parent_path": self.parent_path,
            "root_lines": self.roots,
            "reading_gloss_lines": self.glosses,
            "graph_line": self.raw,
            "surface_lines": self.evidence,
        }


def extract_surface(text: str, *, diagnostic_rows: list | None = None) -> tuple[list[Occurrence], Counter]:
    records = []
    diagnostics = Counter()
    # Removing notes before parsing prevents their graphs and italics from joining members.
    original_lines = text.split("\n")
    code_lines = [split_latex_comment(line)[0] for line in original_lines]
    visible_lines = without_tex_notes("\n".join(code_lines)).split("\n")
    series = context = ""
    stack: list[tuple[str, ...]] = []
    active = None
    secondary_depth = None
    pending_item = False

    def diagnose(kind: str) -> None:
        diagnostics[kind] += 1
        if diagnostic_rows is not None:
            diagnostic_rows.append({"kind": kind, "series": series, "line": number, "raw": raw})

    for number, (raw, code) in enumerate(zip(original_lines, visible_lines, strict=True), 1):
        code = code.strip()
        target = TARGET.match(code)
        if target:
            series, context = target[1], "edition"
            active, secondary_depth, pending_item = None, None, False
            stack.clear()
            code = code[target.end():].strip()
        if code.startswith(r"\paragraph"):
            heading = extract_paragraph_metadata(code)
            active, secondary_depth, pending_item = None, None, False
            stack.clear()
            if heading and heading["gsc_number"] and re.fullmatch(SERIES, heading["gsc_number"]):
                series, context = heading["gsc_number"], "edition"
                graphs = graph_expression(heading["head_raw"])
                if graphs:
                    active = Occurrence(series, graphs, (), number, "head", raw)
                    records.append(active)
                code = heading["heading_extra_raw"]
            else:
                series = ""
                continue
        if not series:
            continue
        addendum = ADDITION.match(raw)
        if addendum:
            context, active, pending_item = "marked_addendum", None, False
            stack.clear()
            continue
        if not code:
            continue
        if code.startswith(r"\begin{itemize}"):
            stack.append(())
            active, pending_item = None, False
            continue
        if code.startswith(r"\end{itemize}"):
            if secondary_depth == len(stack):
                secondary_depth = None
            if stack:
                stack.pop()
            active, pending_item = None, False
            continue
        if code.startswith(r"\item"):
            active, pending_item = None, False
            nested_series = SECONDARY.match(code)
            if nested_series:
                secondary_depth = len(stack)
                if stack:
                    stack[-1] = (f"series:{nested_series[1]}",)
                continue
            if secondary_depth == len(stack):
                secondary_depth = None
            code = code.removeprefix(r"\item").strip()
            if not code:
                pending_item = True
                continue
            is_item = True
        else:
            is_item, pending_item = pending_item, False
        # A graph can share the line with a root or a reading.
        prefix = re.split(r"\{?\\large\{|\\textit\{|\s+=\s+\{?\\large", code, maxsplit=1)[0].strip()
        graphs = graph_expression(prefix)
        if graphs:
            parents = stack[:-1] if is_item else stack
            active = Occurrence(series, graphs, tuple(p for p in parents if p), number, context, raw)
            records.append(active)
            if is_item and stack:
                stack[-1] = graphs
            code = code[len(prefix):].strip()
        elif is_item and stack:
            stack[-1] = ()
            diagnose("unparsed_item_lines")
        if not code:
            continue
        if ROOT_LINE.match(code) or ROOT_PREFIX_LINE.fullmatch(code) or code in {"=", ":"}:
            if active:
                active.roots.append(code)
                active.evidence.append((number, raw))
            else:
                diagnose("unassigned_root_lines")
            continue
        if code.startswith(r"\textit{"):
            forms, rest = reading_forms(code)
            if active and forms:
                active.readings.extend(forms)
                active.evidence.append((number, raw))
                if rest:
                    active.glosses.append(code)
            else:
                diagnose("unassigned_or_unparsed_reading_lines")
            continue
        # Headings and prose end the current display sequence.
        active = None
        if code.startswith((r"\subsection", r"\section", r"\end{spacing}", r"\printbibliography")):
            series = ""
    return records, diagnostics


def git(*arguments: str) -> str:
    return subprocess.check_output(["git", *arguments], cwd=ROOT, encoding="utf-8")


def edition_blobs(revision: str) -> dict[str, list[dict]]:
    output = git(
        "-c", "core.abbrev=no", "log", "--raw", "--full-index", "--no-renames",
        "--format=COMMIT %H", "--reverse", revision, "--", *EDITIONS,
    )
    versions = defaultdict(list)
    commit = ""
    for line in output.splitlines():
        if line.startswith("COMMIT "):
            commit = line.split()[1]
        elif line.startswith(":"):
            metadata, path = line.split("\t", 1)
            _, _, _, blob, status = metadata.split()
            if status != "D":
                versions[blob].append({"commit": commit, "path": path})
    return dict(versions)


def dispositions(record: Occurrence, presentations: set, readings: set, graphs: dict) -> str:
    if record.presentation_key() in presentations:
        return "matching_display"
    if record.reading_key() in readings:
        return "same_graph_and_readings_display_differs"
    places = graphs.get(record.graphs, ())
    if record.series in places:
        return "same_series_graph_reading_differs"
    if places:
        return "graph_detected_in_other_series"
    return "no_parsed_canonical_match"


def compare_archived_proposals(revision: str, canonical: list[Occurrence]) -> dict:
    proposal_keys = set()
    files = Counter()
    counts = defaultdict(Counter)
    rows = []
    current = defaultdict(set)
    for record in canonical:
        for reading in record.readings:
            current[record.series, record.graphs].add(reading)
    with subprocess.Popen(["git", "archive", revision, *ARCHIVES], cwd=ROOT, stdout=subprocess.PIPE) as archive:
        with tarfile.open(fileobj=archive.stdout, mode="r|") as members:
            for member in members:
                if not member.isfile() or not member.name.endswith(".json"):
                    continue
                directory, _, filename = member.name.rpartition("/")
                if directory not in ARCHIVES or not re.fullmatch(rf"{SERIES}\.json", filename):
                    continue
                files[directory] += 1
                packet = json.load(members.extractfile(member))
                packet = packet.get("curated_entry", packet)
                if packet is None:
                    continue
                series = Path(filename).stem
                for offset, proposal in enumerate(packet["proposed_additions"]):
                    graph = proposal["character"]
                    readings = (proposal.get("mc_resolution") or {}).get("display_forms") or []
                    key = series, (graph,)
                    proposed_readings = set(readings)
                    candidate_readings = current.get(key, set())
                    if not candidate_readings:
                        status = "no_parsed_canonical_readings_here"
                    elif not proposed_readings:
                        status = "archived_without_resolved_reading"
                    elif proposed_readings == candidate_readings:
                        status = "same_reading_set"
                    elif proposed_readings & candidate_readings:
                        status = "partially_matching_reading_sets"
                    else:
                        status = "different_reading_sets"
                    counts[directory][status] += 1
                    proposal_keys.add((series, graph, tuple(sorted(proposed_readings))))
                    rows.append({
                        "path": member.name,
                        "proposal_index": offset,
                        "series": series,
                        "graph": graph,
                        "readings": readings,
                        "canonical_readings": sorted(candidate_readings),
                        "comparison": status,
                        "render_latex": proposal.get("render_latex"),
                        "semantic_assignment": proposal.get("semantic_assignment"),
                        "hierarchy_assignment": proposal.get("hierarchy_assignment"),
                    })
        if archive.wait():
            raise RuntimeError(f"Could not read archived proposals from {revision}")
    return {
        "snapshot_files_by_directory": files,
        "comparison_counts_by_directory": dict(counts),
        "distinct_series_graph_reading_sets": len(proposal_keys),
        "proposals": rows,
    }


def build_review_queue(
    hand_rows: list[dict], proposals: list[dict], canonical: list[Occurrence],
) -> dict:
    by_graph = defaultdict(list)
    for record in canonical:
        for token in record.graphs:
            if not token.startswith("image:"):
                kind = "exact" if record.graphs == (token,) else "compound_expression"
                by_graph[token].append((kind, record))
            elif match := CODEPOINT_IMAGE.fullmatch(Path(token.removeprefix("image:")).name):
                point = int(match[1], 16)
                if point <= 0x10FFFF and GRAPH_TOKEN.fullmatch(chr(point)):
                    by_graph[chr(point)].append(("codepoint_image", record))

    def candidate(kind: str, record: Occurrence) -> dict:
        return {
            "kind": kind, "series": record.series, "line": record.line,
            "graphs": record.graphs, "readings": record.readings,
        }

    by_expression = defaultdict(list)
    for record in canonical:
        by_expression[record.series, record.graphs].append(record)
    original = []
    for row in hand_rows:
        if row["comparison"] == "matching_display":
            continue
        candidates = by_expression[row["series"], tuple(row["graphs"])]
        original.append({
            "series": row["series"], "graphs": row["graphs"], "line": row["line"],
            "readings": row["readings"], "comparison": row["comparison"],
            "canonical_candidates": [candidate("same_expression", record) for record in candidates],
        })

    archived = {}
    for row in proposals:
        if row["comparison"] == "same_reading_set":
            continue
        key = row["series"], row["graph"], tuple(sorted(set(row["readings"])))
        if key not in archived:
            series, graph, readings = key
            archived[key] = {
                "series": series, "graph": graph, "readings": readings,
                "comparison": row["comparison"], "canonical_readings": row["canonical_readings"],
                "historical_readings_retained": bool(readings) and set(readings) <= set(row["canonical_readings"]),
                "canonical_candidates": [
                    candidate(kind, record) for kind, record in by_graph[graph]
                ],
                "sources": [],
            }
        archived[key]["sources"].append({"path": row["path"], "proposal_index": row["proposal_index"]})
    return {
        "original_display_cases": original,
        "archived_proposal_cases": [archived[key] for key in sorted(archived)],
    }


def run(history: str, hand_ref: str, book: Path) -> dict:
    current_tex = book.read_text(encoding="utf-8")
    current, diagnostics = extract_surface(current_tex)
    presentations = {record.presentation_key() for record in current}
    readings = {record.reading_key() for record in current}
    current_places = defaultdict(set)
    for record in current:
        current_places[record.graphs].add(record.series)
    hand, hand_diagnostics = extract_surface(git("show", f"{hand_ref}:main.tex"))
    hand_readings = {record.reading_key() for record in hand}
    coverage = defaultdict(Counter)
    variants: dict[tuple, dict] = {}
    snapshots = []
    for blob, sources in edition_blobs(history).items():
        historical, unparsed = extract_surface(git("cat-file", "blob", blob))
        counts = Counter()
        for occurrence in historical:
            group = (
                "marked_addendum" if occurrence.context == "marked_addendum"
                else "also_in_original_hand_surface" if occurrence.reading_key() in hand_readings
                else "other_generated_surface"
            )
            counts[group] += 1
            key = group, occurrence.presentation_key()
            if key not in variants:
                variants[key] = {
                    "source_class": group,
                    "series": occurrence.series,
                    "graphs": occurrence.graphs,
                    "readings": occurrence.readings,
                    **occurrence.presentation(),
                    "comparison": dispositions(occurrence, presentations, readings, current_places),
                    "canonical_series_with_graph_expression": sorted(current_places.get(occurrence.graphs, ())),
                    "first_locator": [blob, occurrence.line],
                    "last_locator": [blob, occurrence.line],
                    "edition_occurrences": 0,
                }
            row = variants[key]
            row["last_locator"] = [blob, occurrence.line]
            row["edition_occurrences"] += 1
        snapshots.append({"blob": blob, "sources": sources, "surfaces": counts, "parser_diagnostics": unparsed})
    for row in variants.values():
        coverage[row["source_class"]][row["comparison"]] += 1
    hand_rows = []
    for record in hand:
        status = dispositions(record, presentations, readings, current_places)
        coverage["original_hand"][status] += 1
        hand_rows.append({
            "series": record.series, "graphs": record.graphs, "line": record.line,
            "readings": record.readings, "comparison": status, **record.presentation(),
        })
    archived = compare_archived_proposals(history, current)
    return {
        "history": git("rev-parse", history).strip(),
        "hand_source": f"{git('rev-parse', hand_ref).strip()}:main.tex",
        "canonical": {
            "path": str(book), "sha256": sha256(current_tex.encode("utf-8")).hexdigest(),
            "parsed_occurrences": len(current), "parsed_series": len({record.series for record in current}),
            "parser_diagnostics": diagnostics,
        },
        "hand_parser_diagnostics": hand_diagnostics,
        "comparison_counts": dict(coverage),
        "edition_snapshots": snapshots,
        "original_hand_surfaces": hand_rows,
        "historical_surface_variants": list(variants.values()),
        "archived_proposal_snapshot": archived,
        "review_queue": build_review_queue(hand_rows, archived["proposals"], current),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", default="HEAD")
    parser.add_argument("--hand-ref", default="94c2b4c62")
    parser.add_argument("--book", type=Path, default=ROOT / "build/book.tex")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--queue-out", type=Path, help="Also write only the review queue and source identifiers")
    args = parser.parse_args()
    audit = run(args.history, args.hand_ref, args.book)
    args.out.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.queue_out:
        queue = {key: audit[key] for key in ("history", "hand_source", "canonical")}
        queue.update(audit["review_queue"])
        args.queue_out.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "comparison_counts": audit["comparison_counts"],
        "archived_proposal_counts": audit["archived_proposal_snapshot"]["comparison_counts_by_directory"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
