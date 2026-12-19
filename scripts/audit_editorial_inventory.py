"""Count editorial records and unresolved evidence without counting TeX lines."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from collections.abc import Iterable
import csv
from hashlib import sha256
import json
from pathlib import Path
import re

from editorial_mc_display import cut_form, display_mc
from editorial_model import has_inherited_cut_source, validate_inventory
from editorial_store import load_inventory
from export_editorial_publication import load_publication, publication_payload
from inventory_tex import split_latex_comment
from migrate_editorial_inventory import ANNOTATED_FANQIE, BARE_FANQIE, FANQIE, PROSE_MACRO, published_reading, replay
from render_editorial_book import verify_semantic_surfaces


ROOT = Path(__file__).resolve().parents[1]
CUT_LABEL_BEFORE = re.compile(
    r"\b(?:cut|fanqie)\b(?:\s+(?:at|as|is|prints|reads|transmitted|written))*\s*[:,]?\s*$",
    re.IGNORECASE,
)
CUT_LABEL_AFTER = re.compile(r"\s+(?:cut|fanqie)\b", re.IGNORECASE)
CUT_CITATION_CUE = re.compile(
    r"\b(?:at|under)\s+(?:(?:level|rising|departing|checked)\s+)?$", re.IGNORECASE
)
CUT_DESCRIPTION_CUE = re.compile(
    r"\b(?:exact|received|transmitted|printed|later|voiced|unvoiced|level|rising|departing|checked)\s+$",
    re.IGNORECASE,
)
CUT_NEARBY_NOUN = re.compile(r"\s+(?:small rhyme|heads?|entries|entry|group|word)\b", re.IGNORECASE)
CUT_RELATION_CUE = re.compile(
    r"\b(?:has|gives|takes|with|both|cites|before|and|from|as|to|of|beside|versus)\s+$", re.IGNORECASE
)
WORDING_CUE = re.compile(
    r"(?:^|(?<=[.!?;])\s+|(?<=\\par)\s*)"
    r"(?P<cue>Keep|Retain|Preserve|Do not|Leave|Record|Use|Treat|Put|Place|Move)\b"
)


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


def missing_gloss_queue(model: dict) -> dict:
    """Find comparison candidates without transferring glosses between displays."""
    glossed_readings = {sense["reading"] for sense in model["senses"].values()}
    occurrences = model["occurrences"]
    exact, sibling = defaultdict(list), defaultdict(list)

    def key(reading):
        return tuple(occurrences[reading["occurrence"]]["graph_tokens"]), reading["transcription"]

    for rid in sorted(glossed_readings):
        reading = model["readings"][rid]
        exact[key(reading)].append(rid)
        sibling[reading["occurrence"]].append(rid)
    items = []
    for rid, reading in sorted(model["readings"].items()):
        if reading["gloss_status"] != "missing":
            continue
        occurrence = occurrences[reading["occurrence"]]
        series = occurrence["series"]
        candidates = exact[key(reading)]
        local = [other for other in candidates
                 if occurrences[model["readings"][other]["occurrence"]]["series"] == series]
        other_readings = [other for other in sibling[reading["occurrence"]] if other not in candidates]
        reason = ("same_graph_and_reading_in_series" if local else
                  "same_graph_and_reading_in_other_series" if candidates else
                  "only_other_readings_glossed_on_occurrence" if other_readings else "no_gloss_comparison")
        items.append({"reading": rid, "series": series, "reason": reason, "exact_candidates": candidates,
                      "other_readings_on_occurrence": other_readings})
    return {"readings": len(items), "reason_counts": Counter(row["reason"] for row in items), "items": items}


def fanqie_review(model: dict) -> dict:
    """Find explicit cut strings; a local reading candidate is not a witness identification."""
    reviewed_dispositions = {
        "inherited_fanqie_interpretation": "reviewed_inherited_interpretation",
        "reviewed_fanqie": "reviewed_interpretation",
        "reviewed_unpaired_fanqie": "reviewed_unpaired",
    }
    local = defaultdict(list)
    inherited = defaultdict(list)
    for aid, attestation in model["attestations"].items():
        cut = attestation.get("transmitted_fanqie")
        if not cut:
            continue
        reading = model["readings"][attestation["reading"]]
        occurrence = model["occurrences"][reading["occurrence"]]
        sid = occurrence["series"]
        candidate = {"attestation": aid, "reading": attestation["reading"],
                     "transcription": display_mc(reading), "work": attestation["work"]}
        if attestation["verification"] == "verified" and attestation["graph_relation"] == "exact":
            local[sid, cut].append(candidate)
        elif has_inherited_cut_source(attestation) and len(occurrence["graph_tokens"]) == 1:
            inherited[sid, cut].append({**candidate, "graph": occurrence["graph_tokens"][0]})
    rows = []
    inherited_counts = Counter()
    for nid, note in model["notes"].items():
        if note["kind"] not in {"published_series_note", "published_series_commentary"}:
            continue
        sid = note["target"]
        reviewed = {c["end"] - len(c["fanqie"]): c for c in note.get("clauses", ())
                    if c["kind"] in reviewed_dispositions}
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
                derived = approved and ("pass2" in approved or "editorial_cut" in approved)
                disposition = ("reviewed_editorial_interpretation" if approved and "editorial_cut" in approved else
                               "reviewed_independent_derivation" if derived else
                               reviewed_dispositions[approved["kind"]] if approved else
                               "already_paired" if interpretation else
                               "conflicting_local_interpretations" if len(forms) > 1 else
                               "local_candidate_needs_context_check" if forms else
                               "needs_interpretation")
                inherited_candidates = sorted(inherited[sid, cut], key=lambda item: item["attestation"])
                if not approved and not interpretation:
                    inherited_forms = {item["transcription"] for item in inherited_candidates}
                    review = ("no_local_inherited_interpretation" if not inherited_forms else
                              "one_local_inherited_interpretation" if len(inherited_forms) == 1 else
                              "multiple_local_inherited_interpretations")
                    inherited_counts[review] += 1
                rows.append({"note": nid, "series": sid, "line_in_note": line,
                             "column": match.start() + 1, "transmitted": cut,
                             "explicit_interpretation": interpretation,
                             "reviewed_interpretation": cut_form(approved) if approved else None,
                             "unpaired_reason": approved.get("reason") if approved and not derived else None,
                             "local_candidates": candidates, "inherited_candidates": inherited_candidates,
                             "disposition": disposition})
            start += len(text)
    rows.sort(key=lambda row: (row["series"], row["note"], row["line_in_note"], row["column"]))
    return {"counts": Counter(row["disposition"] for row in rows),
            "inherited_screening_counts": inherited_counts, "items": rows}


def suffixless_fanqie_screen(model: dict) -> dict:
    """Queue plausible bare spellings without assigning readings or source claims."""
    local = defaultdict(set)
    for aid, attestation in model["attestations"].items():
        cut = attestation.get("transmitted_fanqie")
        if not cut:
            continue
        spelling = cut[:-1] if FANQIE.fullmatch(cut) else cut
        if BARE_FANQIE.fullmatch(spelling):
            reading = model["readings"][attestation["reading"]]
            sid = model["occurrences"][reading["occurrence"]]["series"]
            local[sid, spelling].add(aid)
    rows = []
    for nid, note in model["notes"].items():
        if note["kind"] not in {"published_series_note", "published_series_commentary"}:
            continue
        sid = note["target"]
        reviewed = {c["end"] - len(c["fanqie"]): c for c in note.get("clauses", ())
                    if c["kind"] == "reviewed_unpaired_fanqie" or "evidence_fanqie" in c}
        excluded = {c["start"] + c["original"].index(c["non_fanqie"]): c["non_fanqie"]
                    for c in note.get("clauses", ()) if "non_fanqie" in c}
        start = 0
        for line, text in enumerate(note["text"].splitlines(keepends=True), 1):
            code = split_latex_comment(text)[0]
            annotated = list(ANNOTATED_FANQIE.finditer(code))
            for match in annotated + list(BARE_FANQIE.finditer(code)):
                spelling = match[0]
                interrupted = match in annotated
                if not interrupted and any(c.start() <= match.start() < c.end() for c in annotated):
                    continue
                candidates = local.get((sid, spelling), ())
                labelled = (CUT_LABEL_BEFORE.search(code[:match.start()])
                            or CUT_LABEL_AFTER.match(code, match.end()))
                approval = reviewed.get(start + match.start())
                if approval and approval["fanqie"] != spelling:
                    approval = None
                non_cut = excluded.get(start + match.start()) == spelling
                if interrupted or labelled or candidates or approval:
                    before = code[:match.start()]
                    citation_cue = bool(CUT_CITATION_CUE.search(before))
                    hint = None
                    if candidates and not (interrupted or labelled or approval or non_cut or citation_cue):
                        if CUT_DESCRIPTION_CUE.search(before):
                            hint = "reading_or_witness_description"
                        elif CUT_NEARBY_NOUN.match(code, match.end()):
                            hint = "following_head_or_group_noun"
                        elif CUT_RELATION_CUE.search(before):
                            hint = "relation_or_coordination"
                        else:
                            hint = "other"
                    rows.append({"note": nid, "series": sid, "line_in_note": line,
                                 "column": match.start() + 1, "spelling": spelling,
                                 "basis": ("interposed_annotation" if interrupted else
                                           "labelled_context" if labelled else
                                           "same_series_cut_spelling" if candidates else "manual_review"),
                                 "citation_cue": citation_cue,
                                 "uncued_context_hint": hint,
                                 "local_candidates": sorted(candidates),
                                 "disposition": ("reviewed_not_fanqie" if non_cut else
                                                 "reviewed_editorial_interpretation" if approval and "editorial_cut" in approval else
                                                 "reviewed_independent_derivation" if approval and "pass2" in approval else
                                                 "reviewed_inherited_interpretation" if approval and
                                                 "evidence_fanqie" in approval else
                                                 "reviewed_unpaired" if approval else "candidate"),
                                 "unpaired_reason": approval.get("reason") if approval and not cut_form(approval) else None})
            start += len(text)
    rows.sort(key=lambda row: (row["series"], row["note"], row["line_in_note"], row["column"]))
    return {"screened_mentions": len(rows), "distinct_spellings": len({row["spelling"] for row in rows}),
            "basis_counts": Counter(row["basis"] for row in rows),
            "disposition_counts": Counter(row["disposition"] for row in rows),
            "open_same_spelling_counts": Counter("citation_cue" if row["citation_cue"] else "no_citation_cue"
                                                 for row in rows if row["basis"] == "same_series_cut_spelling"
                                                 and row["disposition"] == "candidate"),
            "open_uncued_context_counts": Counter(row["uncued_context_hint"] for row in rows
                                                  if row["uncued_context_hint"] is not None),
            "items": rows}


def commentary_wording_screen(model: dict) -> dict:
    """Locate likely internal-style instructions without classifying the propositions."""
    rows = []
    for nid, note in model["notes"].items():
        if note["kind"] not in {"published_series_note", "published_series_commentary"}:
            continue
        replacements = [(clause["start"], clause["end"]) for clause in note.get("clauses", ())
                        if clause["kind"] in {"editorial_instruction_with_public_explanation",
                                              "reviewed_scholarly_clarification"}]
        start = 0
        for line, text in enumerate(note["text"].splitlines(keepends=True), 1):
            code = split_latex_comment(text)[0]
            for match in WORDING_CUE.finditer(code):
                position = start + match.start("cue")
                if not any(left <= position < right for left, right in replacements):
                    rows.append({"note": nid, "series": note["target"], "line_in_note": line,
                                 "column": match.start("cue") + 1, "cue": match["cue"]})
            start += len(text)
    rows.sort(key=lambda row: (row["series"], row["note"], row["line_in_note"], row["column"]))
    return {"candidate_mentions": len(rows), "candidate_series": len({row["series"] for row in rows}),
            "cue_counts": Counter(row["cue"] for row in rows), "items": rows}


def screen_fanqie_sources(cuts: set[str], shengfu: Iterable[dict], mand2mc: Iterable[dict]) -> dict:
    """Retain exact graph joins across tables as candidates, never witness verification."""
    pairs = {cut.removesuffix("切").removesuffix("反") for cut in cuts}
    sources = defaultdict(list)
    for row in shengfu:
        spelling = row["normalized_fanqie"]
        pair = spelling.removesuffix("切").removesuffix("反")
        if pair in pairs and row["normalized_character"]:
            sources[pair].append(row)
    graphs = {row["normalized_character"] for rows in sources.values() for row in rows}
    mc = defaultdict(list)
    for row in mand2mc:
        graph, form = row["normalized_character"], row["normalized_mc_nwh"]
        if graph in graphs and form:
            mc[graph].append({"row": row["source_row_number"], "transcription": form,
                              "guangyun_locator": row["normalized_guangyun"]})
    screened = {}
    for pair, rows in sorted(sources.items()):
        evidence = [{"shengfu_row": row["source_row_number"], "graph": row["normalized_character"],
                     "shengfu_normalized_fanqie": row["normalized_fanqie"],
                     "shengfu_normalized_source": row["normalized_source"],
                     "mand2mc_exact_graph_candidates": mc[row["normalized_character"]]} for row in rows]
        forms = sorted({item["transcription"] for row in evidence for item in row["mand2mc_exact_graph_candidates"]})
        screened[pair] = {"forms": forms, "evidence": evidence}
    return {"screened_pairs": len(pairs), "pairs_with_shengfu_rows": len(screened),
            "pairs_with_mand2mc_forms": sum(bool(item["forms"]) for item in screened.values()),
            "pairs_with_multiple_recorded_forms": sum(len(item["forms"]) > 1 for item in screened.values()),
            "exact_spelling_candidates": screened}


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
        if occurrence.get("display_status") == "implicit":
            count(sid, "nonprinting_occurrences", "comment_anchored")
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
    for comparison in model.get("comparisons", {}).values():
        count(comparison["series"], "comparisons", "graphic_comparison")
        for _ in comparison["readings"]:
            count(comparison["series"], "comparisons", "comparative_reading_surface")
    for note in model["notes"].values():
        target = note["target"]
        if note["scope"] == "reading":
            target = model["readings"][target]["occurrence"]
        if note["scope"] == "series":
            sid = target
        elif note["scope"] == "comparison":
            sid = model["comparisons"][target]["series"]
        else:
            sid = model["occurrences"][target]["series"]
        count(sid, "notes_by_scope", note["scope"])
        count(sid, "notes_by_disposition", note["disposition"])
        if note["kind"] in {"printed_character_footnote", "printed_series_footnote", "printed_footnote",
                            "printed_comparison_footnote",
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
        "missing_gloss_review": missing_gloss_queue(model),
        "explicit_fanqie_review": fanqie_review(model),
        "suffixless_fanqie_screen": suffixless_fanqie_screen(model),
        "commentary_wording_screen": commentary_wording_screen(model),
        "legacy_surface_diagnostics": model.get("legacy_surface_diagnostics", []),
        "prior_reading_verifications": {
            "counts": Counter(row["disposition"] for row in model.get("prior_reading_verifications", ())),
            "items": model.get("prior_reading_verifications", []),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--frozen-tex", type=Path, help="require the compatibility replay to match this frozen TeX")
    parser.add_argument("--semantic-tex", type=Path, help="require ordered scholarly surfaces to match this proof TeX")
    parser.add_argument("--publication", type=Path, help="require the entire public projection to match the inventory")
    parser.add_argument("--summary-only", action="store_true", help="omit detailed locators and evidence candidates")
    parser.add_argument("--shengfu", type=Path, help="optionally screen the imported Shengfu CSV for explicit cuts")
    parser.add_argument("--mand2mc", type=Path, help="with --shengfu, report authorial forms from the imported CSV")
    args = parser.parse_args()
    if bool(args.shengfu) != bool(args.mand2mc):
        parser.error("--shengfu and --mand2mc must be supplied together")
    model = load_inventory(args.inventory)
    registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_bytes())
    validate_inventory(model, registry)
    result = audit(model)
    if args.frozen_tex:
        baseline = args.frozen_tex.read_bytes()
        compatibility = replay(model).encode("utf-8")
        if compatibility != baseline:
            parser.error("compatibility replay differs from --frozen-tex")
        result["frozen_tex_equivalence"] = {
            "status": "exact_compatibility_replay", "baseline_ref": model.get("baseline_ref"),
            "sha256": sha256(baseline).hexdigest(),
            "reviewed_public_changes": dict(Counter(c["kind"] for note in model["notes"].values()
                                                     for c in note.get("clauses", ())
                                                     if c["kind"] != "reviewed_unpaired_fanqie")),
        }
    if args.semantic_tex:
        proof = args.semantic_tex.read_bytes()
        try:
            surfaces = verify_semantic_surfaces(model, registry, proof.decode("utf-8"))
        except ValueError as exc:
            parser.error(str(exc))
        result["semantic_tex_surfaces"] = {"sha256": sha256(proof).hexdigest(), "ordered_counts": surfaces}
    if args.publication:
        try:
            published, metadata = verify_publication_projection(model, registry, args.publication)
        except ValueError as exc:
            parser.error(str(exc))
        result["publication_equivalence"] = {
            "status": "exact_semantic_projection",
            "sha256": sha256(published.encode("utf-8")).hexdigest(),
            "active_series": len(metadata["active_series"]),
            "ordered_counts": metadata["semantic_surface_counts"],
        }
    if args.shengfu:
        cuts = {item["transmitted"] for item in result["explicit_fanqie_review"]["items"]}
        with args.shengfu.open(encoding="utf-8-sig", newline="") as shengfu, \
             args.mand2mc.open(encoding="utf-8-sig", newline="") as mand2mc:
            result["phonological_table_screening"] = screen_fanqie_sources(
                cuts, csv.DictReader(shengfu), csv.DictReader(mand2mc)
            )
    if args.summary_only:
        for key in ("gloss_evidence_review", "missing_gloss_review",
                    "explicit_fanqie_review", "suffixless_fanqie_screen", "commentary_wording_screen",
                    "prior_reading_verifications"):
            result[key].pop("items")
        result["legacy_surface_diagnostics"] = Counter(
            row["disposition"] for row in result["legacy_surface_diagnostics"]
        )
        if "phonological_table_screening" in result:
            result["phonological_table_screening"].pop("exact_spelling_candidates")
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                           encoding="utf-8")


def verify_publication_projection(model: dict, registry: dict, directory: Path) -> tuple[str, dict]:
    published, metadata = load_publication(directory)
    expected, expected_metadata = publication_payload(model, registry)
    if published.encode("utf-8") != expected or metadata != expected_metadata:
        raise ValueError("Public projection differs from the declared editorial inventory")
    return published, metadata


if __name__ == "__main__":
    main()
