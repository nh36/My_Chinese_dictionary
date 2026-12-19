"""Occurrence-scoped display decisions; inherited reading and witness data stay intact."""

import re
import unicodedata

from editorial_fanqie import ANNOTATED_FANQIE, HILL_INITIALS, split_hill, spellers


def validate_mc_display(form):
    """Validate and segment a working-dictionary surface, not its attestation.

    An inherited display need not distinguish divisions I, II and IV. Also,
    written i can serve as both the division marker and the high vowel.
    """
    if form != unicodedata.normalize("NFC", form):
        raise ValueError(f"Non-NFC Middle Chinese display: {form!r}")
    for initial in HILL_INITIALS:
        if not form.startswith(initial):
            continue
        rime = form[len(initial):]
        if initial == "y" and not rime.startswith("i"):
            continue
        parts = re.fullmatch(r"(ywi|yi|iw(?=[iuəeaɨ])|i(?=[iuəeaɨ])|w)?"
                             r"([iuəeaɨ]+w?)([ymnṅptk]?)([XH]?)", rime)
        if not parts:
            continue
        medial, nucleus, coda, tone = parts.groups()
        if tone and coda in {"p", "t", "k"}:
            break
        if medial in {"yi", "ywi"} and not nucleus.rstrip("w"):
            continue
        return {"initial": initial, "division": 3 if initial == "y" or
                (medial and "i" in medial) or nucleus.startswith("i") else None,
                "rounding": bool(medial and "w" in medial),
                "chongniu_rank": 4 if medial in {"yi", "ywi"} else None,
                "nucleus": nucleus, "coda": coda, "tone": tone}
    # In rank-IV yi, the i itself can be the nucleus (e.g. kyiw).
    rank = re.fullmatch(r"(.+?)(yw?)i(w?)([ymnṅptk]?)([XH]?)", form)
    if rank and rank[1] in HILL_INITIALS and rank[1] != "y" and not (
            rank[5] and rank[4] in {"p", "t", "k"}):
        return {"initial": rank[1], "division": 3, "rounding": "w" in rank[2],
                "chongniu_rank": 4, "nucleus": "i" + rank[3], "coda": rank[4], "tone": rank[5]}
    raise ValueError(f"Invalid working Middle Chinese display: {form!r}")


def display_mc(record):
    edit = record.get("mc_display")
    if not edit:
        return record["transcription"]
    if (edit["original"] != record["transcription"] or edit["form"] == edit["original"]
            or not split_hill(edit["form"]) or not edit["basis"]):
        raise ValueError("Invalid or stale Middle Chinese display decision")
    return edit["form"]


def clause_work(clause, attestations):
    if "editorial_cut" in clause:
        return clause["editorial_cut"]["work"]
    if "pass2" in clause:
        return clause["pass2"]["phonology"]["work"]
    if work := clause.get("work"):
        return work
    sources = {attestations[aid].get("work") for aid in clause.get("support", ())}
    return next(iter(sources)) if len(sources) == 1 else None


def cut_form(clause):
    if "philological_hold" in clause and ("editorial_cut" in clause or "pass2" in clause
                                         or "transcription" in clause):
        raise ValueError("A paired cut cannot also be a philological hold")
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


def reviewed_surface(text, edit):
    if not edit:
        return text
    if edit["original"] != text or not edit["basis"].strip():
        raise ValueError("Invalid or stale Middle Chinese surface edit")
    return edit["form"]
