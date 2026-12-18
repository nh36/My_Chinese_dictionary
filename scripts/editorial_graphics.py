"""Render scoped graphic-transliteration decisions without modifying inherited TeX."""

from hashlib import sha256
import re


SUPERSCRIPT = re.compile(r"\\textsuperscript\{([^{}]*)\}")
GRAPHIC_LABEL = r"[·:ˣ]?[a-z]+[·:ˣ]?"
GRAPHIC_BASE = r"(?:[^\W\d_]|\\textoverset\{[ab]\}\{[^\W\d_]+\})+[₀-₉]*"
DETERMINER_ONLY = re.compile(rf"(?:\\textsuperscript\{{{GRAPHIC_LABEL}\}})+")
PROVISIONAL_ROOT = r"xx\textoverset{x}{x}"
PORT_PREFIX = re.compile(
    r"^(?:[{}\s]|\\textsuperscript\{[^{}]*\})*?"
    r"\\textsuperscript\{(port[:˸·])\}"
)


def graphic_transliteration(root: dict) -> str:
    text = root["text"]
    decision = root.get("graphic_presentation")
    if decision is None:
        return text
    if "comparison_only" in decision:
        if (set(decision) != {"decision", "anchor", "comparison_only"}
                or decision["decision"] != "GT-008" or decision["comparison_only"] is not True
                or decision["anchor"] != root_anchor(text)):
            raise ValueError("Stale or invalid historical graphic comparison")
        return text
    if "completion" in decision:
        if (set(decision) != {"decision", "anchor", "completion"}
                or decision["decision"] != "GT-004" or not DETERMINER_ONLY.fullmatch(text)
                or decision["anchor"] != root_anchor(text)
                or not re.fullmatch(GRAPHIC_BASE, decision["completion"])):
            raise ValueError("Stale or invalid graphic base completion")
        return text + decision["completion"]
    if "replacement" in decision:
        if (set(decision) != {"decision", "anchor", "replacement"}
                or decision["decision"] != "GT-009" or text != PROVISIONAL_ROOT
                or decision["anchor"] != root_anchor(text)
                or not re.fullmatch(r"[^\W\d_]+[₀-₉]*", decision["replacement"])):
            raise ValueError("Stale or invalid provisional-root decision")
        return decision["replacement"]
    if "edits" in decision:
        if (set(decision) != {"decision", "anchor", "edits"}
                or not decision["decision"] or decision["anchor"] != root_anchor(text)
                or not decision["edits"]):
            raise ValueError("Stale graphic transliteration anchor")
        replacements = {}
        labels = SUPERSCRIPT.findall(text)
        prefix = suffix = ""
        for edit in decision["edits"]:
            old, new, *placement = edit
            if placement:
                marker = r"\textsuperscript{" + old + "}"
                to_prefix = (placement == ["prefix"] and not prefix and text.endswith(marker)
                             and re.fullmatch(r"[a-z]+·", new))
                to_suffix = (placement == ["suffix"] and not suffix and text.startswith(marker)
                             and re.fullmatch(r"·[a-z]+", new))
                if (not (to_prefix or to_suffix) or old in replacements
                        or labels.count(old) != 1 or new in labels):
                    raise ValueError("Invalid graphic superscript relocation")
                replacements[old] = ""
                moved = r"\textsuperscript{" + new + "}"
                if to_prefix:
                    prefix = moved
                else:
                    suffix = moved
                continue
            if old == "" and re.fullmatch(r"[a-z]+·", new) and not prefix and new not in labels:
                prefix = r"\textsuperscript{" + new + "}"
                continue
            if old == "" and re.fullmatch(r"·[a-z]+", new) and not suffix and new not in labels:
                suffix = r"\textsuperscript{" + new + "}"
                continue
            if new == "" and old and labels == [old] and len(decision["edits"]) == 1:
                marker = r"\textsuperscript{" + old + "}"
                if re.fullmatch(GRAPHIC_BASE, text.replace(marker, "", 1)):
                    replacements[old] = ""
                    continue
            if (old in replacements or labels.count(old) != 1
                    or not re.fullmatch(GRAPHIC_LABEL, new)):
                raise ValueError("Invalid graphic superscript replacement")
            replacements[old] = new
        def replace_layer(match):
            label = replacements.get(match[1], match[1])
            return r"\textsuperscript{" + label + "}" if label else ""

        revised = SUPERSCRIPT.sub(replace_layer, text)
        return prefix + revised + suffix
    match = PORT_PREFIX.match(text)
    if (set(decision) != {"decision", "inherited", "separator"}
            or decision["decision"] != "GT-001"
            or decision["separator"] != "·"
            or not match or match[1] != decision["inherited"]
            or match[1] not in {"port:", "port˸"}
            or sum(s in {"port:", "port˸", "port·"} for s in SUPERSCRIPT.findall(text)) != 1):
        raise ValueError("Stale or unsupported graphic presentation decision")
    return text[:match.start(1)] + "port·" + text[match.end(1):]


def root_anchor(text: str) -> str:
    return sha256(text.encode("utf-8")).hexdigest()


def literal_graphic_layer(literal: str, side: str) -> str:
    if side == "prefix":
        pattern = r"\s*%[a-z0-9]+\n\{\{\\textsuperscript\{([a-z]+[·:˸])\}\}\s*"
    else:
        pattern = r"\{\\textsuperscript\{([·:˸][a-z]+)\}\}\},\n"
    match = re.fullmatch(pattern, literal)
    return match[1] if match else ""


def reviewed_literal_layer(literal: str, old: str, new: str | None) -> str:
    marker = r"\textsuperscript{" + old + "}"
    if old.startswith((":", "˸")) and literal_graphic_layer(literal, "suffix") == old:
        if new == "":
            return "},\n"
        ordinary = "·" + old[1:]
    elif old.endswith((":", "˸")) and literal_graphic_layer(literal, "prefix") == old:
        if new == "":
            return literal.replace("{" + marker + "}", "", 1)
        ordinary = old[:-1] + "·"
    else:
        raise ValueError("Invalid reviewed legacy graphic layer")
    if new is None:
        return literal
    if new != ordinary:
        raise ValueError("Invalid reviewed legacy graphic layer")
    return literal.replace(marker, r"\textsuperscript{" + new + "}", 1)


RECOVERED_LITERAL = r"\{[^\n%]*\},\n(?:[ \t]*%[^\n]*\n)*"


def check_added_root(root: dict) -> None:
    addition = root["graphic_addition"]
    legacy = addition.get("legacy_literal", "")
    if (addition.keys() - {"decision", "evidence", "reading", "legacy_literal"}
            or {"decision", "evidence", "reading"} - addition.keys()
            or not all(addition.values())
            or (legacy and not re.fullmatch(RECOVERED_LITERAL, legacy))
            or not re.fullmatch(rf"(?:[^\s{{}}\\%#&$]|\\textsuperscript\{{{GRAPHIC_LABEL}\}}"
                                r"|\\textoverset\{[ab]\}\{[^{}\\]+\})+", root["text"])):
        raise ValueError("Invalid added graphic transliteration")
