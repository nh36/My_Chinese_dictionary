"""Screen the structured edition and apply the scoped, approved 門 decision."""

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import json
from pathlib import Path
import re
import unicodedata

from editorial_graphics import PORT_PREFIX, SUPERSCRIPT, graphic_transliteration
from editorial_store import ROOT, load_inventory, write_store


def has_han(text: str) -> bool:
    return any(unicodedata.name(c, "").startswith(("CJK UNIFIED", "CJK COMPATIBILITY IDEOGRAPH"))
               for c in text)


def surface_key(text: str) -> str:
    # Ignore redundant grouping around a complete superscript, not phonetic structure.
    while (unwrapped := re.sub(r"\{(\\textsuperscript\{[^{}]*\})\}", r"\1", text)) != text:
        text = unwrapped
    return re.sub(r"\s+", "", text)


def roots(model: dict):
    for node in model["layout"]:
        if "root" in node:
            occurrence = model["occurrences"][node["occurrence"]]
            yield occurrence, occurrence["transliterations"][node["root"]]


def apply_port(model: dict, decisions: dict) -> dict:
    approved = {(series, graph): label for label, series_map in decisions["prefixes"].items()
                for series, graphs in series_map.items() for graph in graphs}
    if len(approved) != sum(len(graphs) for group in decisions["prefixes"].values() for graphs in group.values()):
        raise ValueError("Duplicate 門 decision target")
    updated = deepcopy(model)
    found = set()
    for occurrence, root in roots(updated):
        labels = [s for s in SUPERSCRIPT.findall(root["text"])
                  if re.fullmatch(r"[:˸·]?port[:˸·]?", s)]
        if not labels:
            continue
        key = occurrence["series"], "".join(occurrence["graph_tokens"])
        match = PORT_PREFIX.match(root["text"])
        if len(labels) != 1 or not match or approved.get(key) != match[1] or key in found:
            raise ValueError(f"Unreviewed or stale 門 target: {key}")
        found.add(key)
        if match[1] != "port·":
            root["graphic_presentation"] = {"decision": decisions["decision"], "inherited": match[1],
                                            "separator": "·"}
            graphic_transliteration(root)
    if missing := approved.keys() - found:
        raise ValueError(f"Missing 門 targets: {sorted(missing)}")
    return updated


def audit(model: dict, updated: dict, ids_path: Path, semantics: dict) -> dict:
    ids = defaultdict(list)
    for line in ids_path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("#"):
            fields = line.split("\t")
            if len(fields) >= 3:
                ids[fields[1]].extend(fields[2:])
    occurrences = model["occurrences"]
    port, placeholders, collisions = [], defaultdict(list), defaultdict(list)
    superscripts, annotations, by_label = Counter(), Counter(), defaultdict(set)
    for item in semantics["items"]:
        by_label[item["graph_raw"]].add(item["abbreviation"])
    canon_labels = {item["abbreviation"] for item in semantics["items"]}
    unregistered = Counter()
    for (occurrence, root), (_, revised) in zip(roots(model), roots(updated), strict=True):
        raw = root["text"]
        row = {"series": occurrence["series"], "graph": "".join(occurrence["graph_tokens"])}
        actual = graphic_transliteration(revised)
        for key, pattern in {"division_overset": r"\\textoverset\{[ab]\}",
                             "numeric_subscript": r"[₀-₉]|_\{?\d",
                             "graphic_differentiation": r"\bdiscr\b",
                             "earlier_phonogram": r"\bprior\b"}.items():
            annotations[key] += bool(re.search(pattern, raw))
        labels = SUPERSCRIPT.findall(raw)
        if raw.count(r"\textsuperscript{") != len(labels):
            raise ValueError(f"Unparsed graphic superscript: {row}")
        annotations["multiple_superscripts"] += len(labels) > 1
        for label in labels:
            superscripts[label] += 1
            if has_han(label):
                placeholders[label].append(row)
            elif (base := label.strip("·:˸.")).isalpha() and base not in canon_labels:
                unregistered[base] += 1
        if match := PORT_PREFIX.match(raw):
            port.append({**row, "before": raw, "after": actual})
        collisions[surface_key(actual)].append((surface_key(raw), row))
    changed_collisions = [
        {"transliteration": key, "distinct_graphs": len({row["graph"] for _, row in group}),
         "members": [dict(row, before=old) for old, row in group]}
        for key, group in sorted(collisions.items()) if len({old for old, _ in group}) > 1
    ]
    port_keys = {(row["series"], row["graph"]) for row in port}
    other_gate = sorted({(o["series"], g) for o in occurrences.values() for g in o["graph_tokens"]
                         if (o["series"], g) not in port_keys
                         and (g == "門" or any("門" in s for s in ids[g]))})
    seen, missing = set(), []
    lexical = {item["occurrence"] for item in model["readings"].values()}
    for node in model["layout"]:
        oid = node.get("graph")
        if oid not in lexical:
            continue
        o = occurrences[oid]
        graph = tuple(o["graph_tokens"])
        if graph not in seen and not o.get("transliterations"):
            missing.append({"series": o["series"], "graph": "".join(graph), "role": o["role"]})
        seen.add(graph)
    return {
        "counts": {"occurrences": len(occurrences), "readings": len(model["readings"]),
                   "glosses": len(model["senses"]), "notes": len(model["notes"]),
                   "series": dict(Counter(s["kind"] for s in model["series"].values())),
                   "images": len({p for o in occurrences.values() for p in o.get("image_paths", [])}),
                   "transliterations": sum(1 for _ in roots(model)), "first_lexical_graph_keys": len(seen),
                   "missing_first_structured_root_candidates": len(missing),
                   "missing_first_by_role": dict(Counter(row["role"] for row in missing)),
                   "inventory_entries": len(semantics["items"]), "inventory_labels": len(canon_labels),
                   "superscript_tokens": sum(superscripts.values()),
                   "unique_superscript_spellings": len(superscripts),
                   "han_superscript_spellings": len(placeholders),
                   "han_superscript_occurrences": sum(map(len, placeholders.values()))},
        "annotation_counts": dict(annotations),
        "superscript_counts": dict(superscripts),
        "unregistered_simple_labels": dict(unregistered),
        "han_superscripts": {
            label: {"occurrences": rows, "exact_registry_labels": sorted(by_label[label.strip("·:˸.")])}
            for label, rows in placeholders.items()},
        "port": {"counts_before": dict(Counter(PORT_PREFIX.match(r["before"])[1] for r in port)),
                 "changed": sum(r["before"] != r["after"] for r in port),
                 "occurrences": port, "new_collisions": changed_collisions,
                 "other_direct_ids_or_gate_heads": [{"series": s, "graph": g} for s, g in other_gate]},
        "missing_first_structured_roots": missing,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--store", type=Path, help="persist revisions to a fresh private store")
    args = parser.parse_args()
    read = lambda path: json.loads((ROOT / path).read_bytes())
    model = load_inventory(args.inventory)
    updated = apply_port(model, read("data/editorial/graphic_port_decisions.json"))
    report = audit(model, updated, ROOT / "data/raw/cjkvi_ids.txt",
                   read("data/semantic_components/canonical_semantics.json"))
    if args.store:
        write_store(updated, args.store, read("data/editorial/lexicographical_sources.json"))
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
