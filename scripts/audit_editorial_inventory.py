"""Count editorial records and unresolved evidence without counting TeX lines."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from editorial_model import validate_inventory
from editorial_store import load_inventory
from inventory_tex import split_latex_comment
from migrate_editorial_inventory import FANQIE, PROSE_MACRO, published_reading


ROOT = Path(__file__).resolve().parents[1]


def gloss_evidence_queue(model: dict) -> dict:
    graphs, expressions, readings = defaultdict(list), defaultdict(list), defaultdict(list)
    for oid, item in model["occurrences"].items():
        tokens = item["graph_tokens"]
        if len(tokens) == 1 and not tokens[0].startswith("image:"):
            graphs[item["series"], tokens[0]].append(oid)
        else:
            for token in tokens:
                expressions[item["series"], token].append(oid)
    for rid, item in model["readings"].items():
        readings[item["occurrence"], item["transcription"]].append(rid)
    groups = defaultdict(list)
    for row in model["exceptions"]:
        if row["kind"] == "unresolved_legacy_gloss_evidence":
            layer = row["locator"].split("/", 1)[0]
            scope = ("generated" if layer in {"proposed_additions", "canonical_reading_glosses"}
                     else row["locator"])
            key = (row["series"], row["graph"], row["reading"], scope,
                   json.dumps(row["evidence"], sort_keys=True))
            groups[key].append(row)
    queue = []
    for (sid, graph, transcription, _, _), group in groups.items():
        layers = {row["locator"].split("/", 1)[0] for row in group}
        aliases = (len(group) == 2 and group[0]["evidence"].get("id")
                   and layers == {"proposed_additions", "canonical_reading_glosses"})
        for rows in ([group] if aliases else [[row] for row in group]):
            row = rows[0]
            exact_graphs = graphs[sid, graph]
            candidates = sorted(rid for oid in exact_graphs for rid in readings[oid, transcription])
            if row["match_count"] > 1:
                reason = "multiple_reading_displays_match_gloss"
            elif candidates:
                reason = "matching_reading_needs_gloss_or_anchor_review"
            elif exact_graphs:
                reason = "no_matching_reading_on_exact_graph"
            elif expressions[sid, graph]:
                reason = "only_in_graphic_expression"
            else:
                reason = "no_matching_graph_token"
            queue.append({"series": sid, "graph": graph, "transcription": transcription,
                          "locators": sorted(item["locator"] for item in rows),
                          "source_block": row.get("source_block"), "reason": reason,
                          "exact_graph_occurrences": sorted(exact_graphs), "candidate_readings": candidates,
                          "graphic_expression_occurrences": sorted(expressions[sid, graph])})
    return {"review_items": len(queue), "reason_counts": Counter(row["reason"] for row in queue),
            "items": queue}


def fanqie_review(model: dict) -> dict:
    """Find explicit cut strings; a local reading candidate is not a witness identification."""
    local = defaultdict(list)
    for aid, attestation in model["attestations"].items():
        if attestation["verification"] != "verified" or attestation["graph_relation"] != "exact":
            continue
        cut = attestation.get("transmitted_fanqie")
        if not cut:
            continue
        reading = model["readings"][attestation["reading"]]
        sid = model["occurrences"][reading["occurrence"]]["series"]
        local[sid, cut].append({"attestation": aid, "reading": attestation["reading"],
                                "transcription": reading["transcription"], "work": attestation["work"]})
    rows = []
    for nid, note in model["notes"].items():
        if note["kind"] not in {"published_series_note", "published_series_commentary"}:
            continue
        sid = note["target"]
        reviewed = {c["end"] - len(c["fanqie"]): c for c in note.get("clauses", ())
                    if c["kind"] == "reviewed_fanqie"}
        start = 0
        for line, text in enumerate(note["text"].splitlines(keepends=True), 1):
            code = split_latex_comment(text)[0]
            explicit = {match.start(): published_reading(match["interpretation"])
                        for match in PROSE_MACRO.finditer(code) if match["cut"]}
            for match in FANQIE.finditer(code):
                cut = match[1]
                interpretation = explicit.get(match.start())
                approved = reviewed.get(start + match.start())
                candidates = sorted(local[sid, cut], key=lambda item: item["attestation"])
                forms = {item["transcription"] for item in candidates}
                disposition = ("reviewed_interpretation" if approved else "already_paired" if interpretation else
                               "conflicting_local_interpretations" if len(forms) > 1 else
                               "local_candidate_needs_context_check" if forms else
                               "needs_interpretation")
                rows.append({"note": nid, "series": sid, "line_in_note": line,
                             "column": match.start() + 1, "transmitted": cut,
                             "explicit_interpretation": interpretation,
                             "reviewed_interpretation": approved["transcription"] if approved else None,
                             "local_candidates": candidates, "disposition": disposition})
            start += len(text)
    return {"counts": Counter(row["disposition"] for row in rows), "items": rows}


def audit(model: dict) -> dict:
    scopes = defaultdict(lambda: defaultdict(Counter))
    graphs = defaultdict(set)
    graph_tokens = defaultdict(set)
    graph_readings = defaultdict(set)
    sources = defaultdict(Counter)

    def count(series: str, kind: str, label: str) -> None:
        for scope in ("all", series.split("-", 1)[0]):
            scopes[scope][kind][label] += 1

    for sid, series in model["series"].items():
        count(sid, "series", series["kind"])
    for occurrence in model["occurrences"].values():
        sid = occurrence["series"]
        count(sid, "occurrences", occurrence["role"])
        for scope in ("all", sid[:2]):
            graphs[scope].add(tuple(occurrence["graph_tokens"]))
            graph_tokens[scope].update(occurrence["graph_tokens"])
    for reading in model["readings"].values():
        occurrence = model["occurrences"][reading["occurrence"]]
        sid = occurrence["series"]
        count(sid, "reading_gloss_status", reading["gloss_status"])
        count(sid, "reading_verification", reading["verification"])
        count(sid, "reading_earliest_attestation", reading["earliest_attestation"]["status"])
        for scope in ("all", sid[:2]):
            graph_readings[scope].add((tuple(occurrence["graph_tokens"]), reading["transcription"]))
    for sense in model["senses"].values():
        occurrence = model["occurrences"][model["readings"][sense["reading"]]["occurrence"]]
        count(occurrence["series"], "senses", "lexical_text")
    for attestation in model["attestations"].values():
        reading = model["readings"][attestation["reading"]]
        sid = model["occurrences"][reading["occurrence"]]["series"]
        work = attestation.get("work") or "unidentified_work"
        count(sid, "attestation_records", attestation["verification"])
        sources[work][attestation["verification"]] += 1
    for note in model["notes"].values():
        target = note["target"]
        if note["scope"] == "reading":
            target = model["readings"][target]["occurrence"]
        sid = target if note["scope"] == "series" else model["occurrences"][target]["series"]
        count(sid, "notes_by_scope", note["scope"])
        count(sid, "notes_by_disposition", note["disposition"])
        if note["kind"] in {"printed_character_footnote", "printed_series_footnote", "printed_footnote",
                            "published_series_commentary"}:
            count(sid, "apparatus", note["kind"])
        for clause in note.get("clauses", ()):
            count(sid, "reviewed_commentary_clauses", clause["kind"])
    for scope, table in scopes.items():
        table["distinct_inventory"] = {
            "graphic_token_sequences": len(graphs[scope]),
            "non_image_graph_tokens": sum(not token.startswith("image:") for token in graph_tokens[scope]),
            "image_paths": sum(token.startswith("image:") for token in graph_tokens[scope]),
            "graphic_token_sequence_reading_pairs": len(graph_readings[scope]),
        }
    return {
        "corpus": scopes.pop("all"),
        "chapters": scopes,
        "attestation_records_by_work": sources,
        "exception_counts": Counter(record["kind"] for record in model["exceptions"]),
        "gloss_evidence_review": gloss_evidence_queue(model),
        "explicit_fanqie_review": fanqie_review(model),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    model = load_inventory(args.inventory)
    registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_bytes())
    validate_inventory(model, registry)
    args.output.write_text(json.dumps(audit(model), ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                           encoding="utf-8")


if __name__ == "__main__":
    main()
