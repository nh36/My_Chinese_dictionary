"""Persist a validated editorial inventory as diffable, record-oriented JSONL."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from editorial_model import validate_inventory


ROOT = Path(__file__).resolve().parents[1]
KEYED = ("series", "occurrences", "readings", "senses", "attestations", "notes")
OPTIONAL_KEYED = ("comparisons",)
ORDERED = ("layout", "exceptions")
AUDIT_TRAILS = ("legacy_surface_diagnostics", "prior_reading_verifications")


def load_inventory(path: Path) -> dict:
    if not path.is_dir():
        return json.loads(path.read_bytes())
    model = json.loads((path / "inventory.json").read_bytes())
    for collection in (*KEYED, *(key for key in OPTIONAL_KEYED if (path / f"{key}.jsonl").is_file())):
        records = {}
        with (path / f"{collection}.jsonl").open(encoding="utf-8") as rows:
            for line, row in enumerate(rows, 1):
                ident, record = json.loads(row)
                if not isinstance(ident, str) or not ident or ident in records:
                    raise ValueError(f"Invalid or duplicate ID in {collection}.jsonl:{line}: {ident!r}")
                records[ident] = record
        model[collection] = records
    for collection in (*ORDERED, *(key for key in AUDIT_TRAILS if (path / f"{key}.jsonl").is_file())):
        with (path / f"{collection}.jsonl").open(encoding="utf-8") as rows:
            model[collection] = [json.loads(row) for row in rows]
    return model


def write_store(model: dict, directory: Path, registry: dict) -> None:
    validate_inventory(model, registry)
    if any(key not in model for key in (*KEYED, *ORDERED)):
        raise ValueError("A persisted inventory requires all record collections and the document layout")
    directory.mkdir(mode=0o700, exist_ok=False)
    collections = (*KEYED, *ORDERED, *(key for key in (*OPTIONAL_KEYED, *AUDIT_TRAILS) if key in model))
    header = {key: value for key, value in model.items() if key not in (*collections, "summary")}
    (directory / "inventory.json").write_text(json.dumps(header, ensure_ascii=False, indent=2, sort_keys=True)
                                             + "\n", encoding="utf-8")
    for collection in collections:
        rows = sorted(model[collection].items()) if collection in (*KEYED, *OPTIONAL_KEYED) else model[collection]
        with (directory / f"{collection}.jsonl").open("w", encoding="utf-8", newline="\n") as output:
            for record in rows:
                output.write(json.dumps(record, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--store", required=True, type=Path, help="new directory, outside public Git by default")
    args = parser.parse_args()
    registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_bytes())
    write_store(load_inventory(args.inventory), args.store, registry)


if __name__ == "__main__":
    main()
