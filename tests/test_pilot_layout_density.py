from __future__ import annotations

import re
import shutil
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CURATED_PDF_PATH = ROOT / "build" / "generated_curated_series_sample.pdf"
CURATED_TEX_PATH = ROOT / "build" / "generated_curated_series_sample.tex"
INTEGRATED_PDF_PATH = ROOT / "build" / "generated_integrated_dictionary.pdf"
INTEGRATED_TEX_PATH = ROOT / "build" / "generated_integrated_dictionary.tex"
WORD_RE = re.compile(
    r'<word xMin="([0-9.]+)" yMin="([0-9.]+)" xMax="([0-9.]+)" yMax="([0-9.]+)">([^<]+)</word>'
)
PAGE_DIM_RE = re.compile(r'width="([0-9.]+)" height="([0-9.]+)"')
ENTRY_ID_RE = re.compile(r"^\d{2}-\d{2}$")
TEX_ENTRY_ID_RE = re.compile(r"\\paragraph\{\\textoversetlarge\{(\d{2}-\d{2})\}")


def parse_pdf_layout(pdf_path: Path) -> list[dict[str, object]]:
    text = subprocess.run(
        ["pdftotext", "-bbox-layout", str(pdf_path), "-"],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    ).stdout
    pages: list[dict[str, object]] = []
    for page_index, chunk in enumerate(text.split("<page ")[1:], start=1):
        dims = PAGE_DIM_RE.search(chunk)
        if not dims:
            continue
        width, height = map(float, dims.groups())
        words = WORD_RE.findall(chunk)
        left_words = []
        right_words = []
        left_ids = []
        right_ids = []
        for x_min, y_min, x_max, y_max, word in words:
            x_center = (float(x_min) + float(x_max)) / 2
            target_words = left_words if x_center < width / 2 else right_words
            target_words.append((float(y_min), float(y_max), word))
            if ENTRY_ID_RE.fullmatch(word):
                target_ids = left_ids if x_center < width / 2 else right_ids
                target_ids.append((word, float(y_min)))
        left_ids.sort(key=lambda item: item[1])
        right_ids.sort(key=lambda item: item[1])
        pages.append(
            {
                "page_number": page_index,
                "height": height,
                "left_max_y": max((y_max for _, y_max, _ in left_words), default=0.0),
                "right_max_y": max((y_max for _, y_max, _ in right_words), default=0.0),
                "left_ids": left_ids,
                "right_ids": right_ids,
            }
        )
    return pages


def estimate_first_entry_height(page: dict[str, object], column: str) -> float | None:
    ids = page[f"{column}_ids"]  # type: ignore[index]
    max_y = page[f"{column}_max_y"]  # type: ignore[index]
    if not ids:
        return None
    ids = list(ids)  # type: ignore[assignment]
    start_y = ids[0][1]
    if len(ids) >= 2:
        return ids[1][1] - start_y
    return max_y - start_y  # type: ignore[operator]


def collapse_consecutive_duplicates(values: list[str]) -> list[str]:
    collapsed: list[str] = []
    for value in values:
        if not collapsed or collapsed[-1] != value:
            collapsed.append(value)
    return collapsed


class PilotLayoutDensityTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("pdftotext"), "requires pdftotext")
    def test_integrated_pdf_preserves_entry_order_in_two_column_reading_order(self) -> None:
        import json
        # Load secondary IDs from BS rendering overrides - these intentionally appear
        # at two locations in the PDF (in the primary grouping block and at their own
        # cross-reference position), so exclude them from the PDF order check.
        overrides_path = ROOT / "data/baxter_sagart/rendering_overrides.json"
        bs_secondary_ids: set[str] = set()
        if overrides_path.exists():
            overrides = json.loads(overrides_path.read_text(encoding="utf-8"))
            for merge in (overrides.get("merges") or []):
                bs_secondary_ids.update(merge.get("secondary_gsc_ids") or [])

        expected_ids = collapse_consecutive_duplicates(
            TEX_ENTRY_ID_RE.findall(INTEGRATED_TEX_PATH.read_text(encoding="utf-8"))
        )
        pages = parse_pdf_layout(INTEGRATED_PDF_PATH)
        observed_ids: list[str] = []
        for page in pages:
            observed_ids.extend(entry_id for entry_id, _ in page["left_ids"])  # type: ignore[index]
            observed_ids.extend(entry_id for entry_id, _ in page["right_ids"])  # type: ignore[index]
        # Remove secondary IDs that intentionally appear twice (in primary grouping block
        # and at their own cross-reference position).
        observed_ids = collapse_consecutive_duplicates(
            [eid for eid in observed_ids if eid not in bs_secondary_ids]
        )
        observed_set = set(observed_ids)
        expected_subsequence = [entry_id for entry_id in expected_ids
                                 if entry_id in observed_set and entry_id not in bs_secondary_ids]
        self.assertEqual(observed_ids, expected_subsequence)

        unique_expected = list(dict.fromkeys(expected_ids))
        unique_observed = set(observed_ids) | bs_secondary_ids
        missing_unique = [entry_id for entry_id in unique_expected if entry_id not in unique_observed]
        self.assertLessEqual(
            len(missing_unique),
            max(10, len(unique_expected) // 10),
            f"pdftotext missed too many entry IDs: {missing_unique}",
        )

    @unittest.skipUnless(shutil.which("pdftotext"), "requires pdftotext")
    def test_integrated_pdf_text_extraction_recovers_section_01_hand_entries(self) -> None:
        pages = parse_pdf_layout(INTEGRATED_PDF_PATH)
        observed_ids: list[str] = []
        for page in pages:
            observed_ids.extend(entry_id for entry_id, _ in page["left_ids"])  # type: ignore[index]
            observed_ids.extend(entry_id for entry_id, _ in page["right_ids"])  # type: ignore[index]
        observed_set = set(collapse_consecutive_duplicates(observed_ids))
        required = {"01-01", "01-02", "01-03", "01-04", "01-05", "01-06", "01-07", "01-09"}
        missing = sorted(required - observed_set)
        self.assertFalse(
            missing,
            msg=(
                "Integrated PDF text extraction should recover section 01 hand entries. "
                f"Missing IDs: {missing}"
            ),
        )

    @unittest.skipUnless(shutil.which("pdftotext"), "requires pdftotext")
    def test_curated_pdf_does_not_leave_huge_left_blank_before_short_right_entry(self) -> None:
        pages = parse_pdf_layout(CURATED_PDF_PATH)
        self.assertGreater(len(pages), 3)
        tolerance = 36.0
        for page in pages[1:-1]:
            page_height = page["height"]  # type: ignore[index]
            half_page = page_height / 2
            left_blank = page_height - page["left_max_y"]  # type: ignore[index]

            right_first_height = estimate_first_entry_height(page, "right")
            if right_first_height is not None and left_blank > half_page:
                self.assertGreater(
                    right_first_height + tolerance,
                    left_blank,
                    f"Page {page['page_number']} leaves too much blank space in the left column before a short right-column entry.",
                )


if __name__ == "__main__":
    unittest.main()
