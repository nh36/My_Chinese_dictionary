"""Screen an independent source inventory against structured dictionary readings."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from editorial_model import validate_inventory
from editorial_store import load_inventory


ROOT = Path(__file__).resolve().parents[1]


def compare(model: dict, witnesses: list[dict], registry: dict) -> dict:
    exact_graph = defaultdict(set)
    graph_expressions = defaultdict(set)
    by_occurrence = defaultdict(list)
    verified = defaultdict(list)
    for oid, occurrence in model["occurrences"].items():
        tokens = occurrence["graph_tokens"]
        if len(tokens) == 1 and not tokens[0].startswith("image:"):
            exact_graph[tokens[0]].add(oid)
        else:
            for graph in tokens:
                graph_expressions[graph].add(oid)
    for rid, reading in model["readings"].items():
        by_occurrence[reading["occurrence"]].append((rid, reading["transcription"]))
    for evidence in model["attestations"].values():
        if evidence["verification"] == "verified" and evidence["graph_relation"] == "exact":
            verified[evidence["reading"], evidence["work"]].append(evidence)
    unique = set()
    dispositions = []
    for witness in witnesses:
        key = witness["id"]
        graph, transcription, work = (witness[k] for k in ("graph", "transcription", "work"))
        edition, witness_id = witness.get("edition"), witness.get("witness")
        role = witness.get("role", "headword")
        if (not key or key in unique or work not in registry["works"]
                or not graph or not transcription or not witness.get("locator")
                or role not in {"headword", "cited_variant"}):
            raise ValueError(f"Duplicate or invalid source inventory row: {key}")
        if edition and registry["editions"].get(edition, {}).get("work") != work:
            raise ValueError(f"Source inventory edition does not belong to {work}: {key}")
        if witness_id:
            identity = registry["witnesses"].get(witness_id, {})
            if identity.get("work") != work or (edition and identity.get("edition") != edition):
                raise ValueError(f"Source inventory witness does not match the work or edition: {key}")
        unique.add(key)
        occurrences = exact_graph[graph]
        expressions = graph_expressions[graph]
        readings = sorted(rid for oid in occurrences for rid, form in by_occurrence[oid]
                          if form == transcription)
        work_evidence = [item for rid in readings for item in verified[rid, work]]
        cuts = sorted({item["transmitted_fanqie"] for item in work_evidence
                       if item.get("transmitted_fanqie") and (not edition or item.get("edition") == edition)
                       and (not witness_id or item.get("witness") == witness_id)})
        other_cuts = sorted({item["transmitted_fanqie"] for item in work_evidence
                             if item.get("transmitted_fanqie")} - set(cuts))
        if role == "cited_variant":
            disposition = ("cited_variant_reading_match" if readings else "cited_variant_review")
        elif readings:
            cut = witness.get("fanqie")
            disposition = ("exact_graph_reading_multiple_verified_cuts" if cut in cuts and len(cuts) > 1 else
                           "exact_graph_reading_and_verified_cut" if cut in cuts else
                           "exact_graph_reading_cut_differs" if cut and cuts else
                           "exact_graph_reading_witness_unverified")
        elif occurrences:
            disposition = "additional_reading_candidate"
        elif expressions:
            disposition = "graphic_expression_review"
        else:
            disposition = "additional_graph_candidate"
        dispositions.append({"witness": witness, "disposition": disposition,
                             "reading_ids": readings, "exact_graph_occurrences": sorted(occurrences),
                             "graphic_expression_occurrences": sorted(expressions), "verified_cuts": cuts,
                             "other_work_cuts": other_cuts})
    return {"counts": dict(Counter(r["disposition"] for r in dispositions)), "rows": dispositions}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--source-jsonl", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    model = load_inventory(args.inventory)
    registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_bytes())
    validate_inventory(model, registry)
    witnesses = [json.loads(line) for line in args.source_jsonl.read_text(encoding="utf-8").splitlines()
                 if line.strip()]
    args.output.write_text(json.dumps(compare(model, witnesses, registry), ensure_ascii=False, indent=2)
                           + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
