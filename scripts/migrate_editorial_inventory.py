"""Migrate a frozen effective edition, preserving unresolved material explicitly."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
from unicodedata import category

from audit_retrospective_editions import extract_surface
from editorial_model import VERSION, earliest_verified, mint_id, title_aliases, validate_inventory
from inventory_editorial_baseline import ROOT, reading_candidates
from inventory_tex import extract_paragraph_metadata, split_latex_comment


TAG = "scholarly-reconciliation-baseline"
XREF = re.compile(r"\\gsclink\{(\d\d-\d\d)\}")
SEMANTIC = re.compile(r"\\textsuperscript\{([^{}]*)\}")
READING_PREFIX = re.compile(r"\\textit\s*\{")
GRAPH_TAIL = re.compile(r"\s+(?:\{*\\large\b|\\textit\b)|\s+=\s+")
FANQIE = re.compile(r"([\u3400-\u9fff]{2}[切反])")
LEGACY_DECISIONS = ("canonical_scoped_decisions", "canonical_graph_decisions",
                    "canonical_reading_decisions", "inherited_reading_decisions")


def editorial_work(source: dict, aliases: dict) -> tuple[str | None, str | None]:
    name = source.get("work") or ""
    # A comma may introduce a named edition, not another work.
    work = aliases.get(name.casefold()) or aliases.get(name.split(",", 1)[0].casefold())
    witness_text = " ".join(str(source.get(k) or "") for k in ("work", "witness", "location"))
    edition = None
    if work == "guangyun":
        for marker, key in (("澤存堂", "zecuntang"), ("四部叢刊", "sibu-congkan"),
                            ("文淵閣", "wenyuange")):
            if marker in witness_text:
                edition = f"guangyun-{key}"
                break
    return work, edition


def source_evidence(packet: dict):
    """Return accepted evidence with its legacy locator; leave proposals intact."""
    for i, candidate in enumerate(packet.get("proposed_additions", [])):
        for j, gloss in enumerate(candidate.get("reading_glosses") or ()):
            if gloss.get("status") == "approved":
                yield candidate["character"], gloss, f"proposed_additions/{i}/reading_glosses/{j}"
    for i, gloss in enumerate(packet.get("canonical_reading_glosses") or ()):
        if gloss.get("status") == "approved":
            yield gloss["target"].get("character"), gloss, f"canonical_reading_glosses/{i}"
    for i, decision in enumerate(packet.get("inherited_reading_decisions") or ()):
        if decision.get("status") == "approved":
            for j, gloss in enumerate(decision.get("readings") or ()):
                yield decision.get("character"), gloss, f"inherited_reading_decisions/{i}/readings/{j}"


def published_reading(argument: str) -> str | None:
    value = argument.replace(r"{\sil{ꞏ}}", "・")
    if value and all(category(c)[0] in "LM" or c in "・ː'’" for c in value):
        return value
    return None


def graph_expression(entry) -> str:
    code = split_latex_comment(entry.raw)[0].strip()
    heading = extract_paragraph_metadata(code)
    if heading:
        return heading["head_raw"] if entry.context == "head" else heading["heading_extra_raw"]
    return GRAPH_TAIL.split(code.removeprefix(r"\item").strip(), maxsplit=1)[0]


def register_manifest(text: str, manifest: dict) -> list:
    spans = []
    end = 0
    ordinal = defaultdict(int)
    for block in manifest["entries"]:
        body = block["rendered_latex"].strip()
        start = text.find(body, end)
        if start < 0:
            raise ValueError(f"Rendered manifest block not found: {block['gsc_id']}")
        end = start + len(body)
        sid = block["gsc_id"]
        ordinal[sid] += 1
        spans.append((text.count("\n", 0, start) + 1, text.count("\n", 0, end) + 1,
                      mint_id("block", TAG, sid, str(ordinal[sid])), block))
    return spans


def replay(model: dict) -> str:
    """Round-trip the legacy presentation; semantic formatting is a separate pass."""
    parts = []
    for node in model["layout"]:
        if "literal" in node:
            parts.append(node["literal"])
            continue
        reading = model["readings"][node["reading"]]
        argument = node.get("legacy_argument", reading["transcription"])
        parts.append(node["italic_prefix"] + argument + "}" if "italic_prefix" in node else argument)
        if sense := node.get("sense"):
            parts.append(node["gloss_prefix"] + model["senses"][sense]["english"] + "’")
    return "".join(parts)


def migrate(text: str, manifest: dict, ledger: dict, effective: list, registry: dict,
            dispositions: dict | None = None) -> dict:
    aliases = title_aliases(registry)
    parsed, diagnostics = extract_surface(text)
    spans = register_manifest(text, manifest)
    starts = [span[0] for span in spans]
    crossrefs = {sid for sid, row in ledger.items() if row["active_document_plan"] == "yes"}
    crossrefs -= {entry.series for entry in parsed}
    series = {}
    occurrences, readings, senses, attestations, notes = {}, {}, {}, {}, {}
    exceptions = []
    model = {
        "format_version": VERSION, "baseline_ref": TAG, "series": series,
        "occurrences": occurrences, "readings": readings, "senses": senses,
        "attestations": attestations, "notes": notes, "exceptions": exceptions,
    }
    for sid, row in ledger.items():
        kind = ("inactive" if row["active_document_plan"] != "yes"
                else "cross_reference" if sid in crossrefs else "table")
        series[sid] = {"kind": kind, "editorial_status": row["series_reconciliation"],
                       "disposition": row["notes"], "cross_references": [], "blocks": []}
    for start, _, bid, block in spans:
        sid = block["gsc_id"]
        item = series[sid]
        item["blocks"].append({"id": bid, "line": start, "kind": block["kind"],
                               "source_blocks": block.get("source_blocks", [])})
        item["cross_references"] = sorted(set(item["cross_references"]) |
                                          (set(XREF.findall(block["rendered_latex"])) - {sid}))

    owner_by_line, previous_graph, head = {}, {}, {}
    occurrences_by_line = defaultdict(list)
    for entry in parsed:
        start, end, bid, block = spans[bisect_right(starts, entry.line) - 1]
        if not (start <= entry.line <= end and block["gsc_id"] == entry.series):
            exceptions.append({"kind": "graph_outside_manifest_series", "series": entry.series,
                               "line": entry.line, "raw": entry.raw})
            continue
        oid = mint_id("graph", bid, str(entry.line - start), entry.context)
        if oid in occurrences:
            raise ValueError(f"Two graph observations have the same baseline locator: {oid}")
        if entry.context == "head":
            head[bid] = oid
            parent = None
        elif entry.parent_path:
            parent = previous_graph.get((bid, entry.parent_path[:-1], entry.parent_path[-1]))
            if parent is None:
                exceptions.append({"kind": "unresolved_phonetic_parent", "occurrence": oid,
                                   "witness_path": entry.parent_path})
        else:
            parent = head.get(bid)
        previous_graph[bid, entry.parent_path, entry.graphs] = oid
        occurrences[oid] = {
            "series": entry.series, "block": bid, "parent": parent,
            "role": "head" if entry.context == "head" else "member",
            "graphic_expression": graph_expression(entry), "graph_tokens": list(entry.graphs),
            "image_paths": [g.removeprefix("image:") for g in entry.graphs if g.startswith("image:")],
            "transliteration_fragments": entry.roots,
            "semantic_component_surfaces": [label for root in entry.roots for label in SEMANTIC.findall(root)],
            "provenance": {"baseline_line": entry.line, "printed_graph_line": entry.raw},
        }
        occurrences_by_line[entry.line].append(oid)
        for line, _ in entry.evidence:
            key = entry.series, line
            if key in owner_by_line and owner_by_line[key] != oid:
                raise ValueError(f"Ambiguous baseline evidence span: {key}")
            owner_by_line[key] = oid
    for occurrence in occurrences.values():
        if occurrence["parent"] and occurrences[occurrence["parent"]]["role"] == "member":
            occurrences[occurrence["parent"]]["role"] = "subordinate_phonetic"

    reviewed = dispositions or {}
    if reviewed and reviewed["baseline_ref"] != TAG:
        raise ValueError("Reading dispositions belong to a different baseline")
    raw_lines = text.split("\n")
    for key, decision in reviewed.get("graph_occurrences", {}).items():
        line = int(key)
        graph = decision["graph"]
        start, end, bid, block = spans[bisect_right(starts, line) - 1]
        if not (start <= line <= end and raw_lines[line - 1].strip().endswith(" " + graph)):
            raise ValueError(f"Stale reviewed graph locator: {line}")
        oid = mint_id("graph", bid, str(line - start), "reviewed_comparison")
        root = raw_lines[line]
        occurrences[oid] = {
            "series": block["gsc_id"], "block": bid, "parent": head.get(bid), "role": "member",
            "graphic_expression": graph, "graph_tokens": [graph], "image_paths": [],
            "transliteration_fragments": [root], "semantic_component_surfaces": SEMANTIC.findall(root),
            "provenance": {"baseline_line": line, "printed_graph_line": raw_lines[line - 1],
                           "disposition": decision["reason"]},
        }
        occurrences_by_line[line].append(oid)

    layout, position = [], 0
    line_offsets = [0]
    for match in re.finditer("\n", text):
        line_offsets.append(match.end())
    reading_index = defaultdict(list)
    observed = list(reading_candidates(text))
    reviewed_readings = reviewed.get("readings", {})
    non_display = reviewed.get("non_display_italics", {})
    for key, decision in reviewed_readings.items():
        if decision.get("presentation") != "plain":
            continue
        line = int(key)
        argument = decision["argument"]
        raw = raw_lines[line - 1]
        if not raw.startswith(argument):
            raise ValueError(f"Stale plain reading locator: {line}")
        _, _, _, block = spans[bisect_right(starts, line) - 1]
        observed.append({"line": line, "series": block["gsc_id"], "raw": raw, "gloss": None,
                         "italic_argument": argument, "display_markup": argument, "position": "plain"})
    resolved_locators = set()
    for record in sorted(observed, key=lambda row: row["line"]):
        line, sid = record["line"], record["series"]
        oid = owner_by_line.get((sid, line))
        value = published_reading(record.get("italic_argument", ""))
        if decision := non_display.get(str(line)):
            if record["italic_argument"] != decision["argument"]:
                raise ValueError(f"Stale editorial prose locator: {line}")
            exceptions.append({"kind": "classified_non_display_italic", **record, "reason": decision["reason"]})
            resolved_locators.add(str(line))
            continue
        if decision := reviewed_readings.get(str(line)):
            if record["italic_argument"] != decision["argument"]:
                raise ValueError(f"Stale reviewed reading locator: {line}")
            matches = [key for key in occurrences_by_line[decision["graph_line"]]
                       if occurrences[key]["series"] == sid
                       and decision["graph"] in occurrences[key]["graph_tokens"]]
            if len(matches) != 1:
                raise ValueError(f"Ambiguous reviewed reading attribution: {line}")
            oid = matches[0]
            value = decision.get("transcription", value)
            resolved_locators.add(str(line))
        start = text.find(record.get("display_markup", "\0"),
                          max(position, line_offsets[line - 1]),
                          line_offsets[line] if line < len(line_offsets) else len(text))
        if not (oid and value and start >= 0):
            exceptions.append({"kind": "unresolved_legacy_reading_candidate", **record})
            continue
        rid = mint_id("reading", oid, str(line), str(start - line_offsets[line - 1]))
        reading = {
            "occurrence": oid, "transcription": value, "status": "inherited", "verification": "unreviewed",
            "earliest_attestation": earliest_verified([]), "gloss_status": "missing",
            "provenance": {"baseline_line": line, "column": start - line_offsets[line - 1]},
        }
        node = {"reading": rid}
        if markup := record.get("italic_markup"):
            node["italic_prefix"] = READING_PREFIX.match(markup)[0]
        if value != record["italic_argument"]:
            node["legacy_argument"] = record["italic_argument"]
        if (gloss := record["gloss"]) is not None:
            sense = mint_id("sense", rid, "published-lexical-text")
            senses[sense] = {"reading": rid, "english": gloss}
            reading["gloss_status"] = "present"
            node.update(sense=sense, gloss_prefix=record["display_markup"][len(record["italic_markup"]):].split("‘", 1)[0] + "‘")
        layout.extend(({"literal": text[position:start], "kind": "legacy_presentation"}, node))
        position = start + len(record["display_markup"])
        readings[rid] = reading
        tokens = occurrences[oid]["graph_tokens"]
        if len(tokens) == 1 and not tokens[0].startswith("image:"):
            reading_index[sid, tokens[0], value].append((rid, gloss))
    if resolved_locators != reviewed_readings.keys() | non_display.keys():
        raise ValueError("Unused reading dispositions")
    layout.append({"literal": text[position:], "kind": "legacy_presentation"})
    model["layout"] = layout

    graph_index = defaultdict(list)
    for oid, occurrence in occurrences.items():
        if len(occurrence["graph_tokens"]) == 1:
            graph_index[occurrence["series"], occurrence["graph_tokens"][0]].append(oid)
    for effective_entry in effective:
        sid = effective_entry["id"]
        packet = effective_entry.get("curated_entry") or {}
        root = packet.get("resolved_series_root") or {}
        series[sid]["legacy_phonetic_analysis"] = {key: root[key] for key in
                                                   ("root", "display_root", "ordinal", "division_class", "confidence")
                                                   if key in root}
        series[sid]["decision_provenance"] = {
            key: [{"id": item.get("id"), "status": item.get("status"), "legacy_index": i}
                  for i, item in enumerate(packet[key])]
            for key in LEGACY_DECISIONS if packet.get(key)
        }
        for key in ("published_series_commentary", "published_series_note"):
            note = packet.get(key)
            if not isinstance(note, dict) or not note.get("text"):
                continue
            nid = mint_id("note", TAG, sid, key)
            notes[nid] = {"scope": "series", "target": sid, "kind": key,
                          "disposition": "needs_classification", "text": note["text"],
                          "citations": note.get("sources", []),
                          "provenance": {"series": sid, "legacy_field": key}}
        for i, note in enumerate(effective_entry.get("normalized_notes") or ()):
            text_value = note.get("text")
            if not text_value:
                continue
            nid = mint_id("note", TAG, sid, "normalized_notes", str(i))
            matching = graph_index[sid, note.get("anchor_value")] if note.get("anchor_kind") == "character" else ()
            scope, target = ("occurrence", matching[0]) if len(matching) == 1 else ("series", sid)
            visibility = note.get("visibility")
            disposition = ("internal" if visibility == "internal" else "needs_classification")
            notes[nid] = {"scope": scope, "target": target, "kind": note.get("source_layer"),
                          "disposition": disposition, "text": text_value, "provenance": note}
        for graph, gloss, locator in source_evidence(packet):
            reading = gloss.get("reading")
            english = gloss.get("english") or gloss.get("english_gloss")
            sources = gloss.get("sources") or ([gloss["source"]] if "source" in gloss else [])
            matches = reading_index[sid, graph, reading]
            exact = [rid for rid, printed in matches if printed and english and
                     (printed == english or english in printed.split("; "))]
            if len(exact) != 1 or not sources:
                exceptions.append({"kind": "unresolved_legacy_gloss_evidence", "series": sid,
                                   "locator": locator, "graph": graph, "reading": reading,
                                   "match_count": len(exact), "evidence": gloss})
                continue
            rid = exact[0]
            for i, source in enumerate(sources):
                work, edition = editorial_work(source, aliases)
                location = source.get("location") or source.get("citation")
                cut_match = FANQIE.search(str(location or ""))
                cut = gloss.get("fanqie") or (cut_match[1] if cut_match else None)
                aid = mint_id("attestation", TAG, sid, locator, str(i))
                attestations[aid] = {
                    "reading": rid, "graph": None, "graph_relation": "unresolved",
                    "work": work, "edition": edition, "locator": location,
                    "verification": "specified_unverified" if work and location else "unspecified",
                    "transmitted_fanqie": cut, "interpreted_reading": reading,
                    "chinese_definition": gloss.get("source_gloss_chinese") or gloss.get("source_gloss"),
                    "source_ref": source, "provenance": {"series": sid, "legacy_locator": locator},
                }
                if attestations[aid]["verification"] == "specified_unverified":
                    readings[rid]["verification"] = "specified_unverified"

    validate_inventory(model, registry)
    if replay(model) != text:
        raise ValueError("Structured reading migration did not preserve the rendered edition")
    model["summary"] = {
        **{key: len(model[key]) for key in ("series", "occurrences", "readings", "senses", "attestations", "notes")},
        "series_kinds": dict(Counter(r["kind"] for r in series.values())),
        "legacy_diagnostics": dict(diagnostics),
        "exception_counts": dict(Counter(r["kind"] for r in exceptions)),
        "gloss_statuses": dict(Counter(r["gloss_status"] for r in readings.values())),
        "attestation_statuses": dict(Counter(r["verification"] for r in attestations.values())),
    }
    return model


def main() -> None:
    import csv

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-root", type=Path, default=ROOT)
    parser.add_argument("--effective-records", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--summary", type=Path)
    args = parser.parse_args()
    baseline = json.loads((ROOT / "data/editorial/consolidation_baseline.json").read_bytes())
    registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_bytes())
    dispositions = json.loads((ROOT / "data/editorial/baseline_reading_dispositions.json").read_bytes())
    data = {}
    for path in ("build/book.tex", "build/book.manifest.json", "data/editorial/series_scholarly_review.csv"):
        data[path] = (args.baseline_root / path).read_bytes()
        if sha256(data[path]).hexdigest() != baseline["sha256"][path]:
            raise ValueError(f"Not the frozen migration input: {path}")
    effective = args.effective_records.read_bytes()
    if sha256(effective).hexdigest() != baseline["effective_records_sha256"]:
        raise ValueError("Not the frozen effective records")
    rows = csv.DictReader(data["data/editorial/series_scholarly_review.csv"].decode("utf-8").splitlines())
    model = migrate(data["build/book.tex"].decode("utf-8"), json.loads(data["build/book.manifest.json"]),
                    {row["series_id"]: row for row in rows}, json.loads(effective), registry, dispositions)
    args.output.write_text(json.dumps(model, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    if args.summary:
        args.summary.write_text(json.dumps(model["summary"], indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
