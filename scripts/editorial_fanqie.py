"""Speller extraction and Hill syllable segmentation for editorial cut evidence."""

import re
import unicodedata

from mc_baxter_hill import INITIALS

FANQIE_GRAPH = r"[\u3400-\u9fff\uf900-\ufaff\U00020000-\U000323af]"
FANQIE_SURFACE = rf"{FANQIE_GRAPH}{{2}}[切反]"
FANQIE = re.compile(rf"({FANQIE_SURFACE})")
BARE_FANQIE = re.compile(rf"(?<!{FANQIE_GRAPH}){FANQIE_GRAPH}{{2}}(?!{FANQIE_GRAPH})")
ANNOTATED_FANQIE = re.compile(
    rf"{FANQIE_GRAPH}(?:〈{FANQIE_GRAPH}〉{FANQIE_GRAPH}|{FANQIE_GRAPH}〈{FANQIE_GRAPH}〉)[切反]"
)
HILL_INITIALS = sorted(set(INITIALS.values()), key=lambda s: (-len(s), s))


def spellers(transmitted: str) -> str | None:
    if FANQIE.fullmatch(transmitted):
        return transmitted[:-1]
    if BARE_FANQIE.fullmatch(transmitted):
        return transmitted
    if ANNOTATED_FANQIE.fullmatch(transmitted):
        return re.sub(r"〈[^〉]+〉", "", transmitted)[:-1]
    return None


def split_hill(form: str) -> tuple[str, str] | None:
    form = unicodedata.normalize("NFC", form)
    for onset in HILL_INITIALS:
        rime = form[len(onset):]
        if (form.startswith(onset) and re.fullmatch(r"[iuywoeəaɨ]+[ymnṅptk]?[XH]?", rime)
                and re.search(r"[iuoeəaɨ]", rime)
                and not re.search(r"[ptk][XH]$", rime)):
            return onset, rime
    return None
