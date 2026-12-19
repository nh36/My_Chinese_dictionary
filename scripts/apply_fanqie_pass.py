#!/usr/bin/env python3
"""Reproduce the Pass 2 sound analysis without asserting new witness matches."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re

from audit_editorial_inventory import fanqie_review, suffixless_fanqie_screen
from editorial_fanqie import ANNOTATED_FANQIE, FANQIE, spellers, split_hill
from editorial_mc_display import cut_form, display_mc
from editorial_model import FANQIE_CLAUSES, has_inherited_cut_source, validate_inventory
from editorial_store import ROOT, load_inventory, write_store

SOURCE_LABELS = {
    "guangyun": r"Guǎngyùn|Guangyun|廣韻",
    "jiyun": r"Jíyùn|Jiyun|集韻",
    "shuowen": r"Shuōwén(?: jiězì)?|Shuowen|說文",
    "longkan-shoujian": r"Lóngkān shǒujiàn|Longkan shoujian|龍龕手鏡|龍龕手鑑",
    "yupian": r"Yùpiān|Yupian|玉篇",
}


class CutNetwork:
    """Index upper-speller onsets, lower-speller rimes, and whole readings by work."""

    def __init__(self, model: dict):
        self.pairs = defaultdict(lambda: defaultdict(set))
        self.upper = defaultdict(lambda: defaultdict(set))
        self.lower = defaultdict(lambda: defaultdict(set))
        self.form_pairs = defaultdict(set)
        for aid, attestation in model["attestations"].items():
            work = attestation.get("work")
            cut = attestation.get("transmitted_fanqie") or ""
            if not work or not (attestation["verification"] == "verified" or has_inherited_cut_source(attestation)):
                continue
            pair = spellers(cut)
            reading = model["readings"][attestation["reading"]]
            if reading.get("mc_review"):
                continue
            form = display_mc(reading)
            parts = split_hill(form)
            if not pair or not parts or ANNOTATED_FANQIE.fullmatch(cut):
                continue
            onset, rime = parts
            self.pairs[work, pair][form].add(aid)
            self.upper[work, pair[0]][onset].add((pair, aid))
            self.lower[work, pair[1]][rime].add((pair, aid))
            self.form_pairs[work, form].add(pair)

    def analyze(self, work: str, pair: str) -> dict:
        def independent(index, graph):
            return {part: sorted(aid for other, aid in records if other != pair)
                    for part, records in index.get((work, graph), {}).items()
                    if any(other != pair for other, _ in records)}

        upper = independent(self.upper, pair[0])
        lower = independent(self.lower, pair[1])
        exact = self.pairs.get((work, pair), {})
        cross = {onset + rime: (onset, rime) for onset in upper for rime in lower}
        held_out = sorted(form for form in cross
                          if self.form_pairs.get((work, form), set()) - {pair})
        candidates = sorted(set(exact) & cross.keys())
        selection = None
        # A conflicting exact record remains visible even if the network would favor one side.
        if len(exact) == len(candidates) == 1:
            form, = candidates
            onset, rime = cross[form]
            selection = {"reading": form, "onset": onset, "rime": rime,
                         "upper_basis": upper[onset][:3], "lower_basis": lower[rime][:3],
                         "whole_basis": sorted(exact[form])[:3]}
        return {"exact": sorted(exact), "upper": sorted(upper), "lower": sorted(lower), "held_out": held_out,
                "compatible": candidates, "selection": selection}


def source_hints(text: str) -> list[str]:
    return sorted(work for work, pattern in SOURCE_LABELS.items() if re.search(pattern, text, re.I))


def clause_anchor(clause: dict) -> str:
    return sha256(clause["original"].encode("utf-8")).hexdigest()


def run_pass(model: dict, decisions: dict, *, audit_existing: bool = False) -> dict:
    network = CutNetwork(model)
    counts = Counter()
    validation = Counter()
    disagreements, unresolved, applied, suggestions = [], [], [], []
    seen = set()
    for nid, note in sorted(model["notes"].items(), key=lambda item: (item[1]["target"], item[0])):
        for clause in note.get("clauses", ()):
            kind = clause["kind"]
            if kind not in FANQIE_CLAUSES | {"reviewed_unpaired_fanqie"}:
                continue
            cut = clause["fanqie"]
            identity = clause["id"]
            location = {"series": note["target"], "note": nid, "clause": identity,
                        "start": clause["end"] - len(cut), "transmitted": cut}
            pair = spellers(cut)
            style = ("annotated" if ANNOTATED_FANQIE.fullmatch(cut) else
                     "explicit" if FANQIE.fullmatch(cut) else "bare")
            if kind in FANQIE_CLAUSES or (audit_existing and cut_form(clause)):
                counts[style, "accepted"] += 1
                if "editorial_cut" in clause:
                    work = clause["editorial_cut"]["work"]
                    pair = spellers(clause["editorial_cut"].get("analysis_cut", cut))
                elif "pass2" in clause:
                    work = clause["pass2"]["phonology"]["work"]
                else:
                    work = clause.get("work") or model["attestations"][clause["support"][0]].get("work")
                result = network.analyze(work, pair) if work and pair else {}
                selection = result.get("selection")
                if selection:
                    validation["exact_corroborated_agreement" if selection["reading"] == cut_form(clause)
                               else "exact_corroborated_difference"] += 1
                    if selection["reading"] != cut_form(clause):
                        disagreements.append({**location, "work": work, "accepted": cut_form(clause),
                                              "method": "exact_with_role_corroboration",
                                              "automatic": selection["reading"], "basis": selection})
                candidates = result.get("held_out", [])
                if len(candidates) != 1:
                    validation["no_unique_supported_result"] += 1
                elif candidates == [cut_form(clause)]:
                    validation["agreement"] += 1
                else:
                    validation["difference_retained"] += 1
                    disagreements.append({**location, "work": work, "accepted": cut_form(clause),
                                          "method": "pair_held_out", "automatic": candidates[0], "exact": result["exact"],
                                          "upper": result["upper"], "lower": result["lower"]})
                continue
            if clause.get("pass2"):
                raise ValueError(f"Use the unmodified Pass 1 store as input: {identity}")
            options = {work: network.analyze(work, pair) for work in SOURCE_LABELS} if pair else {}
            decision = decisions.get(identity)
            if decision:
                if (decision["note"], decision["anchor"], decision["transmitted"]) != (nid, clause_anchor(clause), cut):
                    raise ValueError(f"Stale Pass 2 occurrence anchor: {identity}")
                seen.add(identity)
                work = decision["phonological_work"]
                use_pair = spellers(decision.get("analysis_cut", cut))
                if not use_pair or (use_pair != pair and not decision.get("variant_evidence")):
                    raise ValueError(f"Unjustified alternative spellers: {identity}")
                if style == "annotated" and not decision.get("annotation_evidence"):
                    raise ValueError(f"Unreviewed interposed annotation: {identity}")
                analysis = network.analyze(work, use_pair)
                result = analysis["selection"]
                if not result or result["reading"] != decision["expected"]:
                    raise ValueError(f"Pass 2 phonological result changed: {identity}: {analysis}")
                clause["pass2"] = {
                    "transcription": result["reading"],
                    "phonology": {"work": work, "spellers": use_pair, **result,
                                  **{field: decision[field] for field in ("variant_evidence", "annotation_evidence")
                                     if field in decision}},
                    "attestation": decision["attestation"],
                }
                applied.append({**location, **clause["pass2"]})
                counts[style, "new"] += 1
            else:
                unresolved.append({**location, "reason": clause["reason"],
                                   **({"editorial_hold": clause["philological_hold"]}
                                      if "philological_hold" in clause else {}),
                                   "source_candidates": {work: item["exact"] for work, item in options.items()
                                                         if item["exact"]}})
                suggestions.append({**location, "anchor": clause_anchor(clause), "original": clause["original"],
                                    "reason": clause["reason"], "source_hints": source_hints(clause["original"]),
                                    "analysis": {work: result for work, result in options.items() if result["exact"]}})
                counts[style, "unpaired"] += 1
    if unexpected := decisions.keys() - seen:
        raise ValueError(f"Unused Pass 2 decisions: {sorted(unexpected)}")
    explicit = fanqie_review(model)
    bare = suffixless_fanqie_screen(model)
    prepaired = sum(row["disposition"] == "already_paired" for row in explicit["items"])
    counts["explicit", "accepted"] += prepaired
    if (sum(count for (style, _), count in counts.items() if style == "explicit") != len(explicit["items"])
            or sum(count for (style, _), count in counts.items() if style != "explicit")
            != sum(row["disposition"] != "reviewed_not_fanqie" for row in bare["items"])):
        raise ValueError("The recovered citation scopes no longer match their reviewed screens")
    return {"counts": {style: {kind: counts[style, kind] for kind in ("accepted", "new", "unpaired")}
                       for style in ("explicit", "bare", "annotated")},
            "validation": dict(validation), "prepaired_without_clause": prepaired,
            "applied": applied, "disagreements": disagreements, "unresolved": unresolved, "suggestions": suggestions}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--decisions", type=Path)
    parser.add_argument("--audit", type=Path, required=True, help="restricted audit with exact occurrence evidence")
    parser.add_argument("--store", type=Path)
    parser.add_argument("--audit-existing", action="store_true", help="audit the current, already edited store")
    args = parser.parse_args()
    if args.audit_existing and (args.decisions or args.store):
        parser.error("--audit-existing does not modify or export a store")
    model = load_inventory(args.inventory)
    registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_text())
    validate_inventory(model, registry)
    audit = run_pass(model, json.loads(args.decisions.read_text()) if args.decisions else {},
                     audit_existing=args.audit_existing)
    if args.store:
        write_store(model, args.store, registry)
    with args.audit.open("x", encoding="utf-8") as file:
        json.dump(audit, file, ensure_ascii=False, indent=2)
        file.write("\n")


if __name__ == "__main__":
    main()
