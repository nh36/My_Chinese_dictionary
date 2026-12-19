"""Render the structured editorial edition and package verified release candidates."""

from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from editorial_graphics import graphic_transliteration, reviewed_literal_layer
from editorial_mc_display import (apply_prose_edits, cut_form, cut_surface, display_mc,
                                  reviewed_surface, validate_mc_display)
from editorial_model import FANQIE_CLAUSES, earliest_verified_work, title_aliases, validate_inventory
from editorial_store import load_inventory
from inventory_tex import parse_braced, split_latex_comment
from migrate_editorial_inventory import PROSE_MACRO, prose_nodes, replay


ROOT = Path(__file__).resolve().parents[1]
MACROS = r"""
% Semantic dictionary macros; page layout is inherited.
\newcommand{\dictsize}[2]{\upshape\fontsize{#1}{#2}\selectfont}
\newcommand{\dictgraphsize}{\dictsize{12}{14}}
\DeclareRobustCommand{\dictgraph}[1]{{\dictgraphsize#1}}
\newcommand{\dicthead}[1]{{\def\dictgraphsize{\dictsize{25}{28}}\let\huge\relax#1}}
\newcommand{\dictsubhead}[1]{{\def\dictgraphsize{\dictsize{17}{20}}\let\Large\relax#1}}
\newcommand{\dictgroup}[2]{\leavevmode#1\enspace
  {\normalfont\dictsize{9}{11}\hyperlink{#2}{see earlier entry}}\par\nobreak}
\providecommand{\textoversetlarge}[2]{}
\renewcommand{\textoversetlarge}[2]{%
  \begin{tabular}[b]{@{}c@{}}{\dictsize{8}{10}#1}\\[-0.2em]#2\end{tabular}}
\newcommand{\dictscript}[1]{\raisebox{0.65ex}{\normalfont\dictsize{8}{10}#1}}
\newcommand{\dicttranslit}[1]{{\rmfamily\dictsize{14}{17}\let\textsuperscript\dictscript#1}}
\newcommand{\dicttranslitcomparison}[1]{\mbox{{\dictsize{10}{12}inherited comparison: }\dicttranslit{#1}}}
\ExplSyntaxOn
\NewDocumentCommand{\dictreading}{m}
  {{\fontsize{12}{14}\selectfont\itshape
    \tl_if_head_eq_charcode:nNTF {#1} ・
      {\makebox[.5em][c]{・}\tl_tail:n {#1}} {#1}}}
\ExplSyntaxOff
\newcommand{\dictprosemc}[1]{\dictreading{#1}}
\newcommand{\dictmcquote}[1]{\textup{`#1'}}
\newcommand{\dictgraphicquote}[1]{\textup{#1}}
\newcommand{\dictcomparison}[2]{\dictgraph{#1} #2}
\newcommand{\dictgloss}[1]{{\dictsize{10}{12}`#1'}}
\newcommand{\dictattestation}[1]{\raisebox{-0.3ex}{\normalfont\dictsize{8}{10}#1}}
\newcommand{\dictfanqie}[2]{\mbox{\dictreading{#1}\space\upshape(#2)}}
\newcommand{\dictcut}[1]{\mbox{\upshape#1}}
\newcommand{\dictwork}[1]{\textit{#1}}
\newcommand{\dictxref}[1]{\gsclink{#1}}
\newcommand{\dictcommentary}[1]{\par\smallskip{\normalfont\dictsize{12}{14}#1\par}}
\makeatletter
\newcommand{\dictcharfootnote}[2]{%
  \begingroup
  \renewcommand{\thefootnote}{#1}%
  \renewcommand{\thempfootnote}{#1}%
  \def\@makefnmark{\hbox{\dictscript{\@thefnmark}}}%
  \footnote[1]{\normalfont\dictsize{10}{12}#2}%
  \endgroup}
\makeatother
"""
SOURCE_LEGEND = (
    r"\par\smallskip\noindent Source subscripts give the earliest exact attestation "
    r"currently verified for the reading, not a claim that earlier witnesses lack it."
    r"\par\smallskip" "\n"
)
GRAPHIC_INVENTORY_END = "\\end{itemize}\n\\end{spacing}\n\\end{multicols*}"


def graphic_inventory_rows(model: dict) -> list[str]:
    rows = []
    for item in model.get("graphic_inventory", []):
        graph, label, latin = (item[key] for key in ("graph_raw", "abbreviation", "expanded_latin"))
        if not (re.fullmatch(r"[^\x00-\x7f\s]+", graph) and re.fullmatch(r"[a-z]+", label)
                and re.fullmatch(r"[a-z]+", latin)):
            raise ValueError("Invalid added graphic inventory row")
        scope = ""
        if "only_in" in item:
            targets = item["only_in"]
            if not targets or not all(re.fullmatch(r"[^\x00-\x7f\s]+", target) for target in targets):
                raise ValueError("Invalid added graphic inventory scope")
            scope = " --- (only in " + "、".join(targets) + ")"
        rows.append(rf"\item {graph} \textbf{{{label}}} {latin}" + scope)
    return rows


def heading_links(model):
    links = model.get("pass3", {}).get("heading_links", {})
    positions = {n["graph"]: i for i, n in enumerate(model["layout"]) if n.get("graph")}
    for gid, edit in links.items():
        target = edit["target"]
        head, earlier = (model["occurrences"][key] for key in (gid, target))
        if (head["role"] != "subordinate_phonetic" or head["series"] != earlier["series"]
                or head["graph_tokens"] != earlier["graph_tokens"] or not head["graph_tokens"]
                or head["graphic_expression"] != edit["original"] or not edit["basis"].strip()
                or positions[target] >= positions[gid] or target in links):
            raise ValueError(f"Invalid repeated heading link: {gid}")
    return links


def reading_attestation_index(attestations):
    result = defaultdict(list)
    for witness in attestations.values():
        result[witness["reading"]].append(witness)
    return result


def reading_attestation_label(witnesses, registry):
    work = earliest_verified_work(witnesses)
    return registry["works"][work].get("label") if work else None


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


def comparison_arguments(comparison: dict) -> tuple[str, str]:
    readings = reviewed_surface(comparison["readings"], comparison.get("mc_comparison"))
    return comparison["graph"], ", ".join(rf"\dictreading{{{reading}}}" for reading in readings)


def reviewed_prose(note: dict) -> str:
    text, fragments, cursor = note["text"], [], 0
    for clause in note.get("clauses", ()):
        fragments.append(text[cursor:clause["start"]])
        if clause["kind"] in FANQIE_CLAUSES:
            cut = clause["fanqie"]
            fragments.append(clause["original"].removesuffix(cut))
            fragments.append(render_fanqie(cut_form(clause), cut))
        elif clause["kind"] == "reviewed_unpaired_fanqie":
            cut = clause["fanqie"]
            fragments.append(clause["original"].removesuffix(cut))
            if form := cut_form(clause):
                fragments.append(render_fanqie(form, cut_surface(clause)))
            else:
                fragments.append(rf"\dictcut{{{cut}}}")
        else:
            fragments.append(clause["public"])
        cursor = clause["end"]
    fragments.append(text[cursor:])
    text = apply_prose_edits("".join(fragments), note.get("mc_prose_edits", ()))
    return reviewed_surface(text, note.get("mc_surface_edit"))


def semantic_footnote(notes: dict, nid: str) -> str:
    note = notes[nid]
    if "body_note" in note:
        return "~" + reviewed_prose(notes[note["body_note"]])
    return reviewed_prose(note)


def prose_tokenizer(model: dict, registry: dict):
    aliases = title_aliases(registry)
    names = sorted((alias for alias in aliases if alias.isascii()), key=lambda alias: (-len(alias), alias))
    matcher = PROSE_MACRO
    if names:
        protected = r"""‘(?:[^’\n]|’(?=\w))*’|“[^”\n]*”|`[^'\n]*'|"[^"\n]*"|\[[^\]\n]*\]|https?://\S+|(?P<argument>\{)"""
        matcher = re.compile(PROSE_MACRO.pattern + "|" + protected
                             + r"|(?<![\w\\])(?P<bare_title>(?ai:" + "|".join(map(re.escape, names))
                             + r"))(?!\w)")
    return lambda text: prose_nodes(text, aliases, model["series"], matcher=matcher)


def title_markup(text: str, tokenize, registry: dict) -> str:
    return "".join(rf"\dictwork{{{registry['works'][node['work']]['pinyin']}}}"
                   if "work" in node else node.get("literal", node.get("baseline_markup", ""))
                   for node in tokenize(text))


def semantic_layout(model: dict, tokenize):
    for node in model["layout"]:
        if "archived_note" in node:
            continue
        if note_id := node.get("series_note"):
            note = model["notes"][note_id]
            if note["disposition"] != "internal":
                commentary = note["kind"] == "published_series_commentary"
                if commentary:
                    yield {"literal": r"\dictcommentary{"}
                text = pass3_prose(model, note_id, reviewed_prose(note))
                yield from tokenize(text)
                if commentary:
                    yield {"literal": "}"}
        else:
            yield node


def pass3_prose(model, note_id, text):
    for edit in model.get("pass3", {}).get("commentary", {}).get(note_id, ()):
        if text.count(edit["original"]) != 1 or not edit["basis"]:
            raise ValueError(f"Stale Pass 3 prose edit: {note_id}")
        text = text.replace(edit["original"], edit["form"], 1)
    return text


def footnote_surface(model, registry, tokenize, footnote):
    text = semantic_footnote(model["notes"], footnote)
    # These two inherited footnotes explicitly discuss graphic abstractions.
    text = text.replace("The provisional lateral leṅ follows", r"The provisional lateral \dictgraphicquote{leṅ} follows")
    text = text.replace(r"我 {\large{ṅay}} could", r"我 {\large{\dictgraphicquote{ṅay}}} could")
    return ("charfootnote", alphabetic_marker(model["notes"][footnote]["number"]),
            title_markup(pass3_prose(model, footnote, text), tokenize, registry))


def transliteration_surface(record: dict) -> tuple[str, str]:
    role = ("translitcomparison" if record.get("graphic_presentation", {}).get("comparison_only")
            else "translit")
    return role, graphic_transliteration(record)


def reading_gloss_surfaces(model, node, tokenize, registry):
    edit = model.get("pass3", {}).get("glosses", {}).get(node["reading"])
    sense = node.get("sense")
    if edit and sense == edit["original_sense"]:
        yield "gloss", title_markup(edit["english"], tokenize, registry)
        if note := edit.get("public_note"):
            yield "charfootnote", note["marker"], title_markup(note["text"], tokenize, registry)
    elif sense:
        yield "gloss", title_markup(model["senses"][sense]["english"], tokenize, registry)


def render_semantic(model: dict, registry: dict) -> str:
    nodes = []
    labels = set()
    tokenize = prose_tokenizer(model, registry)
    witnesses = reading_attestation_index(model.get("attestations", {}))
    links = heading_links(model)
    heading_targets = {edit["target"] for edit in links.values()}
    for node in semantic_layout(model, tokenize):
        if "literal" in node:
            literal = node["literal"]
            if edit := node.get("graphic_layer_edit"):
                if node.get("kind") != "legacy_presentation":
                    raise ValueError("Invalid reviewed legacy graphic layer")
                literal = reviewed_literal_layer(literal, *edit)
            if separator := node.get("mc_separator"):
                if literal != separator["original"]:
                    raise ValueError("Stale suppressed reading separator")
                literal = literal.replace(";", "", 1)
            literal = apply_prose_edits(literal, node.get("mc_prose_edits", ()))
            nodes.append(reviewed_surface(literal, node.get("mc_surface_edit")))
            continue
        if work := node.get("work"):
            nodes.append(rf"\dictwork{{{registry['works'][work]['pinyin']}}}")
            continue
        if target := node.get("cross_reference"):
            nodes.append(rf"\dictxref{{{target}}}")
            continue
        if fanqie := node.get("fanqie"):
            nodes.append(render_fanqie(display_mc({"transcription": node["interpretation"],
                                                   "mc_display": node.get("mc_display")})
                                       if node.get("interpretation") else None, fanqie))
            continue
        if cid := node.get("comparison"):
            graph, readings = comparison_arguments(model["comparisons"][cid])
            nodes.append(rf"\dictcomparison{{{graph}}}{{{readings}}}")
            continue
        if sense := node.get("sense_display"):
            nodes.append(r"\dictgloss{" + title_markup(model["senses"][sense]["english"], tokenize, registry) + "}")
            continue
        if graph := node.get("graph"):
            occurrence = model["occurrences"][graph]
            display = r"\dictgraph{" + occurrence["graphic_expression"] + "}"
            role = occurrence["role"]
            if role == "head":
                display = rf"\dicthead{{{display}}}"
            elif role == "subordinate_phonetic":
                display = rf"\dictsubhead{{{display}}}"
            if graph in links:
                display = rf"\dictgroup{{{display}}}{{{links[graph]['target']}}}"
            if graph in heading_targets:
                display = rf"\hypertarget{{{graph}}}{{}}" + display
            nodes.append(display)
            continue
        if root := node.get("root"):
            record = model["occurrences"][node["occurrence"]]["transliterations"][root]
            role, text = transliteration_surface(record)
            nodes.append(rf"\dict{role}{{{text}}}")
            if "graphic_addition" in record:
                nodes.append(r",\space ")
            continue
        if footnote := node.get("footnote"):
            _, marker, body = footnote_surface(model, registry, tokenize, footnote)
            nodes.append(rf"\dictcharfootnote{{{marker}}}{{{body}}}")
            continue
        reading = model["readings"][node["reading"]]
        if suppress_reading(node, reading):
            continue
        if model.get("mc_closeout") and reading.get("mc_review"):
            raise ValueError("Unresolved notation in an ordinary reading")
        nodes.append(rf"\dictreading{{{display_mc(reading)}}}")
        if label := reading_attestation_label(witnesses[node["reading"]], registry):
            nodes.append(rf"\dictattestation{{{label}}}")
            labels.add(label)
        for role, *args in reading_gloss_surfaces(model, node, tokenize, registry):
            nodes.append((r"\space" if role == "gloss" else "") + rf"\dict{role}" +
                         "".join("{" + arg + "}" for arg in args))
        nodes.append(node.get("italic_suffix", ""))
    text = "".join(nodes)
    head, sep, body = text.partition(r"\begin{document}")
    if not sep:
        raise ValueError("Editorial document layout has no document boundary")
    rows = []
    for item, row in zip(model.get("graphic_inventory", []), graphic_inventory_rows(model), strict=True):
        if inherited := item.get("inherited_note"):
            label_row = row.rsplit(" ", 1)[0]
            marker = label_row + " --- " + inherited
            body, replacements = re.subn(r"(?m)^" + re.escape(marker) + r"$", lambda _: label_row, body)
            if replacements != 1:
                raise ValueError(f"Graphic inventory note has no unique inherited row: {item['abbreviation']}")
        else:
            rows.append(row)
    if rows:
        if body.count(GRAPHIC_INVENTORY_END) != 1:
            raise ValueError("Graphic inventory list has no unique insertion point")
        body = body.replace(GRAPHIC_INVENTORY_END, "\n".join(rows) + "\n" + GRAPHIC_INVENTORY_END)
    for edit in model.get("pass3", {}).get("inventory_edits", ()):
        old = edit["original"]
        if not old or body.count(old) != 1 or not edit["basis"].strip():
            raise ValueError("Stale Pass 3 graphic inventory edit")
        left, marker, tail = body.partition(r"\markright{Schuessler Series}")
        if old not in left:
            raise ValueError("Graphic inventory edit outside the inventory")
        body = left.replace(old, edit["form"], 1) + marker + tail
    if labels:
        marker = r"\markright{Schuessler Series}"
        left, header, right = body.partition(marker)
        if not header:
            raise ValueError("No dictionary heading at which to declare source subscripts")
        works = "; ".join(rf"{work['label']} = \dictwork{{{work['pinyin']}}}"
                          for work in registry["works"].values() if work.get("label") in labels)
        body = left + header + "\n" + SOURCE_LEGEND + r"\noindent " + works + r".\par" + right
    if model.get("mc_closeout"):
        cover = r"{\Huge\bfseries A Chinese Historical Phonology Dictionary\par}"
        if body.count(cover) != 1:
            raise ValueError("No unique Pass 2 cover heading")
        body = body.replace(cover, cover + "\n" +
                            r"\vspace{1em}{\large Pass 2 Review Edition --- Pending Authorial Approval\par}"
                            "\n" + r"{Corrected Middle Chinese transcription. This is not the canonical edition.\par}")
        division = (r"Division-III syllables are marked with \texttt{i}, except where the initial or "
                    r"other notation already makes the category clear.")
        if body.count(division) != 1:
            raise ValueError("No unique inherited division-III explanation")
        body = body.replace(division, r"Division III is written \texttt{i}, including after the palatal "
                            r"glide initial \texttt{y}. For example, Baxter \dictmcquote{yengX} is "
                            r"\dictprosemc{yieṅX}.")
        if model.get("pass3"):
            body = body.replace("Pass 2 Review Edition --- Pending Authorial Approval", "Pass 3 Working Review")
            body = body.replace("Corrected Middle Chinese transcription. This is not the canonical edition.",
                                "Reading-specific glosses and local notes. This is not the canonical edition.")
    document = head + MACROS + sep + body
    if model.get("mc_closeout"):
        audit_mc_surfaces(document)
    return document


def suppress_reading(node, reading):
    if edit := node.get("mc_suppress"):
        if (set(node) != {"reading", "italic_prefix", "mc_suppress"}
                or edit["reading"] != node["reading"] or edit["original"] != reading["transcription"]
                or not edit["basis"].strip()):
            raise ValueError("Invalid or stale suppressed reading")
        return True
    return False


# The semantic proof still contains inherited italics for titles, terminology,
# graphic forms and Tibetan. No dictionary reading belongs on this list.
NON_MC_ITALICS = frozenset({
    "Odes", "Longkan shoujian", "Guangya", "ibid.", "Zihui bu", "Zhengzitong", "Zhuangzi",
    "Tongjian", "w", "wr", "xiéshēng", "lyṅ", "lym", "Song shu", "Zhou li", "Libu yunlüe",
    "Shi jing", "Hongwu zhengyun", "Libian", "Analects", "Nan Qi shu", "Tongdian",
    "Dictionary of Chinese Character Variants", "bse", "Xing zi ming chu", "Xingqing lun",
    "Xuanhe huapu", "Wulin jiushi", "Sisheng pianhai", "Zihui", "Wenyuan", "Jingdian shiwen",
    "Chongxiu Guangyun", "kǎishū", "xíngshēng", "Shuōwén", "Minimal Old Chinese and Later Han Chinese",
    "The Book of Odes", "Grammata Serica Recensa", "A Handbook of Old Chinese Phonology",
    "Old Chinese: A New Reconstruction", "aqua", "arbor", "dico", "manus", "'Phags-pa",
    "chóngniǔ", "go", "shengfu", "r-l", "m-",
})


def audit_mc_surfaces(document, *, analyses=None):
    """Scan every MC macro, including those nested inside footnotes and comparisons."""
    _, boundary, body = remove_comment_text(document).partition(r"\begin{document}")
    if not boundary:
        raise ValueError("Missing TeX body for MC audit")
    commands = re.compile(r"\\(dictreading|dictfanqie|dictprosemc|dictmcquote|textit|emph|itshape)\b")
    counts = {}
    line, position = 1, 0
    for match in commands.finditer(body):
        macro = match[1]
        if macro == "itshape" or body[match.end():match.end() + 1] != "{":
            raise ValueError(f"Unclassified italic or MC surface: {body[match.start():match.start()+70]!r}")
        form, _ = parse_braced(body, match.end())
        if macro in {"emph", "textit"}:
            if form not in NON_MC_ITALICS:
                raise ValueError(f"Unclassified italic surface: {form!r}")
        elif macro == "dictmcquote":
            if not form or not re.fullmatch(r"[a-zA-Zḫṅñśṣṭẓźḍṇɨəæɛ+・’'ʔꞏ]+", form):
                raise ValueError(f"Invalid literal MC quotation: {form!r}")
        else:
            analysis = validate_mc_display(form)
            if analyses is not None:
                line += body.count("\n", position, match.start())
                position = match.start()
                analyses.append({"macro": macro, "line": line,
                                 "form": form, **analysis})
        counts[macro] = counts.get(macro, 0) + 1
    for match in re.finditer(r"\\(dictcommentary|dictcharfootnote)\{", body):
        prose, _ = parse_braced(body, match.end() - 1)
        if match[1] == "dictcharfootnote":
            _, end = parse_braced(body, match.end() - 1)
            prose, _ = parse_braced(body, end)
        scope = "footnote" if match[1] == "dictcharfootnote" else "commentary"
        prose = re.sub(r"\\dict(?:reading|fanqie|prosemc|mcquote|graphicquote|translit|work)\{[^{}]+\}", "", prose)
        for token in re.findall(r"(?<![\w\\-])[a-zəɨṅḫśṣẓṭṇñḍź・XH]+(?!\w)", prose):
            if re.search(r"[a-z][XH]$", token):
                raise ValueError(f"Unmarked Middle Chinese in {scope}: {token!r}")
            if re.search(r"[əɨṅḫśṣẓṭṇñḍź・]|[a-z][XH]$", token):
                try:
                    validate_mc_display(token)
                except ValueError:
                    continue
                raise ValueError(f"Unmarked Middle Chinese in {scope}: {token!r}")
    return counts


def remove_comment_text(document: str) -> str:
    lines = []
    for physical_line in document.splitlines(keepends=True):
        line = physical_line.rstrip("\r\n")
        ending = physical_line[len(line):]
        code, comment = split_latex_comment(line)
        # Retain TeX's suppression of the end-of-line token.
        lines.append(code + ("%" if comment is not None else "") + ending)
    return "".join(lines)


def verify_semantic_surfaces(model: dict, registry: dict, document: str, *,
                             comments_removed: bool = False) -> dict[str, int]:
    """Check ordered lexical, comparative and footnote surfaces in emitted TeX."""
    expected = []
    tokenize = prose_tokenizer(model, registry)
    witnesses = reading_attestation_index(model.get("attestations", {}))
    for node in model["layout"]:
        if graph := node.get("graph"):
            expected.append(("graph", model["occurrences"][graph]["graphic_expression"]))
        elif root := node.get("root"):
            expected.append(transliteration_surface(
                model["occurrences"][node["occurrence"]]["transliterations"][root]))
        elif rid := node.get("reading"):
            reading = model["readings"][rid]
            if suppress_reading(node, reading):
                continue
            expected.append(("reading", display_mc(reading)))
            if label := reading_attestation_label(witnesses[rid], registry):
                expected.append(("attestation", label))
            expected.extend(reading_gloss_surfaces(model, node, tokenize, registry))
        elif fid := node.get("footnote"):
            expected.append(footnote_surface(model, registry, tokenize, fid))
        elif cid := node.get("comparison"):
            expected.append(("comparison", *comparison_arguments(model["comparisons"][cid])))
        if sense := node.get("sense_display"):
            expected.append(("gloss", title_markup(model["senses"][sense]["english"], tokenize, registry)))
    if comments_removed:
        expected = [tuple(remove_comment_text(value) for value in surface) for surface in expected]

    _, boundary, body = document.partition(r"\begin{document}")
    if not boundary:
        raise ValueError("Semantic proof has no document boundary")
    command = re.compile(r"(?<!\\)\\dict(graph|translit(?:comparison)?|reading|attestation|gloss|charfootnote|comparison)(?=\{)")
    actual = []
    end = 0
    for match in command.finditer(body):
        if match.start() < end:
            continue
        prefix = body[body.rfind("\n", 0, match.start()) + 1:match.start()]
        if split_latex_comment(prefix)[1] is not None:
            continue
        macro = match[1]
        argument, end = parse_braced(body, match.end())
        if macro in {"charfootnote", "comparison"}:
            text, end = parse_braced(body, end)
            actual.append((macro, argument, text))
        else:
            actual.append((macro, argument))
    for index, (seen, wanted) in enumerate(zip(actual, expected), 1):
        if seen != wanted:
            raise ValueError(f"Semantic TeX surface {index} differs from the inventory ({wanted[0]})")
    if len(actual) != len(expected):
        raise ValueError(f"Semantic TeX has {len(actual)} scholarly surfaces; expected {len(expected)}")
    if model.get("mc_closeout"):
        audit_mc_surfaces(document)
        regenerated = render_semantic(model, registry)
        if document != (remove_comment_text(regenerated) if comments_removed else regenerated):
            raise ValueError("Review differs from the audited MC rendering")
    return {role: sum(surface[0] == role for surface in actual)
            for role in sorted({surface[0] for surface in actual})}


def compile_review_pdf(document: str, output: Path, repository: Path = ROOT) -> None:
    with TemporaryDirectory(prefix="editorial-review-") as directory:
        work = Path(directory)
        (work / "book.tex").write_text(document, encoding="utf-8")
        for resource in ("asia.bib", "hard-character-images"):
            (work / resource).symlink_to(repository / resource)
        subprocess.run(["latexmk", "-xelatex", "-interaction=nonstopmode", "-halt-on-error",
                        "-no-shell-escape", "book.tex"], cwd=work, check=True)
        if "Missing character:" in (work / "book.log").read_text(encoding="utf-8", errors="replace"):
            raise ValueError("XeLaTeX reported missing characters in the editorial proof")
        shutil.copyfile(work / "book.pdf", output)


def check_pdf_series_destinations(pdf: Path, series: dict) -> int:
    expected = sorted(sid for sid, item in series.items() if item["kind"] in {"table", "cross_reference"})
    destinations = subprocess.run(["pdfinfo", "-dests", str(pdf)], check=True,
                                  text=True, capture_output=True).stdout
    printed = sorted(re.findall(r'"gsc-(\d\d-\d\d)"\s*$', destinations, re.MULTILINE))
    if printed != expected:
        missing, extra = set(expected) - set(printed), set(printed) - set(expected)
        duplicates = len(printed) - len(set(printed))
        raise ValueError(f"PDF series destinations differ: missing={sorted(missing)}, "
                         f"unexpected={sorted(extra)}, repeated={duplicates}")
    return len(printed)


def package_semantic_release(document: str, series: dict, directory: Path, inputs: dict) -> None:
    directory = directory.resolve()
    if directory.exists():
        raise FileExistsError(directory)
    with TemporaryDirectory(prefix=".editorial-release-", dir=directory.parent) as tmp:
        stage = Path(tmp) / "release"
        stage.mkdir()
        tex, pdf = stage / "book.tex", stage / "book.pdf"
        tex.write_text(document, encoding="utf-8")
        compile_review_pdf(document, pdf)
        destination_count = check_pdf_series_destinations(pdf, series)
        glyphs = ROOT / "hard-character-images"
        glyph_inputs = [(file.relative_to(glyphs).as_posix(), sha256(file.read_bytes()).hexdigest())
                        for file in sorted(glyphs.glob("*.png"))]

        def digest(value) -> str:
            return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode()).hexdigest()

        metadata = {
            **inputs,
            "active_series_destinations": destination_count,
            "bibliography_sha256": sha256((ROOT / "asia.bib").read_bytes()).hexdigest(),
            "glyph_set_sha256": digest(glyph_inputs),
            "artifacts": {file.name: sha256(file.read_bytes()).hexdigest() for file in (tex, pdf)},
            "tex_engine": subprocess.run(["xelatex", "--version"], check=True, text=True,
                                         capture_output=True).stdout.splitlines()[0],
        }
        (stage / "build-metadata.json").write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n",
                                                   encoding="utf-8")
        stage.rename(directory)


def build_release_candidate(model: dict, registry: dict, directory: Path) -> None:
    """Write public build products, never the input inventory or private provenance."""
    document = render_semantic(model, registry)
    surface_counts = verify_semantic_surfaces(model, registry, document)

    def digest(value) -> str:
        return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode()).hexdigest()

    # The separate migration summary is not part of the persisted store.
    inventory = {key: value for key, value in model.items() if key != "summary"}
    package_semantic_release(document, model["series"], directory, {
        "baseline_ref": model["baseline_ref"],
        "inventory_format_version": model["format_version"],
        "semantic_surface_counts": surface_counts,
        "inventory_sha256": digest(inventory),
        "registry_sha256": digest(registry),
    })


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--inventory", type=Path)
    source.add_argument("--publication", type=Path, help="reviewed public projection directory")
    destination = parser.add_mutually_exclusive_group(required=True)
    destination.add_argument("--output", type=Path)
    destination.add_argument("--release-dir", type=Path,
                             help="new directory for clean semantic TeX, PDF, and build metadata")
    parser.add_argument("--pdf-output", type=Path, help="compile in an isolated directory and copy the review PDF here")
    parser.add_argument("--compatibility", action="store_true", help="replay the original typography")
    args = parser.parse_args()
    if args.release_dir and (args.pdf_output or args.compatibility):
        parser.error("--release-dir always produces a clean semantic PDF; do not combine it with review flags")
    if args.publication:
        if not args.release_dir:
            parser.error("--publication requires --release-dir")
        from export_editorial_publication import load_publication

        document, publication = load_publication(args.publication)
        series = {sid: {"kind": "table"} for sid in publication["active_series"]}
        package_semantic_release(document, series, args.release_dir, {
            "publication_format_version": publication["format_version"],
            "publication_tex_sha256": publication["tex_sha256"],
            "semantic_surface_counts": publication["semantic_surface_counts"],
        })
        return
    if args.pdf_output and args.pdf_output.resolve() == args.output.resolve():
        parser.error("--pdf-output and --output must be different files")
    model = load_inventory(args.inventory)
    registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_bytes())
    validate_inventory(model, registry)
    if args.release_dir:
        build_release_candidate(model, registry, args.release_dir)
        return
    document = replay(model) if args.compatibility else render_semantic(model, registry)
    args.output.write_text(document, encoding="utf-8")
    if args.pdf_output:
        compile_review_pdf(document, args.pdf_output)


if __name__ == "__main__":
    main()
