from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import ab_division
import extract_semantic_components
import hierarchy_utils
import inventory_tex
import mc_resolution
import resolve_series_roots
import semantic_label_normalization


DEFAULT_CURRENT_SOURCE = "main.tex"
DEFAULT_TEX_ENTRIES = "data/current_tex_entries.json"
DEFAULT_SEMANTIC_INVENTORY = "data/current_semantic_components.json"
DEFAULT_SEMANTIC_INVENTORY_REPORT = "reports/semantic_components_inventory.md"
DEFAULT_SHENGFU = "data/derived/shengfu.csv"
DEFAULT_CURATION_DIR = "data/entries/curation"
DEFAULT_REPORT_OUT = "reports/semantic_evidence_reuse.md"
DEFAULT_AB_REPORT_OUT = "reports/ab_subseries_classification.md"
DEFAULT_IDS_PATH = "data/raw/cjkvi_ids.txt"

CHINESE_CHAR_RE = inventory_tex.CHINESE_CHAR_RE
BEGIN_END_RE = re.compile(r"^\\(begin|end)\{")
ITEM_RE = re.compile(r"^\\item\b")
PARAGRAPH_RE = re.compile(r"^\\paragraph\b")
TEXTSUP_RE = re.compile(r"\\textsuperscript\{([^}]*)\}")
TEXTSUP_CONTENT_RE = re.compile(r"(\\textsuperscript\{)([^}]*)(\})")
LATIN_ABBREVIATION_RE = re.compile(r"^[A-Za-z]+$")
BINARY_IDS = {"⿰", "⿱", "⿴", "⿵", "⿶", "⿷", "⿸", "⿹", "⿺", "⿻"}
TRINARY_IDS = {"⿲", "⿳"}
IDS_NOTE_RE = re.compile(r"\[[^]]*\]")
IMAGE_CODEPOINT_RE = re.compile(r"U\+([0-9A-F]{4,6})\.png", re.IGNORECASE)
COMPONENT_ALIASES = {
    "王": "玉",
    "玨": "玉",
    "珡": "玉",
    "黄": "黃",
    "㐌": "它",
    "𧘇": "衣",
    "兑": "兌",
    "内": "內",
    "𤇾": "熒",
    "𦎫": "享",
    "礻": "示",
    "衤": "衣",
    "忄": "心",
    "扌": "手",
    "刂": "刀",
    "彡": "髟",
    "氵": "水",
    "钅": "金",
    "釒": "金",
    "艹": "艸",
    "亻": "人",
    "⺅": "人",
    "𠦒": "网",
    "⺮": "竹",
    "𥫗": "竹",
    "⺘": "手",
    "⺼": "肉",
    "⻂": "衣",
    "㣺": "心",
    "灬": "火",
    "𤣩": "玉",
    "飠": "食",
    "饣": "食",
    "訁": "言",
    "⑤": "皀",
    "云": "雲",
    "襾": "覀",
    "夊": "夂",
    "自": "鼻",
    "能": "熊",
    "户": "戶",
    "虎": "虍",
    "歺": "歹",
    "𨸏": "阜",
    "疒": "疒",
}
SYMBOL_GRAPH_RE = re.compile(r'^\\symbol\{"([0-9A-F]{4,6})\}$', re.IGNORECASE)
WIKTIONARY_CACHE_DIR = Path("data/raw/wiktionary")
GSR_BASE_RE = re.compile(r"^0*(\d+)([a-z]?(?:')?)?$", re.IGNORECASE)
SUPERSCRIPT_RELATION_COLON = "˸"
SEMANTIC_GLYPH_IMAGE_DIR = Path("hard-character-images")
NONPRODUCTIVE_STROKE_SEMANTIC_COMPONENTS = {"丿", "乚", "龴", "丶"}


def iter_semantic_inventory_items(semantic_inventory: dict[str, Any]) -> list[dict[str, Any]]:
    items = list(semantic_inventory["items"])
    supplement = semantic_label_normalization.load_semantic_label_supplement()
    for item in supplement["items"]:
        abbreviation = item.get("abbreviation")
        graph_raw = item.get("graph_raw")
        if not abbreviation or not graph_raw:
            continue
        items.append(
            {
                "graph_raw": graph_raw,
                "label_token": item.get("label_token") or abbreviation,
                "abbreviation": abbreviation,
                "start_line": item.get("start_line"),
                "source": "semantic_label_supplement",
            }
        )
    return items
RESEARCH_BACKED_SEMANTICS = {
    "甞": {
        "semantic_component": "甘",
        "position": "suffix-colon",
        "source": "research_layered_variant",
        "note": "Earlier layer related to 嘗; treat variant as separate graph.",
    },
    "𣥺": {
        "semantic_component": "止",
        "position": "suffix-colon",
        "source": "research_ids_support",
        "note": "Top component aligns with the 甞-layer phonetic line; 止 functions as semantic.",
    },
    "詤": {
        "semantic_component": "言",
        "position": "prefix-dot",
        "source": "research_explicit_phonosemantic",
        "note": "Chinese sources support 言 semantic + 㠩 phonetic.",
    },
    "㡃": {
        "semantic_component": "巾",
        "position": "prefix-dot",
        "source": "research_explicit_phonosemantic",
        "note": "Chinese sources support 巾 semantic + 㠩 phonetic.",
    },
    "旹": {
        "semantic_component": "日",
        "position": "suffix-colon",
        "source": "research_old_form_of_時",
        "note": "Old form of 時 with temporal semantic 日.",
    },
    "墻": {
        "semantic_component": "土",
        "position": "prefix-dot",
        "source": "research_variant_of_牆",
        "note": "Variant of 牆 with 爿 replaced by 土.",
    },
    "廧": {
        "semantic_component": "广",
        "position": "prefix-dot",
        "source": "research_variant_of_牆",
        "note": "Variant of 牆 with 广 semantic shell.",
    },
    "毫": {
        "semantic_component": "毛",
        "position": "suffix-colon",
        "source": "research_explicit_phonosemantic",
        "note": "Chinese and local sources agree on 高 phonetic + 毛 semantic.",
    },
    "翛": {
        "semantic_component": "羽",
        "position": "suffix-dot",
        "source": "research_explicit_phonosemantic",
        "note": "Chinese sources support 羽 semantic + 攸 phonetic.",
    },
    "聽": {
        "semantic_component": "耳",
        "position": "prefix-dot",
        "source": "research_layered_character",
        "note": "Treat 聽 as layered: ear semantic with later added material, not two co-equal semantics.",
    },
    "盇": {
        "semantic_component": "皿",
        "position": "suffix-colon",
        "source": "research_reconciled_packet",
        "note": "Reconciled provisionally with current packet by GSR placement while keeping 皿 as semantic.",
    },
    "鏑": {
        "semantic_component": "金",
        "position": "prefix-dot",
        "source": "research_secondary_phonetic_layer",
        "note": "Metal semantic shell over the 帝/啇 phonetic line.",
    },
    "謫": {
        "semantic_component": "言",
        "position": "prefix-dot",
        "source": "research_secondary_phonetic_layer",
        "note": "Speech semantic shell over the 帝/啇 phonetic line.",
    },
    "駵": {
        "semantic_component": "馬",
        "position": "prefix-dot",
        "source": "research_variant_of_騮",
        "note": "Historical variant of 騮 with 馬 semantic and 丣/留 phonetic line.",
    },
    "園": {
        "semantic_component": "囗",
        "position": "prefix-dot",
        "source": "research_explicit_phonosemantic",
        "note": "Chinese sources support 囗 semantic + 袁 phonetic.",
    },
    "圜": {
        "semantic_component": "囗",
        "position": "prefix-dot",
        "source": "research_explicit_phonosemantic",
        "note": "Chinese sources support 囗 semantic + 睘 phonetic.",
    },
    "覡": {
        "semantic_component": "巫",
        "position": "prefix-dot",
        "source": "research_phonographic_differentiation",
        "note": "Treat 巫 as the semantic determinative and 見 as the direct phonographic ancestor of 覡.",
    },
    "簚": {
        "semantic_component": "竹",
        "position": "prefix-colon",
        "source": "research_opaque_phonetic_package",
        "note": "Treat 竹 as the clear semantic; the lower complex is the opaque phonetic package while the root stays mek from phonological evidence.",
    },
}
APPROVED_SEMANTIC_OVERRIDES = {
    "帝": {
        "abbreviation": None,
        "position": "none",
        "semantic_component": None,
        "source": "approved_nonsemantic_pictogram",
        "note": "Treat 帝 as a pictogram rather than a phono-semantic compound with 丄 as semantic.",
    },
    "咅": {
        "abbreviation": None,
        "position": "none",
        "semantic_component": None,
        "source": "approved_nonsemantic_corrupted_component",
        "note": "Do not treat the upper dot in 咅 as a stable semantic component.",
    },
    "羌": {
        "abbreviation": None,
        "position": "none",
        "semantic_component": None,
        "source": "approved_nonsemantic_stroke_component",
        "note": "Do not treat 乚 as an independent semantic determinative in 羌.",
    },
    "少": {
        "abbreviation": None,
        "position": "none",
        "semantic_component": None,
        "source": "approved_nonsemantic_stroke_component",
        "note": "Do not treat 丿 as a productive semantic determinative in 少.",
    },
    "甬": {
        "abbreviation": None,
        "position": "none",
        "semantic_component": None,
        "source": "approved_nonsemantic_stroke_component",
        "note": "Do not treat 龴 as a productive semantic determinative in 甬.",
    },
    "太": {
        "abbreviation": "discr",
        "position": "suffix-colon",
        "semantic_component": "丶",
        "source": "approved_differentiating_mark",
        "note": "Treat the added dot as a differentiating mark distinguishing 太 from 大.",
    },
    "玉": {
        "abbreviation": "discr",
        "position": "suffix-dot",
        "semantic_component": "丶",
        "source": "approved_differentiating_mark",
        "note": "Treat the added dot as a differentiating mark distinguishing 玉 from 王.",
    },
    "丼": {
        "abbreviation": None,
        "position": "none",
        "semantic_component": None,
        "source": "approved_nonsemantic_stroke_component",
        "note": "Treat 丼 as a graph-level variant development of 井, not as a dot-semantic formation.",
    },
    "㕻": {
        "abbreviation": None,
        "position": "none",
        "semantic_component": None,
        "source": "approved_nonsemantic_stroke_component",
        "note": "Treat 㕻 as aligned with 咅-family usage, not as a dot-semantic formation.",
    },
    "兌": {
        "abbreviation": "hom",
        "position": "suffix-colon",
        "semantic_component": "人",
        "source": "approved_historical_reduction",
        "note": "Reduce the Shuowen-era 儿 semantic in 兌 to the more basic person graph 人.",
    },
    "丕": {
        "abbreviation": "discr",
        "position": "suffix-colon",
        "semantic_component": "一",
        "source": "approved_differentiating_mark",
        "note": "Treat the added lower stroke as an abstract differentiating semantic distinguishing 丕 from 不.",
    },
    "旁": {
        "abbreviation": "discr",
        "position": "prefix-colon",
        "semantic_component": "旁",
        "source": "approved_graphic_differentiation",
        "note": "Treat the elaborated package of 旁 as a differentiating semantic rather than as a historical 同 component.",
    },
    "燅": {
        "abbreviation": "prior",
        "position": "prefix-dot",
        "semantic_component": "坴",
        "source": "approved_prior_phonogram_layer",
        "note": "Treat 坴 as an older phonogram block functioning as the semantic layer from the viewpoint of the later 炎 series.",
    },
    "艱": {
        "abbreviation": "prior",
        "position": "prefix-dot",
        "semantic_component": "𦰩",
        "source": "approved_prior_phonogram_layer",
        "note": "Treat 𦰩 as the older phonogram block and 艮 as the later added phonetic.",
    },
    "𣬔": {
        "abbreviation": "lepus",
        "position": "prefix-colon",
        "semantic_component": "兔",
        "source": "approved_variant_semantic_family",
        "note": "Treat the non-phonetic residue in 𣬔 as the hare-family semantic layer (𭯍/㲋/兔 allographs) over the 吏/史 phonetic element.",
    },
}

CHARACTER_FOOTNOTE_OVERRIDES = {
    "丕": r"The suffix \textsuperscript{˸discr} marks a differentiating stroke added to distinguish 丕 from 不, not an ordinary lexical semantic; Jinqi Ying notes that the two graphs are already interchanged in Warring States manuscripts. \parencite[41--42]{Ji2014Shuowen}",
    "旁": r"Here \textsuperscript{discr˸} marks graphic elaboration rather than a historical 同 component. Following Ying Jinqi's MA thesis, the received 旁 is treated as an elaborated development of 方, while the visually similar older graph cited in her note is a distinct character rather than the ancestor of the received form. \parencite[24, n.~4]{Ying2023ZhouPhonology}",
    "燅": r"Here \textsuperscript{prior·} marks the older phonogram block represented by 坴 (ultimately traced to a Jin-script form written as \mbox{⿱木土}) from the viewpoint of the later 炎-series. \parencite[662--671]{Li1998NanyueTally}; \parencite[50--55]{Xu2022ShangchengPi}; \parencite[278--291]{He2025SpecialPhonology}",
    "艱": r"Here \textsuperscript{prior·} marks the older phonogram 𦰩; 艮 is treated as a later added phonetic. Personal communication from Jinqi Ying, email to Nathan Hill, 23 June 2026.",
    "𣬔": r"Here \textsuperscript{lepus˸} marks the hare-family semantic layer in 𣬔 (graphically written with 𭯍, related to 㲋/兔), while 吏 remains the phonetic element.",
}


def format_candidate_footnote(footnote_text: str) -> str:
    """Wrap a candidate footnote with a thin non-breaking space after the marker.

    Without this, PDF output shows the footnote marker immediately adjacent to the
    first word (e.g. ``aThe suffix'') rather than separated (``a The suffix'').
    The ``~'' inserts a non-breaking space after the superscript marker.
    """
    return rf"\footnote{{~{footnote_text}}}"


def dedupe_preserve(values: list[str]) -> list[str]:
    """Return values with duplicates removed, preserving first-occurrence order."""
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        if value not in seen:
            seen.add(value)
            result.append(value)
    return result


def is_character_line(stripped: str) -> bool:
    if not stripped:
        return False
    if PARAGRAPH_RE.match(stripped) or BEGIN_END_RE.match(stripped) or ITEM_RE.match(stripped):
        return False
    if stripped.startswith("\\textit") or stripped.startswith("{\\large") or stripped.startswith("{{\\textsuperscript"):
        return False
    if "\\includegraphics" in stripped:
        return True
    return bool(CHINESE_CHAR_RE.search(stripped))


def parse_semantic_token(token: str | None, abbreviation_lookup: dict[str, list[dict[str, Any]]]) -> dict[str, Any] | None:
    if not token:
        return None
    stripped = token.strip()
    if stripped.startswith("·"):
        position = "suffix-dot"
    elif stripped.startswith(":"):
        position = "suffix-colon"
    elif stripped.endswith("·"):
        position = "prefix-dot"
    elif stripped.endswith(":"):
        position = "prefix-colon"
    else:
        position = "bare"
    abbreviation = stripped.strip("·:")
    return {
        "token": stripped,
        "abbreviation": abbreviation,
        "position": position,
        "inventory_matches": abbreviation_lookup.get(abbreviation, []),
    }


def parse_occurrence_block(
    *,
    entry_id: str,
    start_line_number: int,
    character_line: str,
    block_lines: list[str],
    inventory_lookup: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    joined = "\n".join(block_lines).strip()
    transliteration_lines = [
        line.strip()
        for line in block_lines[1:]
        if line.strip()
        and not line.strip().startswith("\\textit")
        and not BEGIN_END_RE.match(line.strip())
        and not ITEM_RE.match(line.strip())
    ]
    transliteration_latex = "\n".join(transliteration_lines).strip() or None
    semantic_token = None
    if transliteration_latex:
        match = TEXTSUP_RE.search(transliteration_latex)
        if match:
            semantic_token = match.group(1)

    mc_forms = []
    for line in block_lines:
        mc_forms.extend(inventory_tex.find_macro_arguments(line, "textit"))
    gsr_markers = []
    for line in block_lines:
        _, comment = inventory_tex.split_latex_comment(line)
        if comment:
            gsr_markers.extend(inventory_tex.GSR_RE.findall(comment))
    pinyins = []
    _, first_comment = inventory_tex.split_latex_comment(character_line)
    if first_comment:
        pinyins.extend(inventory_tex.PINYIN_RE.findall(first_comment))

    characters = CHINESE_CHAR_RE.findall(character_line)
    for image_name in inventory_tex.find_macro_arguments(character_line, "includegraphics", has_optional_arg=True):
        match = IMAGE_CODEPOINT_RE.search(image_name)
        if match:
            try:
                characters.append(chr(int(match.group(1), 16)))
            except Exception:
                pass
    characters = dedupe_preserve(characters)
    occurrences = []
    for character in characters:
        occurrences.append(
            {
                "character": character,
                "entry_id": entry_id,
                "source_line_number": start_line_number,
                "character_line_raw": character_line,
                "raw_block": joined,
                "transliteration_latex": transliteration_latex,
                "semantic_assignment": parse_semantic_token(semantic_token, inventory_lookup),
                "mc_forms": dedupe_preserve(mc_forms),
                "gsr_markers": dedupe_preserve(gsr_markers),
                "pinyins": dedupe_preserve(pinyins),
            }
        )
    return occurrences


def build_inventory_lookup(semantic_inventory: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    lookup: dict[str, list[dict[str, Any]]] = {}
    for item in iter_semantic_inventory_items(semantic_inventory):
        abbreviation = item.get("abbreviation")
        if not abbreviation:
            continue
        lookup.setdefault(abbreviation, []).append(
            {
                "graph_raw": item.get("graph_raw"),
                "label_token": item.get("label_token"),
                "start_line": item.get("start_line"),
                "source": item.get("source"),
            }
        )
    return lookup


def build_inventory_graph_lookup(semantic_inventory: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    lookup: dict[str, list[dict[str, Any]]] = {}
    for item in iter_semantic_inventory_items(semantic_inventory):
        graph_raw = item.get("graph_raw")
        if not graph_raw:
            continue
        lookup.setdefault(normalize_component_graph(graph_raw), []).append(
            {
                "graph_raw": graph_raw,
                "label_token": item.get("label_token"),
                "abbreviation": item.get("abbreviation"),
                "start_line": item.get("start_line"),
                "source": item.get("source"),
            }
        )
    return lookup


def load_csv_records(path: Path) -> list[dict[str, Any]]:
    import pandas as pd

    frame = pd.read_csv(path, dtype=object).where(lambda table: table.notna(), None)
    return frame.to_dict("records")


def normalize_component_graph(component: str) -> str:
    if not component:
        return component
    match = SYMBOL_GRAPH_RE.fullmatch(component)
    if match:
        try:
            component = chr(int(match.group(1), 16))
        except ValueError:
            pass
    return COMPONENT_ALIASES.get(component, component)


def auto_semantic_component_is_blocked(component: str | None) -> bool:
    normalized = normalize_component_graph(component)
    return normalized in NONPRODUCTIVE_STROKE_SEMANTIC_COMPONENTS


def split_gsr_base(value: str | None) -> tuple[int, str] | None:
    if not value:
        return None
    match = GSR_BASE_RE.match(str(value).strip())
    if not match:
        return None
    return int(match.group(1)), (match.group(2) or "").lower()


def load_ids_map(path: Path) -> dict[str, str]:
    ids_map: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        character = parts[1]
        ids = IDS_NOTE_RE.sub("", parts[2]).strip()
        ids_map[character] = ids
    return ids_map


def parse_ids_expression(ids: str, index: int = 0):
    token = ids[index]
    if token in BINARY_IDS:
        left, next_index = parse_ids_expression(ids, index + 1)
        right, final_index = parse_ids_expression(ids, next_index)
        return {"op": token, "children": [left, right]}, final_index
    if token in TRINARY_IDS:
        first, index1 = parse_ids_expression(ids, index + 1)
        second, index2 = parse_ids_expression(ids, index1)
        third, final_index = parse_ids_expression(ids, index2)
        return {"op": token, "children": [first, second, third]}, final_index
    if token == "&":
        end = ids.index(";", index)
        return ids[index : end + 1], end + 1
    return token, index + 1


def resolve_semantic_from_ids(
    *,
    character: str,
    phonetic_component: str | None,
    ids_map: dict[str, str],
    graph_lookup: dict[str, list[dict[str, Any]]],
) -> dict[str, Any] | None:
    if not phonetic_component:
        return None
    ids = ids_map.get(character)
    if not ids:
        return None
    try:
        tree, _ = parse_ids_expression(ids)
    except Exception:
        return None
    if not isinstance(tree, dict):
        return None
    children = tree["children"]
    if len(children) < 2:
        return None

    phonetic_norm = normalize_component_graph(phonetic_component)
    operator = tree["op"]

    def subtree_contains(node: Any, component: str, visited: set[str] | None = None) -> bool:
        visited = visited or set()
        if isinstance(node, str):
            normalized = normalize_component_graph(node)
            if normalized == component:
                return True
            if node in visited:
                return False
            nested_ids = ids_map.get(node)
            if nested_ids:
                try:
                    nested_tree, _ = parse_ids_expression(nested_ids)
                    if isinstance(nested_tree, dict):
                        visited.add(node)
                        return subtree_contains(nested_tree, component, visited)
                except Exception:
                    return False
            return False
        return any(subtree_contains(child, component, visited.copy()) for child in node.get("children", []))

    def subtree_head(node: Any) -> str | None:
        if isinstance(node, str):
            return normalize_component_graph(node)
        if node.get("children"):
            first_child = node["children"][0]
            if isinstance(first_child, str):
                return normalize_component_graph(first_child)
        return None

    matches = [subtree_contains(child, phonetic_norm) for child in children]
    if sum(1 for matched in matches if matched) != 1:
        return None
    phonetic_index = matches.index(True)

    semantic_candidates: list[tuple[int, str]] = []
    preferred_semantic_candidates: list[tuple[int, str]] = []
    for index, child in enumerate(children):
        if index == phonetic_index:
            continue
        head = subtree_head(child)
        if not head:
            continue
        semantic_candidates.append((index, head))
        if graph_lookup.get(head):
            preferred_semantic_candidates.append((index, head))

    chosen_candidates = preferred_semantic_candidates or semantic_candidates
    if len(chosen_candidates) != 1:
        return None
    semantic_index, semantic_component = chosen_candidates[0]

    position = None
    if operator in {"⿰", "⿲"}:
        position = "prefix-dot" if semantic_index < phonetic_index else "suffix-dot"
    elif operator in {"⿱", "⿳"}:
        position = "prefix-colon" if semantic_index < phonetic_index else "suffix-colon"
    elif operator in {"⿸", "⿷", "⿺", "⿹"}:
        position = "prefix-dot" if semantic_index < phonetic_index else "suffix-dot"
    elif operator in {"⿴", "⿵", "⿶"}:
        position = "prefix-colon" if semantic_index < phonetic_index else "suffix-colon"

    if semantic_component is None or position is None:
        return None
    if auto_semantic_component_is_blocked(semantic_component):
        return None

    inventory_matches = graph_lookup.get(semantic_component, [])
    resolved_abbreviation = inventory_matches[0].get("abbreviation") if inventory_matches else semantic_component

    return {
        "source": "ids_top_level" if inventory_matches else "ids_component_literal_fallback",
        "character": character,
        "ids": ids,
        "phonetic_component": phonetic_component,
        "semantic_component": semantic_component,
        "position": position,
        "abbreviation": resolved_abbreviation,
        "inventory_matches": inventory_matches,
    }


def resolve_semantic_from_wiktionary_template(
    *,
    character: str,
    han_compound: dict[str, Any],
    ids_map: dict[str, str],
    graph_lookup: dict[str, list[dict[str, Any]]],
) -> dict[str, Any] | None:
    named_args = han_compound.get("named_args") or {}
    raw_positional = list(han_compound.get("positional_components_raw") or han_compound.get("positional_components") or [])
    positional: list[str] = []
    replacement_map: dict[str, str] = {}
    for index, raw_component in enumerate(raw_positional, start=1):
        alt_graph = named_args.get(f"alt{index}")
        normalized_raw = normalize_component_graph(raw_component)
        if alt_graph and not graph_lookup.get(normalized_raw):
            positional.append(alt_graph)
            replacement_map[raw_component] = alt_graph
        else:
            positional.append(raw_component)

    semantic_components: list[str] = []
    phonetic_components: list[str] = []
    for index, component in enumerate(positional, start=1):
        role = named_args.get(f"c{index}")
        if not normalize_component_graph(component):
            continue
        if role == "s":
            semantic_components.append(component)
        elif role == "p":
            phonetic_components.append(component)
    if not semantic_components:
        semantic_components = [
            replacement_map.get(component, component)
            for component in (han_compound.get("semantic_components") or [])
            if normalize_component_graph(replacement_map.get(component, component))
        ]
    if not phonetic_components:
        phonetic_components = [
            replacement_map.get(component, component)
            for component in (han_compound.get("phonetic_components") or [])
            if normalize_component_graph(replacement_map.get(component, component))
        ]
    if not semantic_components and len(phonetic_components) == 1 and len(positional) == 2:
        other = [
            component
            for component in positional
            if normalize_component_graph(component)
            and normalize_component_graph(component)
            != normalize_component_graph(phonetic_components[0])
        ]
        if len(other) == 1:
            semantic_components = [other[0]]
    if not phonetic_components and len(semantic_components) == 1 and len(positional) == 2:
        other = [
            component
            for component in positional
            if normalize_component_graph(component)
            and normalize_component_graph(component)
            != normalize_component_graph(semantic_components[0])
        ]
        if len(other) == 1:
            phonetic_components = [other[0]]
    if len(semantic_components) != 1 or len(phonetic_components) != 1:
        return None

    semantic_component = normalize_component_graph(semantic_components[0])
    phonetic_component = normalize_component_graph(phonetic_components[0])
    if not semantic_component or not phonetic_component:
        return None
    if auto_semantic_component_is_blocked(semantic_component):
        return None
    semantic_index = None
    phonetic_index = None
    for index, component in enumerate(positional):
        normalized = normalize_component_graph(component)
        if semantic_index is None and normalized == semantic_component:
            semantic_index = index
        if phonetic_index is None and normalized == phonetic_component:
            phonetic_index = index

    ids = ids_map.get(character)
    operator = None
    if ids:
        try:
            tree, _ = parse_ids_expression(ids)
            if isinstance(tree, dict):
                operator = tree["op"]
        except Exception:
            operator = None

    position = None
    if semantic_index is not None and phonetic_index is not None and operator:
        if operator == "⿰":
            position = "prefix-dot" if semantic_index < phonetic_index else "suffix-dot"
        elif operator == "⿱":
            position = "prefix-colon" if semantic_index < phonetic_index else "suffix-colon"
        elif operator == "⿲":
            position = "prefix-dot" if semantic_index < phonetic_index else "suffix-dot"
        elif operator == "⿳":
            position = "prefix-colon" if semantic_index < phonetic_index else "suffix-colon"
        elif operator in {"⿸", "⿷", "⿺", "⿹"}:
            position = "prefix-dot" if semantic_index < phonetic_index else "suffix-dot"
        elif operator in {"⿴", "⿵", "⿶"}:
            position = "prefix-colon" if semantic_index < phonetic_index else "suffix-colon"

    if position is None and semantic_index is not None and phonetic_index is not None:
        if named_args.get("c1") == "s" and named_args.get("c2") == "p":
            position = "prefix-dot" if semantic_index < phonetic_index else "suffix-dot"
        elif named_args.get("c1") == "p" and named_args.get("c2") == "s":
            position = "suffix-dot" if semantic_index > phonetic_index else "prefix-dot"

    inventory_matches = graph_lookup.get(semantic_component, [])
    abbreviation = (
        (inventory_matches[0].get("abbreviation") if inventory_matches else None)
        or semantic_component
    )
    if not position:
        return None

    return {
        "source": "wiktionary_han_compound" if inventory_matches else "wiktionary_component_literal_fallback",
        "character": character,
        "semantic_component": semantic_component,
        "phonetic_component": phonetic_component,
        "position": position,
        "abbreviation": abbreviation,
        "inventory_matches": inventory_matches,
        "template_raw": han_compound.get("template_raw"),
    }


def load_wiktionary_wikitext_from_cache(character: str) -> str | None:
    cache_path = WIKTIONARY_CACHE_DIR / f"{ord(character):05X}.json"
    if not cache_path.exists():
        return None
    payload = json.loads(cache_path.read_text(encoding="utf-8"))
    return payload.get("wikitext")


def load_semantic_inventory(
    inventory_path: Path,
    source_path: Path | None = None,
    report_path: Path | None = None,
) -> dict[str, Any]:
    if source_path is not None and inventory_path == Path(DEFAULT_SEMANTIC_INVENTORY):
        inventory = extract_semantic_components.build_inventory(
            source_path.read_text(encoding="utf-8"),
            str(source_path),
        )
        extract_semantic_components.write_outputs(
            inventory,
            inventory_path,
            report_path or Path(DEFAULT_SEMANTIC_INVENTORY_REPORT),
        )
        return inventory
    return json.loads(inventory_path.read_text(encoding="utf-8"))


def resolve_historical_wiktionary_note(
    character: str,
    ids_map: dict[str, str],
    graph_lookup: dict[str, list[dict[str, Any]]],
) -> dict[str, Any] | None:
    wikitext = load_wiktionary_wikitext_from_cache(character)
    if not wikitext:
        return None

    if character == "禽" and "{{zh-l|*𠦒}}" in wikitext and "phonetic component {{och-l|今}} was added" in wikitext:
        semantic_component = normalize_component_graph("𠦒")
        inventory_matches = graph_lookup.get(semantic_component, [])
        abbreviation = inventory_matches[0].get("abbreviation") if inventory_matches else semantic_component
        return {
            "source": "wiktionary_historical_stage",
            "character": character,
            "semantic_component": semantic_component,
            "phonetic_component": "今",
            "position": "suffix-colon",
            "abbreviation": abbreviation,
            "inventory_matches": inventory_matches,
        }
    return None


def resolve_semantic_from_packet_family(
    *,
    character: str,
    ids_map: dict[str, str],
    graph_lookup: dict[str, list[dict[str, Any]]],
    packet_family: set[str],
) -> dict[str, Any] | None:
    ids = ids_map.get(character)
    if not ids:
        return None
    try:
        tree, _ = parse_ids_expression(ids)
    except Exception:
        return None
    if not isinstance(tree, dict) or len(tree.get("children", [])) < 2:
        return None

    def subtree_has_packet_component(node: Any) -> bool:
        if isinstance(node, str):
            normalized = normalize_component_graph(node)
            if normalized in packet_family:
                return True
            nested_ids = ids_map.get(node)
            if nested_ids:
                try:
                    nested_tree, _ = parse_ids_expression(nested_ids)
                    if isinstance(nested_tree, dict):
                        return subtree_has_packet_component(nested_tree)
                except Exception:
                    return False
            return False
        return any(subtree_has_packet_component(child) for child in node.get("children", []))

    def subtree_head(node: Any) -> str | None:
        preferred: list[str] = []
        fallback: list[str] = []

        def walk(value: Any) -> None:
            if isinstance(value, str):
                normalized = normalize_component_graph(value)
                if graph_lookup.get(normalized):
                    preferred.append(normalized)
                fallback.append(normalized)
                return
            for child in value.get("children", []):
                walk(child)

        walk(node)
        if preferred:
            return preferred[0]
        return fallback[0] if fallback else None

    children = tree["children"]
    matches = [subtree_has_packet_component(child) for child in children]
    if sum(1 for matched in matches if matched) != 1:
        return None
    phonetic_index = matches.index(True)

    semantic_candidates: list[tuple[int, str]] = []
    preferred_semantic_candidates: list[tuple[int, str]] = []
    for index, child in enumerate(children):
        if index == phonetic_index:
            continue
        head = subtree_head(child)
        if not head:
            continue
        semantic_candidates.append((index, head))
        if graph_lookup.get(head):
            preferred_semantic_candidates.append((index, head))

    chosen_candidates = preferred_semantic_candidates or semantic_candidates
    if len(chosen_candidates) != 1:
        return None
    semantic_index, semantic_component = chosen_candidates[0]
    if auto_semantic_component_is_blocked(semantic_component):
        return None
    inventory_matches = graph_lookup.get(semantic_component, [])
    abbreviation = inventory_matches[0].get("abbreviation") if inventory_matches else semantic_component

    operator = tree["op"]
    if operator in {"⿰", "⿲"}:
        position = "prefix-dot" if semantic_index < phonetic_index else "suffix-dot"
    elif operator in {"⿱", "⿳"}:
        position = "prefix-colon" if semantic_index < phonetic_index else "suffix-colon"
    elif operator in {"⿸", "⿷", "⿺", "⿹"}:
        position = "prefix-dot" if semantic_index < phonetic_index else "suffix-dot"
    elif operator in {"⿴", "⿵", "⿶"}:
        position = "prefix-colon" if semantic_index < phonetic_index else "suffix-colon"
    else:
        return None

    return {
        "source": "packet_family_ids" if inventory_matches else "packet_family_component_literal_fallback",
        "character": character,
        "ids": ids,
        "semantic_component": semantic_component,
        "position": position,
        "abbreviation": abbreviation,
        "inventory_matches": inventory_matches,
    }


def collect_ids_component_family(
    character: str,
    ids_map: dict[str, str],
) -> set[str]:
    normalized = normalize_component_graph(character)
    family = {normalized}
    ids = ids_map.get(character)
    if not ids:
        return family
    try:
        tree, _ = parse_ids_expression(ids)
    except Exception:
        return family

    def walk(node: Any) -> None:
        if isinstance(node, str):
            child_normalized = normalize_component_graph(node)
            family.add(child_normalized)
            return
        for child in node.get("children", []):
            walk(child)

    if isinstance(tree, dict):
        walk(tree)
    return family


def collect_direct_ids_components(character: str, ids_map: dict[str, str]) -> set[str]:
    ids = ids_map.get(character)
    if not ids:
        return {normalize_component_graph(character)}
    try:
        tree, _ = parse_ids_expression(ids)
    except Exception:
        return {normalize_component_graph(character)}

    components: set[str] = set()

    def walk(node: Any) -> None:
        if isinstance(node, str):
            components.add(normalize_component_graph(node))
            return
        for child in node.get("children", []):
            walk(child)

    if isinstance(tree, dict):
        walk(tree)
    return components or {normalize_component_graph(character)}


def resolve_semantic_from_parent_ids(
    *,
    character: str,
    parent_character: str,
    ids_map: dict[str, str],
    graph_lookup: dict[str, list[dict[str, Any]]],
) -> dict[str, Any] | None:
    ids = ids_map.get(character)
    if not ids:
        return None
    try:
        tree, _ = parse_ids_expression(ids)
    except Exception:
        return None
    if not isinstance(tree, dict) or len(tree.get("children", [])) != 2:
        return None

    parent_family = collect_ids_component_family(parent_character, ids_map)

    def subtree_matches_parent(node: Any) -> bool:
        if isinstance(node, str):
            normalized = normalize_component_graph(node)
            return normalized in parent_family
        return any(subtree_matches_parent(child) for child in node.get("children", []))

    def subtree_head(node: Any) -> str | None:
        preferred: list[str] = []
        fallback: list[str] = []

        def walk(value: Any) -> None:
            if isinstance(value, str):
                normalized = normalize_component_graph(value)
                if graph_lookup.get(normalized):
                    preferred.append(normalized)
                fallback.append(normalized)
                return
            for child in value.get("children", []):
                walk(child)

        walk(node)
        if preferred:
            return preferred[0]
        return fallback[0] if fallback else None

    left = tree["children"][0]
    right = tree["children"][1]
    left_match = subtree_matches_parent(left)
    right_match = subtree_matches_parent(right)
    if left_match == right_match:
        return None

    semantic_component = subtree_head(right if left_match else left)
    if auto_semantic_component_is_blocked(semantic_component):
        return None
    inventory_matches = graph_lookup.get(semantic_component, [])
    abbreviation = inventory_matches[0].get("abbreviation") if inventory_matches else semantic_component
    operator = tree["op"]
    if operator == "⿰":
        position = "suffix-dot" if left_match else "prefix-dot"
    elif operator == "⿱":
        position = "suffix-colon" if left_match else "prefix-colon"
    elif operator in {"⿸", "⿷", "⿺", "⿹"}:
        position = "suffix-dot" if left_match else "prefix-dot"
    elif operator in {"⿴", "⿵", "⿶"}:
        position = "suffix-colon" if left_match else "prefix-colon"
    else:
        return None

    return {
        "source": "parent_ids_semantic" if inventory_matches else "parent_ids_component_literal_fallback",
        "character": character,
        "ids": ids,
        "semantic_component": semantic_component,
        "position": position,
        "abbreviation": abbreviation,
        "inventory_matches": inventory_matches,
        "phonetic_component": parent_character,
    }


def infer_parent_from_ids_family(
    *,
    character: str,
    candidate_characters: set[str],
    ids_map: dict[str, str],
    graph_lookup: dict[str, list[dict[str, Any]]],
    candidate_map: dict[str, dict[str, Any]],
) -> tuple[str | None, dict[str, Any] | None]:
    ids = ids_map.get(character) or ""
    character_components = collect_direct_ids_components(character, ids_map)
    target_candidate = candidate_map.get(character) or {}
    explicit_hints = hierarchy_utils.iter_phonetic_hints(target_candidate)
    ordered_candidates = sorted(
        (candidate for candidate in candidate_characters if candidate != character),
        key=lambda candidate: (candidate not in ids, candidate),
    )
    for parent_character in ordered_candidates:
        if parent_character not in ids and explicit_hints:
            continue
        parent_candidate = candidate_map.get(parent_character) or {}
        parent_semantic = normalize_component_graph(
            (parent_candidate.get("semantic_assignment") or {}).get("semantic_component")
        )
        direct_parent_family = collect_ids_component_family(parent_character, ids_map)
        if parent_semantic:
            direct_parent_family = direct_parent_family - {parent_semantic}
        if not (character_components & direct_parent_family):
            continue
        semantic_candidate = resolve_semantic_from_parent_ids(
            character=character,
            parent_character=parent_character,
            ids_map=ids_map,
            graph_lookup=graph_lookup,
        )
        if semantic_candidate is not None:
            return parent_character, semantic_candidate
    return None, None


def find_candidate_parent_cycles(entry: dict[str, Any]) -> list[list[str]]:
    parent_map: dict[str, str] = {}
    for candidate in entry.get("proposed_additions", []):
        assignment = candidate.get("hierarchy_assignment") or {}
        if assignment.get("status") != "assigned-to-candidate-node":
            continue
        parent_character = assignment.get("parent_character")
        if parent_character and parent_character != candidate["character"]:
            parent_map[candidate["character"]] = parent_character

    cycles: list[list[str]] = []
    visited: set[str] = set()
    for start in parent_map:
        if start in visited:
            continue
        path: list[str] = []
        path_index: dict[str, int] = {}
        current = start
        while current in parent_map and current not in path_index and current not in visited:
            path_index[current] = len(path)
            path.append(current)
            current = parent_map[current]
        visited.update(path)
        if current in path_index:
            cycles.append(path[path_index[current] :])
    return cycles


def repair_candidate_parent_cycles(entry: dict[str, Any], top_level_head: str | None) -> None:
    candidate_map = {candidate["character"]: candidate for candidate in entry.get("proposed_additions", [])}
    for cycle in find_candidate_parent_cycles(entry):
        for character in cycle:
            if top_level_head and character != top_level_head:
                candidate_map[character]["hierarchy_assignment"] = {
                    "status": "assigned-to-top-level",
                    "parent_character": top_level_head,
                    "parent_display_line": None,
                    "parent_rhs_snippet": None,
                    "parent_kind": "top_level",
                    "source": "cycle_repair_top_level_fallback",
                    "phonetic_hint": top_level_head,
                }
            else:
                candidate_map[character]["hierarchy_assignment"] = None


def merge_graph_lookups(*lookups: dict[str, list[dict[str, Any]]]) -> dict[str, list[dict[str, Any]]]:
    merged: dict[str, list[dict[str, Any]]] = {}
    for lookup in lookups:
        for graph, values in lookup.items():
            merged.setdefault(graph, [])
            merged[graph].extend(values)
    return merged


def build_learned_graph_lookup(
    evidence: dict[str, list[dict[str, Any]]],
    shengfu_rows: list[dict[str, Any]],
    ids_map: dict[str, str],
) -> dict[str, list[dict[str, Any]]]:
    shengfu_by_character: dict[str, list[dict[str, Any]]] = {}
    for row in shengfu_rows:
        character = row.get("normalized_character")
        if not character:
            continue
        shengfu_by_character.setdefault(character, []).append(row)

    component_counts: dict[str, dict[str, int]] = {}
    for character, occurrences in evidence.items():
        shengfu_char_rows = shengfu_by_character.get(character, [])
        if not shengfu_char_rows:
            continue
        phonetic_component = shengfu_char_rows[0].get("normalized_phonetic_component")
        if not phonetic_component:
            continue
        resolved = resolve_semantic_from_ids(
            character=character,
            phonetic_component=phonetic_component,
            ids_map=ids_map,
            graph_lookup={},
        )
        if not resolved or not resolved.get("semantic_component"):
            continue
        semantic_component = resolved["semantic_component"]
        for occurrence in occurrences:
            semantic_assignment = occurrence.get("semantic_assignment")
            if not semantic_assignment or not semantic_assignment.get("abbreviation"):
                continue
            abbreviation = semantic_assignment["abbreviation"]
            component_counts.setdefault(semantic_component, {})
            component_counts[semantic_component][abbreviation] = (
                component_counts[semantic_component].get(abbreviation, 0) + 1
            )

    learned_lookup: dict[str, list[dict[str, Any]]] = {}
    for graph, counts in component_counts.items():
        sorted_counts = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
        if not sorted_counts:
            continue
        abbreviation, count = sorted_counts[0]
        if len(sorted_counts) > 1 and count <= sorted_counts[1][1]:
            continue
        learned_lookup[graph] = [
            {
                "graph_raw": graph,
                "label_token": abbreviation,
                "abbreviation": abbreviation,
                "learned": True,
                "evidence_count": count,
            }
        ]
    return learned_lookup


def build_tex_character_evidence(
    tex_entries: list[dict[str, Any]],
    semantic_inventory: dict[str, Any],
) -> dict[str, list[dict[str, Any]]]:
    inventory_lookup = build_inventory_lookup(semantic_inventory)
    evidence: dict[str, list[dict[str, Any]]] = {}

    for entry in tex_entries:
        head_root = extract_series_root_latex(entry["raw_block"])
        for head_character in entry.get("head", {}).get("characters", []):
            evidence.setdefault(head_character, []).append(
                {
                    "character": head_character,
                    "entry_id": entry["id"],
                    "source_line_number": entry["start_line"],
                    "character_line_raw": entry["paragraph_line_raw"],
                    "raw_block": entry["raw_block"],
                    "transliteration_latex": head_root,
                    "semantic_assignment": None,
                    "mc_forms": entry.get("mc_forms", []),
                    "gsr_markers": entry.get("gsr_markers", []),
                    "pinyins": entry.get("commented_pinyin", []),
                    "is_head_occurrence": True,
                }
            )

        lines = entry["raw_block"].splitlines()
        i = 0
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            if not is_character_line(stripped):
                i += 1
                continue

            block_lines = [line]
            j = i + 1
            while j < len(lines):
                next_line = lines[j]
                next_stripped = next_line.strip()
                if is_character_line(next_stripped):
                    break
                if PARAGRAPH_RE.match(next_stripped):
                    break
                block_lines.append(next_line)
                j += 1

            occurrences = parse_occurrence_block(
                entry_id=entry["id"],
                start_line_number=entry["start_line"] + i,
                character_line=line,
                block_lines=block_lines,
                inventory_lookup=inventory_lookup,
            )
            for occurrence in occurrences:
                evidence.setdefault(occurrence["character"], []).append(occurrence)
            i = j

    return evidence


def build_tex_entry_index(tex_entries: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {
        entry["id"]: entry
        for entry in tex_entries
        if entry.get("id")
    }


def refresh_curated_tex_entry_from_current_tex(
    entry: dict[str, Any],
    tex_entry_index: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    current_tex_entry = tex_entry_index.get(entry.get("id"))
    if current_tex_entry is None:
        return entry
    entry["tex_entry"] = current_tex_entry
    entry["entry_hierarchy"] = {
        "top_level_head": hierarchy_utils.extract_head_character(current_tex_entry.get("head")),
        "nodes": hierarchy_utils.extract_hierarchy_nodes(current_tex_entry["raw_block"]),
    }
    return entry


def canonicalize_semantic_assignment_from_inventory(
    candidate: dict[str, Any],
    graph_lookup: dict[str, list[dict[str, Any]]],
) -> bool:
    semantic_assignment = candidate.get("semantic_assignment") or {}
    raw_semantic_component = semantic_assignment.get("semantic_component")
    semantic_component = normalize_component_graph(raw_semantic_component)
    if not semantic_component:
        return False
    component_changed = raw_semantic_component != semantic_component
    semantic_assignment["semantic_component"] = semantic_component
    inventory_matches = graph_lookup.get(semantic_component, [])
    if not inventory_matches:
        return False
    canonical_abbreviation = inventory_matches[0].get("abbreviation")
    if not canonical_abbreviation:
        return False
    if semantic_assignment.get("abbreviation") == canonical_abbreviation:
        semantic_assignment["inventory_matches"] = inventory_matches
        candidate["semantic_assignment"] = semantic_assignment
        return component_changed
    semantic_assignment["abbreviation"] = canonical_abbreviation
    semantic_assignment["inventory_matches"] = inventory_matches
    candidate["semantic_assignment"] = semantic_assignment
    candidate["transliteration_latex"] = None
    candidate["render_latex"] = None
    return True


def semantic_abbreviation_is_latin(abbreviation: str | None) -> bool:
    return bool(abbreviation) and bool(LATIN_ABBREVIATION_RE.fullmatch(abbreviation))


def unique_non_null(values: list[Any]) -> list[Any]:
    result: list[Any] = []
    seen: set[str] = set()
    for value in values:
        if value in (None, "", []):
            continue
        key = json.dumps(value, ensure_ascii=False, sort_keys=True)
        if key not in seen:
            seen.add(key)
            result.append(value)
    return result


def normalize_transliteration_latex(value: str | None) -> str | None:
    if not value:
        return None
    lines = []
    for raw_line in value.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("%"):
            continue
        lines.append(stripped)
    normalized = "\n".join(lines) if lines else None
    return normalize_superscript_relation_punctuation(normalized)


def normalize_superscript_relation_punctuation(value: str | None) -> str | None:
    if not value:
        return value

    def replace(match: re.Match[str]) -> str:
        content = match.group(2).replace(":", SUPERSCRIPT_RELATION_COLON)
        return match.group(1) + content + match.group(3)

    return TEXTSUP_CONTENT_RE.sub(replace, value)


def strip_visible_mc_warning(render_latex: str | None) -> str | None:
    if not render_latex:
        return None
    lines = [
        line.rstrip()
        for line in render_latex.splitlines()
        if line.strip() and "[MC disagreement among imported sources]" not in line
    ]
    return normalize_superscript_relation_punctuation("\n".join(lines) if lines else None)


def apply_research_backed_semantic(
    candidate: dict[str, Any],
    graph_lookup: dict[str, list[dict[str, Any]]],
) -> dict[str, Any] | None:
    override = RESEARCH_BACKED_SEMANTICS.get(candidate["character"])
    if override is None:
        return None
    semantic_component = normalize_component_graph(override["semantic_component"])
    inventory_matches = graph_lookup.get(semantic_component, [])
    abbreviation = inventory_matches[0].get("abbreviation") if inventory_matches else semantic_component
    return {
        "token": None,
        "abbreviation": abbreviation,
        "position": override["position"],
        "inventory_matches": inventory_matches,
        "source": override["source"],
        "semantic_component": semantic_component,
        "research_note": override["note"],
    }


def apply_approved_semantic_override(
    candidate: dict[str, Any],
    graph_lookup: dict[str, list[dict[str, Any]]],
) -> dict[str, Any] | None:
    override = APPROVED_SEMANTIC_OVERRIDES.get(candidate["character"])
    if override is None:
        return None

    semantic_component = normalize_component_graph(override.get("semantic_component"))
    inventory_matches = graph_lookup.get(semantic_component, []) if semantic_component else []
    abbreviation = override.get("abbreviation")
    if abbreviation is None and inventory_matches:
        abbreviation = inventory_matches[0].get("abbreviation")

    return {
        "token": None,
        "abbreviation": abbreviation,
        "position": override["position"],
        "inventory_matches": inventory_matches,
        "source": override["source"],
        "semantic_component": semantic_component,
        "research_note": override["note"],
    }


def disambiguate_occurrences(candidate: dict[str, Any], matches: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if len(matches) <= 1:
        return matches
    candidate_gsr = {
        row["gsr"] for row in candidate.get("mand2mc_rows", []) if row.get("gsr")
    } | {
        row["gsr"] for row in candidate.get("bs_gsr_rows", []) if row.get("gsr")
    }
    if candidate_gsr:
        exact = [match for match in matches if set(match.get("gsr_markers", [])) & candidate_gsr]
        if exact:
            return exact
        no_gsr = [match for match in matches if not match.get("gsr_markers")]
        mismatched = [
            match for match in matches if match.get("gsr_markers") and not (set(match.get("gsr_markers", [])) & candidate_gsr)
        ]
        if no_gsr and mismatched:
            return no_gsr

    candidate_mc = {
        row["mc_nwh"] for row in candidate.get("mand2mc_rows", []) if row.get("mc_nwh")
    } | {
        row["mc_bs"] for row in candidate.get("bs_gsr_rows", []) if row.get("mc_bs")
    }
    if candidate_mc:
        mc_matches = [match for match in matches if set(match.get("mc_forms", [])) & candidate_mc]
        if mc_matches:
            return mc_matches

    candidate_pinyin = {
        row["pinyin"] for row in candidate.get("mand2mc_rows", []) if row.get("pinyin")
    } | {
        row["pinyin"] for row in candidate.get("bs_gsr_rows", []) if row.get("pinyin")
    }
    if candidate_pinyin:
        pinyin_matches = [match for match in matches if set(match.get("pinyins", [])) & candidate_pinyin]
        if pinyin_matches:
            return pinyin_matches

    return matches


def maybe_mark_base_graph(candidate: dict[str, Any], ids_map: dict[str, str]) -> dict[str, Any] | None:
    if any(match.get("is_head_occurrence") for match in candidate.get("tex_occurrence_candidates", [])):
        return {
            "token": None,
            "abbreviation": None,
            "position": "none",
            "inventory_matches": [],
            "source": "existing_tex_head",
            "semantic_component": None,
        }

    for row in candidate.get("shengfu_character_rows", []):
        if normalize_component_graph(row.get("phonetic_component", "")) == normalize_component_graph(candidate["character"]):
            return {
                "token": None,
                "abbreviation": None,
                "position": "none",
                "inventory_matches": [],
                "source": "self_phonetic_base",
                "semantic_component": None,
            }

    ids = ids_map.get(candidate["character"])
    if ids and len(ids) == 1 and ids == candidate["character"]:
        return {
            "token": None,
            "abbreviation": None,
            "position": "none",
            "inventory_matches": [],
            "source": "simple_graph",
            "semantic_component": None,
        }
    return None


def maybe_mark_series_head(entry: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any] | None:
    if entry.get("packet_kind") != "missing_series":
        return None
    header_tokens = {
        int(token)
        for token in entry.get("schuessler", {}).get("k_tokens", [])
        if str(token).isdigit()
    }
    if not header_tokens:
        return None
    for row in candidate.get("mand2mc_rows", []) + candidate.get("bs_gsr_rows", []):
        parsed = split_gsr_base(row.get("gsr"))
        if parsed is None:
            continue
        digits, suffix = parsed
        if digits in header_tokens and suffix in {"", "a"}:
            return {
                "token": None,
                "abbreviation": None,
                "position": "none",
                "inventory_matches": [],
                "source": "schuessler_series_head",
                "semantic_component": None,
            }
    return None


def extract_series_root_latex(raw_block: str) -> str | None:
    for line in raw_block.splitlines()[1:]:
        stripped = line.strip()
        if not stripped.startswith("{\\large") and not stripped.startswith("{\\Large"):
            continue
        try:
            outer_content, _ = inventory_tex.parse_braced(stripped, 0)
        except Exception:
            continue
        if not (outer_content.startswith(r"\large") or outer_content.startswith(r"\Large")):
            continue
        brace_index = outer_content.find("{")
        if brace_index == -1:
            continue
        try:
            root, _ = inventory_tex.parse_braced(outer_content, brace_index)
            return root
        except Exception:
            continue
    return None


def compose_transliteration_from_root(root: str, semantic_assignment: dict[str, Any]) -> str | None:
    abbreviation = semantic_assignment.get("abbreviation")
    semantic_component = semantic_assignment.get("semantic_component")
    position = semantic_assignment.get("position")

    def format_semantic_marker(value: str | None) -> str | None:
        if not value:
            return None
        if len(value) == 1:
            image_path = SEMANTIC_GLYPH_IMAGE_DIR / f"U+{ord(value):05X}.png"
            if image_path.exists():
                return rf"\raisebox{{0.1ex}}{{\includegraphics[height=1.6ex]{{{image_path.name}}}}}"
        return value

    display_abbreviation = format_semantic_marker(abbreviation)
    if display_abbreviation is None and semantic_component:
        display_abbreviation = format_semantic_marker(semantic_component)
    if not display_abbreviation or not position:
        return None
    if position == "prefix-dot":
        return rf"{{\large{{\textsuperscript{{{display_abbreviation}·}}{root}}}}},"
    if position == "prefix-colon":
        return rf"{{\large{{\textsuperscript{{{display_abbreviation}{SUPERSCRIPT_RELATION_COLON}}}{root}}}}},"
    if position == "suffix-dot":
        return rf"{{\large{{{root}\textsuperscript{{·{display_abbreviation}}}}}}},"
    if position == "suffix-colon":
        return rf"{{\large{{{root}\textsuperscript{{{SUPERSCRIPT_RELATION_COLON}{display_abbreviation}}}}}}},"
    return None


def derive_missing_series_transliteration(entry: dict[str, Any], candidate: dict[str, Any]) -> str | None:
    resolved = entry.get("resolved_series_root") or {}
    resolved_root = resolved.get("display_root") or resolved.get("root")
    if not resolved_root:
        return candidate.get("transliteration_latex")
    semantic_assignment = candidate.get("semantic_assignment") or {}
    if semantic_assignment.get("position") == "none":
        return rf"{{\large{{{resolved_root}}}}},"
    return compose_transliteration_from_root(resolved_root, semantic_assignment)


def derive_transliteration_from_resolved_root(root: str | None, candidate: dict[str, Any]) -> str | None:
    if not root:
        return candidate.get("transliteration_latex")
    semantic_assignment = candidate.get("semantic_assignment") or {}
    if semantic_assignment.get("position") == "none":
        return rf"{{\large{{{root}}}}},"
    return compose_transliteration_from_root(root, semantic_assignment)


def resolve_missing_series_head_character(entry: dict[str, Any]) -> str | None:
    resolved = entry.get("resolved_series_root") or {}
    proposed_additions = entry.get("proposed_additions") or []
    resolved_character = resolved.get("character")
    if resolved.get("source") == "head_graph_supplement" and resolved_character:
        return resolved_character
    if proposed_additions:
        return proposed_additions[0]["character"]
    return resolved_character


def derive_candidate_oc_roots(candidate: dict[str, Any], *, mode: str) -> list[str]:
    roots: list[str] = []
    for row in candidate.get("bs_gsr_rows", []):
        root = resolve_series_roots.derive_oc_root(row.get("oc_bs"), mode=mode)
        if root:
            roots.append(root)
    for row in candidate.get("shengfu_character_rows", []):
        oc_syllable = row.get("oc_syllable")
        if oc_syllable:
            root = resolve_series_roots.derive_oc_root(f"*{oc_syllable}", mode=mode)
            if root:
                roots.append(root)
    return dedupe_preserve(roots)


def candidate_gsr_bases(candidate: dict[str, Any]) -> set[int]:
    bases: set[int] = set()
    for row in candidate.get("mand2mc_rows", []) + candidate.get("bs_gsr_rows", []):
        parts = resolve_series_roots.split_gsr(row.get("gsr"))
        if parts is not None:
            bases.add(parts[0])
    return bases


def entry_packet_gsr_bases(entry: dict[str, Any]) -> set[int]:
    return {
        parts[0]
        for token in entry.get("schuessler", {}).get("k_tokens", [])
        if (parts := resolve_series_roots.split_gsr(str(token).strip())) is not None
    }


def collect_subgroup_display_forms(
    candidate: dict[str, Any],
    candidate_children: dict[str, list[dict[str, Any]]],
    candidate_map: dict[str, dict[str, Any]],
) -> list[str]:
    relevant_candidates = [candidate] + [
        candidate_map[character]
        for character in hierarchy_utils.collect_descendant_characters(candidate["character"], candidate_children)
        if character in candidate_map
    ]
    return ab_division.collect_group_display_forms(relevant_candidates)


def resolve_generated_node_root(
    candidate: dict[str, Any],
    candidate_children: dict[str, list[dict[str, Any]]],
    candidate_map: dict[str, dict[str, Any]],
    parent_root: str | None,
    primary_packet_token: int | None,
    packet_tokens: set[int],
) -> dict[str, Any] | None:
    descendant_characters = hierarchy_utils.collect_descendant_characters(candidate["character"], candidate_children)
    relevant_candidates = [candidate] + [
        candidate_map[character]
        for character in descendant_characters
        if character in candidate_map
    ]
    bs_broad_roots_by_character: dict[str, list[str]] = {}
    bs_node_roots_by_character: dict[str, list[str]] = {}
    for item in relevant_candidates:
        broad_roots = dedupe_preserve(
            resolve_series_roots.derive_oc_root(row.get("oc_bs"), mode="broad")
            for row in item.get("bs_gsr_rows", [])
            if resolve_series_roots.derive_oc_root(row.get("oc_bs"), mode="broad")
        )
        node_roots = dedupe_preserve(
            resolve_series_roots.derive_oc_root(row.get("oc_bs"), mode="node")
            for row in item.get("bs_gsr_rows", [])
            if resolve_series_roots.derive_oc_root(row.get("oc_bs"), mode="node")
        )
        if broad_roots:
            bs_broad_roots_by_character[item["character"]] = broad_roots
        if node_roots:
            bs_node_roots_by_character[item["character"]] = node_roots

    all_bs_broad_roots = dedupe_preserve(
        root
        for roots in bs_broad_roots_by_character.values()
        for root in roots
        if root
    )
    all_bs_node_roots = dedupe_preserve(
        root
        for roots in bs_node_roots_by_character.values()
        for root in roots
        if root
    )

    resolved_root = None
    source = None
    bs_support_count = len(bs_broad_roots_by_character)
    if bs_support_count >= 2 and len(all_bs_node_roots) == 1:
        resolved_root = all_bs_node_roots[0]
        source = "node_bs_consensus"
    elif bs_support_count >= 2 and len(all_bs_broad_roots) == 1:
        resolved_root = all_bs_broad_roots[0]
        source = "node_bs_broad_consensus"
    elif (
        len(packet_tokens) > 1
        and primary_packet_token is not None
        and any(base != primary_packet_token and base in packet_tokens for base in candidate_gsr_bases(candidate))
    ):
        head_broad_roots = dedupe_preserve(
            resolve_series_roots.derive_oc_root(row.get("oc_bs"), mode="broad")
            for row in candidate.get("bs_gsr_rows", [])
            if resolve_series_roots.derive_oc_root(row.get("oc_bs"), mode="broad")
        )
        if len(head_broad_roots) == 1:
            resolved_root = head_broad_roots[0]
            source = "node_merged_k_token_head"
    elif bs_support_count >= 1 and parent_root:
        resolved_root = parent_root
        source = "node_inherit_parent"
    elif len(all_bs_broad_roots) == 1:
        resolved_root = all_bs_broad_roots[0]
        source = "node_single_bs_head"
    else:
        fallback = hierarchy_utils.extract_large_content(candidate.get("transliteration_latex"))
        if fallback:
            if any(marker in fallback for marker in (r"\textoverset{", r"\textunderset{")):
                resolved_root = fallback
            else:
                resolved_root = re.sub(TEXTSUP_RE, "", fallback).replace("{", "").replace("}", "")
            source = "node_transliteration_fallback"
    if not resolved_root:
        return None
    root_resolution = {
        "root": resolved_root,
        "source": source,
        "descendant_count": len(descendant_characters),
        "bs_support_count": bs_support_count,
        "bs_broad_roots": all_bs_broad_roots,
        "bs_node_roots": all_bs_node_roots,
    }
    root_resolution.update(
        ab_division.resolve_root_display(
            resolved_root,
            collect_subgroup_display_forms(candidate, candidate_children, candidate_map),
        )
    )
    return root_resolution


def resolve_parent_root_for_candidate(
    entry: dict[str, Any],
    candidate: dict[str, Any],
    candidate_map: dict[str, dict[str, Any]],
) -> str | None:
    assignment = candidate.get("hierarchy_assignment") or {}
    status = assignment.get("status")
    if status == "assigned-to-inherited-node":
        return hierarchy_utils.extract_large_content(assignment.get("parent_rhs_snippet"))
    if status == "assigned-to-candidate-node":
        packet_head_character = None
        if entry.get("packet_kind") == "missing_series":
            packet_head_character = resolve_missing_series_head_character(entry)
        if packet_head_character and assignment.get("parent_character") == packet_head_character:
            packet_root = (entry.get("resolved_series_root") or {}).get("root")
            if packet_root:
                return packet_root
            parent = candidate_map.get(assignment.get("parent_character"))
            if parent:
                node_root = (parent.get("resolved_node_root") or {}).get("root")
                if node_root:
                    return node_root
        parent = candidate_map.get(assignment.get("parent_character"))
        if parent:
            node_root = (parent.get("resolved_node_root") or {}).get("root")
            if node_root:
                return node_root
    if entry.get("packet_kind") == "missing_series":
        return (entry.get("resolved_series_root") or {}).get("root")
    if entry.get("tex_entry") is not None:
        return extract_series_root_latex(entry["tex_entry"]["raw_block"])
    return None


def resolve_parent_display_root_for_candidate(
    entry: dict[str, Any],
    candidate: dict[str, Any],
    candidate_map: dict[str, dict[str, Any]],
) -> str | None:
    assignment = candidate.get("hierarchy_assignment") or {}
    status = assignment.get("status")
    if status == "assigned-to-inherited-node":
        return hierarchy_utils.extract_large_content(assignment.get("parent_rhs_snippet"))
    if status == "assigned-to-candidate-node":
        packet_head_character = None
        if entry.get("packet_kind") == "missing_series":
            packet_head_character = resolve_missing_series_head_character(entry)
        if packet_head_character and assignment.get("parent_character") == packet_head_character:
            resolved = entry.get("resolved_series_root") or {}
            packet_root = resolved.get("display_root") or resolved.get("root")
            if packet_root:
                return packet_root
            parent = candidate_map.get(assignment.get("parent_character"))
            if parent:
                node_root = parent.get("resolved_node_root") or {}
                if node_root.get("display_root") or node_root.get("root"):
                    return node_root.get("display_root") or node_root.get("root")
        parent = candidate_map.get(assignment.get("parent_character"))
        if parent:
            node_root = parent.get("resolved_node_root") or {}
            if node_root.get("display_root") or node_root.get("root"):
                return node_root.get("display_root") or node_root.get("root")
    if entry.get("packet_kind") == "missing_series":
        resolved = entry.get("resolved_series_root") or {}
        return resolved.get("display_root") or resolved.get("root")
    if entry.get("tex_entry") is not None:
        return extract_series_root_latex(entry["tex_entry"]["raw_block"])
    return None


def infer_parent_from_semantic_and_ids(
    candidate: dict[str, Any],
    ids_map: dict[str, str],
    candidate_characters: set[str],
) -> str | None:
    semantic_component = normalize_component_graph((candidate.get("semantic_assignment") or {}).get("semantic_component"))
    ids = ids_map.get(candidate["character"])
    if not ids or not semantic_component:
        return None
    try:
        tree, _ = parse_ids_expression(ids)
    except Exception:
        return None
    if not isinstance(tree, dict):
        return None
    for child in tree.get("children", []):
        if isinstance(child, str) and child in candidate_characters and child != candidate["character"]:
            others = [c for c in tree.get("children", []) if c is not child]
            for other in others:
                if isinstance(other, str) and normalize_component_graph(other) == semantic_component:
                    return child
    return None


def synthesize_render_latex(candidate: dict[str, Any]) -> str | None:
    transliteration_latex = normalize_transliteration_latex(candidate.get("transliteration_latex"))
    if not transliteration_latex:
        return None

    first_line = candidate["character"]
    pinyins = dedupe_preserve(
        [row["pinyin"] for row in candidate.get("mand2mc_rows", []) if row.get("pinyin")]
        + [row["pinyin"] for row in candidate.get("bs_gsr_rows", []) if row.get("pinyin")]
    )
    if pinyins:
        first_line += "\t%" + " / ".join(pinyins)

    gsr_values = dedupe_preserve(
        [row["gsr"] for row in candidate.get("mand2mc_rows", []) if row.get("gsr")]
        + [row["gsr"] for row in candidate.get("bs_gsr_rows", []) if row.get("gsr")]
    )
    resolution = candidate.get("mc_resolution") or mc_resolution.resolve_candidate_mc(candidate)
    mc_forms = resolution["display_forms"]

    lines = [first_line]
    transliteration_lines = transliteration_latex.splitlines()
    footnote_latex = CHARACTER_FOOTNOTE_OVERRIDES.get(candidate["character"])
    if footnote_latex and transliteration_lines:
        transliteration_lines[0] += format_candidate_footnote(footnote_latex)
    lines.extend(transliteration_lines)
    for index, mc_form in enumerate(mc_forms):
        suffix = ""
        if index == 0 and gsr_values:
            suffix = "\t%" + ", ".join(gsr_values)
        lines.append(f"\\textit{{{mc_form}}};{suffix}")
    return "\n".join(lines)


def enrich_curated_entry(entry: dict[str, Any], evidence: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    raise RuntimeError("Use enrich_curated_entry_with_ids instead.")


def enrich_curated_entry_with_ids(
    entry: dict[str, Any],
    evidence: dict[str, list[dict[str, Any]]],
    ids_map: dict[str, str],
    graph_lookup: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    packet_tokens = entry_packet_gsr_bases(entry)
    packet_family = {
        normalize_component_graph(candidate["character"])
        for candidate in entry.get("proposed_additions", [])
    }
    if entry.get("tex_entry") is not None:
        entry["entry_hierarchy"] = {
            "top_level_head": hierarchy_utils.extract_head_character(entry["tex_entry"].get("head")),
            "nodes": hierarchy_utils.extract_hierarchy_nodes(entry["tex_entry"]["raw_block"]),
        }
    if entry.get("tex_entry"):
        packet_family.update(
            normalize_component_graph(ch) for ch in entry["tex_entry"].get("chinese_characters", [])
        )
    for candidate in entry.get("proposed_additions", []):
        candidate.pop("semantic_assignment_review", None)
        existing_assignment = candidate.get("semantic_assignment") or {}
        existing_semantic_component = normalize_component_graph(
            existing_assignment.get("semantic_component")
        )
        if (
            not existing_assignment.get("abbreviation")
            and not existing_semantic_component
            and existing_assignment.get("position") not in {None, "none"}
        ):
            candidate["semantic_assignment"] = None
        elif existing_assignment:
            canonicalize_semantic_assignment_from_inventory(candidate, graph_lookup)
        candidate["mc_resolution"] = mc_resolution.resolve_candidate_mc(candidate)
        matches = disambiguate_occurrences(candidate, evidence.get(candidate["character"], []))
        candidate["tex_occurrence_candidates"] = matches

        semantic_assignments = unique_non_null(
            [match.get("semantic_assignment") for match in matches if match.get("semantic_assignment")]
        )
        transliterations = unique_non_null(
            [match.get("transliteration_latex") for match in matches if match.get("transliteration_latex")]
        )
        render_candidates = unique_non_null(
            [match.get("raw_block") for match in matches if match.get("raw_block")]
        )

        if len(semantic_assignments) == 1:
            candidate["semantic_assignment"] = semantic_assignments[0]
        if len(transliterations) == 1:
            candidate["transliteration_latex"] = transliterations[0]
        if len(render_candidates) == 1:
            candidate["render_latex"] = render_candidates[0]

        phonetic_component = None
        if candidate.get("shengfu_character_rows"):
            phonetic_component = candidate["shengfu_character_rows"][0].get("phonetic_component")
        candidate["semantic_candidates_from_ids"] = []
        ids_candidate = resolve_semantic_from_ids(
            character=candidate["character"],
            phonetic_component=phonetic_component,
            ids_map=ids_map,
            graph_lookup=graph_lookup,
        )
        if ids_candidate is not None:
            candidate["semantic_candidates_from_ids"].append(ids_candidate)
            if candidate.get("semantic_assignment") is None and ids_candidate.get("abbreviation"):
                candidate["semantic_assignment"] = {
                    "token": None,
                    "abbreviation": ids_candidate["abbreviation"],
                    "position": ids_candidate["position"],
                    "inventory_matches": ids_candidate["inventory_matches"],
                    "source": ids_candidate["source"],
                    "semantic_component": ids_candidate["semantic_component"],
                }

        if candidate.get("transliteration_latex") is None and entry.get("tex_entry") is not None and candidate.get("semantic_assignment"):
            root = extract_series_root_latex(entry["tex_entry"]["raw_block"])
            if root:
                candidate["transliteration_latex"] = compose_transliteration_from_root(
                    root,
                    candidate["semantic_assignment"],
                )
        if candidate.get("transliteration_latex") is None and entry.get("packet_kind") == "missing_series" and candidate.get("semantic_assignment"):
            resolved_root = (entry.get("resolved_series_root") or {}).get("root")
            if resolved_root:
                candidate["transliteration_latex"] = compose_transliteration_from_root(
                    resolved_root,
                    candidate["semantic_assignment"],
                )

        if candidate.get("semantic_assignment") is None:
            research_assignment = apply_research_backed_semantic(candidate, graph_lookup)
            if research_assignment is not None:
                candidate["semantic_assignment"] = research_assignment
        if candidate.get("semantic_assignment") is None:
            packet_candidate = resolve_semantic_from_packet_family(
                character=candidate["character"],
                ids_map=ids_map,
                graph_lookup=graph_lookup,
                packet_family=packet_family - {normalize_component_graph(candidate["character"])},
            )
            if packet_candidate and packet_candidate.get("abbreviation"):
                candidate["semantic_assignment"] = {
                    "token": None,
                    "abbreviation": packet_candidate["abbreviation"],
                    "position": packet_candidate["position"],
                    "inventory_matches": packet_candidate["inventory_matches"],
                    "source": packet_candidate["source"],
                    "semantic_component": packet_candidate["semantic_component"],
                }
                if candidate.get("transliteration_latex") is None and entry.get("tex_entry") is not None:
                    root = extract_series_root_latex(entry["tex_entry"]["raw_block"])
                    if root:
                        candidate["transliteration_latex"] = compose_transliteration_from_root(
                            root,
                            candidate["semantic_assignment"],
                        )
                if candidate.get("transliteration_latex") is None and entry.get("packet_kind") == "missing_series":
                    resolved_root = (entry.get("resolved_series_root") or {}).get("root")
                    if resolved_root:
                        candidate["transliteration_latex"] = compose_transliteration_from_root(
                            resolved_root,
                            candidate["semantic_assignment"],
                        )
        if candidate.get("semantic_assignment") is None:
            base_graph = maybe_mark_base_graph(candidate, ids_map)
            if base_graph is not None:
                candidate["semantic_assignment"] = base_graph
        candidate["transliteration_latex"] = normalize_transliteration_latex(candidate.get("transliteration_latex"))
        candidate["render_latex"] = strip_visible_mc_warning(candidate.get("render_latex"))
        if candidate.get("render_latex") is None:
            candidate["render_latex"] = synthesize_render_latex(candidate)

        han_templates = (candidate.get("wiktionary_validation") or {}).get("han_compounds") or []
        explicit_candidate = None
        for han_compound in han_templates:
            if han_compound.get("semantic_components") or han_compound.get("phonetic_components"):
                explicit_candidate = resolve_semantic_from_wiktionary_template(
                    character=candidate["character"],
                    han_compound=han_compound,
                    ids_map=ids_map,
                    graph_lookup=graph_lookup,
                )
                if explicit_candidate:
                    break
        candidate["wiktionary_semantic_validation"] = None
        if explicit_candidate:
            candidate["wiktionary_semantic_validation"] = {
                "semantic_component": explicit_candidate["semantic_component"],
                "phonetic_component": explicit_candidate["phonetic_component"],
                "resolved_assignment": explicit_candidate,
            }
            candidate["semantic_assignment"] = {
                "token": None,
                "abbreviation": explicit_candidate["abbreviation"],
                "position": explicit_candidate["position"],
                "inventory_matches": explicit_candidate["inventory_matches"],
                "source": explicit_candidate["source"],
                "semantic_component": explicit_candidate["semantic_component"],
            }
            if candidate.get("transliteration_latex") is None and entry.get("tex_entry") is not None:
                root = extract_series_root_latex(entry["tex_entry"]["raw_block"])
                if root:
                    candidate["transliteration_latex"] = compose_transliteration_from_root(
                        root,
                        candidate["semantic_assignment"],
                    )
            if candidate.get("transliteration_latex") is None and entry.get("packet_kind") == "missing_series":
                resolved_root = (entry.get("resolved_series_root") or {}).get("root")
                if resolved_root:
                    candidate["transliteration_latex"] = compose_transliteration_from_root(
                        resolved_root,
                        candidate["semantic_assignment"],
                    )
        elif candidate.get("semantic_assignment") is None:
            historical_candidate = resolve_historical_wiktionary_note(
                candidate["character"], ids_map, graph_lookup
            )
            if historical_candidate is not None:
                candidate["semantic_assignment"] = {
                    "token": None,
                    "abbreviation": historical_candidate["abbreviation"],
                    "position": historical_candidate["position"],
                    "inventory_matches": historical_candidate["inventory_matches"],
                    "source": historical_candidate["source"],
                    "semantic_component": historical_candidate["semantic_component"],
                }
                if candidate.get("transliteration_latex") is None and entry.get("tex_entry") is not None:
                    root = extract_series_root_latex(entry["tex_entry"]["raw_block"])
                    if root:
                        candidate["transliteration_latex"] = compose_transliteration_from_root(
                            root,
                            candidate["semantic_assignment"],
                        )
                if candidate.get("transliteration_latex") is None and entry.get("packet_kind") == "missing_series":
                    resolved_root = (entry.get("resolved_series_root") or {}).get("root")
                    if resolved_root:
                        candidate["transliteration_latex"] = compose_transliteration_from_root(
                            resolved_root,
                            candidate["semantic_assignment"],
                        )
        if candidate.get("semantic_assignment") is None and entry.get("packet_kind") == "missing_series":
            bases = candidate_gsr_bases(candidate)
            if packet_tokens and bases & packet_tokens:
                candidate["semantic_assignment"] = {
                    "token": None,
                    "abbreviation": None,
                    "position": "none",
                    "inventory_matches": [],
                    "source": "same_series_variant",
                    "semantic_component": None,
                }
        if candidate.get("semantic_assignment") is None:
            series_head = maybe_mark_series_head(entry, candidate)
            if series_head is not None:
                candidate["semantic_assignment"] = series_head
        approved_override = apply_approved_semantic_override(candidate, graph_lookup)
        if approved_override is not None:
            candidate["semantic_assignment"] = approved_override
            candidate["transliteration_latex"] = None
            candidate["render_latex"] = None
        if entry.get("packet_kind") == "missing_series":
            candidate["transliteration_latex"] = derive_missing_series_transliteration(entry, candidate)
            candidate["render_latex"] = synthesize_render_latex(candidate)
        candidate["hierarchy_assignment"] = None
    hierarchy = entry.get("entry_hierarchy") or {}
    hierarchy_nodes = hierarchy.get("nodes") or []
    top_level_head = hierarchy.get("top_level_head")
    if top_level_head is None and entry.get("packet_kind") == "missing_series":
        top_level_head = resolve_missing_series_head_character(entry)
    candidate_characters = {candidate["character"] for candidate in entry.get("proposed_additions", [])}
    candidate_map = {candidate["character"]: candidate for candidate in entry.get("proposed_additions", [])}
    for candidate in entry.get("proposed_additions", []):
        if hierarchy_nodes:
            candidate["hierarchy_assignment"] = hierarchy_utils.assign_candidate_to_inherited_hierarchy(
                candidate,
                hierarchy_nodes,
                top_level_head,
            )
        if candidate.get("hierarchy_assignment") is None:
            candidate["hierarchy_assignment"] = hierarchy_utils.assign_candidate_to_candidate(
                candidate,
                candidate_characters,
                top_level_head,
            )
        inferred_parent = infer_parent_from_semantic_and_ids(candidate, ids_map, candidate_characters)
        if inferred_parent:
            current_assignment = candidate.get("hierarchy_assignment") or {}
            if current_assignment.get("status") in {None, "assigned-to-top-level"} and inferred_parent != top_level_head:
                candidate["hierarchy_assignment"] = {
                    "status": "assigned-to-candidate-node",
                    "parent_character": inferred_parent,
                    "parent_display_line": None,
                    "parent_rhs_snippet": None,
                    "parent_kind": "candidate",
                    "source": "ids_inferred_phonetic_parent",
                    "phonetic_hint": inferred_parent,
                }
        if candidate.get("hierarchy_assignment") is None or (
            (candidate.get("hierarchy_assignment") or {}).get("status") == "assigned-to-top-level"
        ):
            parent_from_ids_family, semantic_from_parent_ids = infer_parent_from_ids_family(
                character=candidate["character"],
                candidate_characters=candidate_characters,
                ids_map=ids_map,
                graph_lookup=graph_lookup,
                candidate_map=candidate_map,
            )
            if parent_from_ids_family:
                candidate["hierarchy_assignment"] = {
                    "status": "assigned-to-candidate-node",
                    "parent_character": parent_from_ids_family,
                    "parent_display_line": None,
                    "parent_rhs_snippet": None,
                    "parent_kind": "candidate",
                    "source": "ids_parent_family_inference",
                    "phonetic_hint": parent_from_ids_family,
                }
                if candidate.get("semantic_assignment") is None and semantic_from_parent_ids is not None:
                    candidate["semantic_assignment"] = {
                        "token": None,
                        "abbreviation": semantic_from_parent_ids["abbreviation"],
                        "position": semantic_from_parent_ids["position"],
                        "inventory_matches": semantic_from_parent_ids["inventory_matches"],
                        "source": semantic_from_parent_ids["source"],
                        "semantic_component": semantic_from_parent_ids["semantic_component"],
                    }
    repair_candidate_parent_cycles(entry, top_level_head)
    for candidate in entry.get("proposed_additions", []):
        assignment = candidate.get("hierarchy_assignment") or {}
        if candidate.get("semantic_assignment") is None and assignment.get("status") == "assigned-to-candidate-node":
            parent_character = assignment.get("parent_character")
            if parent_character:
                parent_ids_candidate = resolve_semantic_from_parent_ids(
                    character=candidate["character"],
                    parent_character=parent_character,
                    ids_map=ids_map,
                    graph_lookup=graph_lookup,
                )
                if parent_ids_candidate is not None:
                    candidate["semantic_assignment"] = {
                        "token": None,
                        "abbreviation": parent_ids_candidate["abbreviation"],
                        "position": parent_ids_candidate["position"],
                        "inventory_matches": parent_ids_candidate["inventory_matches"],
                        "source": parent_ids_candidate["source"],
                        "semantic_component": parent_ids_candidate["semantic_component"],
                    }
    candidate_children = hierarchy_utils.collect_candidate_children(entry)
    packet_tokens = entry_packet_gsr_bases(entry)
    primary_packet_token = None
    primary_character = (entry.get("resolved_series_root") or {}).get("character")
    if primary_character and primary_character in candidate_map:
        bases = candidate_gsr_bases(candidate_map[primary_character])
        if bases:
            primary_packet_token = sorted(bases)[0]
    if primary_packet_token is None and packet_tokens:
        primary_packet_token = sorted(packet_tokens)[0]
    packet_head_character = None
    if entry.get("packet_kind") == "missing_series":
        packet_head_character = resolve_missing_series_head_character(entry)
    for candidate in entry.get("proposed_additions", []):
        if candidate.get("semantic_assignment") is None and candidate_children.get(candidate["character"]):
            candidate["semantic_assignment"] = {
                "token": None,
                "abbreviation": None,
                "position": "none",
                "inventory_matches": [],
                "source": "generated_subseries_head",
                "semantic_component": None,
            }
    for candidate in entry.get("proposed_additions", []):
        candidate["resolved_node_root"] = None
    unresolved = {candidate["character"] for candidate in entry.get("proposed_additions", []) if candidate_children.get(candidate["character"])}
    while unresolved:
        progressed = False
        for character in list(unresolved):
            candidate = candidate_map[character]
            parent_root = resolve_parent_root_for_candidate(entry, candidate, candidate_map)
            if (candidate.get("hierarchy_assignment") or {}).get("status") == "assigned-to-candidate-node":
                parent_character = (candidate.get("hierarchy_assignment") or {}).get("parent_character")
                if parent_character and parent_character in unresolved:
                    continue
            candidate["resolved_node_root"] = resolve_generated_node_root(
                candidate,
                candidate_children,
                candidate_map,
                parent_root,
                primary_packet_token,
                packet_tokens,
            )
            unresolved.remove(character)
            progressed = True
        if not progressed:
            for character in list(unresolved):
                candidate = candidate_map[character]
                parent_root = (entry.get("resolved_series_root") or {}).get("root")
                candidate["resolved_node_root"] = resolve_generated_node_root(
                    candidate,
                    candidate_children,
                    candidate_map,
                    parent_root,
                    primary_packet_token,
                    packet_tokens,
                )
                unresolved.remove(character)
    if packet_head_character and packet_head_character in candidate_map:
        root_data = candidate_map[packet_head_character].get("resolved_node_root")
        if root_data and entry.get("resolved_series_root"):
            display_info = ab_division.resolve_root_display(
                (entry.get("resolved_series_root") or {}).get("root"),
                root_data.get("mc_forms") or [],
            )
            entry["resolved_series_root"].update(display_info)
    if entry.get("packet_kind") == "missing_series" and entry.get("resolved_series_root"):
        entry["resolved_series_root"].setdefault("display_root", entry["resolved_series_root"].get("root"))
    for candidate in entry.get("proposed_additions", []):
        parent_display_root = resolve_parent_display_root_for_candidate(entry, candidate, candidate_map)
        if parent_display_root:
            candidate["transliteration_latex"] = derive_transliteration_from_resolved_root(parent_display_root, candidate)
            candidate["render_latex"] = synthesize_render_latex(candidate)
            continue
        own_root_data = candidate.get("resolved_node_root") or {}
        own_display_root = own_root_data.get("display_root") or own_root_data.get("root")
        if own_display_root:
            candidate["transliteration_latex"] = derive_transliteration_from_resolved_root(own_display_root, candidate)
            candidate["render_latex"] = synthesize_render_latex(candidate)
    return entry


def write_curated_entry(entry: dict[str, Any], path: Path) -> None:
    path.write_text(json.dumps(entry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def render_report(entries: list[dict[str, Any]]) -> str:
    total_candidates = sum(len(entry.get("proposed_additions", [])) for entry in entries)
    semantic_ready = sum(
        1 for entry in entries for candidate in entry.get("proposed_additions", []) if candidate.get("semantic_assignment")
    )
    transliteration_ready = sum(
        1 for entry in entries for candidate in entry.get("proposed_additions", []) if candidate.get("transliteration_latex")
    )
    render_ready = sum(
        1 for entry in entries for candidate in entry.get("proposed_additions", []) if candidate.get("render_latex")
    )

    lines = [
        "# Semantic evidence reuse",
        "",
        f"- Curated entries inspected: {len(entries)}",
        f"- Proposed additions inspected: {total_candidates}",
        f"- Additions with reusable semantic assignment from existing TeX: {semantic_ready}",
        f"- Additions with reusable transliteration LaTeX from existing TeX: {transliteration_ready}",
        f"- Additions with reusable render block from existing TeX: {render_ready}",
        f"- Additions with IDS-derived semantic candidates: {sum(1 for entry in entries for c in entry.get('proposed_additions', []) if c.get('semantic_candidates_from_ids'))}",
        f"- Additions with explicit Wiktionary Han-compound support: {sum(1 for entry in entries for c in entry.get('proposed_additions', []) if c.get('wiktionary_semantic_validation'))}",
        f"- Additions assigned to inherited hierarchy nodes: {sum(1 for entry in entries for c in entry.get('proposed_additions', []) if (c.get('hierarchy_assignment') or {}).get('status') == 'assigned-to-inherited-node')}",
        f"- Additions assigned under generated candidate nodes: {sum(1 for entry in entries for c in entry.get('proposed_additions', []) if (c.get('hierarchy_assignment') or {}).get('status') == 'assigned-to-candidate-node')}",
        f"- Additions requiring MC investigation because BS/GSR has a reading absent from Mand2MC: {sum(1 for entry in entries for c in entry.get('proposed_additions', []) if (c.get('mc_resolution') or {}).get('needs_investigation'))}",
        "",
        "| GSC | Proposed additions | Semantic reuse | Transliteration reuse | Render-block reuse |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]

    for entry in entries:
        candidates = entry.get("proposed_additions", [])
        lines.append(
            f"| `{entry['id']}` | {len(candidates)} | "
            f"{sum(1 for c in candidates if c.get('semantic_assignment'))} | "
            f"{sum(1 for c in candidates if c.get('transliteration_latex'))} | "
            f"{sum(1 for c in candidates if c.get('render_latex'))} |"
        )

    return "\n".join(lines) + "\n"


def render_ab_subseries_report(entries: list[dict[str, Any]]) -> str:
    subgroup_rows: list[dict[str, Any]] = []
    for entry in entries:
        candidate_children = hierarchy_utils.collect_candidate_children(entry)
        for candidate in entry.get("proposed_additions", []):
            if not candidate_children.get(candidate["character"]):
                continue
            resolved = candidate.get("resolved_node_root") or {}
            subgroup_rows.append(
                {
                    "entry_id": entry["id"],
                    "character": candidate["character"],
                    "root": resolved.get("root"),
                    "display_root": resolved.get("display_root") or resolved.get("root"),
                    "division_class": resolved.get("division_class") or "unknown",
                    "mark_required": bool(resolved.get("mark_required")),
                    "mc_forms": resolved.get("mc_forms") or [],
                    "division_note": resolved.get("division_note") or "",
                }
            )

    marked_a = sum(1 for row in subgroup_rows if row["division_class"] == "a" and row["mark_required"])
    marked_b = sum(1 for row in subgroup_rows if row["division_class"] == "b" and row["mark_required"])
    uniform_unmarked = sum(
        1 for row in subgroup_rows if row["division_class"] in {"a", "b"} and not row["mark_required"]
    )
    mixed = sum(1 for row in subgroup_rows if row["division_class"] == "mixed")
    unknown = sum(1 for row in subgroup_rows if row["division_class"] == "unknown")

    lines = [
        "# a/b subseries classification",
        "",
        f"- Generated subgroup heads inspected: {len(subgroup_rows)}",
        f"- Subgroups newly marked with `a`: {marked_a}",
        f"- Subgroups newly marked with `b`: {marked_b}",
        f"- Uniform subgroups left unmarked because the root already signals the quality clearly: {uniform_unmarked}",
        f"- Mixed subgroups left unmarked: {mixed}",
        f"- Unresolved subgroups left unmarked: {unknown}",
        "",
        "| GSC | Head | Plain root | Display root | Class | Added mark | MC forms | Note |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in subgroup_rows:
        lines.append(
            f"| `{row['entry_id']}` | {row['character']} | `{row['root'] or ''}` | `{row['display_root'] or ''}` | "
            f"`{row['division_class']}` | {'yes' if row['mark_required'] else 'no'} | "
            f"`{', '.join(row['mc_forms'])}` | {row['division_note']} |"
        )
    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Reuse existing TeX character analyses as semantic evidence for curated packets.")
    parser.add_argument("--tex-entries", default=DEFAULT_TEX_ENTRIES)
    parser.add_argument("--semantic-inventory", default=DEFAULT_SEMANTIC_INVENTORY)
    parser.add_argument("--curation-dir", default=DEFAULT_CURATION_DIR)
    parser.add_argument("--shengfu", default=DEFAULT_SHENGFU)
    parser.add_argument("--ids-path", default=DEFAULT_IDS_PATH)
    parser.add_argument("--report-out", default=DEFAULT_REPORT_OUT)
    parser.add_argument("--ab-report-out", default=DEFAULT_AB_REPORT_OUT)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    tex_entries = json.loads(Path(args.tex_entries).read_text(encoding="utf-8"))["entries"]
    tex_entry_index = build_tex_entry_index(tex_entries)
    semantic_inventory_path = Path(args.semantic_inventory)
    semantic_inventory = load_semantic_inventory(
        semantic_inventory_path,
        Path(DEFAULT_CURRENT_SOURCE) if semantic_inventory_path == Path(DEFAULT_SEMANTIC_INVENTORY) else None,
        Path(DEFAULT_SEMANTIC_INVENTORY_REPORT),
    )
    curation_dir = Path(args.curation_dir)
    report_path = Path(args.report_out)
    ab_report_path = Path(args.ab_report_out)

    inventory_lookup = build_inventory_lookup(semantic_inventory)
    graph_lookup = build_inventory_graph_lookup(semantic_inventory)
    ids_map = load_ids_map(Path(args.ids_path))
    evidence = build_tex_character_evidence(tex_entries, semantic_inventory)
    shengfu_rows = load_csv_records(Path(args.shengfu))
    learned_graph_lookup = build_learned_graph_lookup(evidence, shengfu_rows, ids_map)
    merged_graph_lookup = merge_graph_lookups(graph_lookup, learned_graph_lookup)
    enriched_entries: list[dict[str, Any]] = []
    for path in sorted(curation_dir.glob("*.json")):
        entry = json.loads(path.read_text(encoding="utf-8"))
        entry = refresh_curated_tex_entry_from_current_tex(entry, tex_entry_index)
        entry = enrich_curated_entry_with_ids(entry, evidence, ids_map, merged_graph_lookup)
        write_curated_entry(entry, path)
        enriched_entries.append(entry)

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(render_report(enriched_entries), encoding="utf-8")
    ab_report_path.parent.mkdir(parents=True, exist_ok=True)
    ab_report_path.write_text(render_ab_subseries_report(enriched_entries), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
