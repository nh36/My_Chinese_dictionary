"""Vocabulary and integrity rules for the versioned editorial inventory."""

from __future__ import annotations

from collections import defaultdict
from hashlib import sha256
import json
import re

from editorial_fanqie import ANNOTATED_FANQIE, spellers, split_hill
from editorial_graphics import check_added_root, graphic_transliteration
from editorial_mc_display import cut_form, display_mc


VERSION = 1
SERIES_ID = re.compile(r"[0-9]{2}-[0-9]{2}")
SERIES_KINDS = {"table", "cross_reference", "inactive", "proposed"}
GLOSS_STATUSES = {"present", "needs_revision", "known_not_incorporated", "missing", "not_applicable"}
FANQIE_CLAUSES = {"reviewed_fanqie", "inherited_fanqie_interpretation"}


def fanqie_evidence_cut(clause: dict) -> str:
    cut = clause["fanqie"]
    cited = clause.get("evidence_fanqie", cut)
    if "evidence_fanqie" in clause and (clause["kind"] != "inherited_fanqie_interpretation"
                                       or cited not in (cut + "切", cut + "反")):
        raise ValueError("A bare fanqie pairing must preserve both transmitted spellers")
    return cited
READING_STATUSES = {"attested", "inherited", "comparative", "disputed", "unclassified"}
VERIFICATIONS = {"verified", "specified_unverified", "unspecified", "unreviewed"}
GRAPH_RELATIONS = {"exact", "variant", "comparative", "unresolved"}
PRINTED_FOOTNOTES = {"printed_character_footnote", "printed_comparison_footnote",
                     "printed_series_footnote", "printed_footnote"}
SERIES_PROSE = {"published_series_note", "published_series_commentary"}


def mint_id(kind: str, *birth_anchor: str) -> str:
    """Mint once from immutable migration locators, not mutable field values."""
    digest = sha256(json.dumps(birth_anchor, ensure_ascii=False).encode("utf-8")).hexdigest()
    return f"{kind}-{digest[:24]}"


def title_aliases(registry: dict) -> dict[str, str]:
    result = {}
    for key, work in registry["works"].items():
        for alias in (work["title"], work["pinyin"], *work["aliases"]):
            previous = result.setdefault(alias.casefold(), key)
            if previous != key:
                raise ValueError(f"Ambiguous work title: {alias}")
    return result


def validate_registry(registry: dict) -> None:
    if registry["format_version"] != VERSION:
        raise ValueError("Unsupported source registry version")
    title_aliases(registry)
    identities: set[str] = set()
    for collection in ("works", "editions", "witnesses", "resources"):
        for key, entry in registry[collection].items():
            if key in identities:
                raise ValueError(f"Duplicate registry identity: {key}")
            identities.add(key)
            if collection in {"editions", "witnesses"} and entry["work"] not in registry["works"]:
                raise ValueError(f"Unknown work for {key}")
            if edition := entry.get("edition"):
                if registry["editions"].get(edition, {}).get("work") != entry["work"]:
                    raise ValueError(f"Wrong edition for {key}")
            if date := entry.get("date_range"):
                if len(date) != 2 or not all(type(y) is int for y in date) or date[0] > date[1]:
                    raise ValueError(f"Invalid date range for {key}")


def earliest_verified(attestations: list[dict]) -> dict:
    """Do not resolve overlapping ranges or treat a resource date as a witness date."""
    exact = [a for a in attestations if a["verification"] == "verified"
             and a["graph_relation"] == "exact"]
    if not exact:
        return {"status": "not_established", "attestation": None}
    if any(not a.get("date_range") for a in exact):
        return {"status": "verified_but_not_ordered", "attestation": None}
    ordered = sorted(exact, key=lambda a: a["date_range"])
    first, *others = ordered
    if any(first["date_range"][1] >= a["date_range"][0] for a in others):
        return {"status": "verified_but_not_ordered", "attestation": None}
    return {"status": "earliest_currently_verified", "attestation": first["id"]}


def earliest_verified_work(attestations):
    """Identify the work even when its individual witnesses cannot be ordered."""
    exact = [a for a in attestations if a["verification"] == "verified"
             and a["graph_relation"] == "exact"]
    works = {a["work"] for a in exact}
    if len(works) < 2:
        return next(iter(works), None)
    return next((a["work"] for a in exact if a.get("date_range") and all(
        b["work"] == a["work"] or (b.get("date_range") and a["date_range"][1] < b["date_range"][0])
        for b in exact)), None)


def has_inherited_cut_source(attestation: dict) -> bool:
    """A cited work can support interpretation without identifying a witness passage."""
    return bool(attestation.get("verification") in {"specified_unverified", "unspecified"}
                and attestation.get("work")
                and (attestation.get("locator") or (attestation.get("source_ref") or {}).get("url")))


def valid_fanqie_derivation(clause, readings, attestations, registry):
    derived = clause["pass2"]
    phonology = derived["phonology"]
    source = derived["attestation"]
    cut = clause["fanqie"]
    pair, work = phonology["spellers"], phonology["work"]
    onset, rime = phonology["onset"], phonology["rime"]
    if (not spellers(cut) or spellers(pair) != pair
            or work not in registry["works"]
            or source["work"] not in registry["works"]
            or not source["reason"].strip() or source["status"] != "inherited_claim_not_reverified"
            or source["work"] != work
            or (pair != spellers(cut) and not phonology.get("variant_evidence"))
            or (ANNOTATED_FANQIE.fullmatch(cut) and not phonology.get("annotation_evidence"))
            or derived["transcription"] != phonology["reading"]
            or split_hill(derived["transcription"]) != (onset, rime)):
        return False
    for role, key in enumerate(("upper_basis", "lower_basis", "whole_basis")):
        ids = phonology[key]
        if not ids or len(ids) != len(set(ids)):
            return False
        for aid in ids:
            attestation = attestations.get(aid, {})
            text = attestation.get("transmitted_fanqie") or ""
            other = spellers(text)
            form = readings.get(attestation.get("reading"), {}).get("transcription") or ""
            parts = split_hill(form)
            if (not other or ANNOTATED_FANQIE.fullmatch(text) or not parts or attestation["work"] != work
                   or not (attestation["verification"] == "verified" or has_inherited_cut_source(attestation))):
                return False
            if role == 2:
                if other != pair or form != derived["transcription"]:
                   return False
            elif other == pair or other[role] != pair[role] or parts[role] != (onset, rime)[role]:
                return False
    return True


def validate_inventory(model: dict, registry: dict) -> None:
    validate_registry(registry)
    if model["format_version"] != VERSION:
        raise ValueError("Unsupported editorial inventory version")
    series = model["series"]
    occurrences = model["occurrences"]
    readings = model["readings"]
    senses = model["senses"]
    attestations = model["attestations"]
    notes = model["notes"]
    comparisons = model.get("comparisons", {})
    for sid, item in series.items():
        if not SERIES_ID.fullmatch(sid) or item["kind"] not in SERIES_KINDS:
            raise ValueError(f"Invalid series: {sid}")
        if any(target not in series for target in item["cross_references"]):
            raise ValueError(f"Unknown series cross-reference in {sid}")
        if item["kind"] == "cross_reference" and not item["cross_references"]:
            raise ValueError(f"Cross-reference entry has no destination: {sid}")
    for oid, item in occurrences.items():
        sid = item["series"]
        if series.get(sid, {}).get("kind") != "table":
            raise ValueError(f"Occurrence outside an ordinary table: {oid}")
        if not item["graphic_expression"] or not item["graph_tokens"]:
            raise ValueError(f"Unidentified graph occurrence: {oid}")
        for root in item.get("transliterations", {}).values():
            if "graphic_presentation" in root:
                graphic_transliteration(root)
            if "graphic_addition" in root:
                check_added_root(root)
                anchor = root["graphic_addition"]["reading"]
                if readings.get(anchor, {}).get("occurrence") != oid:
                    raise ValueError(f"Graphic addition is not anchored to its own reading: {oid}")
        visited = {oid}
        parent = item["parent"]
        while parent is not None:
            if parent in visited or occurrences.get(parent, {}).get("series") != sid:
                raise ValueError(f"Invalid phonetic parent chain for {oid}: {parent}")
            visited.add(parent)
            parent = occurrences[parent]["parent"]
    by_reading = defaultdict(list)
    for aid, item in attestations.items():
        rid = item["reading"]
        if rid not in readings or item["verification"] not in VERIFICATIONS:
            raise ValueError(f"Invalid attestation: {aid}")
        if item["graph_relation"] not in GRAPH_RELATIONS:
            raise ValueError(f"Invalid attested graph relation: {aid}")
        work, edition, witness, resource = (item.get(k) for k in ("work", "edition", "witness", "resource"))
        if work is not None and work not in registry["works"]:
            raise ValueError(f"Unknown attested work: {aid}")
        if edition is not None and (edition not in registry["editions"]
                                    or registry["editions"][edition]["work"] != work):
            raise ValueError(f"Invalid attested edition: {aid}")
        if witness is not None and (witness not in registry["witnesses"]
                                     or registry["witnesses"][witness]["work"] != work):
            raise ValueError(f"Invalid attested witness: {aid}")
        if resource is not None and resource not in registry["resources"]:
            raise ValueError(f"Invalid attestation resource: {aid}")
        if item["verification"] == "verified" and not (work and item.get("locator") and item.get("graph")):
            raise ValueError(f"Verified attestation lacks a historical source or graph locator: {aid}")
        owner = occurrences.get(readings[rid]["occurrence"], {})
        if item["graph_relation"] == "exact" and item.get("graph") not in owner.get("graph_tokens", ()):
            raise ValueError(f"Attested exact graph differs from its occurrence: {aid}")
        by_reading[rid].append({**item, "id": aid})
    for sid, item in senses.items():
        if item["reading"] not in readings or not item["english"].strip():
            raise ValueError(f"Unattached or empty lexical sense: {sid}")
    with_sense = {item["reading"] for item in senses.values()}
    for rid, item in readings.items():
        display_mc(item)
        if item["occurrence"] not in occurrences or not item["transcription"].strip():
            raise ValueError(f"Unattached or empty reading: {rid}")
        if item["gloss_status"] not in GLOSS_STATUSES or item["status"] not in READING_STATUSES:
            raise ValueError(f"Unknown editorial reading status: {rid}")
        if item["gloss_status"] == "present" and rid not in with_sense:
            raise ValueError(f"Present gloss has no lexical sense: {rid}")
        if item["verification"] not in VERIFICATIONS:
            raise ValueError(f"Unknown reading verification status: {rid}")
        if item["earliest_attestation"] != earliest_verified(by_reading[rid]):
            raise ValueError(f"Stale earliest-attestation claim: {rid}")
    for cid, item in comparisons.items():
        sid = item["series"]
        if series.get(sid, {}).get("kind") != "table" or not item["graph"] or not item["readings"]:
            raise ValueError(f"Invalid graphic comparison: {cid}")
        visited = {cid}
        parent = item["parent"]
        while parent is not None:
            if parent in visited or comparisons.get(parent, {}).get("series") != sid:
                raise ValueError(f"Invalid comparison parent chain for {cid}: {parent}")
            visited.add(parent)
            parent = comparisons[parent]["parent"]
    note_targets = {"series": series, "occurrence": occurrences, "reading": readings, "comparison": comparisons}
    for nid, item in notes.items():
        scope, target = item["scope"], item["target"]
        if scope not in note_targets or target not in note_targets[scope]:
            raise ValueError(f"Unattached editorial note: {nid}")
        if item["disposition"] not in {"public", "internal", "needs_classification"}:
            raise ValueError(f"Unclassified note disposition: {nid}")
        if "body_note" in item:
            body = notes.get(item["body_note"], {})
            if (item["kind"] != "printed_series_footnote" or scope != "series"
                    or body.get("kind") != "published_series_note" or body.get("target") != target
                    or not body.get("text")):
                raise ValueError(f"Invalid printed series footnote body: {nid}")
        previous_end = 0
        identities = set()
        for clause in item.get("clauses", ()):
            start, end = clause["start"], clause["end"]
            if (clause["id"] in identities or not previous_end <= start < end <= len(item["text"])
                    or item["text"][start:end] != clause["original"]):
                raise ValueError(f"Stale or overlapping commentary clause: {nid}")
            if "pass2" in clause and (clause["kind"] != "reviewed_unpaired_fanqie"
                                     or not valid_fanqie_derivation(clause, readings, attestations, registry)):
                raise ValueError(f"Invalid independent fanqie derivation: {nid}")
            if "editorial_cut" in clause:
                decision = clause["editorial_cut"]
                if (clause["kind"] != "reviewed_unpaired_fanqie" or "pass2" in clause
                        or decision["work"] not in registry["works"]
                        or (decision.get("witness") and registry["witnesses"].get(
                            decision["witness"], {}).get("work") != decision["work"])):
                    raise ValueError(f"Invalid editorial cut scope: {nid}")
            cut_form(clause)
            if clause["kind"] in FANQIE_CLAUSES:
                if not clause["support"] or not clause["original"].endswith(clause["fanqie"]):
                    qualifier = "exact" if clause["kind"] == "reviewed_fanqie" else "matching inherited"
                    raise ValueError(f"Reviewed fanqie needs {qualifier} local evidence: {nid}")
                for aid in clause["support"]:
                    evidence = attestations.get(aid, {})
                    reading = readings.get(evidence.get("reading"), {})
                    occurrence = occurrences.get(reading.get("occurrence"), {})
                    if clause["kind"] == "reviewed_fanqie":
                        valid_source = (evidence.get("verification") == "verified"
                                        and evidence.get("graph_relation") == "exact")
                    else:
                        valid_source = (has_inherited_cut_source(evidence) and evidence["work"] == clause["work"]
                                        and occurrence.get("graph_tokens") == [clause["graph"]])
                    if (not valid_source or evidence.get("transmitted_fanqie") != fanqie_evidence_cut(clause)
                            or reading.get("transcription") != clause["transcription"]
                            or occurrence.get("series") != target):
                        raise ValueError(f"Invalid support for reviewed fanqie: {nid}")
            elif clause["kind"] == "reviewed_unpaired_fanqie":
                if (not clause["reason"].strip() or not clause["original"].endswith(clause["fanqie"])
                        or {"transcription", "support", "public", "evidence_fanqie"} & clause.keys()):
                    raise ValueError(f"Invalid unpaired fanqie disposition: {nid}")
            elif clause["kind"] == "reviewed_scholarly_clarification":
                if not clause.get("public", "").strip() or not clause.get("reason", "").strip():
                    raise ValueError(f"Scholarly clarification needs public wording and a reason: {nid}")
            elif clause["kind"] != "editorial_instruction_with_public_explanation" or not clause["public"].strip():
                raise ValueError(f"Unclassified reviewed commentary clause: {nid}")
            identities.add(clause["id"])
            previous_end = end
    if "layout" in model:
        validate_layout(model, registry)


def validate_layout(model: dict, registry: dict) -> None:
    targets = {"graph": model["occurrences"], "reading": model["readings"], "series_note": model["notes"],
               "archived_note": model["notes"],
               "comparison": model.get("comparisons", {}), "sense_display": model["senses"],
               "footnote": model["notes"], "work": registry["works"], "cross_reference": model["series"]}
    kinds = targets.keys() | {"literal", "root", "fanqie"}
    unresolved_prose = {item["note"] for item in model.get("exceptions", ())
                        if item["kind"] == "legacy_series_note_span_unresolved"}
    expected = {
        "reading": set(model["readings"]),
        "graph": {oid for oid, item in model["occurrences"].items() if item.get("display_status") != "implicit"},
        "sense_display": set(model["senses"]),
        "comparison": set(model.get("comparisons", {})),
        "note": {nid for nid, note in model["notes"].items() if note["disposition"] != "internal"
                 and (note["kind"] in PRINTED_FOOTNOTES
                      or note["kind"] in SERIES_PROSE and nid not in unresolved_prose)},
        "root": {(oid, root) for oid, item in model["occurrences"].items()
                 for root in item.get("transliterations", {})},
    }
    displayed = {kind: set() for kind in expected}

    def mark(role, key):
        if key not in expected[role]:
            raise ValueError(f"Unexpected layout {role}: {key}")
        if key in displayed[role]:
            raise ValueError(f"Duplicate layout {role}: {key}")
        displayed[role].add(key)

    for index, node in enumerate(model["layout"]):
        roles = kinds & node.keys()
        if len(roles) != 1:
            raise ValueError(f"Layout node has no unique role: {sorted(node)}")
        role, = roles
        key = node[role]
        if role in targets and key not in targets[role]:
            raise ValueError(f"Unknown layout {role}: {key}")
        if role == "archived_note" and model["notes"][key]["disposition"] != "internal":
            raise ValueError(f"Archived layout note must be internal: {key}")
        if role == "root":
            owner = node.get("occurrence")
            if (owner, key) not in expected["root"]:
                raise ValueError(f"Unknown layout transliteration: {key}")
            mark(role, (owner, key))
            root = model["occurrences"][owner]["transliterations"][key]
            if addition := root.get("graphic_addition"):
                if (index + 1 == len(model["layout"])
                        or model["layout"][index + 1].get("reading") != addition["reading"]):
                    raise ValueError(f"Added root is not adjacent to its reading: {owner}")
        elif role in expected:
            mark(role, key)
        if role in {"series_note", "footnote"}:
            note = model["notes"][key]
            body = model["notes"].get(note.get("body_note"), note)
            if "internal" in {note["disposition"], body["disposition"]}:
                raise ValueError(f"Internal note used in layout: {key}")
            if note["kind"] not in (PRINTED_FOOTNOTES if role == "footnote" else SERIES_PROSE):
                raise ValueError(f"Wrong note kind for layout {role}: {key}")
            mark("note", key)
            if body_id := note.get("body_note"):
                mark("note", body_id)
        if role == "footnote" and (type(model["notes"][key].get("number")) is not int
                                   or model["notes"][key]["number"] < 1):
            raise ValueError(f"Invalid layout footnote number: {key}")
        if role == "series_note" and model["notes"][key]["scope"] != "series":
            raise ValueError(f"Layout series note targets a character or reading: {key}")
        if role == "reading":
            if "sense" in node:
                if model["senses"].get(node["sense"], {}).get("reading") != key:
                    raise ValueError(f"Layout sense does not belong to reading: {key}")
                mark("sense_display", node["sense"])
    for role, keys in expected.items():
        if displayed[role] != keys:
            raise ValueError(f"Layout does not display all {role} records")
