"""Render scoped graphic-transliteration decisions without modifying inherited TeX."""

import re


SUPERSCRIPT = re.compile(r"\\textsuperscript\{([^{}]*)\}")
PORT_PREFIX = re.compile(
    r"^(?:[{}\s]|\\textsuperscript\{[^{}]*\})*?"
    r"\\textsuperscript\{(port[:˸·])\}"
)


def graphic_transliteration(root: dict) -> str:
    text = root["text"]
    decision = root.get("graphic_presentation")
    if decision is None:
        return text
    match = PORT_PREFIX.match(text)
    if (set(decision) != {"decision", "inherited", "separator"}
            or decision["decision"] != "GT-001"
            or decision["separator"] != "·"
            or not match or match[1] != decision["inherited"]
            or match[1] not in {"port:", "port˸"}
            or sum(s in {"port:", "port˸", "port·"} for s in SUPERSCRIPT.findall(text)) != 1):
        raise ValueError("Stale or unsupported graphic presentation decision")
    return text[:match.start(1)] + "port·" + text[match.end(1):]
