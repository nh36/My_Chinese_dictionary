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
from editorial_model import (PRINTED_FOOTNOTES, VERSION, earliest_verified, fanqie_evidence_cut, has_inherited_cut_source, mint_id,
                             title_aliases, validate_inventory)
from editorial_store import write_store
from inventory_editorial_baseline import ROOT, reading_candidates
from inventory_tex import extract_paragraph_metadata, parse_braced, split_latex_comment


TAG = "scholarly-reconciliation-baseline"
XREF = re.compile(r"\\gsclink\{(\d\d-\d\d)\}")
SEMANTIC = re.compile(r"\\textsuperscript\{([^{}]*)\}")
READING_PREFIX = re.compile(r"\\textit\s*\{")
GRAPH_TAIL = re.compile(r"\s+(?:\{*\\large\b|\\textit\b)|\s+=\s+|\s*\\footnote\b")
FANQIE_GRAPH = r"[\u3400-\u9fff\uf900-\ufaff\U00020000-\U000323af]"
FANQIE_SURFACE = rf"{FANQIE_GRAPH}{{2}}[切反]"
FANQIE = re.compile(rf"({FANQIE_SURFACE})")
BARE_FANQIE = re.compile(rf"(?<!{FANQIE_GRAPH}){FANQIE_GRAPH}{{2}}(?!{FANQIE_GRAPH})")
ANNOTATED_FANQIE = re.compile(
    rf"{FANQIE_GRAPH}(?:〈{FANQIE_GRAPH}〉{FANQIE_GRAPH}|{FANQIE_GRAPH}〈{FANQIE_GRAPH}〉)[切反]"
)
PROSE_MACRO = re.compile(
    rf"(?P<cut>{FANQIE_SURFACE})\s*\(\\textit\{{(?P<interpretation>[^{{}}\n]+)\}}\)"
    r"|\\textit\{(?P<title>[^{}\n]+)\}"
    r"|\\gsclink\{(?P<target>\d\d-\d\d)\}"
)
BRACED_ROOT = re.compile(r"\\large\s*(?=\{)")
FOOTNOTE = re.compile(r"(?<!\\)\\footnote(?=\{)")
COMPARISON = re.compile(r"^(?P<indent> *)\\item (?P<graph>\S+) (?P<forms>[^<]+?) +<")
LEGACY_DECISIONS = ("canonical_scoped_decisions", "canonical_graph_decisions",
                    "canonical_reading_decisions", "inherited_reading_decisions")


def gloss_evidence_digest(gloss: dict) -> str:
    return sha256(json.dumps(gloss, sort_keys=True).encode()).hexdigest()


def editorial_work(source: dict, aliases: dict) -> tuple[str | None, str | None]:
    name = source.get("work") or ""
    # A comma may introduce a named edition, not another work.
    work = aliases.get(name.casefold()) or aliases.get(name.split(",", 1)[0].casefold())
    if not name and (citation := source.get("citation")):
        heading = re.split("[,，]", citation, maxsplit=1)[0].strip().casefold()
        work = aliases.get(heading) or {"宋本廣韻": "guangyun", "四庫全書本集韻": "jiyun"}.get(heading)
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
                yield candidate["character"], gloss, f"proposed_additions/{i}/reading_glosses/{j}", None
    for i, gloss in enumerate(packet.get("canonical_reading_glosses") or ()):
        if gloss.get("status") == "approved":
            yield gloss["target"].get("character"), gloss, f"canonical_reading_glosses/{i}", None
    for i, decision in enumerate(packet.get("inherited_reading_decisions") or ()):
        if decision.get("status") == "approved":
            for j, gloss in enumerate(decision.get("readings") or ()):
                yield (decision.get("character"), gloss, f"inherited_reading_decisions/{i}/readings/{j}",
                       decision.get("source_block_id"))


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


def presentation_spans(text, spans, starts, line_offsets, occurrences, owner_by_line,
                       occurrences_by_line, notes, exceptions, reviewed_footnotes):
    results = []
    for oid, item in occurrences.items():
        if item.get("display_status") == "implicit":
            continue
        line = item["provenance"]["baseline_line"]
        start = line_offsets[line - 1]
        end = line_offsets[line] if line < len(line_offsets) else len(text)
        code = split_latex_comment(text[start:end])[0]
        expression = item["graphic_expression"]
        index = code.find(expression)
        if index < 0:
            exceptions.append({"kind": "legacy_graph_span_unresolved", "occurrence": oid})
            continue
        if code.count(expression) != 1 and item["role"] != "head":
            exceptions.append({"kind": "legacy_graph_span_ambiguous", "occurrence": oid})
            continue
        results.append((start + index, start + index + len(expression), {"graph": oid}))

    for (_, line), oid in owner_by_line.items():
        start = line_offsets[line - 1]
        end = line_offsets[line] if line < len(line_offsets) else len(text)
        code = split_latex_comment(text[start:end])[0]
        code = re.split(r"\\(?:textit|footnote|baxtersagartnote)\b", code, maxsplit=1)[0]
        for root in BRACED_ROOT.finditer(code):
            try:
                body, stop = parse_braced(code, root.end())
            except ValueError:
                window = text[start:line_offsets[min(line + 1, len(line_offsets) - 1)]]
                try:
                    body, stop = parse_braced(window, root.end())
                except ValueError:
                    exceptions.append({"kind": "legacy_transliteration_span_unresolved", "line": line,
                                       "occurrence": oid, "raw": code.strip()})
                    continue
            token = mint_id("root", oid, str(line), str(root.start()))
            occurrences[oid].setdefault("transliterations", {})[token] = {
                "text": body, "prefix": root[0] + "{",
                "semantic_component_surfaces": SEMANTIC.findall(body),
            }
            results.append((start + root.start(), start + stop, {"occurrence": oid, "root": token}))

    order = Counter()
    used_footnotes = set()
    for match in FOOTNOTE.finditer(text):
        line = bisect_right(line_offsets, match.start())
        block_index = bisect_right(starts, line) - 1
        if block_index < 0:
            continue
        start, end, bid, block = spans[block_index]
        if not start <= line <= end:
            continue
        prefix = text[line_offsets[line - 1]:match.start()]
        if split_latex_comment(prefix)[1] is not None:
            continue
        try:
            body, note_end = parse_braced(text, match.end())
        except ValueError:
            exceptions.append({"kind": "legacy_footnote_span_unresolved", "line": line})
            continue
        sid = block["gsc_id"]
        located = occurrences_by_line[line]
        owner = owner_by_line.get((sid, line)) or (located[0] if len(located) == 1 else None)
        if decision := reviewed_footnotes.get(str(line)):
            candidates = [oid for oid in occurrences_by_line[decision["graph_line"]]
                          if occurrences[oid]["block"] == bid
                          and occurrences[oid]["graph_tokens"] == [decision["graph"]]]
            if len(candidates) != 1 or body != decision["text"]:
                raise ValueError(f"Stale reviewed footnote anchor: {line}")
            owner = candidates[0]
            used_footnotes.add(str(line))
        nid = mint_id("note", bid, str(line - start), str(len(prefix)))
        order[sid] += 1
        if not owner:
            exceptions.append({"kind": "legacy_footnote_anchor_unresolved", "note": nid, "line": line})
        notes[nid] = {"scope": "occurrence" if owner else "series", "target": owner or sid,
                      "kind": "printed_character_footnote" if owner else "printed_footnote",
                      "text": body, "number": order[sid],
                      "disposition": "public" if owner else "needs_classification",
                      "provenance": {"baseline_line": line, "block": bid}}
        results.append((match.start(), note_end, {"footnote": nid}))
    if used_footnotes != reviewed_footnotes.keys():
        raise ValueError("Unused footnote dispositions")
    return results


def footnote_text(notes: dict, nid: str) -> str:
    note = notes[nid]
    if "body_note" in note:
        return "~" + notes[note["body_note"]]["text"]
    return note["text"]


def comparison_text(comparison: dict) -> str:
    return comparison["graph"] + " " + ", ".join(comparison["readings"])


def comparison_spans(raw_lines, line_offsets, diagnostics, cases, notes):
    comparisons, placements, parents = {}, [], defaultdict(list)
    footnotes_by_line = defaultdict(list)
    for note in notes.values():
        if note["kind"] == "printed_footnote":
            footnotes_by_line[note["provenance"]["baseline_line"]].append(note)
    for row in diagnostics:
        line, sid = row["line"], row["series"]
        group = cases.get((sid, line))
        if not group or group["role"] != "comparison_equation":
            continue
        match = COMPARISON.match(raw_lines[line - 1])
        forms = match["forms"].split(", ") if match else []
        if not forms or not all(published_reading(form) == form for form in forms):
            raise ValueError(f"Stale reviewed comparison equation: {line}")
        indent = len(match["indent"])
        stack = parents[sid]
        while stack and stack[-1][0] >= indent:
            stack.pop()
        cid = mint_id("comparison", TAG, sid, str(line))
        comparisons[cid] = {"series": sid, "graph": match["graph"], "readings": forms,
                            "parent": stack[-1][1] if stack else None,
                            "provenance": {"baseline_line": line}}
        stack.append((indent, cid))
        start, end = match.start("graph"), match.end("forms")
        if comparison_text(comparisons[cid]) != raw_lines[line - 1][start:end]:
            raise ValueError(f"Reviewed comparison spelling did not round-trip: {line}")
        offset = line_offsets[line - 1]
        placements.append((offset + start, offset + end, {"comparison": cid}))
        row.update(disposition="structured_comparison_retained", comparison=cid, reason=group["reason"])
        del cases[sid, line]
        for note in footnotes_by_line[line]:
            note.update(scope="comparison", target=cid, kind="printed_comparison_footnote", disposition="public")
    return comparisons, placements


def commentary_clauses(note_id: str, passage: str, decisions: list[dict]) -> list[dict]:
    clauses = []
    for decision in decisions:
        original = decision["original"]
        if not original or passage.count(original) != 1:
            raise ValueError(f"Stale editorial commentary clause: {note_id}")
        start = passage.index(original)
        clause = {
            "id": mint_id("clause", note_id, str(start)),
            "start": start, "end": start + len(original), "original": original,
        }
        if cut := decision.get("fanqie"):
            unpaired = "unpaired_reason" in decision
            bare_pairing = "evidence_fanqie" in decision
            valid_cut = FANQIE.fullmatch(cut) or (
                unpaired and (BARE_FANQIE.fullmatch(cut) or ANNOTATED_FANQIE.fullmatch(cut))
            ) or (
                bare_pairing and BARE_FANQIE.fullmatch(cut)
            )
            if not valid_cut or not original.endswith(cut):
                raise ValueError(f"Invalid reviewed fanqie clause: {note_id}")
            if unpaired:
                if {"transcription", "work", "graph", "evidence_fanqie"} & decision.keys():
                    raise ValueError(f"Conflicting fanqie dispositions: {note_id}")
                clause.update(kind="reviewed_unpaired_fanqie", fanqie=cut, reason=decision["unpaired_reason"])
            else:
                if not published_reading(decision["transcription"]):
                    raise ValueError(f"Invalid reviewed fanqie clause: {note_id}")
                clause.update(kind="reviewed_fanqie", fanqie=cut, transcription=decision["transcription"])
                if "work" in decision:
                    clause.update(kind="inherited_fanqie_interpretation", work=decision["work"], graph=decision["graph"])
                if bare_pairing:
                    if not BARE_FANQIE.fullmatch(cut):
                        raise ValueError(f"Only bare cut surfaces can name a different evidence form: {note_id}")
                    clause["evidence_fanqie"] = decision["evidence_fanqie"]
                    fanqie_evidence_cut(clause)
        else:
            if "scholarly_reason" in decision:
                clause.update(kind="reviewed_scholarly_clarification", reason=decision["scholarly_reason"])
            else:
                clause["kind"] = "editorial_instruction_with_public_explanation"
            clause["public"] = decision["public"]
            if spelling := decision.get("non_fanqie"):
                if not BARE_FANQIE.fullmatch(spelling) or original.count(spelling) != 1:
                    raise ValueError(f"Invalid excluded bare fanqie candidate: {note_id}")
                clause["non_fanqie"] = spelling
        clauses.append(clause)
    return sorted(clauses, key=lambda clause: clause["start"])


def replay(model: dict) -> str:
    """Round-trip the legacy presentation; semantic formatting is a separate pass."""
    parts = []
    for node in model["layout"]:
        if "literal" in node:
            parts.append(node["literal"])
            continue
        if "work" in node or "cross_reference" in node or "fanqie" in node:
            parts.append(node["baseline_markup"])
            continue
        if "graph" in node:
            parts.append(model["occurrences"][node["graph"]]["graphic_expression"])
            continue
        if "root" in node:
            root = model["occurrences"][node["occurrence"]]["transliterations"][node["root"]]
            if "graphic_addition" in root:
                parts.append(root["graphic_addition"].get("legacy_literal", ""))
                continue
            parts.append(root["prefix"] + root["text"] + "}")
            continue
        archived = node.get("archived_note")
        footnote = node.get("footnote")
        if archived and model["notes"][archived]["kind"] in PRINTED_FOOTNOTES:
            footnote = archived
        if footnote:
            parts.append(r"\footnote{" + footnote_text(model["notes"], footnote) + "}")
            continue
        if note_id := node.get("series_note") or node.get("archived_note"):
            parts.append(model["notes"][note_id]["text"])
            continue
        if "comparison" in node:
            parts.append(comparison_text(model["comparisons"][node["comparison"]]))
            continue
        if "sense_display" in node:
            parts.append("‘" + model["senses"][node["sense_display"]]["english"] + "’")
            continue
        reading = model["readings"][node["reading"]]
        argument = node.get("legacy_argument", reading["transcription"] + node.get("italic_suffix", ""))
        parts.append(node["italic_prefix"] + argument + "}" if "italic_prefix" in node else argument)
        if (sense := node.get("sense")) and "gloss_prefix" in node:
            parts.append(node["gloss_prefix"] + model["senses"][sense]["english"] + "’")
    return "".join(parts)


def prose_nodes(text: str, aliases: dict, series: dict, *, matcher: re.Pattern = PROSE_MACRO) -> list:
    """Adapt explicit title italics, cross-references, and paired fanqie citations."""
    nodes, past, line_start = [], 0, 0
    for line in text.splitlines(keepends=True):
        code = split_latex_comment(line)[0]
        protected_end = 0
        for match in matcher.finditer(code):
            if match.start() < protected_end:
                continue
            groups = match.groupdict()
            if groups.get("argument"):
                try:
                    _, protected_end = parse_braced(code, match.start())
                except ValueError:
                    protected_end = len(code)
                continue
            if cut := match["cut"]:
                interpretation = published_reading(match["interpretation"])
                if not interpretation:
                    continue
                node = {"fanqie": cut, "interpretation": interpretation}
            elif title := match["title"]:
                work = aliases.get(title.casefold()) if title[0].isascii() else None
                if work is None:
                    continue
                node = {"work": work}
            elif title := groups.get("bare_title"):
                node = {"work": aliases[title.casefold()]}
            elif target := match["target"]:
                if target not in series:
                    continue
                node = {"cross_reference": target}
            else:
                continue
            start = line_start + match.start()
            nodes.append({"literal": text[past:start], "kind": "legacy_presentation"})
            nodes.append({**node, "baseline_markup": match[0]})
            past = line_start + match.end()
        line_start += len(line)
    if past < len(text):
        nodes.append({"literal": text[past:], "kind": "legacy_presentation"})
    return nodes


def migrate(text: str, manifest: dict, ledger: dict, effective: list, registry: dict,
            dispositions: dict | None = None) -> dict:
    aliases = title_aliases(registry)
    diagnostic_rows = []
    parsed, diagnostics = extract_surface(text, diagnostic_rows=diagnostic_rows)
    spans = register_manifest(text, manifest)
    starts = [span[0] for span in spans]
    crossrefs = {sid for sid, row in ledger.items() if row["active_document_plan"] == "yes"}
    crossrefs -= {entry.series for entry in parsed}
    series = {}
    occurrences, readings, senses, attestations, notes = {}, {}, {}, {}, {}
    exceptions = []
    prior_verifications = []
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
    reviewed_owners = {}
    for key, decision in reviewed.get("reading_owners", {}).items():
        line = int(key)
        sid = decision["series"]
        graph = decision["graph"]
        first, last, bid, block = spans[bisect_right(starts, line) - 1]
        anchors = [oid for oid in occurrences_by_line[decision["previous_graph_line"]]
                   if occurrences[oid]["block"] == bid
                   and occurrences[oid]["graph_tokens"] == [decision["previous_graph"]]]
        if not (len(anchors) == 1 and first <= line <= last and block["gsc_id"] == sid
                and raw_lines[line - 1] == decision["anchor"]):
            raise ValueError(f"Stale reviewed reading owner: {line}")
        old, = anchors
        oid = mint_id("graph", bid, str(line - first), "reviewed_reading_owner")
        implicit = raw_lines[line - 1].lstrip().startswith("%")
        roots = [] if implicit else [raw_lines[line]]
        occurrences[oid] = {
            "series": sid, "block": bid, "parent": old, "role": "member",
            "graphic_expression": graph, "graph_tokens": [graph], "image_paths": [],
            "transliteration_fragments": roots,
            "semantic_component_surfaces": [label for root in roots for label in SEMANTIC.findall(root)],
            "provenance": {"baseline_line": line, "printed_graph_line": raw_lines[line - 1],
                           "disposition": decision["reason"]},
        }
        if implicit:
            occurrences[oid]["display_status"] = "implicit"
        elif occurrences[old]["role"] == "member":
            occurrences[old]["role"] = "subordinate_phonetic"
        occurrences_by_line[line].append(oid)
        for reading_line, argument in decision["readings"].items():
            reviewed_owners[sid, int(reading_line)] = (oid, old, argument)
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

    position = 0
    line_offsets = [0]
    for match in re.finditer("\n", text):
        line_offsets.append(match.end())
    root_owners = dict(owner_by_line)
    for key, decision in reviewed.get("reading_owners", {}).items():
        line = int(key)
        if not raw_lines[line - 1].lstrip().startswith("%"):
            oid, = occurrences_by_line[line]
            root_owners[decision["series"], line + 1] = oid
    reviewed_roots = {}
    for key, decision in reviewed.get("root_anchors", {}).items():
        line = int(key)
        first, last, bid, block = spans[bisect_right(starts, line) - 1]
        candidates = [oid for oid in occurrences_by_line[decision["graph_line"]]
                      if occurrences[oid]["block"] == bid and occurrences[oid]["graph_tokens"] == [decision["graph"]]]
        if not (first <= line <= last and len(candidates) == 1 and BRACED_ROOT.search(raw_lines[line - 1])):
            raise ValueError(f"Stale reviewed transliteration anchor: {line}")
        owner, = candidates
        root_owners[block["gsc_id"], line] = reviewed_roots[line] = owner
    placements = presentation_spans(text, spans, starts, line_offsets, occurrences, root_owners,
                                    occurrences_by_line, notes, exceptions, reviewed.get("footnotes", {}))
    comparison_cases = {(group["series"], line): group for group in reviewed.get("comparison_diagnostics", ())
                        for line in group["lines"]}
    comparisons, comparison_placements = comparison_spans(raw_lines, line_offsets, diagnostic_rows,
                                                          comparison_cases, notes)
    model["comparisons"] = comparisons
    placements.extend(comparison_placements)
    exceptions[:] = [row for row in exceptions if not (
        row["kind"] == "legacy_footnote_anchor_unresolved" and notes[row["note"]]["scope"] == "comparison"
    )]
    for line, owner in reviewed_roots.items():
        if not any(start >= line_offsets[line - 1] and start < line_offsets[line] and node.get("occurrence") == owner
                   and "root" in node for start, _, node in placements):
            raise ValueError(f"Reviewed transliteration was not structured: {line}")
    series_footnotes = {
        (start + len(r"\footnote{~"), end - 1): node["footnote"]
        for start, end, node in placements if "footnote" in node and text.startswith(r"\footnote{~", start)
    }
    reading_index = defaultdict(list)
    reading_by_line = defaultdict(list)
    observed = list(reading_candidates(text))
    reviewed_readings = reviewed.get("readings", {})
    detached_glosses = dict(reviewed.get("detached_glosses", {}))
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
        if relocated := reviewed_owners.pop((sid, line), None):
            target, previous, argument = relocated
            if oid != previous or value != argument:
                raise ValueError(f"Stale reviewed reading ownership: {line}")
            oid = target
        reading = {
            "occurrence": oid, "transcription": value, "status": "inherited", "verification": "unreviewed",
            "earliest_attestation": earliest_verified([]), "gloss_status": "missing",
            "provenance": {"baseline_line": line, "column": start - line_offsets[line - 1]},
        }
        node = {"reading": rid}
        if markup := record.get("italic_markup"):
            node["italic_prefix"] = READING_PREFIX.match(markup)[0]
        if record["italic_argument"] == value + ";":
            node["italic_suffix"] = ";"
        elif value != record["italic_argument"]:
            node["legacy_argument"] = record["italic_argument"]
        gloss = record["gloss"]
        if detached := detached_glosses.pop(str(line), None):
            gloss_text = "‘" + detached["english"] + "’"
            end = start + len(record["display_markup"])
            line_end = line_offsets[line] if line < len(line_offsets) else len(text)
            suffix = text[end:line_end]
            if (gloss is not None or value != detached["reading"]
                    or occurrences[oid]["graph_tokens"] != [detached["graph"]] or suffix.count(gloss_text) != 1):
                raise ValueError(f"Stale detached gloss locator: {line}")
            gloss = detached["english"]
            gloss_start = end + suffix.index(gloss_text)
        if gloss is not None:
            sense = mint_id("sense", rid, "published-lexical-text")
            senses[sense] = {"reading": rid, "english": gloss}
            reading["gloss_status"] = "present"
            if detached:
                placements.append((gloss_start, gloss_start + len(gloss_text), {"sense_display": sense}))
            else:
                node.update(sense=sense, gloss_prefix=record["display_markup"][len(record["italic_markup"]):].split("‘", 1)[0] + "‘")
        position = start + len(record["display_markup"])
        placements.append((start, position, node))
        readings[rid] = reading
        reading_by_line[sid, line].append((rid, gloss))
        tokens = occurrences[oid]["graph_tokens"]
        if len(tokens) == 1 and not tokens[0].startswith("image:"):
            reading_index[sid, tokens[0], value].append((rid, gloss))
    if resolved_locators != reviewed_readings.keys() | non_display.keys() or detached_glosses or reviewed_owners:
        raise ValueError("Unused reading dispositions")
    graph_index = defaultdict(list)
    reviewed_clauses = reviewed.get("commentary_clauses", {})
    reviewed_evidence_glosses = dict(reviewed.get("reviewed_evidence_glosses", {}))
    reviewed_evidence_targets = {
        (sid, case["locator"]): case for sid, cases in reviewed.get("inherited_evidence_targets", {}).items()
        for case in cases
    }
    repeated_glosses = {
        (sid, locator): case for sid, cases in reviewed.get("repeated_gloss_displays", {}).items()
        for case in cases for locator in case["locators"]
    }
    linked_clauses = set()
    blocks_by_series = defaultdict(list)
    inherited_blocks = defaultdict(set)
    for first, last, bid, block in spans:
        body = block["rendered_latex"].strip()
        offset = text.index(body, line_offsets[first - 1],
                            line_offsets[last] if last < len(line_offsets) else len(text))
        blocks_by_series[block["gsc_id"]].append((bid, offset, body))
        for source in block.get("source_blocks") or ():
            inherited_blocks[source["source_block_id"]].add(bid)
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
            passage = note["text"]
            matching = [(bid, offset + match.start()) for bid, offset, body in blocks_by_series[sid]
                        for match in re.finditer(re.escape(passage), body)]
            locator = {"series": sid, "legacy_field": key}
            if len(matching) == 1:
                bid, start = matching[0]
                locator.update(block=bid, baseline_line=bisect_right(line_offsets, start))
                end = start + len(passage)
                if key == "published_series_note" and (footnote := series_footnotes.get((start, end))):
                    notes[footnote].update(body_note=nid, kind="printed_series_footnote",
                                           scope="series", target=sid)
                    del notes[footnote]["text"]
                else:
                    placements.append((start, end, {"series_note": nid}))
            else:
                exceptions.append({"kind": "legacy_series_note_span_unresolved", "note": nid,
                                   "series": sid, "match_count": len(matching)})
            notes[nid] = {"scope": "series", "target": sid, "kind": key,
                          "disposition": "needs_classification", "text": passage,
                          "citations": note.get("sources", []),
                          "provenance": locator}
            if key == "published_series_commentary" and sid in reviewed_clauses:
                if len(matching) != 1:
                    raise ValueError(f"Reviewed commentary is not uniquely displayed: {sid}")
                notes[nid]["clauses"] = commentary_clauses(nid, passage, reviewed_clauses[sid])
                linked_clauses.add(sid)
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
        for graph, gloss, locator, source_block in source_evidence(packet):
            reading = gloss.get("reading")
            english = gloss.get("english") or gloss.get("english_gloss")
            adjustment = reviewed_evidence_glosses.pop(f"{sid}/{locator}", None)
            if adjustment:
                if (graph, reading, english) != (adjustment["graph"], adjustment["reading"], adjustment["original"]):
                    raise ValueError(f"Stale reviewed gloss evidence: {sid}/{locator}")
                english = adjustment["published"]
            sources = gloss.get("sources") or ([gloss["source"]] if "source" in gloss else [])
            target = reviewed_evidence_targets.pop((sid, locator), None)
            if target:
                if (graph, reading) != (target["graph"], target["reading"]):
                    raise ValueError(f"Stale inherited evidence spelling: {sid}/{locator}")
                matches = [(rid, printed) for rid, printed in reading_by_line[sid, target["line"]]
                           if occurrences[readings[rid]["occurrence"]]["graph_tokens"] == target["tokens"]
                           and readings[rid]["transcription"] == target["transcription"]]
            else:
                matches = reading_index[sid, graph, reading]
            exact = [rid for rid, printed in matches if printed and
                     ((english and f"; {english}; " in f"; {printed}; ")
                      or (not english and target and printed == target.get("published_gloss")))]
            if source_block and (blocks := inherited_blocks.get(source_block)):
                exact = [rid for rid in exact if occurrences[readings[rid]["occurrence"]]["block"] in blocks]
            repeated = repeated_glosses.pop((sid, locator), None)
            if repeated:
                lines = sorted(readings[rid]["provenance"]["baseline_line"] for rid in exact)
                if (not sources or graph != repeated["graph"] or reading != repeated["reading"]
                        or gloss_evidence_digest(gloss) != repeated["approval_sha256"] or len(set(lines)) < 2
                        or lines != repeated["lines"]):
                    raise ValueError(f"Stale repeated gloss display: {sid}/{locator}")
            elif len(exact) != 1 or not sources:
                if adjustment or target:
                    raise ValueError(f"Reviewed gloss evidence has no unique printed target: {sid}/{locator}")
                exceptions.append({"kind": "unresolved_legacy_gloss_evidence", "series": sid,
                                   "locator": locator, "graph": graph, "reading": reading,
                                   "match_count": len(exact), "evidence": gloss,
                                   **({"source_block": source_block} if source_block else {})})
                continue
            for i, source in enumerate(sources):
                work, edition = editorial_work(source, aliases)
                location = source.get("location") or source.get("citation")
                located_cuts = set(FANQIE.findall(str(location or "")))
                cut = gloss.get("fanqie") or (next(iter(located_cuts)) if len(located_cuts) == 1 else None)
                key = (TAG, sid, locator, str(i))
                provenance = {"series": sid, "legacy_locator": locator}
                if source_block:
                    provenance["source_block"] = source_block
                if adjustment:
                    provenance["gloss_evidence_disposition"] = adjustment["reason"]
                if target:
                    provenance["reviewed_display_match"] = target
                if repeated:
                    provenance["shared_display_evidence"] = mint_id("approval", TAG, sid, repeated["locators"][0], str(i))
                verification = "specified_unverified" if work and location else "unspecified"
                for rid in exact:
                    aid = mint_id("attestation", *key, rid) if repeated else mint_id("attestation", *key)
                    attestations[aid] = {
                        "reading": rid, "graph": None, "graph_relation": "unresolved",
                        "work": work, "edition": edition, "locator": location, "verification": verification,
                        "transmitted_fanqie": cut, "interpreted_reading": reading,
                        "chinese_definition": gloss.get("source_gloss_chinese") or gloss.get("source_gloss"),
                        "source_ref": source, "provenance": provenance,
                    }
                    if verification == "specified_unverified":
                        readings[rid]["verification"] = "specified_unverified"

        for i, candidate in enumerate(packet.get("proposed_additions") or ()):
            resolution = candidate.get("mc_resolution") or {}
            if resolution.get("status") != "independently-verified":
                continue
            verified_source = resolution.get("authoritative_source") or ""
            graph = candidate["character"]
            forms = resolution.get("display_forms") or []
            locator = f"proposed_additions/{i}/mc_resolution"
            prior = {"series": sid, "graph": graph, "forms": forms, "locator": locator,
                     "source_as_recorded": verified_source}
            prior_verifications.append(prior)
            match = re.fullmatch(r"([^,]+), ([^;，；]+)", verified_source)
            if not match or len(FANQIE.findall(match[2])) != 1:
                prior["disposition"] = "no_single_explicit_cut_locator"
                continue
            if re.search(r"variant|citing|異體|古文|俗字", match[2], re.IGNORECASE):
                prior["disposition"] = "variant_or_citation_needs_review"
                continue
            work = aliases.get(match[1].casefold())
            if not work:
                prior["disposition"] = "work_not_uniquely_identified"
                continue
            if len(forms) != 1:
                prior["disposition"] = "form_not_uniquely_identified"
                continue
            gloss_matches = reading_index[sid, graph, forms[0]]
            if len(gloss_matches) != 1:
                prior["disposition"] = "display_not_uniquely_identified"
                continue
            rid = gloss_matches[0][0]
            aid = mint_id("attestation", TAG, sid, locator)
            attestations[aid] = {
                "reading": rid, "graph": graph, "graph_relation": "exact",
                "work": work, "locator": match[2], "verification": "verified",
                "transmitted_fanqie": FANQIE.search(match[2])[1], "interpreted_reading": forms[0],
                "date_range": registry["works"][work].get("date_range"),
                "source_ref": {"work": verified_source},
                "provenance": {"series": sid, "legacy_locator": locator},
            }
            readings[rid].update(status="attested", verification="verified")
            prior.update(disposition="exact_attestation_imported", reading=rid, attestation=aid)
    model["prior_reading_verifications"] = prior_verifications

    if reviewed_evidence_glosses or repeated_glosses or reviewed_evidence_targets:
        raise ValueError("Unused evidence gloss dispositions")
    if linked_clauses != reviewed_clauses.keys():
        raise ValueError("Unused commentary clause dispositions")
    layout, position = [], 0
    for start, end, node in sorted(placements, key=lambda span: span[:2]):
        if start < position:
            if any(key in node for key in ("reading", "series_note", "comparison", "sense_display")):
                raise ValueError(f"Overlapping structured display at offset {start}: {node}")
            exceptions.append({"kind": "legacy_presentation_spans_overlap", "offset": start, **node})
            continue
        layout.extend(prose_nodes(text[position:start], aliases, series))
        layout.append(node)
        position = end
    layout.extend(prose_nodes(text[position:], aliases, series))
    model["layout"] = layout
    recovered_readings = defaultdict(list)
    for rid, reading in readings.items():
        recovered_readings[reading["provenance"]["baseline_line"]].append(rid)
    for row in diagnostic_rows:
        line = row["line"]
        if row["kind"] == "unassigned_or_unparsed_reading_lines":
            if line in recovered_readings:
                row.update(disposition="structured_reading_recovered", reading_ids=recovered_readings[line])
            elif decision := non_display.get(str(line)):
                row.update(disposition="not_a_display_reading", reason=decision["reason"])
        elif row["kind"] == "unassigned_root_lines" and line in reviewed_roots:
            row.update(disposition="structured_transliteration_recovered", occurrence=reviewed_roots[line])
        elif row["kind"] == "unparsed_item_lines" and (group := comparison_cases.pop((row["series"], line), None)):
            row.update(disposition="reviewed_comparison_retained", role=group["role"], reason=group["reason"])
        row.setdefault("disposition", "needs_review")
    if comparison_cases:
        raise ValueError("Unused comparison diagnostics dispositions")
    model["legacy_surface_diagnostics"] = diagnostic_rows

    by_reading = defaultdict(list)
    for key, attestation in attestations.items():
        if attestation["verification"] == "verified":
            by_reading[attestation["reading"]].append({**attestation, "id": key})
    for rid, evidence in by_reading.items():
        readings[rid]["earliest_attestation"] = earliest_verified(evidence)
    for aid, decision in (dispositions or {}).get("inherited_cut_bindings", {}).items():
        evidence = attestations.get(aid, {})
        cuts = set(FANQIE.findall(evidence.get("locator") or ""))
        if (not has_inherited_cut_source(evidence) or evidence.get("transmitted_fanqie") is not None
                or len(cuts) < 2 or decision["fanqie"] not in cuts or not decision["reason"].strip()):
            raise ValueError(f"Stale or unsupported inherited cut binding: {aid}")
        evidence["transmitted_fanqie"] = decision["fanqie"]
        evidence["provenance"]["reviewed_inherited_cut_binding"] = decision["reason"]
    exact_cuts = defaultdict(list)
    inherited_cuts = defaultdict(list)
    for aid, attestation in attestations.items():
        reading = readings[attestation["reading"]]
        occurrence = occurrences[reading["occurrence"]]
        key = (occurrence["series"], attestation.get("transmitted_fanqie"), reading["transcription"])
        if (attestation["verification"], attestation["graph_relation"]) == ("verified", "exact"):
            exact_cuts[key].append(aid)
        elif has_inherited_cut_source(attestation) and len(occurrence["graph_tokens"]) == 1:
            inherited_cuts[(*key, attestation["work"], occurrence["graph_tokens"][0])].append(aid)
    for note in notes.values():
        for clause in note.get("clauses", ()):
            if clause["kind"] == "reviewed_fanqie":
                clause["support"] = sorted(exact_cuts[note["target"], clause["fanqie"], clause["transcription"]])
            elif clause["kind"] == "inherited_fanqie_interpretation":
                key = (note["target"], fanqie_evidence_cut(clause), clause["transcription"],
                       clause["work"], clause["graph"])
                clause["support"] = sorted(inherited_cuts[key])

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
        "presentation_counts": dict(Counter(
            key for node in layout for key in
            ("graph", "root", "reading", "sense_display", "footnote", "series_note", "comparison",
             "work", "cross_reference", "fanqie")
            if key in node
        )),
        "printed_character_footnotes": sum(n["kind"] == "printed_character_footnote" for n in notes.values()),
    }
    return model


def unique_disposition_keys(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate key in baseline reading dispositions: {key!r}")
        result[key] = value
    return result


def main() -> None:
    import csv

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-root", type=Path, default=ROOT)
    parser.add_argument("--effective-records", required=True, type=Path)
    destination = parser.add_mutually_exclusive_group(required=True)
    destination.add_argument("--output", type=Path, help="write a single JSON inventory")
    destination.add_argument("--store", type=Path, help="initialize a new private JSONL record store")
    parser.add_argument("--summary", type=Path)
    args = parser.parse_args()
    baseline = json.loads((ROOT / "data/editorial/consolidation_baseline.json").read_bytes())
    registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_bytes())
    dispositions = json.loads((ROOT / "data/editorial/baseline_reading_dispositions.json").read_bytes(),
                              object_pairs_hook=unique_disposition_keys)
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
    if args.store:
        write_store(model, args.store, registry)
    else:
        args.output.write_text(json.dumps(model, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    if args.summary:
        args.summary.write_text(json.dumps(model["summary"], indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
