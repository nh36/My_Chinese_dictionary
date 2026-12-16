"""Render the structured editorial review edition without replacing the canonical build."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from editorial_model import title_aliases, validate_inventory
from editorial_store import load_inventory
from migrate_editorial_inventory import PROSE_MACRO, comparison_text, footnote_text, prose_nodes, replay


ROOT = Path(__file__).resolve().parents[1]
MACROS = r"""
% Semantic dictionary macros; page layout is inherited.
\DeclareRobustCommand{\dictgraph}[1]{#1}
\newcommand{\dicttranslit}[1]{\large{#1}}
\newcommand{\dictreading}[1]{\textit{#1}}
\newcommand{\dictgloss}[1]{{\upshape\fontsize{10}{12}\selectfont`#1'}}
\newcommand{\dictattestation}[1]{\textsubscript{\normalfont\upshape\scriptsize #1}}
\newcommand{\dictfanqie}[2]{\mbox{\dictreading{#1}\space(#2)}}
\newcommand{\dictwork}[1]{\textit{#1}}
\newcommand{\dictxref}[1]{\gsclink{#1}}
\newcommand{\dictcharfootnote}[2]{%
  \begingroup
  \renewcommand{\thefootnote}{#1}%
  \renewcommand{\thempfootnote}{#1}%
  \footnote[1]{#2}%
  \endgroup}
"""
SOURCE_LEGEND = (
    r"\par\smallskip\noindent Source subscripts give the earliest exact attestation "
    r"currently verified for the reading, not a claim that earlier witnesses lack it."
    r"\par\smallskip" "\n"
)


def reading_attestation_label(reading: dict, attestations: dict, registry: dict) -> str | None:
    earliest = reading["earliest_attestation"]
    if earliest["status"] != "earliest_currently_verified" or not earliest["attestation"]:
        return None
    attestation = attestations[earliest["attestation"]]
    return registry["works"][attestation["work"]].get("label")


def render_fanqie(transcription: str | None, transmitted: str) -> str:
    """Keep the supplied witness string even when the interpretation is unresolved."""
    if not transcription:
        return transmitted + " (reading uncertain)"
    return rf"\dictfanqie{{{transcription}}}{{{transmitted}}}"


def alphabetic_marker(number: int) -> str:
    if number < 1:
        raise ValueError("Footnote numbering starts at one")
    marker = ""
    while number:
        number, residue = divmod(number - 1, 26)
        marker = chr(ord("a") + residue) + marker
    return marker


def semantic_layout(model: dict, registry: dict):
    aliases = title_aliases(registry)
    names = sorted((alias for alias in aliases if alias.isascii()), key=lambda alias: (-len(alias), alias))
    matcher = PROSE_MACRO
    if names:
        protected = r"""‘(?:[^’\n]|’(?=\w))*’|“[^”\n]*”|`[^'\n]*'|"[^"\n]*"|\[[^\]\n]*\]|https?://\S+|(?P<argument>\{)"""
        matcher = re.compile(PROSE_MACRO.pattern + "|" + protected
                             + r"|(?<![\w\\])(?P<bare_title>(?ai:" + "|".join(map(re.escape, names))
                             + r"))(?!\w)")
    for node in model["layout"]:
        if note_id := node.get("series_note"):
            note = model["notes"][note_id]
            if note["disposition"] != "internal":
                text, fragments, cursor = note["text"], [], 0
                for clause in note.get("clauses", ()):
                    fragments.append(text[cursor:clause["start"]])
                    if clause["kind"] == "reviewed_fanqie":
                        cut = clause["fanqie"]
                        fragments.append(clause["original"].removesuffix(cut))
                        fragments.append(render_fanqie(clause["transcription"], cut))
                    else:
                        fragments.append(clause["public"])
                    cursor = clause["end"]
                fragments.append(text[cursor:])
                yield from prose_nodes("".join(fragments), aliases, model["series"], matcher=matcher)
        else:
            yield node


def render_semantic(model: dict, registry: dict) -> str:
    nodes = []
    labels = set()
    for node in semantic_layout(model, registry):
        if "literal" in node:
            nodes.append(node["literal"])
            continue
        if work := node.get("work"):
            nodes.append(rf"\dictwork{{{registry['works'][work]['pinyin']}}}")
            continue
        if target := node.get("cross_reference"):
            nodes.append(rf"\dictxref{{{target}}}")
            continue
        if fanqie := node.get("fanqie"):
            nodes.append(render_fanqie(node.get("interpretation"), fanqie))
            continue
        if cid := node.get("comparison"):
            nodes.append(comparison_text(model["comparisons"][cid]))
            continue
        if sense := node.get("sense_display"):
            nodes.append(r"\dictgloss{" + model["senses"][sense]["english"] + "}")
            continue
        if graph := node.get("graph"):
            nodes.append(r"\dictgraph{" + model["occurrences"][graph]["graphic_expression"] + "}")
            continue
        if root := node.get("root"):
            root_text = model["occurrences"][node["occurrence"]]["transliterations"][root]["text"]
            nodes.append(r"\dicttranslit{" + root_text + "}")
            continue
        if footnote := node.get("footnote"):
            note = model["notes"][footnote]
            body = footnote_text(model["notes"], footnote)
            nodes.append(rf"\dictcharfootnote{{{alphabetic_marker(note['number'])}}}{{{body}}}")
            continue
        reading = model["readings"][node["reading"]]
        nodes.append(rf"\dictreading{{{reading['transcription']}}}")
        if label := reading_attestation_label(reading, model["attestations"], registry):
            nodes.append(rf"\dictattestation{{{label}}}")
            labels.add(label)
        if sense := node.get("sense"):
            nodes.append(r"\space\dictgloss{" + model["senses"][sense]["english"] + "}")
        nodes.append(node.get("italic_suffix", ""))
    text = "".join(nodes)
    head, sep, body = text.partition(r"\begin{document}")
    if not sep:
        raise ValueError("Editorial document layout has no document boundary")
    if labels:
        marker = r"\markright{Schuessler Series}"
        left, header, right = body.partition(marker)
        if not header:
            raise ValueError("No dictionary heading at which to declare source subscripts")
        works = "; ".join(rf"{work['label']} = \dictwork{{{work['pinyin']}}}"
                          for work in registry["works"].values() if work.get("label") in labels)
        body = left + header + "\n" + SOURCE_LEGEND + r"\noindent " + works + r".\par" + right
    return head + MACROS + sep + body


def compile_review_pdf(document: str, output: Path, repository: Path = ROOT) -> None:
    with TemporaryDirectory(prefix="editorial-review-") as directory:
        work = Path(directory)
        (work / "book.tex").write_text(document, encoding="utf-8")
        for resource in ("asia.bib", "hard-character-images"):
            (work / resource).symlink_to(repository / resource)
        subprocess.run(["latexmk", "-xelatex", "-interaction=nonstopmode", "-halt-on-error",
                        "-no-shell-escape", "book.tex"], cwd=work, check=True)
        shutil.copyfile(work / "book.pdf", output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pdf-output", type=Path, help="compile in an isolated directory and copy the review PDF here")
    parser.add_argument("--compatibility", action="store_true", help="replay the original typography")
    args = parser.parse_args()
    if args.pdf_output and args.pdf_output.resolve() == args.output.resolve():
        parser.error("--pdf-output and --output must be different files")
    model = load_inventory(args.inventory)
    registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_bytes())
    validate_inventory(model, registry)
    document = replay(model) if args.compatibility else render_semantic(model, registry)
    args.output.write_text(document, encoding="utf-8")
    if args.pdf_output:
        compile_review_pdf(document, args.pdf_output)


if __name__ == "__main__":
    main()
