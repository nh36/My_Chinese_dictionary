"""Occurrence-scoped display decisions; inherited reading and witness data stay intact."""

import re

from editorial_fanqie import ANNOTATED_FANQIE, split_hill, spellers


def display_mc(record):
    edit = record.get("mc_display")
    if not edit:
        return record["transcription"]
    if (edit["original"] != record["transcription"] or edit["form"] == edit["original"]
            or not split_hill(edit["form"]) or not edit["basis"]):
        raise ValueError("Invalid or stale Middle Chinese display decision")
    return edit["form"]


def cut_form(clause):
    if decision := clause.get("editorial_cut"):
        surface = cut_surface(clause)
        if (decision["transmitted"] != clause["fanqie"] or not spellers(decision["transmitted"])
                or not split_hill(decision["form"]) or not decision["spelling_source"].strip()
                or not decision["phonological_basis"].strip()
                or not spellers(decision.get("analysis_cut", surface))
                or spellers(surface) != spellers(decision["transmitted"])
                or ("annotated_display" in decision and not ANNOTATED_FANQIE.fullmatch(surface))):
            raise ValueError("Invalid or stale editorial cut decision")
        return decision["form"]
    if "pass2" in clause:
        return display_mc(clause["pass2"])
    if "transcription" in clause:
        return display_mc(clause)
    return None


def cut_surface(clause):
    return clause.get("editorial_cut", {}).get("annotated_display", clause["fanqie"])


def apply_prose_edits(text, edits):
    result, start = [], 0
    for edit in edits:
        left, right = edit["start"], edit["end"]
        if (not start <= left < right <= len(text) or text[left:right] != edit["original"]
                or not edit["basis"].strip()):
            raise ValueError("Invalid or stale reviewed prose edit")
        result.extend((text[start:left], edit["display"]))
        start = right
    result.append(text[start:])
    return "".join(result)


def review_patch(text, original, display, basis):
    matches = list(re.finditer(re.escape(original), text))
    if len(matches) != 1:
        raise ValueError(f"Prose decision requires exactly one anchor: {original!r}")
    start, end = matches[0].span()
    return {"start": start, "end": end, "original": original, "display": display, "basis": basis}
