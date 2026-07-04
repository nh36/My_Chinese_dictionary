from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import ab_division
import mc_resolution


DEFAULT_INPUT_DIR = "data/entries/curation"
DEFAULT_REPORT_OUT = "reports/series_root_resolution.md"
DEFAULT_CONFLICT_REPORT_OUT = "reports/series_root_conflict_audit.md"
DEFAULT_SUSPICIOUS_REPORT_OUT = "reports/root_resolution_suspicious_cases_audit.md"
DEFAULT_HEAD_SUPPLEMENT = "data/series_root_head_supplement.json"
WIKTIONARY_CACHE_DIR = Path("data/raw/wiktionary")

GSR_BASE_RE = re.compile(r"^0*(\d+)([a-z]?(?:')?)?$", re.IGNORECASE)
VOWEL_RE = re.compile(r"[aeiouəɨɯ]")
MC_VOWEL_RE = re.compile(r"[aeiouyəɨɛɔ]")
OC_ALT_RE = re.compile(r"\s*\{.*$")
OC_CLEAN_RE = re.compile(r"[\[\]\(\)<>]")
OC_BRACED_ALT_RE = re.compile(r"\{([^}]*)\}")
ZH_SEE_RE = re.compile(r"\{\{zh-see\|([^}|]+)")
HAN_CHAR_RE = re.compile(r"[\u3400-\u4DBF\u4E00-\u9FFF\U00020000-\U0003134A]")
PRIORITY_HEAD_GRAPH_CONFLICT_IDS = {"11-07", "13-37", "13-56", "13-60", "13-62", "13-68", "14-14"}
SHENGFU_L_TO_Y_FOCUS_IDS = {"07-09", "07-22"}
HUMAN_ROOT_CHOICE_SOURCE = "needs_human_root_choice"
SHENGFU_L_CLUSTER_REVIEW_IDS = {"06-13"}


def split_gsr(value: str | None) -> tuple[int, str] | None:
    if not value:
        return None
    match = GSR_BASE_RE.match(str(value).strip())
    if not match:
        return None
    return int(match.group(1)), (match.group(2) or "").lower()


def dedupe_preserve(values: list[str]) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for value in values:
        if value and value not in seen:
            seen.add(value)
            result.append(value)
    return result


PUBLIC_ROOT_PREFIX_RE = re.compile(r"^\s*\*+\s*")


def sanitize_public_root(root: str | None) -> str | None:
    if root is None:
        return None
    cleaned = PUBLIC_ROOT_PREFIX_RE.sub("", str(root)).strip()
    return cleaned or None


def extract_primary_oc_form(oc_bs: str | None) -> str | None:
    if not oc_bs:
        return None
    text = str(oc_bs).strip()
    primary = OC_ALT_RE.sub("", text).lstrip("*").strip()
    alt_match = OC_BRACED_ALT_RE.search(text)
    if primary.startswith(("ˤ", "ʔ", "a", "e", "i", "o", "u", "ə", "ɨ", "ɯ")) and alt_match:
        alt = alt_match.group(1).lstrip("*").strip()
        if alt:
            primary = alt
    primary = OC_CLEAN_RE.sub("", primary)
    return primary or None


def strip_oc_prefixes(oc_form: str, *, mode: str = "broad") -> str:
    form = oc_form.replace("‧", ".")
    if mode == "node":
        if "." in form:
            prefix, stem = form.rsplit(".", 1)
            form = ("s" if prefix.rstrip().endswith(("s", "S")) else "") + stem
    else:
        form = form.split(".")[-1]
    while form.startswith(("C", "N")) and len(form) > 1:
        form = form[1:]
    match = VOWEL_RE.search(form)
    if match is None:
        return form
    onset = form[: match.start()]
    rhyme = form[match.start() :]
    if "-" in onset:
        if mode == "node":
            prefix, stem = onset.rsplit("-", 1)
            onset = ("s" if prefix.rstrip().endswith(("s", "S")) else "") + stem
        else:
            onset = onset.split("-")[-1]
    return onset + rhyme


def split_onset_rhyme(oc_form: str) -> tuple[str, str] | None:
    match = VOWEL_RE.search(oc_form)
    if match is None:
        return None
    return oc_form[: match.start()], oc_form[match.start() :]


def normalize_onset(onset: str, *, mode: str = "broad", source: str = "generic") -> str:
    if not onset:
        return ""
    original = onset
    onset = onset.replace("ʳ", "r").replace("ˡ", "l")
    onset = onset.replace("ˤ", "").replace("̥", "")
    aspirated = "ʰ" in onset or "ʰ" in original
    onset = onset.replace("ʰ", "")
    if "ʷ" in onset:
        labialized = True
        onset = onset.replace("ʷ", "")
    else:
        labialized = False
    has_medial_r = "r" in onset[1:] if len(onset) > 1 else False
    if mode != "node" and len(onset) > 1:
        onset = onset[0] + onset[1:].replace("r", "")

    s_prefix_affricate = False
    if mode != "node" and source == "shengfu":
        if onset.startswith("l"):
            return "l"
        if onset[0] in {"ɡ", "g", "ɢ", "q"} and "l" in onset[1:]:
            return "l"
    if mode == "node":
        s_prefix_affricate = onset.startswith(("st", "sd"))
        if onset.startswith("ŋ"):
            base = "ŋ"
        elif onset.startswith(("ts", "dz")) or s_prefix_affricate:
            base = "ts"
        elif onset.startswith(("ɢ", "ɡ", "g")):
            base = "g"
        elif onset.startswith(("q", "ʔ")):
            base = "q"
        elif onset.startswith(("k", "x")):
            base = "k"
        elif onset.startswith(("t", "d")):
            base = "t"
        elif onset.startswith("n"):
            base = "n"
        elif onset.startswith("m"):
            base = "m"
        elif onset.startswith(("p", "b")):
            base = "p"
        elif onset.startswith(("s", "z", "ś", "ʃ")):
            base = "s"
        elif onset.startswith("l"):
            base = "l"
        elif onset.startswith("r"):
            base = "r"
        else:
            base = onset
    elif "ŋ" in onset:
        base = "ṅ"
    elif "ts" in onset or "dz" in onset:
        base = "ts"
    elif onset.startswith(("q", "ɢ")):
        base = "q"
    elif onset.startswith(("k", "g", "x")):
        base = "k"
    elif onset.startswith(("t", "d", "l̥")):
        base = "t"
    elif onset.startswith("n"):
        base = "n"
    elif onset.startswith("m"):
        base = "m"
    elif onset.startswith(("p", "b")):
        base = "p"
    elif onset.startswith(("s", "z", "ś", "ʃ")):
        base = "s"
    elif onset.startswith("l"):
        base = "l"
    elif onset.startswith("r"):
        base = "r"
    else:
        base = onset

    if labialized and base in {"k", "q"}:
        base = base + "u"
    if mode == "node" and aspirated and base in {"k", "q", "t", "p", "ts", "s"} and not (s_prefix_affricate and base == "ts"):
        base = base + "h"
    if mode == "node" and has_medial_r and not base.endswith("r") and base not in {"r", "l", "n", "m"}:
        base = base + "r"
    return base


def normalize_rhyme(
    rhyme: str,
    *,
    mode: str = "broad",
    source: str = "generic",
) -> tuple[str, str]:
    broad = rhyme.replace("-", "")
    broad = broad.rstrip("ʔs")
    broad = broad.replace("ˤ", "").replace("̠", "")
    for stop in ("ɡ", "k", "b", "p", "d", "t"):
        if broad.endswith(stop + "ʷ"):
            broad = broad[:-1]
            break
    if not broad:
        return "", ""
    if broad.endswith("j"):
        broad = broad[:-1]
        glide = "y"
    elif broad.endswith("w"):
        broad = broad[:-1]
        glide = "w"
    elif source == "shengfu" and broad.endswith("l"):
        # Shengfu final -l corresponds to BS-style -y in this project's display roots.
        broad = broad[:-1]
        glide = "y"
    else:
        glide = ""

    coda = ""
    if broad.endswith("ŋ"):
        broad = broad[:-1]
        coda = "ṅ"
    elif broad.endswith("ɡ"):
        broad = broad[:-1]
        coda = "k"
    elif broad.endswith("b"):
        broad = broad[:-1]
        coda = "p"
    elif broad.endswith("d"):
        broad = broad[:-1]
        coda = "t"
    elif broad.endswith(("k", "m", "n", "r", "t", "p")):
        coda = broad[-1]
        broad = broad[:-1]

    if "ə" in broad or "ɨ" in broad or "ɯ" in broad:
        vowel = "y"
    elif "a" in broad:
        vowel = "a"
    elif "o" in broad:
        vowel = "o"
    elif "e" in broad:
        vowel = "e"
    elif "i" in broad:
        vowel = "i"
    elif "u" in broad:
        vowel = "u"
    else:
        vowel = broad or ""

    if glide and vowel == "y" and glide == "y":
        return vowel, coda
    if glide:
        return vowel + glide, coda
    return vowel, coda


def derive_oc_root(
    oc_bs: str | None,
    *,
    mode: str = "broad",
    source: str = "generic",
) -> str | None:
    primary = extract_primary_oc_form(oc_bs)
    if primary is None:
        return None
    stripped = strip_oc_prefixes(primary, mode=mode)
    parts = split_onset_rhyme(stripped)
    if parts is None:
        return None
    onset, rhyme = parts
    normalized_onset = normalize_onset(onset, mode=mode, source=source)
    normalized_vowel, normalized_coda = normalize_rhyme(rhyme, mode=mode, source=source)
    root = normalized_onset + normalized_vowel + normalized_coda
    return sanitize_public_root(root)


def extract_root_coda(root: str | None) -> str:
    if not root:
        return ""
    for coda in ("ṅ", "k", "p", "t", "m", "n", "r"):
        if root.endswith(coda):
            return coda
    return ""


def extract_mc_coda(form: str | None) -> str:
    if not form:
        return ""
    normalized = ab_division.normalize_mc_form(form)
    for coda in ("ṅ", "k", "p", "t", "m", "n", "r"):
        if normalized.endswith(coda):
            return coda
    return ""


def extract_root_onset(root: str | None) -> str:
    if not root:
        return ""
    match = VOWEL_RE.search(root)
    if match is None:
        return root
    return root[: match.start()]


def root_is_l_type(root: str | None) -> bool:
    return extract_root_onset(root).startswith("l")


def normalize_root_onset(onset: str) -> str:
    if not onset:
        return ""
    if onset.startswith("ts"):
        return "ts"
    if onset.startswith("ṅ"):
        return "ṅ"
    if onset.startswith("q"):
        return "q"
    if onset.startswith("k"):
        return "k"
    if onset.startswith("t"):
        return "t"
    if onset.startswith("n"):
        return "n"
    if onset.startswith("m"):
        return "m"
    if onset.startswith("p"):
        return "p"
    if onset.startswith("s"):
        return "s"
    if onset.startswith("l"):
        return "l"
    if onset.startswith("r"):
        return "r"
    return onset[0]


def extract_mc_onset(form: str | None) -> str:
    if not form:
        return ""
    normalized = ab_division.normalize_mc_form(form)
    match = MC_VOWEL_RE.search(normalized)
    if match is None:
        return normalized
    return normalized[: match.start()]


def normalize_mc_onset(onset: str) -> str:
    if not onset:
        return ""
    if onset.startswith(("dz", "ts", "tś", "dź")):
        return "ts"
    if onset.startswith(("q", "ɢ")):
        return "q"
    if onset.startswith(("k", "g", "ɡ", "x", "h", "ḫ")):
        return "k"
    if onset.startswith(("d", "t")):
        return "t"
    if onset.startswith(("z", "s", "ś", "ź", "ṣ", "ẓ")):
        return "s"
    if onset.startswith(("b", "p")):
        return "p"
    if onset.startswith("m"):
        return "m"
    if onset.startswith("n"):
        return "n"
    if onset.startswith(("ŋ", "ṅ")):
        return "ṅ"
    if onset.startswith("l"):
        return "l"
    if onset.startswith("r"):
        return "r"
    return onset[0]


def derive_head_mc_coda_hints(entry: dict[str, Any], candidates: list[dict[str, Any]]) -> set[str]:
    characters = {candidate.get("character") for candidate in candidates if candidate.get("character")}
    if len(characters) != 1:
        return set()
    character = next(iter(characters))
    proposed = next(
        (candidate for candidate in entry.get("proposed_additions", []) if candidate.get("character") == character),
        None,
    )
    if proposed is None:
        return set()
    resolution = proposed.get("mc_resolution") or mc_resolution.resolve_candidate_mc(proposed)
    codas = {extract_mc_coda(form) for form in resolution.get("display_forms") or []}
    return {coda for coda in codas if coda}


def derive_head_mc_onset_hints(entry: dict[str, Any], candidates: list[dict[str, Any]]) -> set[str]:
    characters = {candidate.get("character") for candidate in candidates if candidate.get("character")}
    if len(characters) != 1:
        return set()
    character = next(iter(characters))
    proposed = next(
        (candidate for candidate in entry.get("proposed_additions", []) if candidate.get("character") == character),
        None,
    )
    if proposed is None:
        return set()
    resolution = proposed.get("mc_resolution") or mc_resolution.resolve_candidate_mc(proposed)
    onsets = {normalize_mc_onset(extract_mc_onset(form)) for form in resolution.get("display_forms") or []}
    return {onset for onset in onsets if onset}


def load_head_supplement(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"heads": {}, "supplemental_shengfu_rows": {}}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {
        "heads": data.get("heads") or {},
        "supplemental_shengfu_rows": data.get("supplemental_shengfu_rows") or {},
    }


def entry_gsc_id(entry: dict[str, Any]) -> str | None:
    return (
        entry.get("id")
        or entry.get("gsc_id")
        or (entry.get("schuessler") or {}).get("gsc_id")
    )


def get_head_supplement(
    entry: dict[str, Any],
    head_supplement: dict[str, Any] | None,
) -> dict[str, Any] | None:
    if not head_supplement:
        return None
    gsc_id = entry_gsc_id(entry)
    if not gsc_id:
        return None
    return (head_supplement.get("heads") or {}).get(gsc_id)


def merge_supplemental_shengfu_rows(
    entry: dict[str, Any],
    head_supplement: dict[str, Any] | None,
) -> dict[str, Any]:
    if not head_supplement:
        return entry
    gsc_id = entry_gsc_id(entry)
    if not gsc_id:
        return entry
    rows_by_character = (head_supplement.get("supplemental_shengfu_rows") or {}).get(gsc_id) or {}
    if not rows_by_character:
        return entry
    candidate_map = {candidate["character"]: candidate for candidate in entry.get("proposed_additions", [])}
    for character, supplemental_rows in rows_by_character.items():
        candidate = candidate_map.get(character)
        if candidate is None:
            continue
        existing_rows = candidate.get("shengfu_character_rows") or []
        seen = {
            json.dumps(row, ensure_ascii=False, sort_keys=True)
            for row in existing_rows
        }
        for row in supplemental_rows:
            key = json.dumps(row, ensure_ascii=False, sort_keys=True)
            if key in seen:
                continue
            existing_rows.append(row)
            seen.add(key)
        candidate["shengfu_character_rows"] = existing_rows
    return entry


def build_head_supplement_candidate(head_data: dict[str, Any] | None) -> dict[str, Any] | None:
    if not head_data:
        return None
    oc_bs = head_data.get("oc_bs")
    if not oc_bs and head_data.get("oc_syllable"):
        oc_bs = f"*{head_data['oc_syllable']}"
    oc_source = "shengfu" if (head_data.get("oc_syllable") and not head_data.get("oc_bs")) else "generic"
    root = head_data.get("root") or derive_oc_root(oc_bs, mode="broad", source=oc_source)
    if not root:
        return None
    return {
        "character": head_data.get("character"),
        "gsr": head_data.get("gsr"),
        "oc_bs": oc_bs,
        "root": sanitize_public_root(root),
        "source": "head_graph_supplement",
    }


def load_wiktionary_wikitext(character: str | None) -> str | None:
    if not character:
        return None
    cache_path = WIKTIONARY_CACHE_DIR / f"{ord(character):05X}.json"
    if not cache_path.exists():
        return None
    payload = json.loads(cache_path.read_text(encoding="utf-8"))
    return payload.get("wikitext")


def extract_wiktionary_variant_targets(wikitext: str | None) -> list[str]:
    if not wikitext:
        return []
    targets: list[str] = []
    for raw_target in ZH_SEE_RE.findall(wikitext):
        targets.extend(HAN_CHAR_RE.findall(raw_target))
    return dedupe_preserve(targets)


def derive_variant_root_candidate(
    entry: dict[str, Any],
    *,
    component_root_index: dict[str, dict[str, Any]] | None,
) -> dict[str, Any] | None:
    if not component_root_index:
        return None
    proposed = entry.get("proposed_additions", [])
    if len(proposed) != 1:
        return None
    head_character = proposed[0].get("character")
    wikitext = load_wiktionary_wikitext(head_character)
    targets = extract_wiktionary_variant_targets(wikitext)
    if not targets:
        return None
    hinted_targets = []
    for target in targets:
        hinted = component_root_index.get(target)
        if not hinted or not hinted.get("root"):
            continue
        hinted_targets.append((target, hinted))
    if not hinted_targets:
        return None
    ranked = sorted(
        hinted_targets,
        key=lambda item: (-(item[1].get("support_count") or 1), item[0]),
    )
    chosen_target, chosen_hint = ranked[0]
    chosen_support = chosen_hint.get("support_count") or 1
    chosen_root = chosen_hint.get("root")
    for target, hint in ranked[1:]:
        support = hint.get("support_count") or 1
        if support != chosen_support:
            break
        if hint.get("root") != chosen_root:
            return None
    return {
        "character": head_character,
        "gsr": None,
        "oc_bs": chosen_hint.get("oc_bs"),
        "root": chosen_root,
        "source": "wiktionary_variant_series_root",
        "variant_reference": chosen_target,
    }


def build_component_root_index(entries: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    hinted_roots: dict[str, list[dict[str, Any]]] = {}

    def record_hint(
        graph: str | None,
        *,
        root: str | None,
        oc_bs: str | None,
        source: str | None,
        gsc_id: str | None,
    ) -> None:
        root = sanitize_public_root(root)
        if not graph or not root:
            return
        hinted_roots.setdefault(graph, []).append(
            {
                "root": root,
                "oc_bs": oc_bs,
                "source": source,
                "gsc_id": gsc_id,
            }
        )

    for entry in entries:
        resolved = entry.get("resolved_series_root") or {}
        root = resolved.get("root")
        if not root:
            continue
        gsc_id = entry_gsc_id(entry)
        record_hint(
            resolved.get("character"),
            root=root,
            oc_bs=resolved.get("oc_bs"),
            source=resolved.get("source"),
            gsc_id=gsc_id,
        )
        for candidate in entry.get("proposed_additions", []):
            node_root = candidate.get("resolved_node_root") or {}
            candidate_root = node_root.get("root") or root
            candidate_oc_bs = node_root.get("oc_bs") or resolved.get("oc_bs")
            record_hint(
                candidate.get("character"),
                root=candidate_root,
                oc_bs=candidate_oc_bs,
                source=node_root.get("source") or resolved.get("source"),
                gsc_id=gsc_id,
            )
            for row in candidate.get("shengfu_character_rows", []) or []:
                phonetic_component = row.get("phonetic_component")
                if not phonetic_component or phonetic_component == candidate.get("character"):
                    continue
                record_hint(
                    phonetic_component,
                    root=candidate_root,
                    oc_bs=candidate_oc_bs or (f"*{row['oc_syllable']}" if row.get("oc_syllable") else None),
                    source="referenced_phonetic_component",
                    gsc_id=gsc_id,
                )

    index: dict[str, dict[str, Any]] = {}
    for graph, hints in hinted_roots.items():
        root_groups: dict[str, list[dict[str, Any]]] = {}
        for hint in hints:
            root = hint.get("root")
            if not root:
                continue
            root_groups.setdefault(root, []).append(hint)
        if not root_groups:
            continue
        if len(root_groups) == 1:
            selected_root, selected_hints = next(iter(root_groups.items()))
        else:
            ranked = sorted(root_groups.items(), key=lambda item: len(item[1]), reverse=True)
            top_root, top_hints = ranked[0]
            second_count = len(ranked[1][1])
            if len(top_hints) <= second_count:
                continue
            selected_root, selected_hints = top_root, top_hints
        chosen = dict(selected_hints[0])
        chosen["root"] = selected_root
        chosen["support_count"] = len(selected_hints)
        chosen["supporting_sources"] = sorted(
            {hint.get("source") for hint in selected_hints if hint.get("source")}
        )
        index[graph] = chosen
    return index


def classify_header_match(
    row_parts: tuple[int, str],
    header_specs: list[tuple[int, str]],
) -> str | None:
    digits, suffix = row_parts
    matched_bare = False
    for header_digits, header_suffix in header_specs:
        if digits != header_digits:
            continue
        if header_suffix:
            if suffix == header_suffix:
                return "preferred"
            continue
        matched_bare = True
    if not matched_bare:
        return None
    if suffix in {"", "a"}:
        return "preferred"
    return "fallback"


def derive_root_candidates(
    entry: dict[str, Any],
    *,
    head_supplement: dict[str, Any] | None = None,
    component_root_index: dict[str, dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    if entry.get("packet_kind") != "missing_series":
        return []

    header_specs = [
        parts
        for token in entry.get("schuessler", {}).get("k_tokens", [])
        if (parts := split_gsr(str(token).strip())) is not None
    ]
    preferred_candidates: list[dict[str, Any]] = []
    fallback_candidates: list[dict[str, Any]] = []

    for candidate in entry.get("proposed_additions", []):
        rows = candidate.get("mand2mc_rows", []) + candidate.get("bs_gsr_rows", [])
        preferred_match = False
        fallback_match = False
        contributed_own_root = False
        for row in rows:
            parts = split_gsr(row.get("gsr"))
            if parts is None:
                continue
            match_kind = classify_header_match(parts, header_specs)
            if match_kind is None:
                continue
            if match_kind == "preferred":
                preferred_match = True
                target_candidates = preferred_candidates
            else:
                fallback_match = True
                target_candidates = fallback_candidates

            oc_bs = row.get("oc_bs")
            root = derive_oc_root(oc_bs, mode="broad", source="bs")
            if not root:
                continue
            target_candidates.append(
                {
                    "character": candidate["character"],
                    "gsr": row.get("gsr"),
                    "oc_bs": oc_bs,
                    "root": root,
                    "source": "head_graph_oc_bs",
                }
            )
            contributed_own_root = True
        if not preferred_match and not fallback_match:
            continue
        target_candidates = preferred_candidates if preferred_match else fallback_candidates
        for row in candidate.get("shengfu_character_rows", []):
            oc_syllable = row.get("oc_syllable")
            if not oc_syllable:
                continue
            root = derive_oc_root(f"*{oc_syllable}", mode="broad", source="shengfu")
            if not root:
                continue
            target_candidates.append(
                {
                    "character": candidate["character"],
                    "gsr": None,
                    "oc_bs": f"*{oc_syllable}",
                    "root": root,
                    "source": "head_graph_oc_shengfu",
                }
            )
            contributed_own_root = True
            phonetic_component = row.get("phonetic_component")
            hinted = None
            if component_root_index and phonetic_component and phonetic_component != candidate["character"]:
                hinted = component_root_index.get(phonetic_component)
            if hinted and hinted.get("root"):
                target_candidates.append(
                    {
                        "character": candidate["character"],
                        "gsr": None,
                        "oc_bs": hinted.get("oc_bs") or f"*{oc_syllable}",
                        "root": hinted["root"],
                        "source": "phonetic_component_series_root",
                    }
                )
        hinted = component_root_index.get(candidate["character"]) if component_root_index else None
        if hinted and hinted.get("root") and not contributed_own_root:
            target_candidates.append(
                {
                    "character": candidate["character"],
                    "gsr": None,
                    "oc_bs": hinted.get("oc_bs"),
                    "root": hinted["root"],
                    "source": "same_character_series_root",
                }
            )

    if not preferred_candidates and not fallback_candidates:
        variant_candidate = derive_variant_root_candidate(
            entry,
            component_root_index=component_root_index,
        )
        if variant_candidate is not None:
            preferred_candidates.append(variant_candidate)

    supplement_candidate = build_head_supplement_candidate(get_head_supplement(entry, head_supplement))
    if supplement_candidate is not None:
        preferred_candidates.append(supplement_candidate)

    candidates = preferred_candidates or fallback_candidates

    deduped: dict[str, dict[str, Any]] = {}
    for item in candidates:
        existing = deduped.get(item["root"])
        if existing is None:
            deduped[item["root"]] = {
                **item,
                "support_count": 1,
                "supporting_sources": [item["source"]],
            }
            continue
        existing["support_count"] = existing.get("support_count", 1) + 1
        supporting_sources = existing.setdefault("supporting_sources", [])
        if item["source"] not in supporting_sources:
            supporting_sources.append(item["source"])
    values = list(deduped.values())
    if any(item["gsr"] and split_gsr(item["gsr"]) and split_gsr(item["gsr"])[1] == "a" for item in values):
        values = [
            item
            for item in values
            if item["gsr"] and split_gsr(item["gsr"]) and split_gsr(item["gsr"])[1] == "a"
        ]
    return values


def derive_packet_root_consensus(entry: dict[str, Any]) -> dict[str, Any] | None:
    roots_by_character: dict[str, list[tuple[str | None, str]]] = {}
    for candidate in entry.get("proposed_additions", []):
        values: list[tuple[str | None, str]] = []
        for row in candidate.get("bs_gsr_rows", []):
            root = derive_oc_root(row.get("oc_bs"), mode="broad", source="bs")
            if root:
                values.append((row.get("oc_bs"), root))
        if values:
            roots_by_character[candidate["character"]] = values
    if len(roots_by_character) < 2:
        return None
    deduped_roots: dict[str, tuple[str | None, str]] = {}
    for values in roots_by_character.values():
        for oc_bs, root in values:
            deduped_roots.setdefault(root, (oc_bs, root))
    if len(deduped_roots) != 1:
        root_counts: dict[str, int] = {}
        root_examples: dict[str, str | None] = {}
        for values in roots_by_character.values():
            local_roots = {root for _, root in values}
            for root in local_roots:
                root_counts[root] = root_counts.get(root, 0) + 1
                root_examples.setdefault(root, next((oc for oc, candidate_root in values if candidate_root == root), None))
        ranked = sorted(root_counts.items(), key=lambda item: (-item[1], item[0]))
        if ranked and ranked[0][1] > 1 and (len(ranked) == 1 or ranked[0][1] > ranked[1][1]):
            root = ranked[0][0]
            return {
                "root": root,
                "source": "packet_bs_majority",
                "character": None,
                "oc_bs": root_examples.get(root),
                "confidence": "provisional-oc",
                "supporting_characters": ranked[0][1],
            }
        return None
    oc_bs, root = next(iter(deduped_roots.values()))
    return {
        "root": root,
        "source": "packet_bs_consensus",
        "character": None,
        "oc_bs": oc_bs,
        "confidence": "provisional-oc",
        "supporting_characters": len(roots_by_character),
    }


def derive_packet_shengfu_consensus(entry: dict[str, Any]) -> dict[str, Any] | None:
    roots_by_character: dict[str, set[str]] = {}
    for candidate in entry.get("proposed_additions", []):
        roots: set[str] = set()
        for row in candidate.get("shengfu_character_rows", []):
            oc_syllable = row.get("oc_syllable")
            if not oc_syllable:
                continue
            root = derive_oc_root(f"*{oc_syllable}", mode="broad", source="shengfu")
            if root:
                roots.add(root)
        if roots:
            roots_by_character[candidate["character"]] = roots
    if len(roots_by_character) < 2:
        return None

    root_counts: dict[str, int] = {}
    for roots in roots_by_character.values():
        for root in roots:
            root_counts[root] = root_counts.get(root, 0) + 1
    ranked = sorted(root_counts.items(), key=lambda item: (-item[1], item[0]))
    if not ranked:
        return None
    if ranked[0][1] <= 1 or (len(ranked) > 1 and ranked[0][1] <= ranked[1][1]):
        return None
    return {
        "root": ranked[0][0],
        "source": "packet_shengfu_majority",
        "character": None,
        "oc_bs": None,
        "confidence": "provisional-oc",
        "supporting_characters": ranked[0][1],
    }


def derive_packet_node_root_consensus(entry: dict[str, Any]) -> dict[str, Any] | None:
    root_votes: dict[str, dict[str, Any]] = {}
    proposed = entry.get("proposed_additions", [])
    for candidate in proposed:
        node_root = candidate.get("resolved_node_root") or {}
        root = node_root.get("root")
        if not root:
            continue
        descendant_count = int(node_root.get("descendant_count") or 0)
        bs_support_count = int(node_root.get("bs_support_count") or 0)
        vote_weight = max(descendant_count, bs_support_count, 1)
        payload = root_votes.setdefault(
            root,
            {
                "vote_weight": 0,
                "candidate_count": 0,
                "descendant_count": 0,
                "bs_support_count": 0,
                "display_root": node_root.get("display_root"),
                "division_class": node_root.get("division_class"),
                "division_note": node_root.get("division_note"),
            },
        )
        payload["vote_weight"] += vote_weight
        payload["candidate_count"] += 1
        payload["descendant_count"] = max(payload["descendant_count"], descendant_count)
        payload["bs_support_count"] = max(payload["bs_support_count"], bs_support_count)

    if not root_votes:
        return None
    ranked = sorted(
        root_votes.items(),
        key=lambda item: (
            -item[1]["vote_weight"],
            -item[1]["candidate_count"],
            item[0],
        ),
    )
    if (
        len(ranked) > 1
        and ranked[0][1]["vote_weight"] == ranked[1][1]["vote_weight"]
        and ranked[0][1]["candidate_count"] == ranked[1][1]["candidate_count"]
    ):
        return None

    top_root, top_data = ranked[0]
    # Require either multi-candidate agreement or strong descendant support.
    if (
        top_data["candidate_count"] < 2
        and top_data["vote_weight"] < 3
        and top_data["descendant_count"] < 5
    ):
        return None

    head_candidate = proposed[0] if proposed else {}
    head_node = (head_candidate.get("resolved_node_root") or {}).get("root")
    source = "packet_node_root_consensus"
    if head_node == top_root and top_data["descendant_count"] >= 5:
        source = "head_candidate_node_root_consensus"

    resolved = {
        "root": top_root,
        "source": source,
        "character": None,
        "oc_bs": None,
        "confidence": "provisional-oc",
        "supporting_characters": top_data["candidate_count"],
        "descendant_support": top_data["descendant_count"],
        "bs_support_count": top_data["bs_support_count"],
    }
    if top_data.get("display_root"):
        resolved["display_root"] = top_data["display_root"]
    if top_data.get("division_class"):
        resolved["division_class"] = top_data["division_class"]
    if top_data.get("division_note"):
        resolved["division_note"] = top_data["division_note"]
    return resolved


def derive_packet_mc_coda_counts(entry: dict[str, Any]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for candidate in entry.get("proposed_additions", []):
        resolution = candidate.get("mc_resolution") or mc_resolution.resolve_candidate_mc(candidate)
        for form in resolution.get("display_forms") or []:
            coda = extract_mc_coda(form)
            if not coda:
                continue
            counts[coda] = counts.get(coda, 0) + 1
    return counts


def derive_packet_dominant_mc_coda(entry: dict[str, Any]) -> str | None:
    counts = derive_packet_mc_coda_counts(entry)
    if not counts:
        return None
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    if ranked[0][1] < 2:
        return None
    if len(ranked) > 1 and ranked[0][1] <= ranked[1][1]:
        return None
    return ranked[0][0]


def resolve_head_graph_lexical_root_conflict(
    entry: dict[str, Any],
    *,
    head_graph_candidate: dict[str, Any],
    packet_node_consensus: dict[str, Any] | None,
    packet_root_consensus: dict[str, Any] | None,
    packet_shengfu_consensus: dict[str, Any] | None,
) -> dict[str, Any] | None:
    dominant_mc_coda = derive_packet_dominant_mc_coda(entry)
    if not dominant_mc_coda:
        return None

    head_root = head_graph_candidate.get("root")
    if not head_root:
        return None
    if extract_root_coda(head_root) == dominant_mc_coda:
        return None

    family_consensus_candidates: list[dict[str, Any]] = []
    for consensus in (packet_node_consensus, packet_root_consensus, packet_shengfu_consensus):
        if not consensus:
            continue
        consensus_root = consensus.get("root")
        if not consensus_root or consensus_root == head_root:
            continue
        if extract_root_coda(consensus_root) != dominant_mc_coda:
            continue
        family_consensus_candidates.append(consensus)
    if not family_consensus_candidates:
        return None

    priority = {
        "head_candidate_node_root_consensus": 0,
        "packet_node_root_consensus": 1,
        "packet_bs_consensus": 2,
        "packet_bs_majority": 3,
        "packet_shengfu_majority": 4,
    }
    selected = sorted(
        family_consensus_candidates,
        key=lambda item: (
            priority.get(str(item.get("source")), 99),
            -(item.get("supporting_characters") or 0),
            -(item.get("descendant_support") or 0),
            str(item.get("root") or ""),
        ),
    )[0]

    resolved = {
        "root": sanitize_public_root(selected["root"]),
        "source": "head_graph_lexical_root_conflicts_with_family_root",
        "character": selected.get("character"),
        "oc_bs": selected.get("oc_bs"),
        "confidence": selected.get("confidence", "provisional-oc"),
        "family_root_source": selected.get("source"),
        "head_graph_root": sanitize_public_root(head_root),
        "head_graph_candidate_source": head_graph_candidate.get("source"),
        "dominant_mc_coda": dominant_mc_coda,
    }
    for key in (
        "supporting_characters",
        "descendant_support",
        "bs_support_count",
        "display_root",
        "division_class",
        "division_note",
    ):
        value = selected.get(key)
        if value is not None:
            resolved[key] = value
    return resolved


def resolve_local_shengfu_component_conflict(
    entry: dict[str, Any],
    *,
    candidates: list[dict[str, Any]],
    packet_root_consensus: dict[str, Any] | None,
    packet_shengfu_consensus: dict[str, Any] | None,
) -> dict[str, Any] | None:
    if packet_root_consensus is not None or packet_shengfu_consensus is None:
        return None
    if any(candidate.get("source") == "head_graph_oc_bs" for candidate in candidates):
        return None
    shengfu_root = packet_shengfu_consensus.get("root")
    if not shengfu_root:
        return None
    if int(packet_shengfu_consensus.get("supporting_characters") or 0) < 2:
        return None

    shengfu_candidate = next(
        (
            candidate
            for candidate in candidates
            if candidate.get("root") == shengfu_root and candidate.get("source") == "head_graph_oc_shengfu"
        ),
        None,
    )
    if shengfu_candidate is None:
        return None

    ranked = sorted(
        candidates,
        key=lambda item: (-item.get("support_count", 1), item["root"]),
    )
    top_candidate = ranked[0]
    if top_candidate.get("root") == shengfu_root:
        return None
    top_sources = set(top_candidate.get("supporting_sources") or [top_candidate.get("source")])
    if not top_sources or not top_sources.issubset({"phonetic_component_series_root", "same_character_series_root"}):
        return None

    resolved = resolved_root_from_candidate(
        shengfu_candidate,
        source="local_shengfu_majority_over_component_cross_series",
    )
    resolved["cross_series_component_root"] = top_candidate.get("root")
    resolved["cross_series_component_sources"] = sorted(source for source in top_sources if source)
    resolved["selection_note"] = (
        "Local shengfu evidence selected; cross-series component hints are retained as non-selected evidence."
    )
    return resolved


def resolve_mixed_packet_root_choice(
    entry: dict[str, Any],
    packet_root_consensus: dict[str, Any] | None,
    packet_shengfu_consensus: dict[str, Any] | None,
) -> dict[str, Any] | None:
    if (entry_gsc_id(entry) or "") not in SHENGFU_L_CLUSTER_REVIEW_IDS:
        return None
    if not packet_root_consensus or not packet_shengfu_consensus:
        return None

    bs_root = packet_root_consensus.get("root")
    shengfu_root = packet_shengfu_consensus.get("root")
    if not bs_root or not shengfu_root or bs_root == shengfu_root:
        return None

    bs_support = int(packet_root_consensus.get("supporting_characters") or 0)
    shengfu_support = int(packet_shengfu_consensus.get("supporting_characters") or 0)
    selected_consensus = packet_shengfu_consensus if shengfu_support >= bs_support else packet_root_consensus
    if not root_is_l_type(selected_consensus.get("root")):
        return None

    resolved = resolved_root_from_candidate(selected_consensus, source=HUMAN_ROOT_CHOICE_SOURCE)
    resolved["packet_bs_consensus_root"] = bs_root
    resolved["packet_bs_consensus_source"] = packet_root_consensus.get("source")
    resolved["packet_bs_consensus_supporting_characters"] = bs_support
    resolved["packet_shengfu_consensus_root"] = shengfu_root
    resolved["packet_shengfu_consensus_source"] = packet_shengfu_consensus.get("source")
    resolved["packet_shengfu_consensus_supporting_characters"] = shengfu_support
    resolved["selection_note"] = (
        "Mixed packet: Shengfu L-type evidence is retained as the provisional display root; "
        "B&S consensus conflicts and needs-human-root-choice."
    )
    return resolved


def resolved_root_from_candidate(
    candidate: dict[str, Any],
    *,
    source: str | None = None,
) -> dict[str, Any]:
    resolved = {
        "root": sanitize_public_root(candidate["root"]),
        "source": source or candidate["source"],
        "character": candidate["character"],
        "oc_bs": candidate.get("oc_bs"),
        "confidence": "provisional-oc",
    }
    if candidate.get("display_root"):
        resolved["display_root"] = sanitize_public_root(candidate.get("display_root"))
    if candidate.get("support_count"):
        resolved["support_count"] = candidate["support_count"]
    if candidate.get("supporting_sources"):
        resolved["supporting_sources"] = candidate["supporting_sources"]
    return resolved


def apply_public_display_overrides(entry: dict[str, Any], resolved: dict[str, Any] | None) -> dict[str, Any] | None:
    if resolved is None:
        return None
    adjusted = dict(resolved)
    for key in ("root", "display_root", "base_root"):
        if key in adjusted:
            adjusted[key] = sanitize_public_root(adjusted.get(key))
            if adjusted[key] is None:
                adjusted.pop(key, None)

    gsc_id = entry_gsc_id(entry)
    if gsc_id == "06-21":
        proposed = entry.get("proposed_additions", [])
        source_head_graph = ""
        if proposed:
            source_head_graph = str(proposed[0].get("character") or "")
        if not source_head_graph:
            source_head_graph = str(adjusted.get("character") or "冫")
        adjusted["source_head_graph"] = source_head_graph
        adjusted["display_head_graph"] = "仌"
        adjusted["source_graph_note"] = (
            "Source rows give 冫; this edition displays 仌 as the unabbreviated phonetic graph."
        )
    return adjusted


def resolve_root(
    entry: dict[str, Any],
    *,
    head_supplement: dict[str, Any] | None = None,
    component_root_index: dict[str, dict[str, Any]] | None = None,
    candidates: list[dict[str, Any]] | None = None,
) -> dict[str, Any] | None:
    packet_node_consensus = derive_packet_node_root_consensus(entry)
    packet_root_consensus = derive_packet_root_consensus(entry)
    packet_shengfu_consensus = derive_packet_shengfu_consensus(entry)
    if candidates is None:
        candidates = derive_root_candidates(
            entry,
            head_supplement=head_supplement,
            component_root_index=component_root_index,
        )
    if not candidates:
        return packet_root_consensus or packet_shengfu_consensus
    existing_resolved = entry.get("resolved_series_root") or {}
    existing_source = existing_resolved.get("source")
    existing_root = existing_resolved.get("root")
    if existing_source == "head_graph_shengfu_head" and len(candidates) == 2:
        shengfu_candidates = [
            candidate for candidate in candidates if candidate.get("source") == "head_graph_oc_shengfu"
        ]
        component_root_candidates = [
            candidate for candidate in candidates if candidate.get("source") == "phonetic_component_series_root"
        ]
        if len(shengfu_candidates) == 1 and len(component_root_candidates) == 1:
            conflict_resolution = resolve_head_graph_lexical_root_conflict(
                entry,
                head_graph_candidate=shengfu_candidates[0],
                packet_node_consensus=packet_node_consensus,
                packet_root_consensus=packet_root_consensus,
                packet_shengfu_consensus=packet_shengfu_consensus,
            )
            if conflict_resolution is not None:
                return conflict_resolution
    if (
        existing_source in {"head_graph_bs_head", "head_graph_mc_coda"}
        and existing_root
        and any(candidate.get("root") == existing_root for candidate in candidates)
    ):
        preserved = dict(existing_resolved)
        preserved["root"] = sanitize_public_root(existing_root)
        preserved["source"] = existing_source
        preserved["character"] = existing_resolved.get("character")
        preserved["oc_bs"] = existing_resolved.get("oc_bs")
        preserved.setdefault("confidence", "provisional-oc")
        return preserved
    supplement_candidates = [
        candidate for candidate in candidates if candidate.get("source") == "head_graph_supplement"
    ]
    if len(supplement_candidates) == 1:
        return resolved_root_from_candidate(supplement_candidates[0], source="head_graph_supplement")
    if len(candidates) == 1:
        return resolved_root_from_candidate(candidates[0])
    schuessler_tokens = [
        int(token)
        for token in entry.get("schuessler", {}).get("k_tokens", [])
        if str(token).isdigit()
    ]
    if len(schuessler_tokens) > 1:
        primary_token = schuessler_tokens[0]
        for candidate in candidates:
            parts = split_gsr(candidate.get("gsr"))
            if parts and parts[0] == primary_token:
                return resolved_root_from_candidate(candidate, source="merged_packet_primary_head")
    mc_coda_hints = derive_head_mc_coda_hints(entry, candidates)
    if mc_coda_hints:
        coda_matched = [
            candidate
            for candidate in candidates
            if extract_root_coda(candidate.get("root")) in mc_coda_hints
        ]
        if len(coda_matched) == 1:
            return resolved_root_from_candidate(coda_matched[0], source="head_graph_mc_coda")
    if len(candidates) == 2:
        bs_candidates = [candidate for candidate in candidates if candidate.get("source") == "head_graph_oc_bs"]
        shengfu_candidates = [
            candidate for candidate in candidates if candidate.get("source") == "head_graph_oc_shengfu"
        ]
        component_root_candidates = [
            candidate for candidate in candidates if candidate.get("source") == "phonetic_component_series_root"
        ]
        if len(bs_candidates) == 1 and len(shengfu_candidates) == 1:
            return resolved_root_from_candidate(bs_candidates[0], source="head_graph_bs_head")
        if len(shengfu_candidates) == 1 and len(component_root_candidates) == 1:
            conflict_resolution = resolve_head_graph_lexical_root_conflict(
                entry,
                head_graph_candidate=shengfu_candidates[0],
                packet_node_consensus=packet_node_consensus,
                packet_root_consensus=packet_root_consensus,
                packet_shengfu_consensus=packet_shengfu_consensus,
            )
            if conflict_resolution is not None:
                return conflict_resolution
            return resolved_root_from_candidate(shengfu_candidates[0], source="head_graph_shengfu_head")
    local_shengfu_resolution = resolve_local_shengfu_component_conflict(
        entry,
        candidates=candidates,
        packet_root_consensus=packet_root_consensus,
        packet_shengfu_consensus=packet_shengfu_consensus,
    )
    if local_shengfu_resolution is not None:
        return local_shengfu_resolution
    ranked = sorted(
        candidates,
        key=lambda item: (-item.get("support_count", 1), item["root"]),
    )
    top_support = ranked[0].get("support_count", 1)
    next_support = ranked[1].get("support_count", 1) if len(ranked) > 1 else 0
    mixed_packet_choice = resolve_mixed_packet_root_choice(entry, packet_root_consensus, packet_shengfu_consensus)
    if mixed_packet_choice is not None:
        return mixed_packet_choice
    if top_support > 1 and top_support > next_support:
        resolved = resolved_root_from_candidate(ranked[0], source="head_graph_supported_root")
        if ranked[0].get("source") == "head_graph_oc_shengfu":
            cross_series_candidates = [
                candidate
                for candidate in ranked[1:]
                if candidate.get("root") != ranked[0].get("root")
                and set(candidate.get("supporting_sources") or [candidate.get("source")]).issubset(
                    {"phonetic_component_series_root", "same_character_series_root"}
                )
            ]
            if cross_series_candidates:
                chosen = cross_series_candidates[0]
                resolved["cross_series_component_root"] = chosen.get("root")
                resolved["cross_series_component_sources"] = sorted(
                    source
                    for source in (chosen.get("supporting_sources") or [chosen.get("source")])
                    if source
                )
                resolved["selection_note"] = (
                    "Local shengfu-supported root selected; conflicting component-derived root retained as non-selected evidence."
                )
        return resolved
    if len({candidate.get("character") for candidate in candidates if candidate.get("character")}) == 1:
        mc_onset_hints = derive_head_mc_onset_hints(entry, candidates)
        if mc_onset_hints:
            onset_matched = [
                candidate
                for candidate in candidates
                if normalize_root_onset(extract_root_onset(candidate.get("root"))) in mc_onset_hints
            ]
            if len(onset_matched) == 1:
                return resolved_root_from_candidate(onset_matched[0], source="head_graph_mc_onset")
    return packet_root_consensus or packet_shengfu_consensus


def apply_root_resolution(
    entry: dict[str, Any],
    *,
    head_supplement: dict[str, Any] | None = None,
    component_root_index: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    entry = merge_supplemental_shengfu_rows(entry, head_supplement)
    candidates = derive_root_candidates(
        entry,
        head_supplement=head_supplement,
        component_root_index=component_root_index,
    )
    resolved = resolve_root(
        entry,
        head_supplement=head_supplement,
        component_root_index=component_root_index,
        candidates=candidates,
    )
    resolved = apply_public_display_overrides(entry, resolved)
    entry["series_root_candidates"] = candidates
    entry["resolved_series_root"] = resolved
    head_data = get_head_supplement(entry, head_supplement)
    if head_data and entry.get("resolved_series_root"):
        entry["resolved_series_root"].setdefault("head_gloss", head_data.get("gloss"))
        entry["resolved_series_root"].setdefault("head_note", head_data.get("note"))
    return entry


def render_report(entries: list[dict[str, Any]]) -> str:
    missing_entries = [entry for entry in entries if entry.get("packet_kind") == "missing_series"]
    lines = [
        "# Series root resolution",
        "",
        f"- Missing-series packets inspected: {len(missing_entries)}",
        f"- Packets with at least one root candidate: {sum(1 for entry in missing_entries if entry.get('series_root_candidates'))}",
        f"- Packets with a single resolved provisional root: {sum(1 for entry in missing_entries if entry.get('resolved_series_root'))}",
        "- Shengfu final -l is mapped to BS-style -y in display roots.",
        "",
        "| GSC | Root candidates | Resolved root | Source |",
        "| --- | --- | --- | --- |",
    ]
    for entry in missing_entries:
        candidates = "; ".join(
            f"{item['character']}→{item['root']} [{item.get('oc_bs', '')}] ({item['gsr']})"
            for item in entry.get("series_root_candidates", [])
        )
        resolved = entry.get("resolved_series_root") or {}
        lines.append(
            f"| `{entry['id']}` | {candidates} | `{resolved.get('root', '')}` | `{resolved.get('source', '')}` |"
        )
    return "\n".join(lines) + "\n"


def render_conflict_audit_report(entries: list[dict[str, Any]]) -> str:
    missing_entries = [entry for entry in entries if entry.get("packet_kind") == "missing_series"]
    lines = [
        "# Series root conflict audit",
        "",
        "Rows include packets where the selected root conflicts with packet-level evidence,",
        "or where priority IDs require explicit review tracking.",
        "",
        "| GSC ID | Head graph | Current resolved root | Current source | MC forms | Dominant MC coda | Candidate node roots | Packet BS consensus root | Packet shengfu majority root | Recommended action | Changed automatically? |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]

    included_rows = 0
    auto_changed_rows = 0
    for entry in missing_entries:
        gsc_id = entry_gsc_id(entry) or ""
        resolved = entry.get("resolved_series_root") or {}
        resolved_root = str(resolved.get("root") or "")
        resolved_source = str(resolved.get("source") or "")
        head_graph = ""
        if entry.get("proposed_additions"):
            head_graph = str(entry["proposed_additions"][0].get("character") or "")

        mc_forms: list[str] = []
        for candidate in entry.get("proposed_additions", []):
            resolution = candidate.get("mc_resolution") or mc_resolution.resolve_candidate_mc(candidate)
            mc_forms.extend(resolution.get("display_forms") or [])
        mc_forms = dedupe_preserve(mc_forms)
        mc_forms_text = ", ".join(mc_forms[:12])
        if len(mc_forms) > 12:
            mc_forms_text += ", ..."
        if not mc_forms_text:
            mc_forms_text = "—"

        dominant_coda = derive_packet_dominant_mc_coda(entry) or "—"
        packet_node_consensus = derive_packet_node_root_consensus(entry)
        packet_bs_consensus = derive_packet_root_consensus(entry)
        packet_shengfu_consensus = derive_packet_shengfu_consensus(entry)

        candidate_node_root_notes: list[str] = []
        candidate_node_roots: list[str] = []
        for candidate in entry.get("proposed_additions", []):
            node_root = candidate.get("resolved_node_root") or {}
            root = node_root.get("root")
            if not root:
                continue
            candidate_node_roots.append(root)
            descendant_count = int(node_root.get("descendant_count") or 0)
            bs_support_count = int(node_root.get("bs_support_count") or 0)
            candidate_node_root_notes.append(
                f"{candidate.get('character')}→{root} (desc={descendant_count}, bs={bs_support_count})"
            )
        node_roots_text = "; ".join(candidate_node_root_notes) if candidate_node_root_notes else "—"

        bs_consensus_text = (
            f"{packet_bs_consensus.get('root')} ({packet_bs_consensus.get('source')})"
            if packet_bs_consensus and packet_bs_consensus.get("root")
            else "—"
        )
        shengfu_consensus_text = (
            f"{packet_shengfu_consensus.get('root')} ({packet_shengfu_consensus.get('source')})"
            if packet_shengfu_consensus and packet_shengfu_consensus.get("root")
            else "—"
        )

        packet_node_root = packet_node_consensus.get("root") if packet_node_consensus else None
        packet_bs_root = packet_bs_consensus.get("root") if packet_bs_consensus else None
        packet_shengfu_root = packet_shengfu_consensus.get("root") if packet_shengfu_consensus else None
        candidate_node_disagrees = bool(
            resolved_root and any(root != resolved_root for root in candidate_node_roots)
        )
        packet_node_disagrees = bool(packet_node_root and packet_node_root != resolved_root)
        packet_bs_disagrees = bool(packet_bs_root and packet_bs_root != resolved_root)
        packet_shengfu_disagrees = bool(packet_shengfu_root and packet_shengfu_root != resolved_root)
        has_consensus_disagreement = (
            candidate_node_disagrees
            or packet_node_disagrees
            or packet_bs_disagrees
            or packet_shengfu_disagrees
        )

        coda_conflict_with_competing_consensus = False
        if dominant_coda != "—" and extract_root_coda(resolved_root) != dominant_coda:
            for root in [packet_node_root, packet_bs_root, packet_shengfu_root, *candidate_node_roots]:
                if not root or root == resolved_root:
                    continue
                if extract_root_coda(root) == dominant_coda:
                    coda_conflict_with_competing_consensus = True
                    break

        is_head_graph_shengfu_tie = resolved_source == "head_graph_shengfu_head"
        is_human_choice = resolved_source == HUMAN_ROOT_CHOICE_SOURCE
        changed_automatically = resolved_source == "head_graph_lexical_root_conflicts_with_family_root"
        is_priority = gsc_id in PRIORITY_HEAD_GRAPH_CONFLICT_IDS
        is_l_to_y_focus = gsc_id in SHENGFU_L_TO_Y_FOCUS_IDS
        include = changed_automatically or (
            is_head_graph_shengfu_tie
            and (coda_conflict_with_competing_consensus or has_consensus_disagreement or is_priority)
        ) or is_l_to_y_focus or is_human_choice
        if not include:
            continue

        if gsc_id == "07-09":
            recommended_action = (
                "The Shengfu cue is usable, but the normalizer was dropping final -l. "
                "Since Shengfu -l corresponds to BS-style -y, the root is corrected from bare ɡu to ɡuy."
            )
        elif gsc_id == "07-22":
            recommended_action = (
                "The local Shengfu evidence points to a -y root after applying the Shengfu -l -> BS -y mapping. "
                "The former lon value came from cross-series 彖 evidence and is retained as non-selected component evidence."
            )
        elif gsc_id == "06-13" or is_human_choice:
            recommended_action = (
                "The rejected 06-13 g- came from undotted Shengfu ɡl rows, not from B&S. "
                "B&S evidence for the key local forms is L-type. "
                "The resolver now treats Shengfu g/ɢ/q + l clusters as L-type unless an explicit source override says otherwise. "
                "The packet is flagged as needs-human-root-choice."
            )
        elif changed_automatically:
            recommended_action = "Auto-corrected to packet family root (retain and monitor)."
            auto_changed_rows += 1
        elif coda_conflict_with_competing_consensus:
            recommended_action = "Manual review: head-graph shengfu root conflicts with dominant MC coda and packet consensus."
        elif has_consensus_disagreement:
            recommended_action = "Manual review: candidate/node/packet consensus disagrees with current head-graph shengfu root."
        else:
            recommended_action = "Priority review: monitor known head-graph-sensitive case."

        lines.append(
            "| "
            + " | ".join(
                [
                    f"`{gsc_id}`" if gsc_id else "—",
                    head_graph or "—",
                    f"`{resolved_root}`" if resolved_root else "—",
                    f"`{resolved_source}`" if resolved_source else "—",
                    mc_forms_text,
                    dominant_coda,
                    node_roots_text,
                    bs_consensus_text,
                    shengfu_consensus_text,
                    recommended_action,
                    "yes" if changed_automatically else "no",
                ]
            )
            + " |"
        )
        included_rows += 1

    lines[4:4] = [
        f"- Missing-series packets inspected: {len(missing_entries)}",
        f"- Conflict/priority rows included: {included_rows}",
        f"- Automatically changed by resolver: {auto_changed_rows}",
        "- Shengfu final -l is mapped to BS-style -y in display roots.",
        "",
    ]
    return "\n".join(lines) + "\n"


def render_suspicious_cases_audit_report(entries: list[dict[str, Any]]) -> str:
    missing_entries = [entry for entry in entries if entry.get("packet_kind") == "missing_series"]
    suspicious_entries = [
        entry
        for entry in missing_entries
        if (entry.get("resolved_series_root") or {}).get("source") == HUMAN_ROOT_CHOICE_SOURCE
        or (entry.get("id") or "") in SHENGFU_L_CLUSTER_REVIEW_IDS
        or bool((entry.get("resolved_series_root") or {}).get("display_head_graph"))
    ]
    lines = [
        "# Root resolution suspicious cases audit",
        "",
        "Rows here keep the provisional human-choice root visible while recording the mixed evidence and public-display overrides that still need editorial adjudication.",
        f"- Missing-series packets inspected: {len(missing_entries)}",
        f"- Suspicious rows included: {len(suspicious_entries)}",
        "- Shengfu final -l is mapped to BS-style -y in display roots.",
        "- Shengfu g/ɢ/q + l clusters are normalized as L-type evidence before packet comparison.",
        "",
        "| GSC ID | Head graph | Provisional root | Source | Packet BS consensus root | Packet Shengfu consensus root | Why flagged |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]

    for entry in suspicious_entries:
        gsc_id = entry_gsc_id(entry) or ""
        resolved = entry.get("resolved_series_root") or {}
        head_graph = (entry.get("proposed_additions") or [{}])[0].get("character") or resolved.get("character") or "—"
        bs_consensus = derive_packet_root_consensus(entry)
        shengfu_consensus = derive_packet_shengfu_consensus(entry)
        provisional_root = resolved.get("display_root") or resolved.get("root") or "—"
        bs_consensus_text = (
            f"{bs_consensus.get('root')} ({bs_consensus.get('source')})"
            if bs_consensus and bs_consensus.get("root")
            else "—"
        )
        shengfu_consensus_text = (
            f"{shengfu_consensus.get('root')} ({shengfu_consensus.get('source')})"
            if shengfu_consensus and shengfu_consensus.get("root")
            else "—"
        )
        if gsc_id == "06-13":
            why_flagged = (
                "The rejected 06-13 g- came from undotted Shengfu ɡl rows, not from B&S. "
                "B&S evidence for the key local forms is L-type. "
                "The resolver now treats Shengfu g/ɢ/q + l clusters as L-type unless an explicit source override says otherwise. "
                "The packet is flagged as needs-human-root-choice."
            )
        elif gsc_id == "06-21":
            why_flagged = (
                "Source rows give 冫; this edition displays 仌 as the unabbreviated phonetic graph."
            )
        else:
            why_flagged = "Mixed packet: provisional human-choice root retained for manual adjudication."

        lines.append(
            "| "
            + " | ".join(
                [
                    f"`{gsc_id}`" if gsc_id else "—",
                    head_graph or "—",
                    f"`{provisional_root}`" if provisional_root else "—",
                    f"`{resolved.get('source')}`" if resolved.get("source") else "—",
                    bs_consensus_text,
                    shengfu_consensus_text,
                    why_flagged,
                ]
            )
            + " |"
        )

    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build provisional root candidates for missing GSC series.")
    parser.add_argument("--input-dir", default=DEFAULT_INPUT_DIR)
    parser.add_argument("--report-out", default=DEFAULT_REPORT_OUT)
    parser.add_argument("--conflict-report-out", default=DEFAULT_CONFLICT_REPORT_OUT)
    parser.add_argument("--suspicious-report-out", default=DEFAULT_SUSPICIOUS_REPORT_OUT)
    parser.add_argument("--head-supplement", default=DEFAULT_HEAD_SUPPLEMENT)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    input_dir = Path(args.input_dir)
    head_supplement = load_head_supplement(Path(args.head_supplement))
    paths = sorted(input_dir.glob("*.json"))
    entries = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
    for _ in range(3):
        changed = False
        component_root_index = build_component_root_index(entries)
        next_entries: list[dict[str, Any]] = []
        for entry in entries:
            before = json.dumps(
                {
                    "series_root_candidates": entry.get("series_root_candidates"),
                    "resolved_series_root": entry.get("resolved_series_root"),
                },
                ensure_ascii=False,
                sort_keys=True,
            )
            updated = apply_root_resolution(
                entry,
                head_supplement=head_supplement,
                component_root_index=component_root_index,
            )
            after = json.dumps(
                {
                    "series_root_candidates": updated.get("series_root_candidates"),
                    "resolved_series_root": updated.get("resolved_series_root"),
                },
                ensure_ascii=False,
                sort_keys=True,
            )
            if before != after:
                changed = True
            next_entries.append(updated)
            component_root_index.update(build_component_root_index([updated]))
        entries = next_entries
        if not changed:
            break
    for path, entry in zip(paths, entries):
        path.write_text(json.dumps(entry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report_path = Path(args.report_out)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(render_report(entries), encoding="utf-8")
    conflict_report_path = Path(args.conflict_report_out)
    conflict_report_path.parent.mkdir(parents=True, exist_ok=True)
    conflict_report_path.write_text(render_conflict_audit_report(entries), encoding="utf-8")
    suspicious_report_path = Path(args.suspicious_report_out)
    suspicious_report_path.parent.mkdir(parents=True, exist_ok=True)
    suspicious_report_path.write_text(render_suspicious_cases_audit_report(entries), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
