from __future__ import annotations

import argparse
import json
import re
import shlex
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import render_curated_series
import build_integrated_series


DEFAULT_MAIN_TEX = "main.tex"
DEFAULT_SEMANTIC_JSON = "data/semantic_components/canonical_semantics.json"
DEFAULT_INTEGRATED_SERIES_DIR = "data/entries/integrated_series"
DEFAULT_BS_RENDERING_OVERRIDES = render_curated_series.DEFAULT_BS_RENDERING_OVERRIDES
DEFAULT_INTRODUCTION_SOURCE = render_curated_series.DEFAULT_INTRODUCTION_SOURCE
DEFAULT_INTRODUCTION_OUTPUT = render_curated_series.DEFAULT_INTRODUCTION_OUTPUT
DEFAULT_OUTPUT_TEX = "build/book.tex"
DEFAULT_OUTPUT_PDF = "build/book.pdf"
DEFAULT_REPORT_OUT = "reports/book_build_report.md"
DEFAULT_REFRESH_SCRIPTS = (
    "scripts/build_integrated_semantic_components.py",
    "scripts/build_integrated_series.py",
)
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
ROOT_ARTIFACT_SUFFIXES = [
    ".aux",
    ".bbl",
    ".bcf",
    ".blg",
    ".fdb_latexmk",
    ".fls",
    ".log",
    ".out",
    ".pdf",
    ".run.xml",
    ".synctex.gz",
    ".xdv",
]
TEX_ENTRY_ID_RE = re.compile(r"\\paragraph\{\\textoversetlarge\{(\d{2}-\d{2})\}")


def attach_source_provenance(
    manifest: list[dict[str, Any]], grouped: dict[str, list[dict[str, Any]]],
    inherited_decisions: dict[str, list[dict[str, Any]]] | None = None,
) -> list[dict[str, Any]]:
    """Match each sanitized source block after applying its approved reading decisions."""
    unresolved = []
    for series, blocks in grouped.items():
        for block in blocks:
            raw = sanitize_hand_entry(block.get("raw_block", ""))
            decisions = (inherited_decisions or {}).get(block['source_block_id'], [])
            if decisions:
                raw = render_curated_series.revise_inherited_readings(raw, decisions)
            matches = [entry for entry in manifest if entry["gsc_id"] == series
                       and raw and raw in entry["rendered_latex"]]
            provenance = {"source_block_id": block["source_block_id"], "source_path": "main.tex",
                          "start_line": block.get("start_line"), "head": block.get("head")}
            if decisions:
                provenance['inherited_reading_decision_ids'] = [d['id'] for d in decisions]
            if len(matches) == 1:
                matches[0].setdefault("source_blocks", []).append(provenance)
            else:
                unresolved.append({**provenance, "gsc_id": series, "matching_rendered_entries": len(matches)})
    return unresolved


def resolve_repo_path(repo_root: Path, raw_path: str) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        return path
    return (repo_root / path).resolve()


def relpath_display(repo_root: Path, path: Path) -> str:
    try:
        return str(path.relative_to(repo_root))
    except ValueError:
        return str(path)


def parse_gsc_id(gsc_id: str) -> tuple[int, int]:
    left, _, right = gsc_id.partition("-")
    return int(left), int(right)


def integrated_record_sort_key(record: dict[str, Any]) -> tuple[int, int, str]:
    schuessler = record.get("schuessler") or {}
    section = schuessler.get("rhyme_section")
    series = schuessler.get("series_number")
    record_id = str(record.get("id", ""))
    if section is not None and series is not None:
        return int(section), int(series), record_id
    try:
        left, right = parse_gsc_id(record_id)
        return left, right, record_id
    except ValueError:
        return 9999, 9999, record_id


def load_integrated_records(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    manifest_path = path.parent / "integrated_series_manifest.json"
    if path.name == "integrated_series" and manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        names = manifest["records"]
        if len(names) != len(set(names)) or any(not re.fullmatch(r"\d{2}-\d{2}", name) for name in names):
            raise ValueError(f"Invalid integrated series manifest: {manifest_path}")
        later = set(manifest.get("post_snapshot_records", ()))
        if not later <= set(names):
            raise ValueError(f"Post-snapshot records outside document plan: {manifest_path}")
        paths = [path / f"{name}.json" for name in names if name not in later]
    else:
        paths = sorted(path.glob("*.json"))
    for record_path in paths:
        record_id = record_path.stem
        if not re.fullmatch(r"\d{2}-\d{2}", record_id):
            continue
        payload = json.loads(record_path.read_text(encoding="utf-8"))
        if payload.get("id") != record_id:
            raise ValueError(f"Integrated record ID does not match filename: {record_path}")
        records.append(payload)
    records.sort(key=integrated_record_sort_key)
    return records


def build_authoritative_records(main_tex_path: Path, manifest_path: Path,
                                curation_dir: Path, pilot_source_path: Path) -> list[dict[str, Any]]:
    """Build the active document plan from declared sources, never snapshots."""
    plan = json.loads(manifest_path.read_text(encoding="utf-8"))
    names = plan["records"]
    if len(names) != len(set(names)) or any(not re.fullmatch(r"\d{2}-\d{2}", n) for n in names):
        raise ValueError(f"Invalid document plan: {manifest_path}")
    curated_ids = set(plan["curated_records"])
    if not curated_ids <= set(names):
        raise ValueError(f"Curated records outside document plan: {manifest_path}")
    current_entries = build_integrated_series.extract_tex_entries.extract_entries(
        main_tex_path.read_text(encoding="utf-8"), source_path="main.tex")["entries"]
    current = build_integrated_series.group_source_entries(current_entries, "main.tex")
    pilot_identity = Path(build_integrated_series.DEFAULT_PILOT_SOURCE)
    pilot = build_integrated_series.load_pilot_entries(pilot_source_path, str(pilot_identity))
    result = []
    for entry_id in names:
        cs, ps = current.get(entry_id, []), pilot.get(entry_id, [])
        curated = None
        if entry_id in curated_ids:
            path = curation_dir / f"{entry_id}.json"
            curated = json.loads(path.read_text(encoding="utf-8"))
            if curated.get("id") != entry_id:
                raise ValueError(f"Curation ID does not match document plan: {path}")
            hand_entries = cs or ps
            if curated.get("packet_kind") == "existing_addendum" and hand_entries:
                curated["tex_entry"] = hand_entries[-1]
        record = build_integrated_series.build_record(
            entry_id, (cs or [None])[-1], (ps or [None])[-1], curated, pilot_identity)
        # A build timestamp is not scholarly content and makes otherwise
        # identical effective records depend on when the command was run.
        record.pop("generated_at", None)
        for provenance in record["provenance"]:
            if provenance.get("source") == "current_curation":
                provenance["source_path"] = f"data/entries/canonical_curation/{entry_id}.json"
        if record["render_mode"] == "unresolved":
            raise ValueError(f"Active series {entry_id} has no authoritative source")
        record["current_source_blocks"], record["pilot_source_blocks"] = cs, ps
        record["additional_hand_entries"] = cs[:-1]
        if len(cs) > 1:
            record["conflicts"].append({"kind": "multiple_current_source_blocks",
                                        "source_block_ids": [x["source_block_id"] for x in cs]})
        if len(ps) > 1:
            record["conflicts"].append({"kind": "multiple_pilot_source_blocks",
                                        "source_block_ids": [x["source_block_id"] for x in ps]})
        result.append(record)
    result.sort(key=integrated_record_sort_key)
    return result


def find_decision_candidate(candidates: list[dict[str, Any]], target: dict[str, Any], path: Path) -> dict[str, Any]:
    """Resolve a decision by source evidence, never by a mutable array position."""
    anchor = target['source_anchor']
    field, row = anchor['source_field'], str(anchor['source_row_number'])
    matches = [candidate for candidate in candidates if any(
        str(evidence.get('source_row_number')) == row
        for evidence in candidate.get(field, [])
    )]
    expected = target.get('character', target.get('source_graph'))
    if len(matches) != 1 or matches[0].get('character') != expected:
        raise ValueError(f'Scoped decision target changed or is ambiguous: {path}: {anchor}')
    return matches[0]


def apply_approved_curation(records: list[dict[str, Any]], curation_dir: Path) -> None:
    """Apply scoped decisions to the declared canonical curation records.

    Each decision checks its target and prior value; unexpected changes fail
    rather than silently overriding unrelated scholarly content.
    """
    for record in records:
        path = curation_dir / (str(record['id']) + '.json')
        if not path.is_file():
            continue
        entry = json.loads(path.read_text(encoding='utf-8'))
        if entry.get('id') != record['id']:
            raise ValueError(f'Curation identifier mismatch: {path}')
        if entry.get('canonical_editorial_approval'):
            raise ValueError(f'Whole-record approval requires migration to scoped decisions: {path}')
        effective = record.get('curated_entry')
        if not effective:
            continue
        decisions = [d for d in entry.get('inherited_reading_decisions', []) if d.get('status') == 'approved']
        if decisions:
            source = (record.get('preferred_hand_entry') or {}).get('source_block_id')
            additional = {block['source_block_id'] for block in record.get('additional_hand_entries', [])}
            if any(not d['source_block_id'] or
                   (d['source_block_id'] not in additional and d['source_block_id'] != source)
                   for d in decisions):
                raise ValueError(f'Inherited reading decision has a changed source block: {path}')
            effective['inherited_reading_decisions'] = [d for d in decisions if d['source_block_id'] == source]
            record['additional_hand_reading_decisions'] = defaultdict(list)
            for decision in decisions:
                if decision['source_block_id'] in additional:
                    record['additional_hand_reading_decisions'][decision['source_block_id']].append(decision)
        for decision in entry.get('canonical_scoped_decisions', []):
            if decision.get('status') != 'approved':
                continue
            target = decision['target']
            if target['kind'] == 'series_root':
                obj = effective['resolved_series_root']
            elif target['kind'] in ('candidate', 'candidate_node_root'):
                obj = find_decision_candidate(effective['proposed_additions'], target, path)
                if target['kind'] == 'candidate_node_root':
                    obj = obj['resolved_node_root']
            else:
                raise ValueError(f'Unsupported scoped decision target: {path}')
            for field, change in decision['fields'].items():
                current = obj.get(field)
                if current != change['before'] and current != change['after']:
                    raise ValueError(f'Scoped decision field changed: {path}: {field}')
                if field == 'transliteration_latex' and 'render_latex' not in decision['fields']:
                    # The whole rendered candidate is a derived representation,
                    # not a second independently approved scholarly decision.
                    rendered = obj.get('render_latex')
                    if rendered and current != change['after']:
                        if rendered.count(change['before']) != 1:
                            raise ValueError(f'Scoped decision rendering changed: {path}: {field}')
                        obj['render_latex'] = rendered.replace(change['before'], change['after'], 1)
                    elif rendered and rendered.count(change['after']) != 1:
                        raise ValueError(f'Scoped decision rendering changed: {path}: {field}')
                obj[field] = change['after']
        note = entry.get('published_series_note')
        if note and note.get('status') == 'published':
            effective['published_series_note'] = note
        commentary = entry.get('published_series_commentary')
        if commentary and commentary.get('status') == 'published':
            effective['published_series_commentary'] = commentary
        for decision in entry.get('canonical_graph_decisions', []):
            if decision.get('status') != 'approved':
                continue
            target = decision['target']
            candidates = effective.get('proposed_additions', [])
            candidate = find_decision_candidate(candidates, target, path)
            old_graph, new_graph = target['source_graph'], decision['graph']
            candidate['source_graph'] = old_graph
            candidate['graph_identity_decision'] = decision
            candidate['character'] = new_graph
            if decision.get('exclude_source_semantic_assignment'):
                if (candidate.get('semantic_assignment') or {}).get('semantic_component') != decision['source_semantic_component']:
                    raise ValueError(f"Graph decision semantic evidence changed: {path}")
                candidate['source_semantic_assignment'] = candidate.get('semantic_assignment')
                candidate['semantic_assignment'] = None
                for field in ('transliteration_latex', 'render_latex'):
                    value = candidate.get(field)
                    if value:
                        fragment = decision['source_semantic_render_fragment']
                        if value.count(fragment) != 1:
                            raise ValueError(f'Graph decision semantic rendering changed: {path}: {field}')
                        candidate[field] = value.replace(fragment, '', 1)
            if candidate.get('render_latex', '').startswith(old_graph):
                candidate['render_latex'] = new_graph + candidate['render_latex'][len(old_graph):]
            for child in candidates:
                assignment = child.get('hierarchy_assignment') or {}
                if assignment.get('parent_character') == old_graph:
                    assignment['parent_character'] = new_graph
            root = effective.get('resolved_series_root') or {}
            if root.get('character') == old_graph:
                root['character'] = new_graph
        for decision in entry.get('canonical_reading_decisions', []):
            if decision.get('status') != 'approved':
                continue
            target = decision['target']
            candidates = effective.get('proposed_additions', [])
            candidate = find_decision_candidate(candidates, target, path)
            forms = candidate['mc_resolution']['display_forms']
            for before, after in decision.get('replace_display_forms', {}).items():
                rendered = candidate.get('render_latex')
                old_fragment = rf'\textit{{{before}}}'
                new_fragment = rf'\textit{{{after}}}'
                if forms.count(before) != 1 or after in forms:
                    raise ValueError(f'Scoped reading decision prior form changed: {path}: {before}')
                if rendered:
                    if rendered.count(old_fragment) != 1 or new_fragment in rendered:
                        raise ValueError(f'Scoped reading decision rendering changed: {path}: {before}')
                    candidate['render_latex'] = rendered.replace(old_fragment, new_fragment, 1)
                forms[forms.index(before)] = after
            for form in decision.get('add_display_forms', []):
                if form not in forms:
                    forms.append(form)
                additions = candidate.setdefault('approved_added_readings', [])
                if form not in additions:
                    additions.append(form)
        for gloss in entry.get('canonical_reading_glosses', []):
            if gloss.get('status') != 'approved':
                continue
            candidate = find_decision_candidate(effective.get('proposed_additions', []), gloss['target'], path)
            if gloss['reading'] not in candidate.get('mc_resolution', {}).get('display_forms', []):
                raise ValueError(f"Gloss reading is absent from candidate: {path}: {gloss['reading']}")
            glosses = candidate.setdefault('reading_glosses', [])
            if not any(item['id'] == gloss['id'] for item in glosses):
                glosses.append(gloss)


def apply_effective_editorial_state(records: list[dict[str, Any]], curation_dir: Path) -> None:
    """Apply approved decisions and number the document actually rendered."""
    apply_approved_curation(records, curation_dir)
    # Imported here to avoid a module cycle: the numbering module shares our plan.
    import number_phonetic_transcriptions
    entries = [record['curated_entry'] for record in records if record.get('curated_entry')]
    number_phonetic_transcriptions.apply_numbering(
        entries, records, preserve_candidate_rendering=True
    )


def group_records_by_rhyme_section(records: list[dict[str, Any]]) -> list[tuple[int, list[dict[str, Any]]]]:
    grouped: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        record_id = str(record.get("id", ""))
        schuessler = record.get("schuessler") or {}
        section = schuessler.get("rhyme_section")
        if section is None:
            section, _ = parse_gsc_id(record_id)
        grouped[int(section)].append(record)
    return [(section, sorted(group, key=integrated_record_sort_key)) for section, group in sorted(grouped.items())]


def cleanup_root_artifacts(repo_root: Path, stem: str) -> None:
    for suffix in ROOT_ARTIFACT_SUFFIXES:
        path = repo_root / f"{stem}{suffix}"
        if path.exists():
            path.unlink()


def sanitize_hand_entry(raw_block: str) -> str:
    filtered = render_curated_series.strip_column_context_lines(raw_block)
    lines: list[str] = []
    for line in filtered.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped in {r"\begin{document}", r"\end{document}"}:
            continue
        lines.append(line.rstrip())
    return "\n".join(lines).rstrip()


def ensure_gsc_target(entry_id: str, rendered_entry: str) -> str:
    target = rf"\gsctarget{{{entry_id}}}"
    body = rendered_entry.rstrip()
    if target in body:
        return body
    return target + "\n" + body


def render_policy_stub(record: dict[str, Any], policy_note: str) -> str:
    entry_id = str(record.get("id", "unknown"))
    heading = rf"\paragraph{{\textoversetlarge{{{entry_id}}}{{\textbf{{{entry_id}.}}}}}}"
    return ensure_gsc_target(
        entry_id,
        "\n".join(
            [
                heading,
                rf"\textit{{{policy_note}}}",
            ]
        ),
    )


def render_integrated_record(
    record: dict[str, Any],
    *,
    bs_rendering_plan: dict[str, Any],
    curated_entry_by_id: dict[str, dict[str, Any]],
) -> str:
    entry_id = str(record.get("id", ""))
    render_mode = str(record.get("render_mode") or "").strip()
    curated_entry = record.get("curated_entry")
    hand_entry = record.get("preferred_hand_entry") or record.get("pilot_entry")

    if render_mode in {"hand_with_generated_additions", "generated_missing_series"}:
        if isinstance(curated_entry, dict):
            rendered = render_curated_series.render_curated_entry(
                curated_entry,
                bs_rendering_plan=bs_rendering_plan,
                entry_by_id=curated_entry_by_id,
            )
            return ensure_gsc_target(entry_id, rendered)
        if isinstance(hand_entry, dict) and isinstance(hand_entry.get("raw_block"), str):
            return ensure_gsc_target(entry_id, sanitize_hand_entry(str(hand_entry["raw_block"])))
        return render_policy_stub(
            record,
            "Integrated record has no renderable curated or hand entry. Manual review required.",
        )

    if render_mode == "hand_only":
        if isinstance(hand_entry, dict) and isinstance(hand_entry.get("raw_block"), str):
            return ensure_gsc_target(entry_id, sanitize_hand_entry(str(hand_entry["raw_block"])))
        return render_policy_stub(
            record,
            "Hand-only mode has no hand raw block. Manual review required.",
        )

    if render_mode == "cross_reference_only_unrendered":
        return render_policy_stub(
            record,
            "Source cross-reference-only record. Kept as an editorial stub in the canonical book.",
        )

    if render_mode == "no_k_source_id_unrendered":
        return render_policy_stub(
            record,
            "No-K source record. Kept as an editorial stub pending explicit editorial decision.",
        )

    return render_policy_stub(
        record,
        f"Render mode `{render_mode or 'missing'}` is unresolved. Manual review required.",
    )


def heading_entry_hint(record: dict[str, Any]) -> dict[str, Any]:
    hint: dict[str, Any] = {"id": record.get("id", "")}
    if isinstance(record.get("schuessler"), dict):
        hint["schuessler"] = record["schuessler"]
    return hint


def build_canonical_rendering_plan(
    curated_entries: list[dict[str, Any]], overrides_path: Path
) -> dict[str, Any]:
    overrides = render_curated_series.load_baxter_sagart_rendering_overrides(overrides_path)
    overrides["merges"] = [
        merge for merge in overrides["merges"] if not merge.get("canonical_exclusion_reason")
    ]
    return render_curated_series.build_baxter_sagart_rendering_plan(curated_entries, overrides)


def render_book_document(
    records: list[dict[str, Any]],
    *,
    main_tex_path: Path,
    semantic_data: dict[str, Any],
    introduction_source_path: Path,
    introduction_output_path: Path,
    bs_rendering_overrides_path: Path,
    rendered_manifest: list[dict[str, Any]] | None = None,
) -> str:
    curated_entries = [
        entry
        for entry in (record.get("curated_entry") for record in records)
        if isinstance(entry, dict) and str(entry.get("id", "")).strip()
    ]
    curated_entry_by_id = {entry["id"]: entry for entry in curated_entries}
    bs_plan = build_canonical_rendering_plan(curated_entries, bs_rendering_overrides_path)

    body: list[str] = [
        r"\begin{document}",
        r"% GENERATED FILE - DO NOT EDIT BY HAND.",
    ]
    body.extend(render_curated_series.COLUMN_GUARDRAIL_MACROS)
    body.append("")
    body.extend(render_curated_series.render_running_header_setup())
    body.extend(render_curated_series.render_title_page())
    body.extend(render_curated_series.render_introduction(introduction_source_path, introduction_output_path))
    body.extend(
        render_curated_series.render_centered_section_heading(
            render_curated_series.SEMANTIC_COMPONENTS_TITLE,
            mark_text=render_curated_series.SEMANTIC_COMPONENTS_TITLE,
        )
    )
    body.extend(render_curated_series.render_semantic_section(semantic_data))
    body.extend(
        render_curated_series.render_centered_section_heading(
            render_curated_series.DICTIONARY_SECTION_TITLE,
            mark_text=render_curated_series.DICTIONARY_SECTION_TITLE,
        )
    )

    for section, section_records in group_records_by_rhyme_section(records):
        heading = render_curated_series.format_rhyme_section_heading(
            section,
            [heading_entry_hint(record) for record in section_records],
        )
        body.extend(render_curated_series.render_right_hand_page_break())
        body.extend(render_curated_series.render_centered_section_heading(heading, mark_text=heading))
        body.extend(
            [
                r"\begin{multicols*}{2}",
                r"\raggedcolumns",
                r"\begin{spacing}{0.7}",
            ]
        )
        for record in section_records:
            rendered_entry = render_integrated_record(
                record,
                bs_rendering_plan=bs_plan,
                curated_entry_by_id=curated_entry_by_id,
            )
            # Keep all source blocks inside the target's series boundary.
            # Coverage consumers use these boundaries to attribute entries.
            target = rf"\gsctarget{{{record['id']}}}"
            if record.get("additional_hand_entries"):
                if not rendered_entry.startswith(target):
                    raise ValueError(f"Missing series target for {record['id']}")
                body.append(target)
                rendered_entry = rendered_entry[len(target):].lstrip("\n")
            for block in record.get("additional_hand_entries", []):
                raw_block = block.get("raw_block")
                if not isinstance(raw_block, str) or not raw_block.strip():
                    raise ValueError(f"Missing raw source for {block.get('source_block_id')}")
                rendered_block = sanitize_hand_entry(raw_block)
                decisions = record.get("additional_hand_reading_decisions", {}).get(block.get("source_block_id"), [])
                if decisions:
                    rendered_block = render_curated_series.revise_inherited_readings(rendered_block, decisions)
                body.append(render_curated_series.wrap_entry_guardrail(rendered_block))
                body.append("")
                if rendered_manifest is not None:
                    rendered_manifest.append({"gsc_id": record["id"], "kind": "additional_hand_source_block",
                                              "source_block_id": block.get("source_block_id"),
                                              "head": block.get("head"), "source_line": block.get("start_line"),
                                              "rendered_latex": rendered_block})
            body.append(render_curated_series.wrap_entry_guardrail(rendered_entry))
            if rendered_manifest is not None:
                rendered_manifest.append({"gsc_id": record["id"], "kind": "integrated_entry",
                                          "render_mode": record.get("render_mode"),
                                          "rendered_latex": rendered_entry})
            body.append("")
        body.extend(
            [
                r"\end{spacing}",
                r"\end{multicols*}",
                "",
            ]
        )

    body.extend(render_curated_series.render_bibliography())
    body.append(r"\end{document}")
    preamble = render_curated_series.extract_preamble(main_tex_path)
    preamble += (
        r"\setCJKfallbackfamilyfont{\CJKrmdefault}{HanaMinB}" "\n"
        r"\xeCJKsetup{AutoFallBack=true}" "\n"
    )
    return preamble + "\n".join(body) + "\n"


def count_heading_occurrences(tex_text: str, title: str) -> int:
    pattern = re.compile(r"\{\\Large\\bfseries\s+" + re.escape(title) + r"\\par\}")
    return len(pattern.findall(tex_text))


def section_01_order_in_tex(tex_text: str) -> tuple[bool, list[str]]:
    positions: list[int] = []
    missing: list[str] = []
    for entry_id in SECTION_01_REQUIRED_IDS:
        marker = rf"\paragraph{{\textoversetlarge{{{entry_id}}}"
        index = tex_text.find(marker)
        if index == -1:
            missing.append(entry_id)
        positions.append(index)
    if missing:
        return False, missing
    for left, right in zip(positions, positions[1:]):
        if left >= right:
            return False, []
    return True, []


def render_book_build_report(
    *,
    repo_root: Path,
    tex_path: Path,
    pdf_path: Path,
    records: list[dict[str, Any]],
    commands_run: list[str],
) -> str:
    tex_text = tex_path.read_text(encoding="utf-8")
    intro_present = r"\markright{Introduction}" in tex_text
    semantic_count = count_heading_occurrences(tex_text, render_curated_series.SEMANTIC_COMPONENTS_TITLE)
    dictionary_count = count_heading_occurrences(tex_text, render_curated_series.DICTIONARY_SECTION_TITLE)
    bibliography_present = r"\printbibliography" in tex_text
    section_01_ok, section_01_missing = section_01_order_in_tex(tex_text)
    tex_entry_count = len(TEX_ENTRY_ID_RE.findall(tex_text))
    pdf_exists = pdf_path.exists()

    lines: list[str] = [
        "# Canonical book build report",
        "",
        f"- Canonical TeX path: `{relpath_display(repo_root, tex_path)}`",
        f"- Canonical PDF path: `{relpath_display(repo_root, pdf_path)}`",
        f"- Canonical PDF exists: {'yes' if pdf_exists else 'no'}",
        "",
        "## Build commands run",
        "",
    ]
    for command in commands_run:
        lines.append(f"- `{command}`")
    if not commands_run:
        lines.append("- (none recorded)")
    lines.extend(
        [
            "",
            "## Content checks",
            "",
            f"- Introduction present: {'yes' if intro_present else 'no'}",
            f"- Semantic component section present: {'yes' if semantic_count > 0 else 'no'} (count: {semantic_count})",
            f"- Dictionary section present: {'yes' if dictionary_count > 0 else 'no'} (count: {dictionary_count})",
            f"- Number of integrated entries rendered: {len(records)}",
            f"- Paragraph entry IDs in canonical TeX: {tex_entry_count}",
            (
                "- Section 01 order (01-01, 01-02, 01-03, 01-04, 01-05, 01-06, 01-07, 01-09): "
                + ("in-order" if section_01_ok else "not verified")
            ),
            (
                "- Section 01 missing IDs from canonical TeX: "
                + (", ".join(f"`{entry_id}`" for entry_id in section_01_missing) if section_01_missing else "none")
            ),
            f"- Bibliography command/section present: {'yes' if bibliography_present else 'no'}",
            "",
            "## Legacy and debug PDF artifact roles",
            "",
            "| Artifact | Role |",
            "| --- | --- |",
            "| `main.pdf` | Legacy hand-authored build artifact (important source reference, not canonical generated book). |",
            "| `build/generated_curated_series_sample.pdf` | Review/debug artifact for curated packet rendering only. |",
            "| `build/generated_integrated_dictionary.pdf` | Review/debug artifact for integrated ordering/pipeline checks only. |",
            "| `build/book.pdf` | Canonical generated book output. |",
            "",
            "---",
            "Generated by `scripts/build_book.py`.",
            "",
        ]
    )
    return "\n".join(lines)


def run_command(repo_root: Path, command: list[str], commands_run: list[str]) -> None:
    subprocess.run(command, cwd=repo_root, check=True)
    commands_run.append(shlex.join(command))


def compile_book_pdf(repo_root: Path, tex_path: Path, pdf_path: Path, commands_run: list[str]) -> None:
    try:
        tex_arg = str(tex_path.relative_to(repo_root))
    except ValueError:
        tex_arg = str(tex_path)
    latexmk_command = ["latexmk", "-xelatex", tex_arg]
    run_command(repo_root, latexmk_command, commands_run)

    root_pdf = repo_root / f"{tex_path.stem}.pdf"
    if not root_pdf.exists():
        raise FileNotFoundError(f"Expected built PDF {root_pdf} was not created.")
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(root_pdf, pdf_path)
    cleanup_root_artifacts(repo_root, tex_path.stem)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Build the canonical generated book (build/book.tex and build/book.pdf)."
    )
    parser.add_argument("--main-tex", default=DEFAULT_MAIN_TEX)
    parser.add_argument("--semantic-json", default=DEFAULT_SEMANTIC_JSON)
    parser.add_argument("--integrated-series-dir", default=DEFAULT_INTEGRATED_SERIES_DIR)
    parser.add_argument("--curation-dir", default="data/entries/canonical_curation")
    parser.add_argument("--document-plan", default="data/entries/integrated_series_manifest.json")
    parser.add_argument("--pilot-source", default=build_integrated_series.DEFAULT_PILOT_SOURCE)
    parser.add_argument("--bs-rendering-overrides", default=DEFAULT_BS_RENDERING_OVERRIDES)
    parser.add_argument("--introduction-source", default=DEFAULT_INTRODUCTION_SOURCE)
    parser.add_argument("--introduction-output", default=DEFAULT_INTRODUCTION_OUTPUT)
    parser.add_argument("--output-tex", default=DEFAULT_OUTPUT_TEX)
    parser.add_argument("--output-pdf", default=DEFAULT_OUTPUT_PDF)
    parser.add_argument("--report-out", default=DEFAULT_REPORT_OUT)
    parser.add_argument("--records-output", help="Write the effective scholarly records as JSON for audit")
    parser.add_argument(
        "--refresh-integrated",
        action="store_true",
        help="Rebuild integrated semantic/components and integrated-series inputs before rendering.",
    )
    parser.add_argument(
        "--no-compile",
        action="store_true",
        help="Render build/book.tex and report only; skip LaTeX compilation.",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    repo_root = Path(__file__).resolve().parents[1]
    commands_run: list[str] = []

    main_tex_path = resolve_repo_path(repo_root, args.main_tex)
    semantic_json_path = resolve_repo_path(repo_root, args.semantic_json)
    integrated_series_dir = resolve_repo_path(repo_root, args.integrated_series_dir)
    bs_rendering_overrides_path = resolve_repo_path(repo_root, args.bs_rendering_overrides)
    introduction_source_path = resolve_repo_path(repo_root, args.introduction_source)
    introduction_output_path = resolve_repo_path(repo_root, args.introduction_output)
    output_tex_path = resolve_repo_path(repo_root, args.output_tex)
    output_pdf_path = resolve_repo_path(repo_root, args.output_pdf)
    report_out_path = resolve_repo_path(repo_root, args.report_out)

    if args.refresh_integrated:
        parser_error = "--refresh-integrated is retired; canonical generation now builds from editorial inputs."
        print(f"ERROR: {parser_error}", file=sys.stderr)
        return 2

    canonical = integrated_series_dir == resolve_repo_path(repo_root, DEFAULT_INTEGRATED_SERIES_DIR)
    curation_dir = resolve_repo_path(repo_root, args.curation_dir)
    records = (build_authoritative_records(
        main_tex_path, resolve_repo_path(repo_root, args.document_plan), curation_dir,
        resolve_repo_path(repo_root, args.pilot_source)) if canonical
        else load_integrated_records(integrated_series_dir))
    if not records:
        print(f"ERROR: No integrated records found in {integrated_series_dir}", file=sys.stderr)
        return 1

    if canonical:
        apply_effective_editorial_state(records, curation_dir)

    if args.records_output:
        records_output = resolve_repo_path(repo_root, args.records_output)
        records_output.parent.mkdir(parents=True, exist_ok=True)
        records_output.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    semantic_data = render_curated_series.load_semantic_items(semantic_json_path)
    rendered_manifest: list[dict[str, Any]] = []
    output_tex_path.parent.mkdir(parents=True, exist_ok=True)
    output_tex_path.write_text(
        render_book_document(
            records,
            main_tex_path=main_tex_path,
            semantic_data=semantic_data,
            introduction_source_path=introduction_source_path,
            introduction_output_path=introduction_output_path,
            bs_rendering_overrides_path=bs_rendering_overrides_path,
            rendered_manifest=rendered_manifest,
        ),
        encoding="utf-8",
    )
    print(f"Wrote canonical book TeX: {output_tex_path}")
    # Provenance must describe the source used by this build, not a possibly
    # stale checked-in extraction of an earlier version of main.tex.
    source_entries = build_integrated_series.extract_tex_entries.extract_entries(
        main_tex_path.read_text(encoding="utf-8"), source_path=str(main_tex_path)
    )["entries"]
    source_blocks = build_integrated_series.group_source_entries(source_entries, "main.tex")
    inherited_decisions: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        for decision in (record.get('curated_entry') or {}).get('inherited_reading_decisions', []):
            if decision.get('status') == 'approved':
                inherited_decisions[decision['source_block_id']].append(decision)
        inherited_decisions.update(record.get('additional_hand_reading_decisions', {}))
    unresolved_sources = attach_source_provenance(rendered_manifest, source_blocks, inherited_decisions)
    output_tex_path.with_suffix('.manifest.json').write_text(
        json.dumps({"description": "Entries emitted by the canonical renderer; LaTeX retains detailed content.",
                    "source_matching": "Exact sanitized source block within a rendered entry, with approved inherited reading decisions identified where applied.",
                    "unresolved_source_blocks": unresolved_sources,
                    "entries": rendered_manifest}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if not args.no_compile:
        compile_book_pdf(repo_root, output_tex_path, output_pdf_path, commands_run)
        print(f"Wrote canonical book PDF: {output_pdf_path}")

    report_out_path.parent.mkdir(parents=True, exist_ok=True)
    report_out_path.write_text(
        render_book_build_report(
            repo_root=repo_root,
            tex_path=output_tex_path,
            pdf_path=output_pdf_path,
            records=records,
            commands_run=commands_run,
        ),
        encoding="utf-8",
    )
    print(f"Wrote report: {report_out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
