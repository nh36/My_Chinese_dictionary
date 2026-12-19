#!/usr/bin/env python3
"""Apply the authorial Pass 2 correction to the private checkpoint."""

import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import re

from editorial_mc_display import apply_prose_edits, clause_work, cut_form, display_mc, validate_mc_display
from editorial_fanqie import spellers
from editorial_store import ROOT, load_inventory, write_store
from export_editorial_publication import publication_payload, export_publication
from mc_baxter_hill import convert
from migrate_editorial_inventory import replay
from render_editorial_book import audit_mc_surfaces, reviewed_prose
from standardize_editorial_mc import mand2mc_categories


CASES = {
    ("07-14", "緹", "thegX"): (None, "Mand2MC 6397 has malformed thegX in both fields. Exact 他禮切 is Baxter thejX, Hill theyX, already printed separately."),
    ("09-17", "郢", "yengX"): ("yieṅX", "Guangyun 以整切, Baxter yengX. The separately preserved exact-source record already prints yieṅX; defer convergence to Pass 4."),
    ("15-08", "䑣", "yuwng"): ("yiuwṅ", "Inherited Baxter–Sagart yuwng: y + division III i + uw + ṅ, level. The postnuclear w in uw is not a prenuclear w marker. Compare 肜 and 彡 without lending their attestations or glosses to 䑣; exact 丑林切 ṭhim remains separate."),
    ("24-18", "𢞩", "hiənH"): ("hiənH", "Yupian variant index transmits this as a spelling of 憲, not an independently verified exact cut; defer lexical identity."),
    ("28-05", "瑋", "hwiɨyX"): ("ḫiwɨyX", "Exact 于鬼切, same-work Guangyun cohort; 云 III 合 微 rising. Baxter hjw+jX, not raw Mand2MC 4091 hwj+jX."),
    ("31-22", "怴", "hiwit"): ("hiwit", "Exact 許聿切: 曉 質B合 III entering. Inherited hiwit retained; Mand2MC 9171 xjwit is anomalous, catalogue Baxter xwit. No rank IV established."),
    ("07-34", "乜", "myaeX"): ("miaeX", "彌也切, 麻 division III, no rank IV established; normalize the inherited medial."),
    ("08-12", "舓", "zyeX"): ("źieX", "Read the inherited spelling as Baxter zy + e + X; 神帋切 supports the 船 category, without adding an attestation."),
    ("24-23", "羴", "syen"): ("śien", "Normalize inherited Baxter sy-en without identifying it with the distinct Guangyun 許閒切 reading."),
    ("36-11", "厃", "tsyem"): ("ciem", "Normalize inherited Baxter tsy-em, consistent with 職廉切 and the 章 category."),
    ("20-03", "缺", "khyiwet"): ("khywiet", "傾雪切; put rounding before the vowel in the inherited rank-IV sequence."),
    ("23-12", "瓊", "gyiweṅ"): ("gywieṅ", "渠營切, Baxter gjwieng; put rounding before the vowel in the inherited rank-IV sequence."),
    ("23-11", "嬛", "hyiwen"): ("hywien", "許緣切; put rounding before the vowel in the inherited rank-IV sequence."),
}
Y_BASIS = "Authorial clarification: Baxter y represents initial y and division III i separately in the Hill display."
VOWEL_BASIS = "Hill §3.3: inherited o represents ə, not a distinct dictionary vowel."
GUANGYUN_SHA256 = "46ed7d7a1cbba3dae2bb463d782bdd46fa9a94e3d6818e553bdc7fadfb45e694"
INITIAL_CATEGORIES = {"曉": "h", "匣": "ḫ", "云": "ḫ", "影": "・", "以": "y"}
IV_CATEGORY = re.compile(r"[幫滂並明見溪羣疑影曉匣云](?:開|合)?三A[支脂祭真仙宵清侵鹽][平上去入]")
MC_MACRO = re.compile(r"(\\dict(?:reading|fanqie|prosemc)\{)([^{}]+)(\})")
PROSE_READINGS = {
    "entering-tone reading ḫak": ("entering-tone reading", "ḫak"),
    "Mand2MC supplies ziə": ("Mand2MC supplies", "ziə"),
    "inherited rising yiəX": ("inherited rising", "yiəX"),
    "the inherited ṇik": ("the inherited", "ṇik"),
    "and inherited muwṅ": ("and inherited", "muwṅ"),
    "the inherited teyX": ("the inherited", "teyX"),
    "both transcribed ḫaew": ("both transcribed", "ḫaew"),
    "Inherited kanH": ("Inherited", "kanH"),
    "transcribes it as manH": ("transcribes it as", "manH"),
    "distinct insect word `ḍiuwṅ'": ("distinct insect word", "ḍiuwṅ"),
}


def corrected(form):
    if form.startswith("y") and not form.startswith("yi"):
        if form.endswith(("ng", "ngX", "ngH")):
            return convert(form)["nwh"], Y_BASIS
        return "yi" + form[1:], Y_BASIS
    if "o" in form:
        return form.replace("o", "ə"), VOWEL_BASIS
    if form == "cweyH":
        return "ciweyH", "Baxter tsywejH; Hill writes the division before rounding."
    return form, None


def set_display(record, form, basis):
    validate_mc_display(form)
    if form != record["transcription"]:
        if prior := record.get("mc_display"):
            record["mc_prior_display"] = prior
        record["mc_display"] = {"original": record["transcription"], "form": form, "basis": basis}


def revise_prose(text):
    text = text.replace(
        r"printed yieṅ is comparative. The inherited \dictprosemc{yengX} differs from the received reading of 郢.",
        r"printed \dictprosemc{yieṅ} is comparative. Inherited Baxter \dictmcquote{yengX} and "
        r"the received \dictprosemc{yieṅX} of 郢 are the same reading in different notations.")
    text = text.replace(r"\textit{pyien}", r"\dictprosemc{pyien}")
    for anchor, (prefix, form) in PROSE_READINGS.items():
        text = text.replace(anchor, prefix + rf" \dictprosemc{{{form}}}")
    return MC_MACRO.sub(lambda m: m[1] + corrected(m[2])[0] + m[3], text)


def guangyun_categories(path):
    if sha256(path.read_bytes()).hexdigest() != GUANGYUN_SHA256:
        raise ValueError("Guangyun catalogue differs from the reviewed snapshot")
    graphs, cuts = defaultdict(set), defaultdict(set)
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            cut = spellers(row["反切"].split("（", 1)[0])
            if cut and row["音韻地位"]:
                graphs[row["字頭"]].add((cut, row["音韻地位"]))
                cuts[cut].add(row["音韻地位"])
    return graphs, cuts


def exact_categories(rows, cuts, form):
    tone = "上" if form.endswith("X") else "去" if form.endswith("H") else (
        "入" if form.endswith(("p", "t", "k")) else "平")
    return {category for cut, category in rows if category.endswith(tone) and (not cuts or cut in cuts)}


def category_display(form, exact, candidates=()):
    """Correct notation only with a unique, compatible historical category."""
    if len(exact) != 1:
        return form, None
    category, = exact
    parsed = validate_mc_display(form)
    initial = INITIAL_CATEGORIES.get(category[0])
    if initial and parsed["initial"] == "y" and initial == "ḫ":
        return initial + form[1:], {"method": "exact Guangyun initial category", "category": category}
    alternatives = {candidate for candidate, _ in candidates}
    if len(alternatives) == 1 and IV_CATEGORY.fullmatch(category) and not parsed["chongniu_rank"]:
        candidate, = alternatives
        prefix = parsed["initial"]
        if form.startswith(prefix + "i"):
            possible = {prefix + "y" + form[len(prefix):]}
            if form.startswith(prefix + "iw"):
                rest = form[len(prefix) + 2:]
                possible.update({prefix + "yw" + rest, prefix + "ywi" + rest})
            if candidate in possible and validate_mc_display(candidate)["chongniu_rank"] == 4:
                return candidate, {"method": "exact graph and inherited reading with corroborated rank IV",
                                   "category": category, "mand2mc": [row for _, row in candidates]}
    return form, None


def corrected_cut(old, transmitted, work, cut_categories, adjusted_cuts):
    form, basis = corrected(old)
    if work != "guangyun":
        return form, basis
    cut = spellers(transmitted)
    category_form, category_basis = category_display(form, cut_categories.get(cut, ()))
    if category_basis:
        return category_form, category_basis
    candidates = adjusted_cuts.get((cut, old), set())
    if len(candidates) == 1 and form != next(iter(candidates)):
        return next(iter(candidates)), {"method": "identical work, whole cut and inherited reading",
                                        "work": work, "spellers": cut}
    return form, basis


def revise(model, catalogue, mand):
    counts = Counter()
    changes = []
    seen = set()
    sources = defaultdict(set)
    for attestation in model["attestations"].values():
        if attestation["work"] == "guangyun" and (cut := spellers(attestation.get("transmitted_fanqie") or "")):
            sources[attestation["reading"]].add(cut)
    graph_categories, cut_categories = catalogue
    adjusted_cuts = defaultdict(set)
    source_questions = {}
    analyses = []
    for index, node in enumerate(model["layout"]):
        if rid := node.get("reading"):
            record = model["readings"][rid]
            occurrence = model["occurrences"][record["occurrence"]]
            raw, before = record["transcription"], display_mc(record)
            key = (occurrence["series"], "".join(occurrence["graph_tokens"]), raw)
            if key in CASES:
                form, basis = CASES[key]
                seen.add(key)
                record["mc_disposition"] = {"original": raw, "basis": basis}
                if key[1] in {"𢞩", "羴", "䑣", "郢"}:
                    record["mc_disposition"]["source_question"] = True
                    source_questions[rid] = {"series": key[0], "graph": key[1], "disposition": basis}
                if prior_review := record.pop("mc_review", None):
                    record["mc_prior_review"] = prior_review
            else:
                form, basis = corrected(before)
                graph, cuts = key[1], sources[rid]
                candidates = mand.get((graph, raw), ())
                categories = exact_categories(graph_categories.get(graph, ()), cuts, form)
                # Without an inherited cut, require an exact source spelling pair
                # before using an independent catalogue category for this record.
                exact = categories if cuts or candidates else set()
                reviewed, category_basis = category_display(form, exact, candidates)
                if category_basis:
                    form, basis = reviewed, category_basis
                if category_basis:
                    for cut in cuts:
                        adjusted_cuts[cut, before].add(form)
                other = {candidate for candidate, _ in candidates} - {form}
                if candidates and other and not category_basis and form not in {candidate for candidate, _ in candidates}:
                    if categories and all(c.startswith("船") for c in categories) and form.startswith("ź"):
                        disposition = "Retain the exact 船 initial; the imported Baxter mapping is not used."
                    elif categories and all(c.startswith("曉") for c in categories) and form.startswith("h"):
                        disposition = "Retain the exact 曉 initial; the imported voiced spelling is not used."
                    else:
                        disposition = "Retain the inherited reading in Hill notation; the alternate source string does not establish a category change at this occurrence."
                        source_questions[rid] = {"series": key[0], "graph": graph, "alternatives": sorted(other),
                                                 "categories": sorted(categories), "disposition": disposition}
                    record["mc_disposition"] = {"original": raw, "basis": disposition,
                                                "source_alternatives": sorted(other),
                                                "categories": sorted(categories)}
            if raw in {"thegX", "yengX"} and key in CASES:
                following = model["layout"][index + 1]
                if (set(node) != {"reading", "italic_prefix"} or
                        following.get("literal", "").split("%", 1)[0].strip() != ";"):
                    raise ValueError(f"Stale display-only suppression: {rid}")
                node["mc_suppress"] = {"reading": rid, "original": raw, "basis": basis}
                following["mc_separator"] = {"original": following["literal"], "reading": rid}
                counts["suppressed"] += 1
            if form is not None:
                if basis:
                    set_display(record, form, basis)
                else:
                    validate_mc_display(form)
                analyses.append({"surface": "lexical", "reading": rid, "layout": index,
                                 "analysis": validate_mc_display(form)})
            if before != form:
                changes.append({"surface": "lexical", "series": key[0], "graph": key[1],
                                "before": before, "after": form, "reading": rid,
                                "basis": basis, "suppressed": bool(node.get("mc_suppress"))})
            counts["standardized_lexical"] += bool(record.get("mc_display")) and not node.get("mc_suppress")
        elif "interpretation" in node:
            old = node["interpretation"]
            form, basis = corrected_cut(old, node["fanqie"], node.get("work"), cut_categories, adjusted_cuts)
            analyses.append({"surface": "inline", "layout": index, "analysis": validate_mc_display(form)})
            if basis:
                node["mc_display"] = {"original": old, "form": form, "basis": basis}
        elif "literal" in node:
            old = apply_prose_edits(node["literal"], node.get("mc_prose_edits", ()))
            new = revise_prose(old)
            if old != new:
                node["mc_surface_edit"] = {"original": old, "form": new,
                                           "basis": "Identify dictionary MC in inherited layout prose."}
    if seen != CASES.keys():
        raise ValueError(f"Named readings not found: {CASES.keys() - seen}")
    for cid, item in model["comparisons"].items():
        forms = [corrected(raw)[0] for raw in item["readings"]]
        for form in forms:
            validate_mc_display(form)
        if forms != item["readings"]:
            item["mc_comparison"] = {"original": item["readings"], "form": forms, "basis": Y_BASIS}
    for nid, note in model["notes"].items():
        for clause in note.get("clauses", ()):
            if "fanqie" not in clause:
                continue
            old = cut_form(clause)
            counts["paired" if old else "unpaired"] += 1
            if not old:
                continue
            if old == "myaeX" and note["target"] == "07-34" and clause["fanqie"] == "彌也":
                form, basis = CASES["07-34", "乜", "myaeX"]
            else:
                form, basis = corrected_cut(old, clause["fanqie"], clause_work(clause, model["attestations"]),
                                            cut_categories, adjusted_cuts)
            analyses.append({"surface": "cut", "clause": clause["id"], "analysis": validate_mc_display(form)})
            if basis:
                record = clause.get("pass2", clause)
                if "editorial_cut" in clause:
                    raise ValueError("Editorial cuts require a separate sourced decision")
                set_display(record, form, basis)
                changes.append({"surface": "cut", "series": note["target"], "cut": clause["fanqie"],
                                "before": old, "after": form, "basis": basis})
            counts["standardized_cut"] += bool(clause.get("mc_display") or clause.get("pass2", {}).get("mc_display"))
        if "text" not in note:
            continue
        old = reviewed_prose(note)
        new = revise_prose(old)
        if old != new:
            note["mc_surface_edit"] = {"original": old, "form": new,
                                       "basis": "Classify the exact commentary display as dictionary MC or a literal source citation."}
            if r"\dictprosemc{yengX}" in old:
                changes.append({"surface": "prose", "series": note["target"], "graph": "郢",
                                "before": "yengX", "after": "yieṅX", "quoted": True,
                                "basis": note["mc_surface_edit"]["basis"]})
    model["mc_closeout"] = True
    return {"counts": counts, "changes": changes, "source_questions": source_questions, "analyses": analyses}


def verify_preservation(before, after):
    def original(model):
        overlays = {"mc_display", "mc_review", "mc_disposition", "mc_suppress", "mc_separator",
                    "mc_surface_edit", "mc_comparison", "mc_closeout", "summary",
                    "mc_prior_display", "mc_prior_review"}
        def strip(value):
            if isinstance(value, dict):
                return {k: strip(v) for k, v in value.items() if k not in overlays}
            if isinstance(value, list):
                return [strip(v) for v in value]
            return value
        return strip(model)
    if original(before) != original(after):
        raise ValueError("Inherited reading, gloss, or source attachment changed")
    if replay(before) != replay(after):
        raise ValueError("Frozen replay changed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inventory", "guangyun", "store", "publication", "audit"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--display-index", type=Path, help="write the public initial-y change list")
    args = parser.parse_args()
    model = load_inventory(args.inventory)
    registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_bytes())
    report = revise(model, guangyun_categories(args.guangyun),
                    mand2mc_categories(ROOT / "data/derived/mand2mc.csv"))
    verify_preservation(load_inventory(args.inventory), model)
    tex, metadata = publication_payload(model, registry)
    report["rendered_analyses"] = []
    report["surface_counts"] = audit_mc_surfaces(tex.decode("utf-8"), analyses=report["rendered_analyses"])
    report["decisions"] = {
        "named_lexical": [{"series": series, "graph": graph, "before": before, "after": after, "basis": basis}
                          for (series, graph, before), (after, basis) in CASES.items()],
        "changes": report["changes"],
    }
    report["decisions_sha256"] = sha256(json.dumps(
        report["decisions"], ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    write_store(model, args.store, registry)
    export_publication(tex, metadata, args.publication, sha256(tex).hexdigest())
    with args.audit.open("x", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=2)
    if args.display_index:
        rows = [entry for entry in report["changes"] if entry["before"].startswith("y")]
        with args.display_index.open("x", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(("series", "surface", "graph_or_cut", "previous", "corrected", "disposition"))
            for entry in sorted(rows, key=lambda row: (row["series"], row["surface"])):
                disposition = ("duplicate suppressed" if entry.get("suppressed") else
                               "original retained only as labeled Baxter quotation" if entry.get("quoted") else "printed")
                writer.writerow((entry["series"], entry["surface"], entry.get("graph", entry.get("cut")),
                                 entry["before"], entry["after"], disposition))


if __name__ == "__main__":
    main()
