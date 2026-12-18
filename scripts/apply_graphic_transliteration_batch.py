"""Apply the second Pass 1 batch and record scoped decisions and remaining candidates."""

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import json
from pathlib import Path
import re

from audit_graphic_transliterations import has_han, roots, surface_key
from editorial_graphics import (
    DETERMINER_ONLY, GRAPHIC_BASE, RECOVERED_LITERAL, SUPERSCRIPT, graphic_transliteration, literal_graphic_layer,
    reviewed_literal_layer, root_anchor,
)
from editorial_store import ROOT, load_inventory, write_store


def graph_key(occurrence: dict) -> str:
    return occurrence["series"] + " " + "".join(occurrence["graph_tokens"])


def graphic_only_heads(model: dict, read_occurrences: set, review: dict) -> list:
    occurrences = model["occurrences"]
    printed = [node["graph"] for node in model["layout"] if "graph" in node]
    rooted = defaultdict(list)
    for oid in printed:
        occurrence = occurrences[oid]
        if occurrence.get("transliterations"):
            key = occurrence["series"], tuple(occurrence["graph_tokens"])
            rooted[key].append(oid)

    candidates = []
    pending = dict(review)
    for oid in printed:
        occurrence = occurrences[oid]
        if (oid in read_occurrences or occurrence.get("transliterations")
                or occurrence.get("role") not in {"head", "subordinate_phonetic"}):
            continue
        key = occurrence["series"], tuple(occurrence["graph_tokens"])
        provenance = occurrence.get("provenance", {})
        candidate = {
            "occurrence": oid,
            "key": graph_key(occurrence),
            "role": occurrence["role"],
            "baseline_line": provenance.get("baseline_line"),
            "same_series_rooted_occurrences": rooted[key],
            "status": "unreviewed",
        }
        if oid in pending:
            target, line, status, evidence = pending.pop(oid)
            if (target != candidate["key"] or line != candidate["baseline_line"]
                    or status not in {"inherited_shared", "intentional_no_display", "reference_only", "unresolved"}
                    or (status == "inherited_shared" and not rooted[key]) or not evidence):
                raise ValueError(f"Stale graphic-only heading decision: {oid}")
            candidate.update(status=status, evidence=evidence)
        candidates.append(candidate)
    if pending:
        raise ValueError(f"Unmatched graphic-only heading decisions: {sorted(pending)}")
    return candidates


def add_root(model: dict, oid: str, reading: str, text: str, evidence: str, legacy_literal: str = "") -> dict:
    occurrence = model["occurrences"][oid]
    if occurrence.get("transliterations"):
        raise ValueError(f"Graphic addition already has a root: {graph_key(occurrence)}")
    root = {"text": text, "graphic_addition": {"decision": "GT-004", "evidence": evidence, "reading": reading}}
    if legacy_literal:
        root["graphic_addition"]["legacy_literal"] = legacy_literal
    rid = "graphic-root-" + root_anchor(oid + ":" + reading)[:24]
    occurrence["transliterations"] = {rid: root}
    return {"root": rid, "occurrence": oid}


def anchored_addition(model: dict, reading: str, decision: list, layout: list | None = None) -> tuple[str, str, str]:
    key, transcription, value, evidence, *recovery = decision
    record = model["readings"][reading]
    if graph_key(model["occurrences"][record["occurrence"]]) != key or record["transcription"] != transcription:
        raise ValueError(f"Stale graphic addition anchor: {reading}")
    legacy = ""
    if recovery:
        node = layout[-1] if layout else {}
        literal = node.get("literal", "")
        if len(recovery) != 1 or node.get("kind") != "legacy_presentation" or root_anchor(literal) != recovery[0]:
            raise ValueError(f"Stale graphic recovery literal: {reading}")
        match = re.search(rf"^{RECOVERED_LITERAL}\Z", literal, re.MULTILINE)
        if not match:
            raise ValueError(f"Invalid graphic recovery literal: {reading}")
        layout[-1] = {**node, "literal": literal[:match.start()]}
        legacy = match.group()
    return value, evidence, legacy


def recover_root_owner(occurrences: dict, oid: str, decision: dict, layout: list) -> dict:
    target = occurrences[oid]
    root_id = decision["root"]
    # This inherited display prints the root immediately before the graph.
    root_node, separator, graph_node, comment = layout[-4:] if len(layout) >= 4 else ({}, {}, {}, {})
    owner = occurrences.get(root_node.get("occurrence"), {})
    root = owner.get("transliterations", {}).get(root_id)
    if (graph_node.get("graph") != oid or root_node.get("root") != root_id
            or separator.get("literal") != "},\n" or "literal" not in comment
            or not root or root.get("graphic_presentation")
            or root_anchor(root["text"]) != decision["anchor"]
            or graph_key(owner) != decision["source"] or graph_key(target) != decision["target"]
            or target.get("transliterations")):
        raise ValueError(f"Stale graphic ownership anchor: {oid}")
    target["transliterations"] = {root_id: owner["transliterations"].pop(root_id)}
    layout[-4] = {**root_node, "occurrence": oid}
    return root


def new_collisions(entries: list, field: str) -> list:
    groups = defaultdict(list)
    for row in entries:
        groups[surface_key(row[field])].append(row)
    return [
        {"surface": surface, "members": [{k: row[k] for k in ("occurrence", "key", "before", field)}
                                         for row in group]}
        for surface, group in sorted(groups.items())
        if len({surface_key(row["before"]) for row in group}) > 1
    ]


def classify_convergences(groups: list, decisions: dict) -> None:
    seen = set()
    for group in groups:
        key = "|".join(sorted({member["key"] for member in group["members"]}))
        decision = decisions.get(key)
        if key in seen or decision not in {"shared_notation", "intentional_variant", "unresolved_inherited_label"}:
            raise ValueError(f"Unreviewed convergence: {key}")
        group["disposition"] = decision
        seen.add(key)
    if stale := decisions.keys() - seen:
        raise ValueError(f"Stale convergence decisions: {sorted(stale)}")


def latin_usage(model: dict) -> set[str]:
    tokens = {token.strip("·:˸ˣ") for _, root in roots(model)
              if not root.get("graphic_presentation", {}).get("comparison_only")
              for token in SUPERSCRIPT.findall(graphic_transliteration(root))}
    return {token for token in tokens if re.fullmatch(r"[a-z]+", token)}


def verify_printed_labels(used: set[str], document: str) -> None:
    _, heading, body = document.partition(r"\markright{Semantic Component Abbreviations}")
    inventory, end, _ = body.partition(r"\end{itemize}")
    printed = set(re.findall(r"(?m)^\\item .*?\\textbf\{([a-z]+)\}", inventory))
    if not heading or not end or used - printed:
        raise ValueError(f"Missing printed semantic labels: {sorted(used - printed)}")


def reviewed_position(rid: str, decision: list, key: str, text: str, layers: list,
                      *, allow_relocation: bool = False) -> tuple:
    expected_key, anchor, old, new, reason, *placement = decision
    bare_addition = placement == ["add_prefix"] and old == "" and not layers
    if key != expected_key or root_anchor(text) != anchor or not (bare_addition or layers.count(old) == 1):
        raise ValueError(f"Stale reviewed positional layer: {rid}")
    if placement == ["comparison"] and new is None and reason:
        return old, new, reason, placement
    if placement == ["add_prefix"]:
        if (not allow_relocation or not reason or not isinstance(new, str)
                or not re.fullmatch(r"[a-z]+·", new) or new in layers
                or text.startswith(r"\textsuperscript{")):
            raise ValueError(f"Invalid reviewed outer graphic layer: {rid}")
        return old, new, reason, placement
    if placement:
        to_prefix = placement == ["prefix"] and old[:1] in (":", "˸") and new == old[1:] + "·"
        to_suffix = placement == ["suffix"] and old[-1:] in (":", "˸") and new == "·" + old[:-1]
        if not allow_relocation or not (to_prefix or to_suffix):
            raise ValueError(f"Invalid reviewed positional relocation: {rid}")
    return old, new, reason, placement


def read_decisions(path: Path) -> dict:
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate graphic decision key in {path.name}: {key}")
            result[key] = value
        return result

    return json.loads(path.read_bytes(), object_pairs_hook=unique_keys)


def anchored_matches(model: dict, selected: dict) -> list:
    if not selected:
        return []
    groups = defaultdict(list)
    for node in model["layout"]:
        if rid := node.get("root"):
            oid = node["occurrence"]
            occurrence = model["occurrences"][oid]
            root = occurrence["transliterations"][rid]
            if root.get("graphic_presentation", {}).get("comparison_only"):
                continue
            reading = root.get("graphic_addition", {}).get("reading")
            groups[surface_key(graphic_transliteration(root))].append({
                "key": graph_key(occurrence), "occurrence": oid, "root": rid, "new": reading in selected,
            })
    return [{"surface": surface, "members": members} for surface, members in sorted(groups.items())
            if len(members) > 1 and any(member["new"] for member in members)]


def classify_anchored_matches(groups: list, decisions: dict) -> None:
    seen = set()
    for group in groups:
        surface = group["surface"]
        decision, expected = decisions.get(surface, (None, ()))
        members = [member["key"] for member in group["members"]]
        if (decision not in {"shared_notation", "intentional_variant", "unresolved_inherited_label"}
                or sorted(members) != sorted(expected)):
            raise ValueError(f"Unreviewed anchored match: {surface}: {members}")
        group["disposition"] = decision
        seen.add(surface)
    if stale := decisions.keys() - seen:
        raise ValueError(f"Stale anchored match decisions: {sorted(stale)}")


def apply_batch(source: dict, registry: dict, policy: dict, ids: dict) -> tuple[dict, dict]:
    result = deepcopy(source)
    labels = defaultdict(set)
    inventory = {item["abbreviation"]: item for item in registry["items"]}
    for item in registry["items"]:
        labels[item["graph_raw"]].add(item["abbreviation"])
    han_review = policy.get("han_review", {})
    reviewed = han_review.get("replacements", {})
    replacements = dict(reviewed)
    holds = dict(han_review.get("holds", {}))
    if not replacements.keys().isdisjoint(holds) or (replacements.keys() | holds.keys()) - policy["han_hold"].keys():
        raise ValueError("Han review must target previously held occurrences")
    inventory_additions = (*policy["graphic_inventory_additions"], *han_review.get("inventory_additions", []),
                           *policy.get("anchored_inventory_additions", []))
    if len(set(inventory_additions)) != len(inventory_additions):
        raise ValueError("Duplicate graphic inventory additions")
    result["graphic_inventory"] = [
        {k: inventory[label][k] for k in ("graph_raw", "abbreviation", "expanded_latin", "only_in")
         if k != "only_in" or inventory[label].get("scope") == "only_in"}
        for label in inventory_additions
    ]
    for label, note in policy.get("graphic_inventory_note_removals", {}).items():
        item = inventory[label]
        if (label in inventory_additions or not note or item["scope"] != "general" or item["notes"]
                or not any(source["label_notes"] == note for source in item["sources"])):
            raise ValueError(f"Stale graphic inventory note removal: {label}")
        result["graphic_inventory"].append({
            **{key: item[key] for key in ("graph_raw", "abbreviation", "expanded_latin")},
            "inherited_note": note,
        })
    occurrences = result["occurrences"]
    for (nid, cid, original, public, replacement, reason) in policy.get("anchored_commentary", ()):
        note = result.get("notes", {}).get(nid, {})
        clauses = [clause for clause in note.get("clauses", ()) if clause["id"] == cid]
        if (note.get("kind") != "published_series_commentary" or note.get("disposition") != "public"
                or len(clauses) != 1 or clauses[0]["original"] != original
                or clauses[0].get("public") != public or not replacement.strip() or not reason.strip()):
            raise ValueError(f"Stale graphic commentary decision: {nid}/{cid}")
        clauses[0].update(public=replacement, reason=reason, kind="reviewed_scholarly_clarification")
    explicit = set(policy["explicit_edits"])
    position_review = {}
    for rid, decision in policy.get("position_review", {}).items():
        decisions = [decision] if decision and isinstance(decision[0], str) else decision
        by_layer = {item[2]: item for item in decisions}
        if not by_layer or len(by_layer) != len(decisions):
            raise ValueError(f"Empty or duplicate graphic position layers: {rid}")
        position_review[rid] = by_layer
    provisional_roots = dict(policy.get("provisional_roots", {}))
    base_completions = dict(policy.get("base_completions", {}))
    legacy_layer_edits = dict(policy.get("legacy_layer_edits", {}))
    han_special = set(policy["han_hold"]) | set(policy["han_overrides"])
    defaults = Counter()
    dispositions, entries, remaining_colons, determiner_only_roots = [], [], [], []

    def disposition(kind, state, oid, key, old, new, evidence):
        dispositions.append({"kind": kind, "status": state, "occurrence": oid, "key": key,
                             "inherited": old, "display": new, "evidence": evidence})

    for index, node in enumerate(result["layout"]):
        if "root" not in node:
            continue
        oid, rid = node["occurrence"], node["root"]
        occurrence = occurrences[oid]
        root = occurrence["transliterations"][rid]
        before = graphic_transliteration(root)
        key = graph_key(occurrence)
        graphs = occurrence["graph_tokens"]
        disposition_start = len(dispositions)
        edits = []
        layers = SUPERSCRIPT.findall(before)
        literal_edit = legacy_layer_edits.pop(rid, None)
        if literal_edit:
            target, anchor, literal_anchor, side, old, new, reason = literal_edit
            if side not in {"prefix", "suffix"} or not old:
                raise ValueError(f"Invalid reviewed legacy layer: {rid}")
            neighbor = index + {"prefix": -1, "suffix": 1}[side]
            adjacent = result["layout"][neighbor:neighbor + 1] if neighbor >= 0 else []
            if (target != key or anchor != root_anchor(root["text"]) or not reason
                    or not adjacent or adjacent[0].keys() != {"kind", "literal"}
                    or adjacent[0]["kind"] != "legacy_presentation"
                    or literal_anchor != root_anchor(adjacent[0]["literal"])
                    or (old[0] in ":˸") != (side == "suffix")
                    or (new and new.strip("·") not in inventory)):
                raise ValueError(f"Stale reviewed legacy layer: {rid}")
            reviewed_literal_layer(adjacent[0]["literal"], old, new)
            if new is None:
                disposition("legacy_layer", "unresolved", oid, key, old, old, reason)
            else:
                adjacent[0]["graphic_layer_edit"] = [old, new]
                disposition("legacy_layer", "implemented", oid, key, old, new, reason)
        position_layers = position_review.pop(rid, {})
        comparison_only = False
        scoped = policy["explicit_edits"].get(key)
        if scoped and (not scoped[0] or scoped[0] in layers):
            if key not in explicit:
                raise ValueError(f"Ambiguous scoped edit at {key}")
            explicit.remove(key)
            old, new, reason = scoped
            old_explicit = old
            edits.append([old, new])
            disposition("scoped", "implemented", oid, key, old, new, reason)
        else:
            old_explicit = None
        for label in layers:
            part = label.rstrip(":˸")
            if label != part and part in policy["default_prefixes"]:
                defaults[part] += 1
                visible = set(policy["default_prefixes"][part])
                if label == old_explicit:
                    disposition("default", "superseded_by_scoped_correction", oid, key, label, None,
                                "The inherited label itself requires revision; see the scoped determination.")
                elif label in position_layers:
                    old, new, reason, mode = reviewed_position(
                        rid, position_layers.pop(label), key, root["text"], layers)
                    if mode == ["comparison"]:
                        comparison_only = True
                        disposition("comparison", "historical_only", oid, key, label, label, reason)
                    else:
                        if new is not None and new != old:
                            edits.append([label, new])
                        disposition("default", "implemented" if new is not None else "unresolved", oid, key,
                                    label, new if new is not None else label, reason)
                elif any(visible & set(d) for graph in graphs for d in ids.get(graph, [])):
                    edits.append([label, part + "·"])
                    disposition("default", "implemented", oid, key, label, part + "·",
                                "Inherited determiner and visible local decomposition agree; ordinary position.")
                else:
                    disposition("default", "unresolved", oid, key, label, label,
                                "The expected component is not explicit in the local decomposition; review the inherited layer.")
            if has_han(label):
                han_special.discard(key)
                base = label.strip("·:˸")
                if key in policy["han_hold"]:
                    if key in reviewed:
                        if key not in replacements:
                            raise ValueError(f"Ambiguous reviewed Han layer: {key}")
                        expected, new, reason, *relocation = replacements.pop(key)
                        if label != expected:
                            raise ValueError(f"Stale reviewed Han layer: {key}")
                        edit = [label, new]
                        if relocation:
                            if relocation != [{"root": rid, "anchor": root_anchor(root["text"]), "placement": "suffix"}]:
                                raise ValueError(f"Stale reviewed Han relocation: {key}")
                            edit.append("suffix")
                        edits.append(edit)
                        disposition("han", "implemented", oid, key, label, new, reason)
                    else:
                        reason = holds.pop(key, policy["han_hold"][key])
                        review = position_layers.get(label)
                        if review and review[5:] == ["comparison"]:
                            disposition("han", "historical_only", oid, key, label, label, review[4])
                        elif review and review[3] == "" and not review[5:]:
                            disposition("han", "removed", oid, key, label, "", review[4])
                        else:
                            disposition("han", "unresolved", oid, key, label, label, reason)
                    continue
                matches = labels[base]
                use = policy["han_overrides"].get(key)
                if not use and len(matches) == 1:
                    use = next(iter(matches))
                if not use:
                    raise ValueError(f"Han placeholder without a disposition: {key} {label}")
                new = "·" + use if label[0] in "·:˸" else use + "·"
                edits.append([label, new])
                reason = "Confirmed variant or approved determiner mapping." if key in policy["han_overrides"] else (
                    "Use the registered Latin label for the same inherited graphic layer; no phonetic reassignment.")
                disposition("han", "implemented", oid, key, label, new, reason)
        for decision in position_layers.values():
            old, new, reason, placement = reviewed_position(
                rid, decision, key, root["text"], layers, allow_relocation=True)
            if placement == ["add_prefix"]:
                edits.append(["", new])
                disposition("outer_layer", "implemented", oid, key, old, new, reason)
                continue
            if placement == ["comparison"]:
                comparison_only = True
                disposition("comparison", "historical_only", oid, key, old, old, reason)
                continue
            ordinary_label_change = (
                isinstance(new, str) and old != new and not placement
                and re.fullmatch(r"(?:[a-z]+·|·[a-z]+)", old)
                and re.fullmatch(r"(?:[a-z]+·|·[a-z]+)", new)
                and old.startswith("·") == new.startswith("·")
            )
            held_han_removal = new == "" and has_han(old) and key in policy["han_hold"]
            if old.rstrip(":˸") in policy["default_prefixes"] or (
                    not ordinary_label_change and not held_han_removal and not ({":", "˸"} & set(old))):
                raise ValueError(f"Reviewed position does not identify a remaining colon layer: {rid}")
            if ordinary_label_change:
                target = inventory.get(new.strip("·"), {})
                if target.get("scope") == "only_in" and not set(graphs) & set(target["only_in"]):
                    raise ValueError(f"Out-of-scope semantic label {new.strip('·')}: {key}")
            if new is not None and new != old:
                edits.append([old, new, *placement])
            disposition("label" if ordinary_label_change else "position",
                        "implemented" if new is not None else "unresolved", oid, key,
                        old, new if new is not None else old, reason)
        if comparison_only:
            if (edits or len(layers) != 1 or "graphic_presentation" in root
                    or rid in provisional_roots or rid in base_completions):
                raise ValueError(f"Overlapping historical graphic comparison: {key}")
            root["graphic_presentation"] = {
                "decision": "GT-008", "anchor": root_anchor(root["text"]), "comparison_only": True,
            }
            continue
        if edits:
            if prior := root.get("graphic_presentation"):
                if (prior["decision"] != "GT-001"
                        or any(old in {prior["inherited"], "port·"} or new.strip("·:ˣ") == "port"
                               for old, new, *_ in edits)):
                    raise ValueError(f"Overlapping decision batches at {key}")
                edits.insert(0, [prior["inherited"], "port·"])
            if any(new and new.strip("·:ˣ") not in inventory for _, new, *_ in edits):
                raise ValueError(f"Unregistered replacement at {key}")
            root["graphic_presentation"] = {"decision": "GT-008", "anchor": root_anchor(root["text"]), "edits": edits}
        if rid in provisional_roots:
            target, anchor, value, reason = provisional_roots.pop(rid)
            if target != key or "graphic_presentation" in root:
                raise ValueError(f"Stale or overlapping provisional root: {rid}")
            root["graphic_presentation"] = {"decision": "GT-009", "anchor": anchor, "replacement": value}
            disposition("provisional_root", "implemented", oid, key, before, value, reason)
        if DETERMINER_ONLY.fullmatch(before) or rid in base_completions:
            following = result["layout"][index + 1] if index + 1 < len(result["layout"]) else {}
            literal = following.get("literal", "") if following.get("kind") == "legacy_presentation" else ""
            status = "inherited_base" if re.fullmatch(GRAPHIC_BASE + r"\},\n", literal) else "unresolved"
            anchor = root_anchor(root["text"])
            if rid in base_completions:
                target, expected_anchor, value, reason = base_completions.pop(rid)
                if (literal != "},\n" or key != target or anchor != expected_anchor
                        or "graphic_presentation" in root or not DETERMINER_ONLY.fullmatch(before) or not reason):
                    raise ValueError(f"Stale or overlapping graphic base completion: {rid}")
                root["graphic_presentation"] = {"decision": "GT-004", "anchor": anchor, "completion": value}
                status = "completed"
                disposition("base_completion", "implemented", oid, key, before,
                            graphic_transliteration(root), reason)
            determiner_only_roots.append({"root": rid, "occurrence": oid, "key": key, "anchor": anchor,
                                          "status": status})
        after = graphic_transliteration(root)
        reviewed_layers = {d["display"]: d for d in dispositions[disposition_start:]}
        for i, layer in enumerate(SUPERSCRIPT.findall(after)):
            if ":" not in layer and "˸" not in layer:
                continue
            review = reviewed_layers.get(layer)
            status = "unreviewed" if not review else (
                "held" if review["status"] == "unresolved" else "retained")
            remaining_colons.append({"root": rid, "occurrence": oid, "key": key,
                                     "anchor": root_anchor(root["text"]), "index": i, "layer": layer,
                                     "status": status, "evidence": review["evidence"] if review else None})
        for side, neighbor in (("prefix", index - 1), ("suffix", index + 1)):
            if not 0 <= neighbor < len(result["layout"]):
                continue
            adjacent = result["layout"][neighbor]
            old = (literal_graphic_layer(adjacent["literal"], side)
                   if adjacent.get("kind") == "legacy_presentation" else "")
            if not old:
                continue
            old_edit, new = adjacent.get("graphic_layer_edit", (old, old))
            if old_edit != old:
                raise ValueError(f"Graphic layer does not match the neighboring root: {rid}")
            old_layer = r"\textsuperscript{" + old + "}"
            new_layer = r"\textsuperscript{" + new + "}" if new else ""
            if side == "prefix":
                before, after = old_layer + before, new_layer + after
            else:
                before, after = before + old_layer, after + new_layer
        hypothetical = SUPERSCRIPT.sub(
            lambda match: r"\textsuperscript{" + (
                match[1].replace("˸", "·").replace(":", "·")
                if match[1].strip("˸:") in inventory and match[1].strip("˸:") not in {"prior", "discr"}
                else match[1]) + "}", before)
        entries.append({"occurrence": oid, "root": rid, "key": key, "before": before,
                        "after": after, "hypothetical": hypothetical})
    unapplied = (explicit | han_special | replacements.keys() | holds.keys() | position_review.keys()
                 | provisional_roots.keys() | base_completions.keys() | legacy_layer_edits.keys())
    if unapplied or sum(defaults.values()) != policy["expected_default_candidates"]:
        raise ValueError(f"Batch inputs have drifted: {sorted(unapplied)}, {defaults}")

    remaining = {f"{series} {g}": text for series, rows in policy["additions"].items() for g, text in rows.items()}
    anchored = dict(policy.get("anchored_additions", {}))
    omitted = {}
    first_reading = set()
    new_layout = []
    for node in result["layout"]:
        if reading := node.get("reading"):
            oid = result["readings"][reading]["occurrence"]
            occurrence = occurrences[oid]
            key = graph_key(occurrence)
            rootless_first = oid not in first_reading and not occurrence.get("transliterations")
            decision = anchored.get(reading)
            if rootless_first and isinstance(decision, dict):
                anchored.pop(reading)
                if status := decision.get("status"):
                    if (status not in {"inherited_shared", "comparative", "scholarly_hold"}
                            or key != decision["target"] or not decision.get("evidence")
                            or result["readings"][reading]["transcription"] != decision["transcription"]):
                        raise ValueError(f"Stale graphic omission anchor: {reading}")
                    omitted[oid] = (status, decision["evidence"])
                    disposition("omission", status, oid, key, None, None, decision["evidence"])
                else:
                    root = recover_root_owner(occurrences, oid, decision, new_layout)
                    disposition("ownership", "implemented", oid, key, decision["source"],
                                graphic_transliteration(root), decision["evidence"])
            elif rootless_first and (reading in anchored or key in remaining):
                legacy_literal = ""
                if reading in anchored:
                    value, evidence, legacy_literal = anchored_addition(result, reading, anchored.pop(reading), new_layout)
                else:
                    evidence = ("Author-approved shared graphic value with 瞷." if key == "23-05 瞯" else
                                "Retained series hierarchy and received graphic analysis; preserve the established phonetic value.")
                    value = remaining.pop(key)
                left, sep, right = value.partition("·")
                if value.startswith(r"\textsuperscript{"):
                    if any(label.strip("·:ˣ") not in inventory for label in SUPERSCRIPT.findall(value)):
                        raise ValueError(f"Unregistered added determiner: {key}")
                elif sep:
                    if left in inventory:
                        value = r"\textsuperscript{" + left + "·}" + right
                    elif right in inventory:
                        value = left + r"\textsuperscript{·" + right + "}"
                    else:
                        raise ValueError(f"Unregistered added determiner: {key}")
                new_layout.append(add_root(result, oid, reading, value, evidence, legacy_literal))
                disposition("recovery" if legacy_literal else "addition", "implemented", oid, key,
                            legacy_literal or None, value, evidence)
            first_reading.add(oid)
        new_layout.append(node)
    if remaining or anchored:
        raise ValueError(f"Missing addition anchors: {sorted(remaining.keys() | anchored.keys())}")
    result["layout"] = new_layout
    if unknown := latin_usage(result) - inventory.keys():
        raise ValueError(f"Unregistered effective semantic labels: {sorted(unknown)}")
    scoped_labels = {item["abbreviation"]: set(item["only_in"]) for item in result["graphic_inventory"]
                     if "only_in" in item}
    if scoped_labels:
        for occurrence in occurrences.values():
            graphs = set(occurrence["graph_tokens"])
            for root in occurrence.get("transliterations", {}).values():
                for layer in SUPERSCRIPT.findall(graphic_transliteration(root)):
                    label = layer.strip("·:˸ˣ")
                    if label in scoped_labels and not graphs & scoped_labels[label]:
                        raise ValueError(f"Out-of-scope semantic label {label}: {graph_key(occurrence)}")

    first = set()
    missing = []
    historical_only_readings = []
    comparison_evidence = {row["occurrence"]: row["evidence"] for row in dispositions
                           if row["kind"] == "comparison"}
    for node in result["layout"]:
        oid = node.get("graph")
        if oid not in first_reading:
            continue
        o = occurrences[oid]
        key, tokens = graph_key(o), tuple(o["graph_tokens"])
        roots = o.get("transliterations", {})
        if roots and all(root.get("graphic_presentation", {}).get("comparison_only") for root in roots.values()):
            historical_only_readings.append({"occurrence": oid, "key": key,
                                             "evidence": comparison_evidence.get(oid)})
        if not roots:
            parent = occurrences.get(o.get("parent"), {})
            parent_values = [root["text"] for root in parent.get("transliterations", {}).values()]
            status = "unresolved"
            if oid in omitted:
                status, obstacle = omitted[oid]
            elif recorded := policy.get("existing_root_evidence", {}).get(key):
                obstacle = recorded
                status = "existing_display"
            elif key == "20-01 闊":
                obstacle = policy["missing_evidence"][key]
                status = "comparative"
            elif not parent:
                obstacle = "No established root at this principal head; series value requires review."
            elif any(r"\textoverset{x}{x}" in value for value in parent_values):
                obstacle = "Parent carries a provisional division placeholder, not an authorized phonetic value."
            elif not parent_values:
                obstacle = "Parent lacks a structured root; retain the graphic attachment pending the series analysis."
            elif len(parent_values) > 1:
                obstacle = "Parent offers multiple values; evidence is needed to select the applicable value."
            else:
                obstacle = "Parent has a value, but its transfer or the function of an additional layer is not yet adjudicated."
            missing.append({"occurrence": oid, "key": key, "first_graph_key": tokens not in first,
                            "status": status,
                            "parent": graph_key(parent) if parent else None, "parent_values": parent_values,
                            "evidence": policy["missing_evidence"].get(key, obstacle)})
        first.add(tokens)
    applied = new_collisions(entries, "after")
    classify_convergences(applied, policy["convergences"])
    matches = anchored_matches(result, policy.get("anchored_additions", {}))
    if "anchored_convergences" in policy:
        classify_anchored_matches(matches, policy["anchored_convergences"])
    positional_changes = {"notation_only": 0, "with_label_change": 0}
    removed_layers = []
    for row in dispositions:
        old, new = row["inherited"], row["display"]
        if (row["kind"] in {"default", "position", "scoped"} and row["status"] == "implemented"
                and old != new and re.search(r"[:˸]", old)):
            if new == "":
                removed_layers.append(row)
            else:
                same_label = re.sub(r"[·:˸ˣ]", "", old) == re.sub(r"[·:˸ˣ]", "", new)
                positional_changes["notation_only" if same_label else "with_label_change"] += 1
    return result, {
        "default_candidates": dict(defaults),
        "dispositions": dispositions,
        "positional_changes": positional_changes,
        "removed_positional_layers": removed_layers,
        "counts": {kind: dict(Counter(d["status"] for d in dispositions if d["kind"] == kind))
                   for kind in sorted({d["kind"] for d in dispositions})},
        "hypothetical_punctuation_edits": sum(a["before"] != a["hypothetical"] for a in entries),
        "hypothetical_collisions": new_collisions(entries, "hypothetical"),
        "remaining_colon_layers": remaining_colons,
        "remaining_colon_counts": dict(Counter(row["status"] for row in remaining_colons)),
        "applied_collisions": applied,
        "anchored_matches": matches,
        "added_roots": sum(d["kind"] == "addition" for d in dispositions),
        "missing_roots": missing,
        "historical_only_readings": historical_only_readings,
        "determiner_only_roots": determiner_only_roots,
        "graphic_only_heads": graphic_only_heads(result, first_reading, policy.get("graphic_only_review", {})),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--store", type=Path, help="new private working store")
    parser.add_argument("--semantic-tex", type=Path, help="check the printed list in a rendered review proof")
    parser.add_argument("--anchored-additions", type=Path, action="append", help="optional reading-specific decisions")
    parser.add_argument("--anchored-convergences", type=Path, help="require reviewed membership of added-root matches")
    parser.add_argument("--han-review", type=Path, help="optional source-backed decisions for previously held Han layers")
    parser.add_argument("--position-review", type=Path, help="optional exact decisions for held positional layers")
    args = parser.parse_args()
    load = lambda name: json.loads((ROOT / name).read_bytes())
    ids = defaultdict(list)
    for line in (ROOT / "data/raw/cjkvi_ids.txt").read_text(encoding="utf-8").splitlines():
        fields = line.split("\t")
        if len(fields) >= 3 and not line.startswith("#"):
            ids[fields[1]].extend(part.split("[")[0] for part in fields[2:])
    policy = read_decisions(ROOT / "data/editorial/graphic_pass1_batch2.json")
    policy["convergences"] = read_decisions(ROOT / "data/editorial/graphic_pass1_convergences.json")
    anchored_additions = {}
    anchored_inventory = []
    anchored_commentary = []
    for path in args.anchored_additions or ():
        extra = read_decisions(path)
        anchored_inventory.extend(extra.pop("inventory_additions", ()))
        anchored_commentary.extend(extra.pop("commentary", ()))
        if overlap := anchored_additions.keys() & extra.keys():
            raise ValueError(f"Duplicate graphic addition anchors: {sorted(overlap)}")
        anchored_additions.update(extra)
    policy["anchored_additions"] = anchored_additions
    policy["anchored_inventory_additions"] = anchored_inventory
    policy["anchored_commentary"] = anchored_commentary
    if args.anchored_convergences:
        policy["anchored_convergences"] = read_decisions(args.anchored_convergences)
    if args.han_review:
        policy["han_review"] = read_decisions(args.han_review)
    if args.position_review:
        policy["position_review"] = read_decisions(args.position_review)
    model, report = apply_batch(load_inventory(args.inventory), load("data/semantic_components/canonical_semantics.json"),
                                policy, ids)
    if args.semantic_tex:
        verify_printed_labels(latin_usage(model), args.semantic_tex.read_text(encoding="utf-8"))
    if args.store:
        write_store(model, args.store, load("data/editorial/lexicographical_sources.json"))
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
