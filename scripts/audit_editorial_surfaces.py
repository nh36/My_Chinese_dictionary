"""Inventory and screen the current public surfaces into a private review queue."""

import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import re

from editorial_graphics import SUPERSCRIPT, reviewed_literal_layer
from editorial_mc_display import display_mc
from editorial_model import earliest_verified_work
from editorial_store import ROOT, load_inventory
from export_editorial_publication import publication_payload
from mc_baxter_hill import convert
from render_editorial_book import (footnote_surface, graphic_inventory_rows, heading_links, pass3_prose, prose_tokenizer,
                                   reading_attestation_index, reading_attestation_label,
                                   reading_gloss_surfaces, remove_comment_text, reviewed_prose,
                                   suppress_reading, title_markup, transliteration_surface)


HAN = r"[\u3400-\u9fff\U00020000-\U000323af]"
CITATION = re.compile(
    rf"\b(?:in|used (?:in|for)|only in|see|called|known as|(?:same|written) as)\s+"
    rf"(?:(?:the\s+)?(?:word|phrase|compound|expression|reversed form|name|form)\s+)?({HAN}+)", re.I)
GENERIC = re.compile(r"\b(?:(?:an?|some|a kind of)\s+)?(?:insect|bird|fish|plant|herb|tree|animal|thing|word|"
                     r"object|name|place|sound|vessel|expression)\s*[,;:]?\s*$", re.I)
UNKNOWN = re.compile(r"\b(?:unknown|unexplained|undefined|(?:of )?uncertain meaning|sense uncertain|"
                     r"without (?:a |separate )*(?:gloss|definition)|"
                     r"no (?:\w+ ){0,2}(?:meaning|gloss|definition)(?!\w)|not (?:explained|defined|glossed))\b", re.I)
REFERRAL = re.compile(r"^\s*(?:cross[- ]refer(?:ence)?|refer(?:s|red|ence)?)\s+to\b", re.I)
PROSE_EXPRESSION = re.compile(
    rf"\b(?:phrase|expression|quotation|wording|reads|quotes|cites|written|glosses|defines|explains|"
    rf"line|compound)\s+({HAN}{{2,}})", re.I)
GRAPHIC_ANALYSIS = re.compile(r"(从[\u2e80-\u2fdf\u3400-\u9fff\U00020000-\U000323af，、。]+?聲。?)")
PROSE_FLAGS = {
    "fanqie_wording": re.compile(r"\b(?:cut|cuts)\b(?!\s+(?:wood|grass|off|down|into|a piece)\b)", re.I),
    "qualification": re.compile(r"\bexact\b(?!\s+graphic match\b)", re.I),
    "production_language": re.compile(r"\b(?:packet|printed|inherited|frozen|working store|display label)\b", re.I),
    "pronunciation_as_definition": re.compile(
        r"(?:\b(?:reading|pronunciation|fǎnqiè|fanqie|cut)(?:s)?(?:\s+\\dict\w+\{[^{}]*\}(?:\{[^{}]*\})?)?"
        r"|\\dict(?:fanqie|prosemc)\{[^{}]*\}(?:\{[^{}]*\})?)\s+"
        r"(?:means?|gives?|gloss(?:es)?|defin(?:e|es)|denotes?)\b", re.I),
}
INVENTORY = re.compile(r"(?m)^\\item (?:(?P<graph>.*?) )?\\textbf\{(?P<label>[a-z]+)\}[ \t]*(?P<details>[^\n]*)")


def text_clauses(text):
    return re.finditer(r"[^;\n]+?(?:\.(?=\s+[A-Z]|$)|(?=;|\n|$))", text)


def gloss_flags(text):
    if text is None or not text.strip():
        return [{"reason": "missing"}]
    flags = []
    for clause in text_clauses(text):
        wording = clause[0]
        if UNKNOWN.search(wording):
            flags.append({"reason": "meaning_not_supplied", "clause": wording})
        if REFERRAL.search(wording):
            flags.append({"reason": "referral", "clause": wording})
        for match in CITATION.finditer(wording):
            before = wording[:match.start()].strip(" ,.:–—")
            after = wording[match.end():].strip(" ,.:–—!?")
            if re.match(r"(?:see|same as)\b", match[0], re.I) and not before:
                reason = "referral"
            elif not before and not after:
                reason = "bare_citation"
            elif GENERIC.fullmatch(before) and not after:
                reason = "generic_compound"
            elif not before and GENERIC.fullmatch(after):
                reason = "generic_compound"
            else:
                continue
            flags.append({"reason": reason, "expression": match[1], "clause": wording})
        # Some citations have no English cue at all. Keep their exact anchor.
        bare = re.fullmatch(rf"\s*(?:also\s+)?({HAN}+)(?:\s*(?:[/、]\s*{HAN}+)+)?[.!]?\s*", wording)
        if bare:
            flags.append({"reason": "bare_chinese", "expression": bare[1], "clause": wording})
        for match in re.finditer(rf"\b(?:glossed|defined as|synonymous with|means|equivalent to)\s+({HAN}+)", wording, re.I):
            if not re.search(r"\s*[‘“`(]", wording[match.end():]):
                flags.append({"reason": "unexplained_definition", "expression": match[1], "clause": wording})
    return flags


def prose_flags(text):
    flags = [{"reason": reason, "offset": m.start(), "match": m[0]}
             for reason, expression in PROSE_FLAGS.items() for m in expression.finditer(text)]
    flags.extend({"reason": "expression", "offset": m.start(1), "expression": m[1]}
                 for pattern in (PROSE_EXPRESSION, GRAPHIC_ANALYSIS)
                 for m in pattern.finditer(text)
                 if not re.match(r"\s*(?:''\s*)?(?:[‘“`]|[,(]\s*[‘“`])", text[m.end():]))
    return flags


def stable_locator(row, counts):
    key = tuple(row.get(k) for k in ("kind", "series", "reading", "sense", "graph", "note", "root"))
    anchor = row.get("inherited")
    if not any(key[1:]):
        key += (row.get("enclosing"), anchor or row.get("published"))
    counts[key] += 1
    return sha256(json.dumps([key, counts[key]], ensure_ascii=False).encode()).hexdigest()[:24]


def source_label_reason(witnesses, reviewed_sources, label, work, hold):
    if label:
        return "work_label"
    if work:
        return "verified_work_without_label"
    if any(w["verification"] == "verified" and w["graph_relation"] == "exact" for w in witnesses):
        return "work_chronology_unresolved"
    relations = [w["graph_relation"] for w in witnesses] + [s["relation"] for s in reviewed_sources]
    if relations and all(r in {"variant", "comparison"} for r in relations):
        return "variant_or_comparison"
    if hold and hold.get("type") == "reading":
        return "reading_uncertain"
    return "source_lead" if relations else "no_witness_checked"


def collect_surfaces(model, registry, document):
    rows = []
    tokenize = prose_tokenizer(model, registry)
    witnesses = reading_attestation_index(model["attestations"])
    holds = model.get("pass3", {}).get("holds", {})
    overlays = model.get("pass3", {})
    links = heading_links(model)
    current_series = None
    current_graph = None
    for index, node in enumerate(model["layout"]):
        if rid := node.get("reading"):
            reading = model["readings"][rid]
            if suppress_reading(node, reading):
                continue
            gid = reading["occurrence"]
            graph = model["occurrences"][gid]
            sid = node.get("sense")
            site = dict(series=graph["series"], graph=gid, graphs=graph["graph_tokens"],
                        reading=rid, layout=index)
            work = earliest_verified_work(witnesses[rid])
            label = reading_attestation_label(witnesses[rid], registry)
            reviewed_sources = [source for kind in ("source_reviews", "glosses")
                                for source in overlays.get(kind, {}).get(rid, {}).get("sources", [])]
            status = source_label_reason(witnesses[rid], reviewed_sources, label, work, holds.get(rid))
            rows.append(dict(site, kind="lexical_reading", inherited=reading["transcription"],
                             published=display_mc(reading), label=label, label_reason=status, work=work))
            surfaces = list(reading_gloss_surfaces(model, node, tokenize, registry))
            shown = next((s[1] for s in surfaces if s[0] == "gloss"), None)
            rest = model["senses"][sid]["english"] if sid else None
            rows.append(dict(site, kind="gloss", sense=sid, inherited=rest, published=shown,
                             flags=gloss_flags(shown), hold=holds.get(rid)))
            for kind, *args in surfaces:
                if kind == "charfootnote":
                    rows.append(dict(site, kind="footnote", inherited=None, published=args[1],
                                     marker=args[0], flags=prose_flags(args[1])))
        elif sid := node.get("sense_display"):
            sense = model["senses"][sid]
            text = title_markup(sense["english"], tokenize, registry)
            rows.append(dict(kind="standalone_gloss", sense=sid, layout=index, inherited=sense["english"],
                             published=text, flags=gloss_flags(text)))
        elif nid := node.get("series_note"):
            note = model["notes"][nid]
            if note["disposition"] == "public":
                text = title_markup(pass3_prose(model, nid, reviewed_prose(note)), tokenize, registry)
                rows.append(dict(kind="commentary", series=note["target"], note=nid, layout=index,
                                 inherited=note["text"], published=text, flags=prose_flags(text)))
        elif nid := node.get("footnote"):
            note = model["notes"][nid]
            body = model["notes"][note["body_note"]] if "body_note" in note else note
            _, marker, text = footnote_surface(model, registry, tokenize, nid)
            rows.append(dict(kind="footnote", series=current_series, target=body.get("target"),
                             graph=body.get("target") if body.get("scope") == "occurrence" else None,
                             note=nid, layout=index,
                             inherited=body["text"], published=text, marker=marker, flags=prose_flags(text)))
        elif gid := node.get("graph"):
            graph = model["occurrences"][gid]
            current_series = graph["series"]
            current_graph = gid
            if graph["role"] != "member":
                original = graph["graphic_expression"]
                rows.append(dict(kind="heading", series=graph["series"], graph=gid, layout=index,
                                 graphs=graph["graph_tokens"], inherited=original,
                                 published=(original + " — see earlier entry" if gid in links else original),
                                 role=graph["role"], parent=graph["parent"], link=links.get(gid)))
        elif root := node.get("root"):
            gid = node["occurrence"]
            graph = model["occurrences"][gid]
            record = graph["transliterations"][root]
            role, text = transliteration_surface(record)
            rows.append(dict(kind=role, series=graph["series"], graph=gid, graphs=graph["graph_tokens"], root=root,
                             layout=index, inherited=record["text"], published=text,
                             labels=[label.strip("·:˸ˣ") for label in SUPERSCRIPT.findall(text)
                                     if re.fullmatch("[·:˸ˣ]?[a-z]+[·:˸ˣ]?", label)]))
        elif current_graph and (literal := node.get("literal")):
            shown = reviewed_literal_layer(literal, *node["graphic_layer_edit"]) if node.get("graphic_layer_edit") else literal
            for match in SUPERSCRIPT.finditer(remove_comment_text(shown)):
                label = match[1]
                if not re.fullmatch(r"(?:[·:˸ˣ][a-z]+|[a-z]+[·:˸ˣ])", label):
                    continue
                rows.append(dict(kind="inline_graphic_layer", series=current_series, graph=current_graph,
                                 graphs=model["occurrences"][current_graph]["graph_tokens"], layout=index,
                                 inherited=literal, published=match[0], labels=[label.strip("·:˸ˣ")]))
    preface = document.partition(r"\markright{Schuessler Series}")[0].partition(r"\begin{document}")[2]
    added = set(graphic_inventory_rows(model))
    inventory_edits = {d["form"]: d["original"] for d in model.get("pass3", {}).get("inventory_edits", ())}
    for match in INVENTORY.finditer(preface):
        text = match[0].rstrip()
        rows.append(dict(kind="graphic_inventory", inherited=inventory_edits.get(text, None if text in added else text),
                         published=text, enclosing="graphic inventory", **match.groupdict()))
    return rows


def screen_inventory(rows):
    definitions, uses, headings, displays = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(set)
    active_spellings = defaultdict(set)
    for row in rows:
        if row["kind"] == "graphic_inventory":
            definitions[row["label"]].append(row)
        elif row["kind"] in {"translit", "inline_graphic_layer"}:
            for label in row["labels"]:
                uses[label].append(row)
            active_spellings[row["graph"]].update(SUPERSCRIPT.findall(row["published"]))
            if row["kind"] == "translit":
                displays[row["graph"]].add("graphic")
        elif row["kind"] == "lexical_reading":
            displays[row["graph"]].add("reading")
        elif row["kind"] == "heading":
            headings[row["series"]].append(row)
    for label, sites in uses.items():
        if label not in definitions:
            for site in sites:
                site.setdefault("flags", []).append({"reason": "no_inventory_label", "expression": label})
    for label, sites in definitions.items():
        for site in sites:
            details, _, scope = site["details"].partition("---")
            if len(sites) > 1:
                site.setdefault("flags", []).append({"reason": "repeated_label", "expression": label})
            if len({s["details"].partition("---")[0].strip() for s in sites}) > 1:
                site.setdefault("flags", []).append({"reason": "different_expansions", "expression": label})
            if "only in" in scope:
                active = sorted({g for s in uses[label] for g in s["graphs"]})
                claimed = set(re.findall(HAN, scope))
                site.setdefault("flags", []).append({"reason": "restricted_scope", "expression": label,
                                                    "active_graphs": active, "outside_scope": sorted(set(active) - claimed)})
    for sites in headings.values():
        for site in sites:
            values = displays[site["graph"]]
            if values != {"graphic", "reading"} and not site["link"]:
                site["flags"] = [{"reason": "partial_heading" if values else "bare_heading",
                                  "displays": sorted(values)}]
    for row in rows:
        if row["kind"] != "footnote" or not (active := active_spellings[row.get("graph")]):
            continue
        for mention in SUPERSCRIPT.findall(row["published"]):
            label = mention.strip("·:˸ˣ")
            if mention not in active and any(a.strip("·:˸ˣ") == label for a in active):
                row["flags"].append({"reason": "note_notation_differs", "expression": mention,
                                     "active": sorted(active)})


def make_queue(model, registry, document):
    rows = collect_surfaces(model, registry, document)
    screen_inventory(rows)
    locators = Counter()
    for row in rows:
        row["id"] = stable_locator(row, locators)
        row["different"] = row["inherited"] != row["published"]
        if row.get("flags") or row.get("hold"):
            row["review"] = {"status": "scholarly_hold" if row.get("hold") else "machine_candidate",
                             "evidence": row.get("hold", {}).get("question") if row.get("hold") else None,
                             "replacement": None}
    return {
        "counts": Counter(row["kind"] for row in rows),
        "candidates": Counter(row["kind"] for row in rows if row.get("flags")),
        "reason_occurrences": Counter(f["reason"] for row in rows for f in row.get("flags", [])),
        "distinct_flagged_expressions": len({f["expression"] for row in rows
                                             for f in row.get("flags", []) if "expression" in f}),
        "label_reasons": Counter(row["label_reason"] for row in rows if "label_reason" in row),
        "items": rows,
    }


def guangyun_leads(csv_path, category_map):
    index = defaultdict(list)
    with csv_path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            graph, category = row["字頭"], row["音韻地位"]
            baxter = category_map.get(category)
            display = convert(baxter)["nwh"] if baxter else None
            original, _, editorial = graph.partition("〈")
            if not re.fullmatch(HAN, original):
                continue
            lead = {"graph": original, "heading": graph, "display": display, "category": category,
                    "cut": row["反切"], "locator": f'{row["小韻號"]}.{row["小韻字號"]}', "baxter": baxter,
                    "definition": row["釋義"], "reference": row["釋義參照"], "relation": "headed"}
            index[original].append(lead)
            if re.fullmatch(HAN, editorial.removesuffix("〉")):
                index[editorial[:-1]].append(lead | {"relation": "editorial_graph"})
    return index


def attach_source_leads(queue, index):
    tally = Counter()
    for row in queue["items"]:
        if row["kind"] != "lexical_reading":
            continue
        leads = [lead for graph in row["graphs"] for lead in index[graph]]
        row["guangyun_leads"] = leads
        matches = [lead for lead in leads if lead["display"] == row["published"]]
        status = ("matching_head" if any(m["relation"] == "headed" for m in matches)
                  else "matching_editorial_graph" if matches else "graph_only" if leads else "no_head")
        row["guangyun_lead_status"] = status
        tally[status] += 1
        if leads and row["label_reason"] == "no_witness_checked":
            row["label_reason"] = "source_lead"
    queue["guangyun_lead_counts"] = tally
    queue["label_reasons"] = Counter(row["label_reason"] for row in queue["items"]
                                     if row["kind"] == "lexical_reading")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("inventory", "tex", "output"):
        parser.add_argument("--" + field, type=Path, required=True)
    parser.add_argument("--guangyun", type=Path)
    parser.add_argument("--categories", type=Path)
    args = parser.parse_args()
    if bool(args.guangyun) != bool(args.categories):
        parser.error("--guangyun and --categories must be used together")
    model = load_inventory(args.inventory)
    registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_bytes())
    tex = args.tex.read_bytes()
    expected, _ = publication_payload(model, registry)
    if tex != expected:
        raise ValueError("Audit requires the exact current rendered publication TeX")
    queue = make_queue(model, registry, tex.decode())
    if args.guangyun:
        attach_source_leads(queue, guangyun_leads(args.guangyun, json.loads(args.categories.read_bytes())))
        queue["source_input_sha256"] = {p.name: sha256(p.read_bytes()).hexdigest()
                                        for p in (args.guangyun, args.categories)}
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(queue, out, ensure_ascii=False, indent=2)
        out.write("\n")


if __name__ == "__main__":
    main()
