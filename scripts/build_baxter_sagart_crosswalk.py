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
DEFAULT_OUT_DOSSIER_REPORT = "reports/baxter_sagart_migration_dossiers.md"

WIKI_REFERENCE_URLS = [
    "https://en.wikiversity.org/wiki/Character_List_for_Karlgren%27s_GSR",
    "https://en.wikiversity.org/wiki/Character_List_for_Schuessler%27s_CGSR",
    "https://en.wikiversity.org/wiki/Character_List_for_Baxter%26Sagart",
    "https://en.wikibooks.org/w/index.php?title=Character_List_for_Karlgren%27s_GSR&oldid=3229525",
]

LOCAL_BS_2014_SOURCE_CANDIDATES = [
    {
        "label": "Baxter & Sagart 2014 English PDF",
        "path": "/Volumes/Green SSD/Library/Authors alphabetical/Baxter/Baxter & Sagart 2014 Old_Chinese_A_New_Reconstruction.pdf",
    },
    {
        "label": "Baxter & Sagart 2014 Chinese translation PDF",
        "path": "/Volumes/Green SSD/Library/Authors alphabetical/Baxter/Baxter & Sagart 2014 上古汉语音系构拟（北大翻译版）.pdf",
    },
]

SAFE_PILOT_MEMBER_SETS = {
    frozenset(("04-26", "04-29")),
    frozenset(("05-37", "13-74")),
    frozenset(("15-07", "27-20")),
    frozenset(("30-19", "30-20")),
}

STRONG_EVIDENCE_TYPES = {
    "explicit-bs-note",
    "oc-root-pattern",
    "repo-internal-current-root",
    "baxter-sagart-book",
    "baxter-sagart-database",
    "palaeographic-literature",
    "baxter-sagart-database",
}

MERGE_OR_SPLIT_ACTIONS = {"merge-under-primary", "split-schussler-series"}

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
        "candidate_characters_sample": candidate_characters[:20],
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
    normalized_notes = {key: sorted(set(values)) for key, values in baxter_notes_by_entry.items()}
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
    for base, members in sorted(
        grouped.items(),
        key=lambda item: gsc_sort_key(sorted(item[1], key=lambda entry: gsc_sort_key(entry["id"]))[0]["id"]),
    ):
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
                    f"Dominant GSR base {base}; BS-derived roots in members: {', '.join(dominant_roots[:10]) or 'none'}"
                ),
                "nathan_root_proposal": primary_summary.get("current_root"),
                "action": action,
                "confidence": confidence,
                "evidence": evidence,
                "notes": (
                    "Current rendering keeps separate GSC entries. "
                    f"Member heads: {', '.join(str(item.get('head_character') or '?') for item in member_summaries[:12])}."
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


def load_bs_gsr_catalog(path: Path) -> dict[str, Any]:
    base_counts: Counter[str] = Counter()
    base_pages: dict[str, set[int]] = defaultdict(set)
    base_oc_examples: dict[str, list[str]] = defaultdict(list)
    for row in csv.DictReader(path.open("r", encoding="utf-8", newline="")):
        gsr_text = str(row.get("normalized_gsr") or row.get("gsr_raw") or "").strip()
        gsr_parts = resolve_series_roots.split_gsr(gsr_text)
        if gsr_parts is None:
            continue
        base = f"{gsr_parts[0]:04d}"
        base_counts[base] += 1
        page_text = str(row.get("source_page_number") or "").strip()
        if page_text.isdigit():
            base_pages[base].add(int(page_text))
        oc_bs = str(row.get("oc_bs") or "").strip()
        if oc_bs and oc_bs not in base_oc_examples[base] and len(base_oc_examples[base]) < 10:
            base_oc_examples[base].append(oc_bs)
    return {
        "base_counts": base_counts,
        "base_pages": {base: sorted(pages) for base, pages in base_pages.items()},
        "base_oc_examples": dict(base_oc_examples),
    }


def load_bs_gsr_base_counts(path: Path) -> Counter[str]:
    return Counter(load_bs_gsr_catalog(path)["base_counts"])


def format_page_locator(pages: list[int]) -> str:
    if not pages:
        return "page unknown"
    if len(pages) == 1:
        return f"p. {pages[0]}"
    return f"pp. {pages[0]}-{pages[-1]}"


def detect_local_baxter_sagart_sources() -> list[dict[str, str]]:
    found: list[dict[str, str]] = []
    for source in LOCAL_BS_2014_SOURCE_CANDIDATES:
        path = Path(source["path"])
        if path.exists():
            found.append(
                {
                    "source": source["label"],
                    "file_name": path.name,
                }
            )
    return found


def proposal_groups_for_review(groups: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [group for group in groups if group.get("action") in MERGE_OR_SPLIT_ACTIONS]


def build_connected_components(
    proposal_groups: list[dict[str, Any]],
    *,
    summary_by_id: dict[str, dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, str], dict[str, list[str]]]:
    member_to_groups: dict[str, set[str]] = defaultdict(set)
    group_by_id = {group["bs_group_id"]: group for group in proposal_groups}
    parent: dict[str, str] = {}

    def find(node: str) -> str:
        parent.setdefault(node, node)
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    def union(left: str, right: str) -> None:
        left_root = find(left)
        right_root = find(right)
        if left_root == right_root:
            return
        if left_root < right_root:
            parent[right_root] = left_root
        else:
            parent[left_root] = right_root

    for group in proposal_groups:
        members = sorted(set(group.get("member_gsc_ids") or []), key=gsc_sort_key)
        if not members:
            continue
        first = members[0]
        parent.setdefault(first, first)
        for member in members:
            member_to_groups[member].add(group["bs_group_id"])
            parent.setdefault(member, member)
            union(first, member)

    raw_components: dict[str, list[str]] = defaultdict(list)
    for member in parent:
        raw_components[find(member)].append(member)

    component_members = sorted(
        [sorted(values, key=gsc_sort_key) for values in raw_components.values()],
        key=lambda members: gsc_sort_key(members[0]),
    )

    components: list[dict[str, Any]] = []
    group_to_component: dict[str, str] = {}
    for index, members in enumerate(component_members, start=1):
        component_id = f"cc-{index:04d}"
        source_group_ids = sorted(
            {group_id for member in members for group_id in member_to_groups[member]},
            key=lambda group_id: (gsc_sort_key(group_by_id[group_id]["primary_gsc_id"]), group_id),
        )
        for group_id in source_group_ids:
            group_to_component[group_id] = component_id
        actions = sorted({group_by_id[group_id]["action"] for group_id in source_group_ids})
        root_map = {member: summary_by_id.get(member, {}).get("current_root") for member in members}
        distinct_roots = sorted({root for root in root_map.values() if root})
        root_conflicts = []
        if len(distinct_roots) > 1:
            root_conflicts = [
                f"{member}:{root_map[member]}"
                for member in members
                if root_map.get(member)
            ]
        overlap_members = sorted(
            [member for member in members if len(member_to_groups[member]) > 1],
            key=gsc_sort_key,
        )
        has_merge = "merge-under-primary" in actions
        has_split = "split-schussler-series" in actions
        if overlap_members or (has_merge and has_split):
            recommended = "overlap-review"
        elif has_split:
            recommended = "split-review"
        elif has_merge and len(distinct_roots) > 1:
            recommended = "root-changing-review"
        else:
            recommended = "note-only-for-now"
        components.append(
            {
                "component_id": component_id,
                "member_gsc_ids": members,
                "source_group_ids": source_group_ids,
                "actions_represented": actions,
                "root_conflicts": root_conflicts,
                "overlap_member_gsc_ids": overlap_members,
                "recommended_handling": recommended,
            }
        )

    normalized_member_to_groups = {
        member: sorted(group_ids, key=lambda group_id: (gsc_sort_key(group_by_id[group_id]["primary_gsc_id"]), group_id))
        for member, group_ids in member_to_groups.items()
    }
    return components, group_to_component, normalized_member_to_groups


def collect_group_dominant_bases(
    group: dict[str, Any],
    *,
    summary_by_id: dict[str, dict[str, Any]],
    bs_catalog: dict[str, Any],
) -> list[str]:
    base_counter: Counter[str] = Counter()
    for member in group["member_gsc_ids"]:
        summary = summary_by_id.get(member, {})
        for base, count in (summary.get("gsr_base_counts") or {}).items():
            try:
                base_counter[str(base)] += int(count)
            except (TypeError, ValueError):
                continue
    if not base_counter and group.get("group_kind") == "dominant_gsr_base":
        group_base = str(group["bs_group_id"]).rsplit("-", 1)[-1]
        if group_base.isdigit():
            base_counter[group_base] = 1
    dominant: list[str] = []
    for base, count in base_counter.most_common(4):
        pages = bs_catalog.get("base_pages", {}).get(base, [])
        dominant.append(f"{base} (n={count}; {format_page_locator(pages)})")
    return dominant


def collect_group_oc_examples(
    group: dict[str, Any],
    *,
    summary_by_id: dict[str, dict[str, Any]],
    bs_catalog: dict[str, Any],
    dominant_bases: list[str],
    limit: int = 8,
) -> list[str]:
    examples: list[str] = []
    seen: set[str] = set()
    for member in group["member_gsc_ids"]:
        summary = summary_by_id.get(member, {})
        for root, oc in (summary.get("bs_root_examples") or {}).items():
            text = f"{root} <- {oc}" if oc else str(root)
            if text and text not in seen:
                seen.add(text)
                examples.append(text)
            if len(examples) >= limit:
                return examples
    for base_description in dominant_bases:
        base = base_description.partition(" ")[0]
        for oc in bs_catalog.get("base_oc_examples", {}).get(base, []):
            text = f"{base}:{oc}"
            if text not in seen:
                seen.add(text)
                examples.append(text)
            if len(examples) >= limit:
                return examples
    return examples


def collect_candidate_characters_for_group(
    group: dict[str, Any],
    *,
    summary_by_id: dict[str, dict[str, Any]],
    limit: int = 20,
) -> list[str]:
    candidates: list[str] = []
    seen: set[str] = set()
    for member in group["member_gsc_ids"]:
        summary = summary_by_id.get(member, {})
        head = summary.get("head_character")
        if head and head not in seen:
            seen.add(head)
            candidates.append(str(head))
        for character in summary.get("candidate_characters_sample", []) or []:
            if character and character not in seen:
                seen.add(character)
                candidates.append(str(character))
            if len(candidates) >= limit:
                return candidates
    return candidates


def roots_nearly_identical(roots: list[str]) -> bool:
    normalized = {root.strip() for root in roots if root and root.strip()}
    return len(normalized) <= 1


def classify_evidence_types(
    *,
    group: dict[str, Any],
    member_ids: list[str],
    roots_are_close: bool,
    has_repo_note: bool,
    local_bs_sources_found: bool,
) -> list[str]:
    evidence_types: set[str] = set()
    if group.get("group_kind") == "explicit_note_merge":
        evidence_types.add("explicit-bs-note")
        evidence_types.add("wikiversity-bs-note")
    if group.get("group_kind") == "dominant_gsr_base":
        evidence_types.add("bs-gsr-base-cluster")
        evidence_types.add("baxter-sagart-database")
    if has_repo_note:
        evidence_types.add("repo-internal-current-root")
    if roots_are_close and len(member_ids) > 1:
        evidence_types.add("oc-root-pattern")
    if local_bs_sources_found:
        evidence_types.add("baxter-sagart-book")
    evidence_types.add("online-reference")
    if group.get("action") == "split-schussler-series" or group.get("confidence") == "low":
        evidence_types.add("manual-review-needed")
    return sorted(evidence_types)


def infer_graphic_argument_summary(
    *,
    group: dict[str, Any],
    member_ids: list[str],
    summary_by_id: dict[str, dict[str, Any]],
    root_change_required: bool,
) -> str:
    heads = [str(summary_by_id.get(member, {}).get("head_character") or "?") for member in member_ids]
    unique_heads = sorted(set(heads))
    if group.get("group_kind") == "explicit_note_merge":
        return (
            "A hand-authored note explicitly says Baxter–Sagart combine these Schuessler series. "
            "This is stronger than simple GSR-base clustering, but the precise derivative-graph chain still needs "
            "page-level confirmation in Baxter–Sagart and/or palaeographic references."
        )
    if len(unique_heads) == 1 and unique_heads[0] != "?":
        if root_change_required:
            return (
                f"All members share the same head graph ({unique_heads[0]}), but current roots differ. "
                "This suggests a plausible graphic merger that still needs root-policy review before rendering."
            )
        return (
            f"All members share the same head graph ({unique_heads[0]}) with no current root change required. "
            "The merger is likely organizational rather than a new root analysis, pending targeted citation checks."
        )
    if len(unique_heads) == 2:
        return (
            f"The proposal links two head graphs ({', '.join(unique_heads)}). "
            "This may reflect historical variant development or reanalysis of phonetic function, but current evidence "
            "is still mostly clustering-level and needs explicit palaeographic justification."
        )
    return (
        "The proposed merger spans multiple distinct head graphs. "
        "Current evidence is insufficient to state a secure historical derivation chain; keep as review-only until "
        "explicit textual or palaeographic support is added."
    )


def build_baxter_sagart_evidence(
    *,
    group: dict[str, Any],
    dominant_bases: list[str],
    local_bs_sources: list[dict[str, str]],
) -> list[dict[str, str]]:
    evidence: list[dict[str, str]] = []
    if dominant_bases:
        evidence.append(
            {
                "source": "Baxter-Sagart database (data/derived/bs_gsr.csv)",
                "locator": "; ".join(dominant_bases[:3]),
                "summary": "Dominant GSR-base clustering and OC examples from imported BS/GSR rows.",
            }
        )
    if group.get("group_kind") == "explicit_note_merge":
        note_text = ""
        for item in group.get("evidence", []):
            if item.get("type") == "repo-data" and item.get("summary"):
                note_text = str(item["summary"])
                break
        evidence.append(
            {
                "source": "Integrated note evidence",
                "locator": f"data/entries/integrated_series/{group['primary_gsc_id']}.json",
                "summary": note_text or "Baxter-Sagart merge note recorded in normalized notes.",
            }
        )
    if local_bs_sources:
        evidence.append(
            {
                "source": "Baxter & Sagart 2014 (local PDFs, English + Chinese translation)",
                "locator": "front matter / methodology sections consulted",
                "summary": "Used for framework context; case-by-case page extraction is still pending.",
            }
        )
    return evidence


def build_secondary_literature() -> list[dict[str, str]]:
    return [
        {
            "citation_key": "Baxter2014OldChinese",
            "locator": "book + associated OC database",
            "summary": "Primary reconstruction framework behind the B&S grouping layer.",
        },
        {
            "citation_key": "Schuessler2009minimal",
            "locator": "CGSR series organization",
            "summary": "Baseline Schuessler partition currently encoded in GSC IDs.",
        },
        {
            "citation_key": "Karlgren1950",
            "locator": "GSR numbering system",
            "summary": "Base numbering used by BS/GSR clustering evidence.",
        },
    ]


def build_online_references(generated_at: str) -> list[dict[str, str]]:
    return [
        {
            "url": WIKI_REFERENCE_URLS[2],
            "retrieved_at": generated_at,
            "confidence": "medium",
            "summary": "B&S-oriented character list with occasional short merger notes; mostly list-like.",
        },
        {
            "url": WIKI_REFERENCE_URLS[1],
            "retrieved_at": generated_at,
            "confidence": "medium",
            "summary": "Schuessler list baseline; useful for membership checks, not a full argument.",
        },
        {
            "url": WIKI_REFERENCE_URLS[0],
            "retrieved_at": generated_at,
            "confidence": "medium",
            "summary": "Karlgren/GSR list baseline for cluster membership cross-checking.",
        },
    ]


def build_open_questions(
    *,
    group: dict[str, Any],
    component: dict[str, Any],
    recommended_action: str,
    root_change_members: list[dict[str, str]],
    based_only_cluster: bool,
) -> list[str]:
    questions: list[str] = []
    if recommended_action == "overlap-review":
        questions.append("Component contains overlapping proposals; adopt/reject at component scope, not row scope.")
    if recommended_action == "root-changing-review" and root_change_members:
        roots = ", ".join(f"{item['gsc_id']}:{item['current_root']}" for item in root_change_members[:6])
        questions.append(f"Root reassignment review required for merged members ({roots}).")
    if group.get("action") == "split-schussler-series":
        questions.append("Split handling should follow a dedicated split policy and not be mixed with first merge pilot.")
    if based_only_cluster:
        questions.append("Current support is mostly clustering-level; add explicit textual/palaeographic citation before migration.")
    if not questions:
        questions.append("Add page-level citations in Baxter–Sagart and related references before final migration.")
    return questions


def determine_recommended_action(
    *,
    group: dict[str, Any],
    component: dict[str, Any],
    member_ids: list[str],
    roots_are_close: bool,
    root_change_required: bool,
    numbering_impact_estimate: int | None,
    evidence_types: list[str],
    graphic_argument_summary: str,
    based_only_cluster: bool,
) -> str:
    source_action = str(group["action"])
    has_split_in_component = "split-schussler-series" in component["actions_represented"]
    has_overlap = bool(component.get("overlap_member_gsc_ids"))
    has_strong_evidence = any(item in STRONG_EVIDENCE_TYPES for item in evidence_types)
    safe_target = frozenset(member_ids) in SAFE_PILOT_MEMBER_SETS
    safe_candidate = (
        source_action == "merge-under-primary"
        and len(member_ids) > 1
        and roots_are_close
        and not root_change_required
        and (numbering_impact_estimate or 0) == 0
        and not has_overlap
        and not has_split_in_component
        and bool(graphic_argument_summary.strip())
        and has_strong_evidence
        and not based_only_cluster
        and safe_target
    )
    if safe_candidate:
        return "safe-pilot-merge"
    if source_action == "split-schussler-series":
        if has_overlap:
            return "overlap-review"
        return "split-review"
    if has_overlap or has_split_in_component:
        return "overlap-review"
    if root_change_required:
        return "root-changing-review"
    if source_action == "merge-under-primary":
        if based_only_cluster:
            return "human-review"
        return "note-only-for-now"
    if based_only_cluster:
        return "reject-crosswalk-artifact"
    return "human-review"


def derive_dossier_status(recommended_action: str) -> str:
    if recommended_action == "safe-pilot-merge":
        return "review-ready"
    if recommended_action in {"note-only-for-now"}:
        return "draft"
    return "needs-human-review"


def build_draft_dictionary_note(dossier: dict[str, Any]) -> str:
    member_ids = dossier["member_gsc_ids"]
    member_text = ", ".join(member_ids)
    primary = dossier["primary_gsc_id"]
    if dossier["source_action"] == "split-schussler-series":
        return (
            f"Schuessler treats {primary} as one series. On the present Baxter–Sagart review, internal clustering appears "
            "possible, but the basis seems partly phonological and still needs confirmation before any split is rendered."
        )
    if dossier["recommended_action"] == "safe-pilot-merge":
        heads = ", ".join(sorted(set(dossier["schuessler_heads"])))
        return (
            f"Schuessler distinguishes {member_text}. Following Baxter and Sagart, this dictionary would provisionally "
            f"treat the material under {primary}, apparently because the same head graph ({heads}) and aligned root "
            "evidence point to one historical series; secondary IDs remain as Schuessler cross-references."
        )
    return (
        f"Schuessler distinguishes {member_text}. Baxter–Sagart clustering suggests possible consolidation under {primary}, "
        "but the historical basis seems incomplete and this should remain a review note until explicit evidence is added."
    )


def build_migration_dossiers(
    *,
    proposal_groups: list[dict[str, Any]],
    summary_by_id: dict[str, dict[str, Any]],
    components: list[dict[str, Any]],
    group_to_component: dict[str, str],
    member_to_groups: dict[str, list[str]],
    bs_catalog: dict[str, Any],
    local_bs_sources: list[dict[str, str]],
    generated_at: str,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    component_by_id = {component["component_id"]: component for component in components}
    component_actions: dict[str, list[str]] = defaultdict(list)
    dossiers: list[dict[str, Any]] = []
    for group in sorted(
        proposal_groups,
        key=lambda item: (gsc_sort_key(item["primary_gsc_id"]), item["bs_group_id"]),
    ):
        member_ids = sorted(set(group["member_gsc_ids"]), key=gsc_sort_key)
        component_id = group_to_component[group["bs_group_id"]]
        component = component_by_id[component_id]
        head_by_member = {
            member: str(summary_by_id.get(member, {}).get("head_character") or "?")
            for member in member_ids
        }
        root_by_member = {
            member: str(summary_by_id.get(member, {}).get("current_root") or "")
            for member in member_ids
        }
        primary_root = root_by_member.get(group["primary_gsc_id"], "")
        root_change_members = []
        if group["action"] == "merge-under-primary" and primary_root:
            for member in member_ids:
                member_root = root_by_member.get(member, "")
                if member_root and member_root != primary_root:
                    root_change_members.append({"gsc_id": member, "current_root": member_root})
        root_change_required = bool(root_change_members)
        numbering_impact_estimate = len(root_change_members) if group["action"] == "merge-under-primary" else None
        rhyme_sections = sorted(
            {
                int(summary_by_id.get(member, {}).get("rhyme_section"))
                for member in member_ids
                if summary_by_id.get(member, {}).get("rhyme_section") is not None
            }
        )
        crosses_rhyme_sections = len(rhyme_sections) > 1
        conflicts_current_hierarchy = group["action"] == "merge-under-primary" and len(member_ids) > 1
        dominant_bases = collect_group_dominant_bases(group, summary_by_id=summary_by_id, bs_catalog=bs_catalog)
        oc_examples = collect_group_oc_examples(
            group,
            summary_by_id=summary_by_id,
            bs_catalog=bs_catalog,
            dominant_bases=dominant_bases,
        )
        candidate_characters = collect_candidate_characters_for_group(group, summary_by_id=summary_by_id)
        roots = [value for value in root_by_member.values() if value]
        roots_are_close = roots_nearly_identical(roots)
        has_repo_note = any(item.get("type") == "repo-note" for item in group.get("evidence", [])) or (
            group.get("group_kind") == "explicit_note_merge"
        )
        evidence_types = classify_evidence_types(
            group=group,
            member_ids=member_ids,
            roots_are_close=roots_are_close,
            has_repo_note=has_repo_note,
            local_bs_sources_found=bool(local_bs_sources),
        )
        graphic_argument_summary = infer_graphic_argument_summary(
            group=group,
            member_ids=member_ids,
            summary_by_id=summary_by_id,
            root_change_required=root_change_required,
        )
        weak_cluster_types = {"bs-gsr-base-cluster", "baxter-sagart-database", "online-reference", "manual-review-needed"}
        based_only_cluster = set(evidence_types).issubset(weak_cluster_types)
        recommended_action = determine_recommended_action(
            group=group,
            component=component,
            member_ids=member_ids,
            roots_are_close=roots_are_close,
            root_change_required=root_change_required,
            numbering_impact_estimate=numbering_impact_estimate,
            evidence_types=evidence_types,
            graphic_argument_summary=graphic_argument_summary,
            based_only_cluster=based_only_cluster,
        )
        dossier_status = derive_dossier_status(recommended_action)
        research_status = {
            "review-ready": "researched",
            "draft": "partial",
            "needs-human-review": "human-review",
        }[dossier_status]
        if group.get("group_kind") == "explicit_note_merge":
            wikiversity_evidence_summary = (
                "Integrated note contains explicit Baxter–Sagart merge wording; this aligns with list-level Wikiversity notes "
                "but still needs page-level textual backing."
            )
        else:
            wikiversity_evidence_summary = (
                "Wikiversity/Wikibooks material is mostly list-style for this case; it supports membership lookup but does not "
                "by itself provide a full analytic merger argument."
            )
        repo_note_evidence_summary = "none"
        for item in group.get("evidence", []):
            if item.get("type") in {"repo-note", "repo-data"} and "Baxter" in str(item.get("summary") or ""):
                repo_note_evidence_summary = str(item.get("summary"))
                break
        dossier = {
            "bs_group_id": group["bs_group_id"],
            "component_id": component_id,
            "status": dossier_status,
            "research_status": research_status,
            "source_action": group["action"],
            "group_kind": group["group_kind"],
            "primary_gsc_id": group["primary_gsc_id"],
            "member_gsc_ids": member_ids,
            "schuessler_heads": [head_by_member[member] for member in member_ids],
            "head_graph_by_member": head_by_member,
            "current_root_by_member": root_by_member,
            "dominant_bs_gsr_bases": dominant_bases,
            "baxter_sagart_oc_examples": oc_examples,
            "candidate_characters_affected": candidate_characters,
            "merge_changes_roots": root_change_required if group["action"] == "merge-under-primary" else None,
            "root_change_members": root_change_members,
            "subscript_numbering_impact_estimate": numbering_impact_estimate,
            "subscript_numbering_would_change": (numbering_impact_estimate or 0) > 0 if numbering_impact_estimate is not None else None,
            "crosses_schuessler_rhyme_sections": crosses_rhyme_sections,
            "rhyme_sections": rhyme_sections,
            "conflicts_current_hierarchy": conflicts_current_hierarchy,
            "component_source_groups": component["source_group_ids"],
            "component_actions": component["actions_represented"],
            "component_overlap_members": component["overlap_member_gsc_ids"],
            "component_recommended_handling": component["recommended_handling"],
            "member_group_membership": {member: member_to_groups.get(member, []) for member in member_ids},
            "evidence_types": evidence_types,
            "wikiversity_evidence_summary": wikiversity_evidence_summary,
            "repo_note_evidence_summary": repo_note_evidence_summary,
            "graphic_argument_summary": graphic_argument_summary,
            "baxter_sagart_evidence": build_baxter_sagart_evidence(
                group=group,
                dominant_bases=dominant_bases,
                local_bs_sources=local_bs_sources,
            ),
            "secondary_literature": build_secondary_literature(),
            "online_references": build_online_references(generated_at),
            "recommended_action": recommended_action,
            "open_questions": build_open_questions(
                group=group,
                component=component,
                recommended_action=recommended_action,
                root_change_members=root_change_members,
                based_only_cluster=based_only_cluster,
            ),
        }
        dossier["draft_dictionary_note"] = build_draft_dictionary_note(dossier)
        dossiers.append(dossier)
        component_actions[component_id].append(recommended_action)

        group["component_id"] = component_id
        group["evidence_types"] = evidence_types
        group["recommended_action"] = recommended_action
        group["dossier_status"] = dossier_status
        group["research_status"] = research_status
        group["root_change_required"] = dossier["merge_changes_roots"]
        group["subscript_numbering_impact_estimate"] = numbering_impact_estimate
        group["crosses_schuessler_rhyme_sections"] = crosses_rhyme_sections
        group["conflicts_current_hierarchy"] = conflicts_current_hierarchy
        group["graphic_argument_summary"] = graphic_argument_summary
        group["draft_dictionary_note"] = dossier["draft_dictionary_note"]

    for component in components:
        recommended = component_actions.get(component["component_id"], [])
        if not recommended:
            continue
        recommendations = set(recommended)
        if "overlap-review" in recommendations:
            component["recommended_handling"] = "overlap-review"
        elif "split-review" in recommendations and len(recommendations) == 1:
            component["recommended_handling"] = "split-review"
        elif "root-changing-review" in recommendations:
            component["recommended_handling"] = "root-changing-review"
        elif "safe-pilot-merge" in recommendations:
            component["recommended_handling"] = "safe-pilot-merge"
        elif "note-only-for-now" in recommendations:
            component["recommended_handling"] = "note-only-for-now"
        elif "human-review" in recommendations:
            component["recommended_handling"] = "human-review"
        elif "reject-crosswalk-artifact" in recommendations:
            component["recommended_handling"] = "reject-crosswalk-artifact"

    by_recommended = Counter(dossier["recommended_action"] for dossier in dossiers)
    overlap_members = sorted(
        [member for member, membership in member_to_groups.items() if len(membership) > 1],
        key=gsc_sort_key,
    )
    summary = {
        "proposal_group_count": len(dossiers),
        "connected_component_count": len(components),
        "overlap_member_count": len(overlap_members),
        "overlap_members": overlap_members,
        "safe_pilot_count": by_recommended.get("safe-pilot-merge", 0),
        "safe_pilot_group_ids": sorted(
            [dossier["bs_group_id"] for dossier in dossiers if dossier["recommended_action"] == "safe-pilot-merge"],
            key=lambda group_id: group_id,
        ),
        "root_changing_review_count": by_recommended.get("root-changing-review", 0),
        "split_review_count": by_recommended.get("split-review", 0),
        "overlap_review_count": by_recommended.get("overlap-review", 0),
        "human_review_count": by_recommended.get("human-review", 0),
        "note_only_count": by_recommended.get("note-only-for-now", 0),
    }
    return dossiers, summary


def group_table(lines: list[str], groups: list[dict[str, Any]], *, limit: int | None = None) -> None:
    lines.extend(
        [
            "| B&S group | primary GSC | member GSC IDs | Schuessler heads | proposed Nathan root | action | confidence | recommended action | evidence types | notes |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    shown_groups = groups if limit is None else groups[:limit]
    for group in shown_groups:
        heads = group.get("member_heads") or []
        evidence_tags = ", ".join(group.get("evidence_types") or sorted({item.get("type", "?") for item in group.get("evidence", [])}))
        lines.append(
            "| `{}` | `{}` | `{}` | `{}` | `{}` | `{}` | `{}` | `{}` | `{}` | {} |".format(
                group["bs_group_id"],
                group["primary_gsc_id"],
                ", ".join(group["member_gsc_ids"]),
                ", ".join(heads) or "-",
                group.get("nathan_root_proposal") or "-",
                group["action"],
                group["confidence"],
                group.get("recommended_action", "-"),
                evidence_tags or "-",
                group.get("notes", "").replace("\n", " "),
            )
        )
    if limit is not None and len(groups) > limit:
        lines.append("")
        lines.append(f"_Showing first {limit} of {len(groups)} rows._")


def component_table(lines: list[str], components: list[dict[str, Any]]) -> None:
    lines.extend(
        [
            "| component_id | all GSC IDs involved | source groups | actions represented | root conflicts | recommended handling |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for component in components:
        lines.append(
            "| `{}` | `{}` | `{}` | `{}` | `{}` | `{}` |".format(
                component["component_id"],
                ", ".join(component["member_gsc_ids"]),
                ", ".join(component["source_group_ids"]),
                ", ".join(component["actions_represented"]),
                ", ".join(component["root_conflicts"]) or "-",
                component["recommended_handling"],
            )
        )


def render_report(
    *,
    metadata: dict[str, Any],
    groups: list[dict[str, Any]],
    summary_by_id: dict[str, dict[str, Any]],
    components: list[dict[str, Any]],
    dossiers: list[dict[str, Any]],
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
    root_change_cases = [
        dossier
        for dossier in dossiers
        if dossier["source_action"] == "merge-under-primary" and dossier["merge_changes_roots"]
    ]
    safe_pilot_cases = [dossier for dossier in dossiers if dossier["recommended_action"] == "safe-pilot-merge"]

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
        f"- Connected components across merger/split proposals: {metadata['dossier_summary']['connected_component_count']}",
        f"- Overlap members in multiple proposal groups: {metadata['dossier_summary']['overlap_member_count']}",
        f"- Safe pilot candidates selected: {metadata['dossier_summary']['safe_pilot_count']}",
        "",
        "## Sources consulted for this draft",
        "",
        "- Repository data: `data/entries/curation/*.json`, `data/entries/integrated_series/*.json`, `data/derived/bs_gsr.csv`.",
        "- Hand-authored B&S note evidence from integrated notes (for explicit merge hints).",
        "- Located wiki references (for review context, not auto-applied as migration rules):",
    ]
    for source in metadata["external_references"]:
        lines.append(f"  - {source['url']} (retrieved {source['retrieved_at']})")
    lines.append("")
    lines.append(
        f"- Wikiversity/Wikibooks assessment: {metadata['wikiversity_wikibooks_assessment']}"
    )
    if metadata["local_baxter_sagart_sources"]:
        lines.append("- Local Baxter–Sagart 2014 copies found and consulted:")
        for source in metadata["local_baxter_sagart_sources"]:
            lines.append(f"  - {source['source']}: `{source['file_name']}`")
    else:
        lines.append("- Local Baxter–Sagart 2014 copies were not found in the configured candidate locations.")

    lines.extend(
        [
            "",
            "## Connected-component handling for merger/split proposals",
            "",
        ]
    )
    component_table(lines, components)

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
            "| Group | Primary root | Affected entries (current root) | Estimated numbering impact | Recommended handling |",
            "| --- | --- | --- | ---: | --- |",
        ]
    )
    if root_change_cases:
        for case in root_change_cases[:120]:
            changed = ", ".join(f"{item['gsc_id']}:{item['current_root']}" for item in case["root_change_members"])
            primary_root = case["current_root_by_member"].get(case["primary_gsc_id"], "-")
            lines.append(
                f"| `{case['bs_group_id']}` | `{primary_root}` | {changed} | {case['subscript_numbering_impact_estimate'] or 0} | `{case['recommended_action']}` |"
            )
    else:
        lines.append("| - | - | - | 0 | - |")

    lines.extend(
        [
            "",
            "## Cases where current subscript numbering might change",
            "",
            "- Numbering impacts are not applied in this draft. Estimates above are for review planning only.",
            "",
            "## Safe pilot cases selected for first migration pass (no moves applied yet)",
            "",
            "| Group | Member GSC IDs | Draft note basis |",
            "| --- | --- | --- |",
        ]
    )
    if safe_pilot_cases:
        for case in safe_pilot_cases:
            lines.append(
                f"| `{case['bs_group_id']}` | `{', '.join(case['member_gsc_ids'])}` | {case['graphic_argument_summary']} |"
            )
    else:
        lines.append("| - | - | - |")

    return "\n".join(lines) + "\n"


def render_dossier_report(
    *,
    metadata: dict[str, Any],
    dossiers: list[dict[str, Any]],
    components: list[dict[str, Any]],
) -> str:
    lines = [
        "# Baxter-Sagart migration dossiers (draft)",
        "",
        "- This report is a second-stage migration dossier. It classifies merger/split proposals for review without moving entries.",
        "- GSC IDs remain stable; root changes and numbering changes are flagged but not applied.",
        f"- Generated at: {metadata['generated_at']}",
        "",
        "## Dossier-level summary",
        "",
        f"- Proposed merger/split groups reviewed: {metadata['dossier_summary']['proposal_group_count']}",
        f"- Connected components: {metadata['dossier_summary']['connected_component_count']}",
        f"- Overlap members: {metadata['dossier_summary']['overlap_member_count']} ({', '.join(metadata['dossier_summary']['overlap_members']) or 'none'})",
        f"- Safe pilot candidates: {metadata['dossier_summary']['safe_pilot_count']}",
        f"- Root-changing review cases: {metadata['dossier_summary']['root_changing_review_count']}",
        f"- Split-review cases: {metadata['dossier_summary']['split_review_count']}",
        "",
        "## Wikiversity/Wikibooks comparison result",
        "",
        f"- {metadata['wikiversity_wikibooks_assessment']}",
        "",
        "## Connected components",
        "",
    ]
    component_table(lines, components)

    lines.extend(
        [
            "",
            "## Detailed dossiers",
            "",
        ]
    )
    for dossier in dossiers:
        lines.append(f"### {dossier['bs_group_id']} ({dossier['component_id']})")
        lines.append("")
        lines.append(f"- B&S group/component ID: `{dossier['bs_group_id']}` / `{dossier['component_id']}`")
        lines.append(f"- status: `{dossier['status']}`")
        lines.append(f"- research_status: `{dossier['research_status']}`")
        lines.append(f"- source action: `{dossier['source_action']}`")
        lines.append(f"- member GSC IDs: `{', '.join(dossier['member_gsc_ids'])}`")
        lines.append(f"- Schuessler heads: `{', '.join(dossier['schuessler_heads'])}`")
        lines.append(
            "- current head graph for each member: "
            + ", ".join(f"{member}:{head}" for member, head in dossier["head_graph_by_member"].items())
        )
        lines.append(
            "- current Nathan root for each member: "
            + ", ".join(
                f"{member}:{(root or '-')}"
                for member, root in dossier["current_root_by_member"].items()
            )
        )
        lines.append(f"- dominant BS/GSR base(s): {', '.join(dossier['dominant_bs_gsr_bases']) or 'none'}")
        lines.append(
            f"- Baxter-Sagart OC examples: {', '.join(dossier['baxter_sagart_oc_examples']) or 'none'}"
        )
        lines.append(
            f"- candidate characters affected: {', '.join(dossier['candidate_characters_affected']) or 'none'}"
        )
        lines.append(
            f"- whether the merge changes roots: `{dossier['merge_changes_roots'] if dossier['merge_changes_roots'] is not None else 'n/a'}`"
        )
        lines.append(
            f"- whether subscript numbering would change: "
            f"`{dossier['subscript_numbering_would_change'] if dossier['subscript_numbering_would_change'] is not None else 'n/a'}` "
            f"(estimate: {dossier['subscript_numbering_impact_estimate'] if dossier['subscript_numbering_impact_estimate'] is not None else 'n/a'})"
        )
        lines.append(
            f"- whether the merger crosses Schuessler rhyme sections: `{dossier['crosses_schuessler_rhyme_sections']}` "
            f"(sections: {', '.join(str(item) for item in dossier['rhyme_sections']) or 'unknown'})"
        )
        lines.append(
            f"- whether the merger conflicts with current hierarchy: `{dossier['conflicts_current_hierarchy']}`"
        )
        lines.append(
            f"- evidence type classification: `{', '.join(dossier['evidence_types'])}`"
        )
        lines.append(f"- evidence from Nathan’s Wikiversity/Wikibooks notes, if any: {dossier['wikiversity_evidence_summary']}")
        lines.append(f"- evidence from repo notes, if any: {dossier['repo_note_evidence_summary']}")
        lines.append(f"- research summary of the graphic / palaeographic argument: {dossier['graphic_argument_summary']}")
        lines.append("- secondary literature consulted:")
        for item in dossier["secondary_literature"]:
            lines.append(
                f"  - `{item['citation_key']}` ({item['locator']}): {item['summary']}"
            )
        lines.append("- Baxter-Sagart evidence:")
        for item in dossier["baxter_sagart_evidence"]:
            lines.append(
                f"  - {item['source']} ({item['locator']}): {item['summary']}"
            )
        lines.append("- online references:")
        for item in dossier["online_references"]:
            lines.append(
                f"  - {item['url']} [{item['confidence']}, retrieved {item['retrieved_at']}]: {item['summary']}"
            )
        lines.append(f"- recommended action: `{dossier['recommended_action']}`")
        lines.append(f"- draft future note for the printed dictionary: {dossier['draft_dictionary_note']}")
        lines.append(f"- open questions: {', '.join(dossier['open_questions'])}")
        lines.append("")

    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build draft Baxter-Sagart to Schuessler/GSC crosswalk reports.")
    parser.add_argument("--curation-dir", default=DEFAULT_CURATION_DIR)
    parser.add_argument("--integrated-dir", default=DEFAULT_INTEGRATED_DIR)
    parser.add_argument("--bs-gsr", default=DEFAULT_BS_GSR)
    parser.add_argument("--out-json", default=DEFAULT_OUT_JSON)
    parser.add_argument("--out-report", default=DEFAULT_OUT_REPORT)
    parser.add_argument("--out-dossier-report", default=DEFAULT_OUT_DOSSIER_REPORT)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    curation_dir = Path(args.curation_dir)
    integrated_dir = Path(args.integrated_dir)
    bs_gsr_path = Path(args.bs_gsr)
    out_json = Path(args.out_json)
    out_report = Path(args.out_report)
    out_dossier_report = Path(args.out_dossier_report)

    entries = [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(curation_dir.glob("*.json"))
    ]
    entry_summaries = [summarize_entry(entry) for entry in entries]
    summary_by_id = {summary["id"]: summary for summary in entry_summaries}
    note_merges, baxter_notes_by_entry = load_note_merges(integrated_dir)
    bs_catalog = load_bs_gsr_catalog(bs_gsr_path)

    note_groups = build_note_merge_groups(note_merges, summary_by_id)
    dominant_groups, unmapped_groups = build_dominant_base_groups(
        entry_summaries,
        bs_gsr_base_counts=Counter(bs_catalog["base_counts"]),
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

    proposal_groups = proposal_groups_for_review(groups)
    components, group_to_component, member_to_groups = build_connected_components(
        proposal_groups,
        summary_by_id=summary_by_id,
    )
    generated_at = datetime.now(timezone.utc).isoformat()
    local_bs_sources = detect_local_baxter_sagart_sources()
    dossiers, dossier_summary = build_migration_dossiers(
        proposal_groups=proposal_groups,
        summary_by_id=summary_by_id,
        components=components,
        group_to_component=group_to_component,
        member_to_groups=member_to_groups,
        bs_catalog=bs_catalog,
        local_bs_sources=local_bs_sources,
        generated_at=generated_at,
    )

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
        "local_baxter_sagart_sources": local_bs_sources,
        "wikiversity_wikibooks_assessment": (
            "The Wikiversity/Wikibooks crosswalk pages are primarily character lists with occasional short merger notes "
            "(often citing personal communication). They are useful for membership checks but usually do not provide "
            "full palaeographic argumentation."
        ),
    }
    metadata["summary"] = summarize_crosswalk(groups, len(entry_summaries))
    metadata["dossier_summary"] = dossier_summary

    payload = {
        **metadata,
        "connected_components": components,
        "migration_dossiers": dossiers,
        "groups": groups,
        "entry_summaries": sorted(entry_summaries, key=lambda item: gsc_sort_key(item["id"])),
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    report_text = render_report(
        metadata=metadata,
        groups=groups,
        summary_by_id=summary_by_id,
        components=components,
        dossiers=dossiers,
    )
    out_report.parent.mkdir(parents=True, exist_ok=True)
    out_report.write_text(report_text, encoding="utf-8")

    dossier_report_text = render_dossier_report(
        metadata=metadata,
        dossiers=dossiers,
        components=components,
    )
    out_dossier_report.parent.mkdir(parents=True, exist_ok=True)
    out_dossier_report.write_text(dossier_report_text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
