from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import resolve_series_roots


DEFAULT_CURATION_DIR = "data/entries/curation"
DEFAULT_INTEGRATED_DIR = "data/entries/integrated_series"
DEFAULT_BS_GSR = "data/derived/bs_gsr.csv"
DEFAULT_OUT_JSON = "data/baxter_sagart/series_crosswalk_draft.json"
DEFAULT_OUT_REPORT = "reports/baxter_sagart_series_crosswalk.md"

WIKI_REFERENCE_URLS = [
    "https://en.wikiversity.org/wiki/Character_List_for_Karlgren%27s_GSR",
    "https://en.wikiversity.org/wiki/Character_List_for_Schuessler%27s_CGSR",
    "https://en.wikiversity.org/wiki/Character_List_for_Baxter%26Sagart",
    "https://en.wikibooks.org/w/index.php?title=Character_List_for_Karlgren%27s_GSR&oldid=3229525",
]

GSC_ID_RE = re.compile(r"\b\d{1,2}-\d{1,2}\b")
NOTE_COMBINE_RE = re.compile(r"combine Schuessler's (?P<body>[^.]+)\.", re.IGNORECASE)
NOTE_BAXTER_RE = re.compile(r"\b(Baxter|Sagart)\b", re.IGNORECASE)


def normalize_gsc_id(raw: str) -> str | None:
    match = GSC_ID_RE.search(raw.strip())
    if not match:
        return None
    left, _, right = match.group(0).partition("-")
    try:
        return f"{int(left):02d}-{int(right):02d}"
    except ValueError:
        return None


def gsc_sort_key(gsc_id: str) -> tuple[int, int, str]:
    left, _, right = gsc_id.partition("-")
    try:
        return (int(left), int(right), gsc_id)
    except ValueError:
        return (9999, 9999, gsc_id)


def parse_schuessler_ids_from_text(text: str) -> list[str]:
    normalized = []
    seen: set[str] = set()
    for match in GSC_ID_RE.finditer(text):
        value = normalize_gsc_id(match.group(0))
        if value and value not in seen:
            seen.add(value)
            normalized.append(value)
    return sorted(normalized, key=gsc_sort_key)


def compact_counts(counter: Counter[str]) -> dict[str, int]:
    return {key: counter[key] for key in sorted(counter)}


def summarize_hierarchy(entry: dict[str, Any]) -> tuple[dict[str, int], dict[str, int]]:
    status_counter: Counter[str] = Counter()
    source_counter: Counter[str] = Counter()
    for candidate in entry.get("proposed_additions", []) or []:
        hierarchy_assignment = candidate.get("hierarchy_assignment") or {}
        status = hierarchy_assignment.get("status")
        source = hierarchy_assignment.get("source")
        if status:
            status_counter[str(status)] += 1
        if source:
            source_counter[str(source)] += 1
    return compact_counts(status_counter), compact_counts(source_counter)


def extract_entry_head_character(entry: dict[str, Any]) -> str | None:
    tex_entry = entry.get("tex_entry") or {}
    tex_head = (tex_entry.get("head") or {}).get("characters") or []
    if tex_head:
        return str(tex_head[0])
    for candidate in entry.get("proposed_additions", []) or []:
        if candidate.get("character"):
            return str(candidate["character"])
    resolved = entry.get("resolved_series_root") or {}
    if resolved.get("character"):
        return str(resolved["character"])
    for candidate in entry.get("proposed_additions", []) or []:
        hierarchy_assignment = candidate.get("hierarchy_assignment") or {}
        if hierarchy_assignment.get("status") == "assigned-to-top-level" and candidate.get("character"):
            return str(candidate["character"])
    return None


def collect_bs_rows(entry: dict[str, Any]) -> list[dict[str, Any]]:
    deduped: dict[tuple[str, str, str], dict[str, Any]] = {}
    for candidate in entry.get("proposed_additions", []) or []:
        for row in candidate.get("bs_gsr_rows", []) or []:
            character = str(row.get("character") or "")
            gsr = str(row.get("gsr") or "")
            oc_bs = str(row.get("oc_bs") or "")
            key = (character, gsr, oc_bs)
            deduped.setdefault(key, row)
    return list(deduped.values())


def summarize_bs_evidence(bs_rows: list[dict[str, Any]]) -> dict[str, Any]:
    gsr_base_counts: Counter[str] = Counter()
    bs_root_counts: Counter[str] = Counter()
    bs_root_examples: dict[str, str] = {}
    for row in bs_rows:
        gsr_parts = resolve_series_roots.split_gsr(str(row.get("gsr") or "").strip())
        if gsr_parts is not None:
            gsr_base_counts[f"{gsr_parts[0]:04d}"] += 1
        root = resolve_series_roots.derive_oc_root(row.get("oc_bs"), mode="broad")
        if root:
            bs_root_counts[root] += 1
            bs_root_examples.setdefault(root, str(row.get("oc_bs") or ""))
    dominant_gsr_base = None
    dominant_gsr_share = 0.0
    if gsr_base_counts:
        base, count = sorted(gsr_base_counts.items(), key=lambda item: (-item[1], item[0]))[0]
        dominant_gsr_base = base
        dominant_gsr_share = count / max(1, sum(gsr_base_counts.values()))
    dominant_bs_root = None
    if bs_root_counts:
        dominant_bs_root = sorted(bs_root_counts.items(), key=lambda item: (-item[1], item[0]))[0][0]
    return {
        "gsr_base_counts": compact_counts(gsr_base_counts),
        "dominant_gsr_base": dominant_gsr_base,
        "dominant_gsr_share": round(dominant_gsr_share, 4),
        "bs_root_counts": compact_counts(bs_root_counts),
        "bs_root_examples": bs_root_examples,
        "dominant_bs_root": dominant_bs_root,
    }


def summarize_entry(entry: dict[str, Any]) -> dict[str, Any]:
    entry_id = str(entry.get("id") or "")
    schuessler = entry.get("schuessler") or {}
    resolved = entry.get("resolved_series_root") or {}
    hierarchy_status_counts, hierarchy_source_counts = summarize_hierarchy(entry)
    bs_rows = collect_bs_rows(entry)
    bs_summary = summarize_bs_evidence(bs_rows)
    candidate_characters = [
        str(candidate["character"])
        for candidate in entry.get("proposed_additions", []) or []
        if candidate.get("character")
    ]
    return {
        "id": entry_id,
        "packet_kind": entry.get("packet_kind"),
        "rhyme_section": int(schuessler.get("rhyme_section") or entry_id.partition("-")[0]),
        "series_number": int(schuessler.get("series_number") or entry_id.partition("-")[2]),
        "head_character": extract_entry_head_character(entry),
        "current_root": resolved.get("root"),
        "current_display_root": resolved.get("display_root"),
        "root_source": resolved.get("source"),
        "candidate_character_count": len(candidate_characters),
        "candidate_characters_sample": candidate_characters[:12],
        "hierarchy_status_counts": hierarchy_status_counts,
        "hierarchy_source_counts": hierarchy_source_counts,
        "bs_row_count": len(bs_rows),
        "bs_character_count": len({row.get("character") for row in bs_rows if row.get("character")}),
        **bs_summary,
    }


def load_note_merges(integrated_dir: Path) -> tuple[list[dict[str, Any]], dict[str, list[str]]]:
    merge_groups: list[dict[str, Any]] = []
    baxter_notes_by_entry: dict[str, list[str]] = defaultdict(list)
    for path in sorted(integrated_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        entry_id = str(data.get("id") or path.stem)
        for note in data.get("normalized_notes", []) or []:
            text = str(note.get("text") or "").strip()
            if not text:
                continue
            if NOTE_BAXTER_RE.search(text):
                baxter_notes_by_entry[entry_id].append(text)
            if not NOTE_COMBINE_RE.search(text):
                continue
            member_ids = parse_schuessler_ids_from_text(text)
            if len(member_ids) < 2:
                continue
            merge_groups.append(
                {
                    "source_entry_id": entry_id,
                    "text": text,
                    "member_gsc_ids": member_ids,
                }
            )
    deduped: dict[tuple[str, ...], dict[str, Any]] = {}
    for group in merge_groups:
        key = tuple(group["member_gsc_ids"])
        deduped.setdefault(key, group)
    ordered_groups = sorted(deduped.values(), key=lambda item: gsc_sort_key(item["member_gsc_ids"][0]))
    normalized_notes = {
        key: sorted(set(values))
        for key, values in baxter_notes_by_entry.items()
    }
    return ordered_groups, normalized_notes


def build_note_merge_groups(
    note_merges: list[dict[str, Any]],
    summary_by_id: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    groups: list[dict[str, Any]] = []
    for index, note_group in enumerate(note_merges, start=1):
        members = sorted(note_group["member_gsc_ids"], key=gsc_sort_key)
        primary = members[0]
        primary_summary = summary_by_id.get(primary, {})
        in_curation = [member for member in members if member in summary_by_id]
        root_values = [
            summary_by_id[member].get("current_root")
            for member in in_curation
            if summary_by_id[member].get("current_root")
        ]
        groups.append(
            {
                "bs_group_id": f"draft-bs-note-{index:04d}",
                "group_kind": "explicit_note_merge",
                "status": "draft",
                "primary_gsc_id": primary,
                "member_gsc_ids": members,
                "bs_head_graph": primary_summary.get("head_character"),
                "bs_reconstructed_basis": "Hand-authored note citing Baxter-Sagart merger.",
                "nathan_root_proposal": primary_summary.get("current_root"),
                "action": "merge-under-primary",
                "confidence": "high",
                "evidence": [
                    {
                        "type": "repo-data",
                        "source": f"data/entries/integrated_series/{note_group['source_entry_id']}.json",
                        "summary": note_group["text"],
                    }
                ],
                "notes": (
                    "Explicit Baxter-Sagart merge note in hand-authored material. "
                    f"Roots currently attested in curation members: {', '.join(sorted(set(root_values))) or 'none'}."
                ),
            }
        )
    return groups


def confidence_for_dominant_group(
    member_summaries: list[dict[str, Any]],
    *,
    average_share: float,
) -> str:
    roots = {summary.get("current_root") for summary in member_summaries if summary.get("current_root")}
    if len(member_summaries) == 1 and average_share >= 0.75:
        return "high"
    if len(member_summaries) > 1 and average_share >= 0.75 and len(roots) <= 2:
        return "high"
    if average_share >= 0.55:
        return "medium"
    return "low"


def action_for_dominant_group(
    member_summaries: list[dict[str, Any]],
    *,
    average_share: float,
) -> str:
    if len(member_summaries) == 1:
        return "keep-as-schussler"
    if average_share >= 0.55 and len(member_summaries) <= 8:
        return "merge-under-primary"
    return "needs-human-review"


def build_dominant_base_groups(
    entry_summaries: list[dict[str, Any]],
    *,
    bs_gsr_base_counts: Counter[str],
    baxter_notes_by_entry: dict[str, list[str]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    unmapped: list[dict[str, Any]] = []
    for summary in entry_summaries:
        dominant_base = summary.get("dominant_gsr_base")
        if dominant_base:
            grouped[str(dominant_base)].append(summary)
        else:
            unmapped.append(summary)

    groups: list[dict[str, Any]] = []
    for base, members in sorted(grouped.items(), key=lambda item: gsc_sort_key(sorted(item[1], key=lambda e: gsc_sort_key(e["id"]))[0]["id"])):
        member_summaries = sorted(members, key=lambda item: gsc_sort_key(item["id"]))
        member_ids = [item["id"] for item in member_summaries]
        primary_summary = member_summaries[0]
        average_share = sum(item.get("dominant_gsr_share") or 0.0 for item in member_summaries) / len(member_summaries)
        action = action_for_dominant_group(member_summaries, average_share=average_share)
        confidence = confidence_for_dominant_group(member_summaries, average_share=average_share)
        evidence = [
            {
                "type": "repo-data",
                "source": "data/entries/curation/*.json (embedded bs_gsr_rows)",
                "summary": (
                    f"Dominant GSR base {base} spans {len(member_ids)} GSC entries; "
                    f"average member share {average_share:.2f}."
                ),
            },
            {
                "type": "repo-data",
                "source": "data/derived/bs_gsr.csv",
                "summary": f"GSR base {base} appears in {bs_gsr_base_counts.get(base, 0)} rows in imported BS/GSR data.",
            },
        ]
        note_snippets = []
        for member_id in member_ids:
            note_snippets.extend(baxter_notes_by_entry.get(member_id, []))
        if note_snippets:
            evidence.append(
                {
                    "type": "repo-note",
                    "source": "data/entries/integrated_series/*.json normalized_notes",
                    "summary": sorted(set(note_snippets))[0],
                }
            )
        dominant_roots = sorted(
            {
                root
                for summary in member_summaries
                for root in summary.get("bs_root_counts", {}).keys()
            }
        )
        groups.append(
            {
                "bs_group_id": f"draft-bs-gsr-{base}",
                "group_kind": "dominant_gsr_base",
                "status": "draft",
                "primary_gsc_id": primary_summary["id"],
                "member_gsc_ids": member_ids,
                "bs_head_graph": primary_summary.get("head_character"),
                "bs_reconstructed_basis": (
                    f"Dominant GSR base {base}; BS-derived roots in members: {', '.join(dominant_roots[:8]) or 'none'}"
                ),
                "nathan_root_proposal": primary_summary.get("current_root"),
                "action": action,
                "confidence": confidence,
                "evidence": evidence,
                "notes": (
                    "Current rendering keeps separate GSC entries. "
                    f"Member heads: {', '.join(str(item.get('head_character') or '?') for item in member_summaries[:8])}."
                ),
            }
        )

    unmapped_groups: list[dict[str, Any]] = []
    for index, summary in enumerate(sorted(unmapped, key=lambda item: gsc_sort_key(item["id"])), start=1):
        unmapped_groups.append(
            {
                "bs_group_id": f"draft-bs-unmapped-{index:04d}",
                "group_kind": "unmapped",
                "status": "draft",
                "primary_gsc_id": summary["id"],
                "member_gsc_ids": [summary["id"]],
                "bs_head_graph": summary.get("head_character"),
                "bs_reconstructed_basis": "No dominant BS/GSR base in packet-linked BS evidence.",
                "nathan_root_proposal": summary.get("current_root"),
                "action": "needs-human-review",
                "confidence": "low",
                "evidence": [
                    {
                        "type": "repo-data",
                        "source": "data/entries/curation/*.json",
                        "summary": "No usable BS/GSR evidence rows linked to this packet for a dominant grouping.",
                    }
                ],
                "notes": "Keep Schuessler placement for now and review manually against external B&S material.",
            }
        )

    return groups, unmapped_groups


def build_split_candidates(entry_summaries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    split_groups: list[dict[str, Any]] = []
    for summary in sorted(entry_summaries, key=lambda item: gsc_sort_key(item["id"])):
        base_counts = summary.get("gsr_base_counts", {})
        if not base_counts:
            continue
        total = sum(base_counts.values())
        significant = [
            (base, count)
            for base, count in sorted(base_counts.items(), key=lambda item: (-item[1], item[0]))
            if count >= 2 and (count / total) >= 0.25
        ]
        if len(significant) < 2:
            continue
        confidence = "medium" if len(significant) == 2 else "low"
        split_groups.append(
            {
                "bs_group_id": f"draft-bs-split-{summary['id']}",
                "group_kind": "split_candidate",
                "status": "draft",
                "primary_gsc_id": summary["id"],
                "member_gsc_ids": [summary["id"]],
                "bs_head_graph": summary.get("head_character"),
                "bs_reconstructed_basis": (
                    "Multiple substantial BS/GSR base clusters in one Schuessler packet: "
                    + ", ".join(f"{base}:{count}" for base, count in significant)
                ),
                "nathan_root_proposal": summary.get("current_root"),
                "action": "split-schussler-series",
                "confidence": confidence,
                "evidence": [
                    {
                        "type": "repo-data",
                        "source": "data/entries/curation/*.json (embedded bs_gsr_rows)",
                        "summary": f"Significant base counts: {', '.join(f'{base}:{count}' for base, count in significant)}.",
                    }
                ],
                "notes": "Draft split candidate only; keep current rendering unchanged until reviewed.",
            }
        )
    return split_groups


def summarize_crosswalk(groups: list[dict[str, Any]], gsc_examined: int) -> dict[str, Any]:
    by_action = Counter(group["action"] for group in groups)
    by_confidence = Counter(group["confidence"] for group in groups)
    return {
        "gsc_series_examined": gsc_examined,
        "group_count": len(groups),
        "by_action": compact_counts(by_action),
        "by_confidence": compact_counts(by_confidence),
        "exact_match_count": by_action.get("keep-as-schussler", 0),
        "merge_count": by_action.get("merge-under-primary", 0),
        "split_count": by_action.get("split-schussler-series", 0),
        "needs_review_count": by_action.get("needs-human-review", 0),
    }


def group_table(lines: list[str], groups: list[dict[str, Any]], *, limit: int | None = None) -> None:
    lines.extend(
        [
            "| B&S group | primary GSC | member GSC IDs | Schuessler heads | proposed Nathan root | action | confidence | evidence | notes |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    shown_groups = groups if limit is None else groups[:limit]
    for group in shown_groups:
        heads = group.get("member_heads") or []
        if not heads:
            heads = []
        evidence_tags = ", ".join(sorted({item.get("type", "?") for item in group.get("evidence", [])}))
        lines.append(
            "| `{}` | `{}` | `{}` | `{}` | `{}` | `{}` | `{}` | {} | {} |".format(
                group["bs_group_id"],
                group["primary_gsc_id"],
                ", ".join(group["member_gsc_ids"]),
                ", ".join(heads) or "-",
                group.get("nathan_root_proposal") or "-",
                group["action"],
                group["confidence"],
                evidence_tags or "-",
                group.get("notes", "").replace("\n", " "),
            )
        )
    if limit is not None and len(groups) > limit:
        lines.append("")
        lines.append(f"_Showing first {limit} of {len(groups)} rows._")


def render_report(
    *,
    metadata: dict[str, Any],
    groups: list[dict[str, Any]],
    summary_by_id: dict[str, dict[str, Any]],
) -> str:
    for group in groups:
        group["member_heads"] = [
            str(summary_by_id.get(member, {}).get("head_character") or "?")
            for member in group["member_gsc_ids"]
        ]

    high_exact = [
        group
        for group in groups
        if group["action"] == "keep-as-schussler" and group["confidence"] == "high"
    ]
    high_mergers = [
        group
        for group in groups
        if group["action"] == "merge-under-primary" and group["confidence"] == "high"
    ]
    possible_mergers = [
        group
        for group in groups
        if len(group["member_gsc_ids"]) > 1
        and (
            group["action"] == "needs-human-review"
            or (group["action"] == "merge-under-primary" and group["confidence"] != "high")
        )
    ]
    split_candidates = [group for group in groups if group["action"] == "split-schussler-series"]
    hierarchy_conflicts = [group for group in groups if group["action"] == "merge-under-primary" and len(group["member_gsc_ids"]) > 1]

    root_change_cases: list[dict[str, Any]] = []
    for group in hierarchy_conflicts:
        primary_root = summary_by_id.get(group["primary_gsc_id"], {}).get("current_root")
        if not primary_root:
            continue
        changed = []
        for member in group["member_gsc_ids"]:
            member_root = summary_by_id.get(member, {}).get("current_root")
            if member_root and member_root != primary_root:
                changed.append((member, member_root))
        if changed:
            root_change_cases.append(
                {
                    "group": group["bs_group_id"],
                    "primary": group["primary_gsc_id"],
                    "primary_root": primary_root,
                    "changed_members": changed,
                    "estimated_numbering_impacted_entries": len(changed),
                }
            )

    lines = [
        "# Baxter-Sagart series crosswalk (draft)",
        "",
        "- This is a non-invasive analytic layer. GSC IDs remain the stable reference organization.",
        "- All groups are draft proposals; no rendered entry movement is applied in this pass.",
        f"- Generated at: {metadata['generated_at']}",
        f"- GSC series examined from curation packets: {metadata['summary']['gsc_series_examined']}",
        "",
        "## Summary",
        "",
        f"- Proposed exact matches (`keep-as-schussler`): {metadata['summary']['exact_match_count']}",
        f"- Proposed mergers (`merge-under-primary`): {metadata['summary']['merge_count']}",
        f"- Proposed splits (`split-schussler-series`): {metadata['summary']['split_count']}",
        f"- Needs human review: {metadata['summary']['needs_review_count']}",
        "",
        "## Sources consulted for this draft",
        "",
        "- Repository data: `data/entries/curation/*.json`, `data/entries/integrated_series/*.json`, `data/derived/bs_gsr.csv`.",
        "- Hand-authored B&S note evidence from integrated notes (for explicit merge hints).",
        "- Located wiki references (for review context, not auto-applied as migration rules):",
    ]
    for source in metadata["external_references"]:
        lines.append(f"  - {source['url']} (retrieved {source['retrieved_at']})")

    lines.extend(
        [
            "",
            "## High-confidence exact matches",
            "",
        ]
    )
    group_table(lines, sorted(high_exact, key=lambda item: gsc_sort_key(item["primary_gsc_id"])), limit=40)

    lines.extend(
        [
            "",
            "## High-confidence mergers",
            "",
        ]
    )
    group_table(lines, sorted(high_mergers, key=lambda item: gsc_sort_key(item["primary_gsc_id"])), limit=40)

    lines.extend(
        [
            "",
            "## Possible mergers needing review",
            "",
        ]
    )
    group_table(lines, sorted(possible_mergers, key=lambda item: gsc_sort_key(item["primary_gsc_id"])), limit=60)

    lines.extend(
        [
            "",
            "## Possible splits needing review",
            "",
        ]
    )
    group_table(lines, sorted(split_candidates, key=lambda item: gsc_sort_key(item["primary_gsc_id"])), limit=60)

    lines.extend(
        [
            "",
            "## Cases where Wikiversity/B&S evidence conflicts with current rendered hierarchy",
            "",
            f"- Candidate merger groups that would conflict with current one-GSC-one-entry placement: {len(hierarchy_conflicts)}",
        ]
    )
    if hierarchy_conflicts:
        lines.append("")
        lines.append("| Group | Primary GSC | Secondary GSC IDs |")
        lines.append("| --- | --- | --- |")
        for group in sorted(hierarchy_conflicts, key=lambda item: gsc_sort_key(item["primary_gsc_id"]))[:80]:
            secondary = [member for member in group["member_gsc_ids"] if member != group["primary_gsc_id"]]
            lines.append(f"| `{group['bs_group_id']}` | `{group['primary_gsc_id']}` | `{', '.join(secondary)}` |")

    lines.extend(
        [
            "",
            "## Cases where current root transcription would change",
            "",
            "| Group | Primary root | Affected entries (current root) | Estimated numbering impact | Confidence |",
            "| --- | --- | --- | ---: | --- |",
        ]
    )
    if root_change_cases:
        for case in root_change_cases[:120]:
            changed = ", ".join(f"{entry}:{root}" for entry, root in case["changed_members"])
            confidence = next((group["confidence"] for group in groups if group["bs_group_id"] == case["group"]), "low")
            lines.append(
                f"| `{case['group']}` | `{case['primary_root']}` | {changed} | {case['estimated_numbering_impacted_entries']} | `{confidence}` |"
            )
    else:
        lines.append("| - | - | - | 0 | - |")

    lines.extend(
        [
            "",
            "## Cases where current subscript numbering might change",
            "",
            "- Numbering impacts are not applied in this draft. The table above lists estimated affected entries if the merge proposal were later adopted.",
        ]
    )

    return "\n".join(lines) + "\n"


def load_bs_gsr_base_counts(path: Path) -> Counter[str]:
    counter: Counter[str] = Counter()
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            gsr_parts = resolve_series_roots.split_gsr(str(row.get("normalized_gsr") or row.get("gsr_raw") or "").strip())
            if gsr_parts is not None:
                counter[f"{gsr_parts[0]:04d}"] += 1
    return counter


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build draft Baxter-Sagart to Schuessler/GSC crosswalk reports.")
    parser.add_argument("--curation-dir", default=DEFAULT_CURATION_DIR)
    parser.add_argument("--integrated-dir", default=DEFAULT_INTEGRATED_DIR)
    parser.add_argument("--bs-gsr", default=DEFAULT_BS_GSR)
    parser.add_argument("--out-json", default=DEFAULT_OUT_JSON)
    parser.add_argument("--out-report", default=DEFAULT_OUT_REPORT)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    curation_dir = Path(args.curation_dir)
    integrated_dir = Path(args.integrated_dir)
    bs_gsr_path = Path(args.bs_gsr)
    out_json = Path(args.out_json)
    out_report = Path(args.out_report)

    entries = [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(curation_dir.glob("*.json"))
    ]
    entry_summaries = [summarize_entry(entry) for entry in entries]
    summary_by_id = {summary["id"]: summary for summary in entry_summaries}
    note_merges, baxter_notes_by_entry = load_note_merges(integrated_dir)
    bs_gsr_base_counts = load_bs_gsr_base_counts(bs_gsr_path)

    note_groups = build_note_merge_groups(note_merges, summary_by_id)
    dominant_groups, unmapped_groups = build_dominant_base_groups(
        entry_summaries,
        bs_gsr_base_counts=bs_gsr_base_counts,
        baxter_notes_by_entry=baxter_notes_by_entry,
    )
    split_groups = build_split_candidates(entry_summaries)

    groups = note_groups + dominant_groups + split_groups + unmapped_groups
    groups = sorted(
        groups,
        key=lambda item: (
            gsc_sort_key(item["primary_gsc_id"]),
            item["bs_group_id"],
        ),
    )

    generated_at = datetime.now(timezone.utc).isoformat()
    metadata = {
        "generated_at": generated_at,
        "status": "draft",
        "source_inputs": {
            "curation_dir": str(curation_dir),
            "integrated_dir": str(integrated_dir),
            "bs_gsr": str(bs_gsr_path),
        },
        "external_references": [
            {"url": url, "retrieved_at": generated_at}
            for url in WIKI_REFERENCE_URLS
        ],
    }
    metadata["summary"] = summarize_crosswalk(groups, len(entry_summaries))

    payload = {
        **metadata,
        "groups": groups,
        "entry_summaries": sorted(entry_summaries, key=lambda item: gsc_sort_key(item["id"])),
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    report_text = render_report(metadata=metadata, groups=groups, summary_by_id=summary_by_id)
    out_report.parent.mkdir(parents=True, exist_ok=True)
    out_report.write_text(report_text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
