#!/usr/bin/env python3
"""Audit printed Middle Chinese and apply anchored Hill (2023) display decisions."""

import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import unicodedata

from editorial_fanqie import spellers, split_hill
from editorial_mc_display import cut_form, display_mc, review_patch
from editorial_model import FANQIE_CLAUSES
from editorial_store import ROOT, load_inventory, write_store
from mc_baxter_hill import convert
from render_editorial_book import reviewed_prose


def notation_equivalent(form):
    form = unicodedata.normalize("NFC", form)
    if form.startswith(("q", "'", "’", "ʔ", "ꞏ")):
        form = "・" + form[1:]
    elif form.startswith("x"):
        form = "h" + form[1:]
    return form


def needs_review(original):
    return (notation_equivalent(original) != original or original.startswith("h")
            or "o" in original or not split_hill(original))


def mand2mc_categories(path):
    exact = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            graph = row["normalized_character"]
            nwh, baxter = row["normalized_mc_nwh"], row["normalized_mc_bs"]
            converted = convert(baxter)
            form = converted.get("nwh")
            if not form or not split_hill(form):
                continue
            basis = {"row": row["source_row_number"], "baxter": baxter,
                     "guangyun": row["normalized_guangyun"], "rules": converted["rules"]}
            if nwh:
                exact[graph, nwh].append((form, basis))
            if baxter and not split_hill(notation_equivalent(baxter)):
                exact[graph, baxter].append((form, basis))
    return exact


def accept_display(record, form, basis):
    if form != record["transcription"]:
        record["mc_display"] = {"original": record["transcription"], "form": form, "basis": basis}


def shengfu_initials(path):
    works = {"广韵": "guangyun", "集韵": "jiyun", "集韻": "jiyun", "说文": "shuowen", "玉篇": "yupian"}
    cuts, uppers = defaultdict(list), defaultdict(list)
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            work = works.get(row["normalized_source"])
            pair = spellers(row["normalized_fanqie"])
            if not work or not pair or not row["声"]:
                continue
            basis = {"row": row["source_row_number"], "category": row["声"],
                     "cut": row["normalized_fanqie"], "work": work}
            cuts[work, pair].append(basis)
            uppers[work, pair[0]].append(basis)
    return cuts, uppers


def inherited_h_category(sources, shengfu):
    cuts, uppers = shengfu
    alternatives = defaultdict(list)
    for aid, att in sources:
        pair = spellers(att.get("transmitted_fanqie") or "")
        work = att.get("work")
        if not work or not pair:
            continue
        evidence = cuts[work, pair] or uppers[work, pair[0]]
        for row in evidence:
            # Baxter hj- is also written ḫi- in the published 雲 example.
            onset = {"曉": "h", "匣": "ḫ", "云": "ḫ", "雲": "ḫ"}.get(row["category"], row["category"])
            alternatives[onset].append({"attachment": aid, **row})
    return alternatives


def phonological_aliases(original):
    form = notation_equivalent(original)
    return {form, "ḫ" + form[1:]} if original.startswith("h") else {form}


def standardize_readings(model, mand, shengfu, manual):
    att_by_reading = defaultdict(list)
    for aid, att in model["attestations"].items():
        att_by_reading[att["reading"]].append((aid, att))
    closed, open_cases = {}, {}
    for rid, item in model["readings"].items():
        graph = model["occurrences"][item["occurrence"]]["graph_tokens"]
        old = item["transcription"]
        if rid in manual:
            row = manual[rid]
            if (graph, old) != (row["graphs"], row["original"]):
                raise ValueError(f"Stale manual reading decision: {rid}")
            form, basis = row["form"], row["basis"]
        elif not needs_review(old):
            continue
        else:
            candidates = mand.get((graph[0], old), []) if len(graph) == 1 else []
            forms = {form for form, _ in candidates}
            alias = phonological_aliases(old)
            initials = inherited_h_category(att_by_reading[rid], shengfu) if old.startswith("h") else {}
            if len(forms) == 1 and forms <= alias and (not initials or initials.keys() == {next(iter(forms))[0]}):
                form, = forms
                basis = {"method": "exact_graph_and_inherited_reading", "mand2mc": [row for _, row in candidates]}
            elif (not forms and len(initials) == 1 and initials.keys() <= {"h", "ḫ"}
                  and split_hill(old) and "o" not in old):
                initial, = initials
                form = initial + old[1:]
                basis = {"method": "same_work_shengfu_speller_category", "source_rows": initials[initial][:8]}
            elif (len(forms) == 1 and not split_hill(notation_equivalent(old))
                  and all(row["baxter"] == old for _, row in candidates)
                  and not any("provisional" in rule for _, row in candidates for rule in row["rules"])):
                form, = forms
                basis = {"method": "exact_graph_and_baxter_reading", "mand2mc": [row for _, row in candidates]}
            elif (not forms and notation_equivalent(old) != old and split_hill(notation_equivalent(old))):
                form = notation_equivalent(old)
                basis = {"method": "unambiguous_inherited_initial", "rule": "Hill 2023 §3.1; rime and tone unchanged"}
            else:
                open_cases[rid] = {"forms": sorted(forms), "mand2mc": [row for _, row in candidates],
                                   "possible_initials": {i: records[:8] for i, records in initials.items()}}
                continue
        accept_display(item, form, basis)
        closed[rid] = form
    for rid in manual.keys() - model["readings"].keys():
        raise ValueError(f"Unknown editorial reading: {rid}")

    # Resolve inherited h by a work-local whole cut and independent, already identified forms.
    by_cut = defaultdict(list)
    for rid, sources in att_by_reading.items():
        reading = model["readings"][rid]
        old = reading["transcription"]
        if rid in closed or (not needs_review(old) and split_hill(old)):
            for aid, att in sources:
                if att.get("work") and att.get("transmitted_fanqie"):
                    by_cut[att["work"], att["transmitted_fanqie"]].append((display_mc(reading), aid))
    for rid, case in list(open_cases.items()):
        record = model["readings"][rid]
        old = record["transcription"]
        evidence = defaultdict(set)
        relevant = set()
        for _, att in att_by_reading[rid]:
            key = (att.get("work"), att.get("transmitted_fanqie"))
            cohort = by_cut[key]
            relevant.update(form for form, _ in cohort)
            for form, aid in cohort:
                if form in phonological_aliases(old):
                    evidence[form].add(aid)
        case["whole_cut_forms"] = sorted(relevant)
        spelling = convert(old).get("nwh") if not split_hill(old) or "o" in old else None
        if spelling and relevant == {spelling} and not case["forms"]:
            evidence[spelling].update(aid for _, att in att_by_reading[rid]
                                     for form, aid in by_cut[att.get("work"), att.get("transmitted_fanqie")]
                                     if form == spelling)
        if (len(evidence) == 1 and len(relevant) == 1 and (not case["forms"] or case["forms"] == sorted(evidence))
                and (not case["possible_initials"] or case["possible_initials"].keys() == {next(iter(evidence))[0]})):
            form, = evidence
            accept_display(record, form, {"method": "same_work_and_exact_cut", "attestations": sorted(evidence[form])})
            closed[rid] = form
            del open_cases[rid]
    return open_cases


def standardize_clauses(model, decisions, holds, open_readings):
    attestations, readings = model["attestations"], model["readings"]
    closed = set()
    held = set()
    open_cases = []
    for nid, note in model["notes"].items():
        for c in note.get("clauses", ()):
            cid = c["id"]
            if hold := holds.get(cid):
                if (hold["note"], hold["anchor"]) != (nid, c["original"]) or cut_form(c):
                    raise ValueError(f"Stale editorial hold anchor: {cid}")
                c["philological_hold"] = {k: v for k, v in hold.items() if k not in {"note", "anchor"}}
                held.add(cid)
            if edit := decisions.get(cid):
                if (edit["note"], edit["anchor"]) != (nid, c["original"]):
                    raise ValueError(f"Stale editorial cut anchor: {cid}")
                c["editorial_cut"] = {k: v for k, v in edit.items() if k not in {"note", "anchor"}}
                closed.add(cid)
                continue
            if c["kind"] in FANQIE_CLAUSES:
                record, support = c, c["support"]
            elif "pass2" in c:
                record, support = c["pass2"], c["pass2"]["phonology"]["whole_basis"]
            else:
                continue
            old = record["transcription"]
            if not needs_review(old):
                continue
            forms = {display_mc(readings[attestations[aid]["reading"]]) for aid in support}
            if len(forms) == 1 and not any(attestations[aid]["reading"] in open_readings for aid in support):
                form, = forms
                if split_hill(form):
                    accept_display(record, form, {"method": "exact_linked_cut_readings", "attestations": support})
                    continue
            open_cases.append({"note": nid, "series": note["target"], "clause": cid, "cut": c["fanqie"],
                               "original": old, "forms": sorted(forms), "support": support})
    if closed != decisions.keys():
        raise ValueError(f"Unused editorial cut decisions: {decisions.keys() - closed}")
    if held != holds.keys():
        raise ValueError(f"Unused editorial cut holds: {holds.keys() - held}")
    return open_cases


def run(model, mand, shengfu, manual):
    open_readings = standardize_readings(model, mand, shengfu, manual.get("readings", {}))
    for rid, case in open_readings.items():
        record = model["readings"][rid]
        occurrence = model["occurrences"][record["occurrence"]]
        case.update(series=occurrence["series"], graph=occurrence["graph_tokens"], inherited=record["transcription"],
                    location=record.get("provenance", {}))
        if case["forms"] or case["whole_cut_forms"] or case["possible_initials"]:
            case["reason"] = "Source or category evidence is not decisive for the complete inherited syllable."
            case["needed"] = "Resolve competing evidence against the exact cut, head and rhyme-table category."
        else:
            case["reason"] = "No exact graph-and-reading pair or independently identified cut establishes the display."
            case["needed"] = "Identify a source-scoped reading or recover the inherited notation context."
        record["mc_review"] = case
    open_cuts = standardize_clauses(model, manual.get("cuts", {}), manual.get("held_cuts", {}), open_readings)
    for nid, changes in manual.get("prose", {}).items():
        note = model["notes"][nid]
        text = reviewed_prose(note)
        note["mc_prose_edits"] = sorted(
            (review_patch(text, **change) for change in changes), key=lambda edit: edit["start"])
    for locator, changes in manual.get("layout_prose", {}).items():
        node = model["layout"][int(locator)]
        if node.get("kind") != "legacy_presentation":
            raise ValueError(f"Prose decision has lost its inherited layout block: {locator}")
        node["mc_prose_edits"] = sorted(
            (review_patch(node["literal"], **change) for change in changes), key=lambda edit: edit["start"])
    visible = Counter(node["reading"] for node in model["layout"] if "reading" in node)
    changed = {rid: value["mc_display"] for rid, value in model["readings"].items() if "mc_display" in value}
    paired = Counter()
    for note in model["notes"].values():
        for c in note.get("clauses", ()):
            if "fanqie" not in c:
                continue
            form = cut_form(c)
            paired["paired" if form else "unpaired"] += 1
            paired["notation_edits"] += ("mc_display" in c or "mc_display" in c.get("pass2", {}))
            paired["philological_pairs"] += "editorial_cut" in c
    return {"standardized_reading_displays": sum(visible[rid] for rid in changed),
            "standardized_reading_records": len(changed),
            "open_reading_displays": sum(visible[rid] for rid in open_readings),
            "open_readings": open_readings, "open_cut_notation": open_cuts,
            "edited_readings": changed, "cuts_excluding_inline": dict(paired)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inventory", type=Path, required=True)
    p.add_argument("--decisions", type=Path, required=True)
    p.add_argument("--store", type=Path, required=True)
    p.add_argument("--audit", type=Path, required=True)
    args = p.parse_args()
    source = load_inventory(args.inventory)
    registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_text())
    report = run(source, mand2mc_categories(ROOT / "data/derived/mand2mc.csv"),
                 shengfu_initials(ROOT / "data/derived/shengfu.csv"),
                 json.loads(args.decisions.read_text()))
    write_store(source, args.store, registry)
    with args.audit.open("x", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=2)
        file.write("\n")


if __name__ == "__main__":
    main()
