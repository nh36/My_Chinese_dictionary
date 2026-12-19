#!/usr/bin/env python3
"""Apply private Pass 3 decisions and rebuild the visible-reading queue."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

from audit_editorial_inventory import gloss_evidence_queue
from editorial_mc_display import display_mc
from editorial_model import earliest_verified, mint_id
from editorial_store import ROOT, load_inventory, write_store
from migrate_editorial_inventory import replay
from render_editorial_book import (reading_attestation_index, reading_attestation_label,
                                   reviewed_prose, suppress_reading)


HAN_EXPRESSION = r"[\u3400-\u9fff\U00020000-\U000323af]{2,}"
CITATION_ONLY = re.compile(
    r"(?:in (?:the (?:expression|phrase|compound) )?|used in |only in |see )("
    + HAN_EXPRESSION + r")[.!]?", re.IGNORECASE
)
NO_DEFINITION = re.compile(
    r"^(?:(?:a (?:separately )?headed (?:\w+ )?reading |a head with )"
    r"|(?:an? (?:alternate|alternative) (?:reading|pronunciation) of [^;]+;\s*))?"
    r"(?:no (?:separate )?|without (?:a |an |any )?)(?:gloss|definition)\b",
    re.IGNORECASE,
)


def visible_readings(model):
    result = defaultdict(list)
    for index, node in enumerate(model["layout"]):
        if (rid := node.get("reading")) and not suppress_reading(node, model["readings"][rid]):
            result[rid].append((index, node.get("sense")))
    return result


def source_labels(model, registry):
    witnesses = reading_attestation_index(model["attestations"])
    return Counter(label for rid, sites in visible_readings(model).items()
                   if (label := reading_attestation_label(witnesses[rid], registry))
                   for _ in sites)


def gloss_queue(model):
    visible = visible_readings(model)
    pilot = model.get("pass3", {})
    attestations = defaultdict(list)
    for aid, row in model["attestations"].items():
        attestations[row["reading"]].append(aid)
    items = []
    for rid, sites in visible.items():
        reading = model["readings"][rid]
        graph = model["occurrences"][reading["occurrence"]]
        reviewed = pilot.get("glosses", {}).get(rid, {})
        for index, sense in sites:
            applied = reviewed and reviewed["original_sense"] == sense
            english = model["senses"][sense]["english"] if sense else None
            if applied:
                english = reviewed["english"]
            bare_citation = CITATION_ONLY.fullmatch(english.strip()) if english else None
            placeholder = english and NO_DEFINITION.match(english.strip())
            if applied and not (bare_citation or placeholder):
                continue
            incomplete = (bare_citation or placeholder
                          or reading["gloss_status"] in {"needs_revision", "known_not_incorporated"})
            triage = ("incomplete" if incomplete
                      else "missing" if sense is None and reading["gloss_status"] == "missing" else None)
            if triage:
                items.append({"reading": rid, "occurrence": reading["occurrence"], "layout": index,
                              "sense": sense, "series": graph["series"], "graphs": graph["graph_tokens"],
                              "original": reading["transcription"], "display": display_mc(reading),
                              "triage": triage, "attestations": sorted(attestations[rid]),
                              "hold": pilot.get("holds", {}).get(rid)})
                if bare_citation:
                    items[-1]["expression"] = bare_citation[1]
    evidence = gloss_evidence_queue(model)["items"]
    for item in evidence:
        item["candidate_readings"] = [rid for rid in item["candidate_readings"] if rid in visible]
    evidence = [item for item in evidence if not item["candidate_readings"]
                or any(rid not in pilot.get("glosses", {}) for rid in item["candidate_readings"])]
    expressions = []
    cue = re.compile(r"\b(?:phrase|expression|quotation|wording|reads|quotes|cites)\s+(" + HAN_EXPRESSION + ")")
    for nid, note in model["notes"].items():
        if not note.get("text") or note.get("disposition") != "public":
            continue
        prose = reviewed_prose(note)
        glossed = pilot.get("expressions", {}).get(nid, {})
        for match in cue.finditer(prose):
            if match[1] not in glossed and not re.match(r"\s*[‘“`(]", prose[match.end():]):
                expressions.append({"note": nid, "series_or_target": note["target"],
                                    "offset": match.start(1), "expression": match[1]})
    return {"visible_readings": len(visible), "visible_occurrences": sum(map(len, visible.values())),
            "counts": Counter(item["triage"] for item in items), "items": items,
            "legacy_evidence_candidates": evidence, "expression_candidates": expressions,
            "explicit_holds": pilot.get("holds", {})}


def apply_decisions(model, decisions, registry):
    baseline = replay(model)
    if "pass3" in model:
        raise ValueError("Expected the reviewed Pass 2 store, without Pass 3 overlays")
    visible = visible_readings(model)
    overlays = {"glosses": {}, "commentary": decisions["commentary"],
                "holds": decisions["holds"], "expressions": decisions["expressions"],
                "source_reviews": decisions.get("source_reviews", {}),
                "heading_links": decisions.get("heading_links", {}),
                "inventory_edits": decisions.get("inventory_edits", [])}
    by_reading = defaultdict(list)
    for aid, a in model["attestations"].items():
        by_reading[a["reading"]].append({**a, "id": aid})
    for rid, decision in decisions["glosses"].items():
        reading = model["readings"][rid]
        graph = model["occurrences"][reading["occurrence"]]
        sense = decision["original_sense"]
        english = model["senses"][sense]["english"] if sense else None
        if ((graph["series"], graph["graph_tokens"], reading["transcription"], display_mc(reading), english)
                != (decision["series"], [decision["graph"]], decision["original"], decision["display"],
                    decision["previous_english"]) or not decision["english"].strip()
                or not decision["sources"] or sum(s == sense for _, s in visible[rid]) != 1):
            raise ValueError(f"Stale Pass 3 reading/gloss anchor: {rid}")
        overlays["glosses"][rid] = decision
    for rid, decision in overlays["source_reviews"].items():
        reading = model["readings"][rid]
        graph = model["occurrences"][reading["occurrence"]]
        if (rid not in visible or not decision["sources"] or
                (graph["series"], graph["graph_tokens"], reading["transcription"], display_mc(reading)) !=
                (decision["series"], [decision["graph"]], decision["original"], decision["display"])):
            raise ValueError(f"Stale Pass 3 source anchor: {rid}")
    batches = ((rid, decision, source_only) for source_only, rows in
               ((False, overlays["glosses"]), (True, overlays["source_reviews"]))
               for rid, decision in rows.items())
    for rid, decision, source_only in batches:
        reading = model["readings"][rid]
        for source in decision["sources"]:
            work, resource, cut = (source.get(k) for k in ("work", "resource", "cut"))
            locator, relation = source["locator"], source["relation"]
            secondary = relation == "secondary_reading"
            if (not locator.strip() or not source["basis"].strip()
                    or (secondary and (work is not None or cut is not None
                                       or resource not in registry.get("resources", {})
                                       or source.get("reading") != display_mc(reading)))
                    or (not secondary and (work not in registry["works"] or not cut
                                           or relation not in {"headed", "headed_cross_reference",
                                                               "variant", "comparison"}))):
                raise ValueError(f"Invalid Pass 3 source: {rid}")
            if relation in {"headed", "headed_cross_reference"} and not any(
                    a["work"] == work and a["verification"] == "verified" and a["graph_relation"] == "exact"
                    and (not source_only or (a.get("edition"), a.get("locator"), a.get("transmitted_fanqie"))
                         == (source.get("edition"), locator, cut))
                    for a in by_reading[rid]):
                edition = source.get("edition")
                identity = (edition or "", cut) if source_only else ()
                aid = mint_id("attestation", "pass3", rid, work, locator, *identity)
                date = (registry.get("editions", {}).get(edition, {}).get("date_range")
                        or registry["works"][work].get("date_range"))
                item = {"reading": rid, "work": work, "edition": edition, "locator": locator,
                        "graph": decision["graph"], "transmitted_fanqie": cut,
                        "interpreted_reading": reading["transcription"], "graph_relation": "exact",
                        "verification": "verified", "date_range": date,
                        "chinese_definition": source["basis"], "provenance": {"pass": 3, "source": source}}
                model["attestations"][aid] = item
                by_reading[rid].append({**item, "id": aid})
                reading["earliest_attestation"] = earliest_verified(by_reading[rid])
    for rid, hold in overlays["holds"].items():
        reading = model["readings"][rid]
        graph = model["occurrences"][reading["occurrence"]]
        if (rid in overlays["glosses"] or rid not in visible
                or (graph["series"], graph["graph_tokens"], reading["transcription"])
                != (hold["series"], [hold["graph"]], hold["original"]) or not hold["question"].strip()):
            raise ValueError(f"Stale Pass 3 scholarly hold: {rid}")
    for nid, rows in overlays["expressions"].items():
        prose = reviewed_prose(model["notes"][nid])
        edits = overlays["commentary"].get(nid, ())
        for expression, evidence in rows.items():
            if (expression not in prose or not all(evidence.get(k) for k in ("work", "locator", "english"))
                    or not any(expression in edit["form"] and evidence["english"] in edit["form"] for edit in edits)):
                raise ValueError(f"Stale or unrendered Pass 3 expression gloss: {nid}")
    model["pass3"] = overlays
    if replay(model) != baseline:
        raise ValueError("Pass 3 changed the frozen replay")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inventory", "decisions", "store", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    model = load_inventory(args.inventory)
    registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_bytes())
    old_queue, old_labels = gloss_queue(model), source_labels(model, registry)
    apply_decisions(model, json.loads(args.decisions.read_bytes()), registry)
    new_queue, new_labels = gloss_queue(model), source_labels(model, registry)
    write_store(model, args.store, registry)
    with args.report.open("x", encoding="utf-8") as stream:
        json.dump({"baseline": old_queue, "current": new_queue,
                   "labels": {"baseline": old_labels, "current": new_labels,
                              "earned": new_labels - old_labels}},
                  stream, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
