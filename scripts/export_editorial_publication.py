"""Export an explicitly approved publication artifact, never a copy of the private store."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from editorial_model import validate_inventory
from editorial_store import ROOT, load_inventory


def publication_payload(model: dict, registry: dict) -> tuple[bytes, dict]:
    from render_editorial_book import remove_comment_text, render_semantic, verify_semantic_surfaces

    validate_inventory(model, registry)
    document = remove_comment_text(render_semantic(model, registry))
    counts = verify_semantic_surfaces(model, registry, document, comments_removed=True)
    tex = document.encode("utf-8")
    metadata = {
        "format_version": 1,
        "tex_sha256": sha256(tex).hexdigest(),
        "active_series": sorted(sid for sid, item in model["series"].items()
                                if item["kind"] in {"table", "cross_reference"}),
        "semantic_surface_counts": counts,
    }
    return tex, metadata


def load_publication(directory: Path) -> tuple[str, dict]:
    if {path.name for path in directory.iterdir()} != {"book.tex", "publication.json"}:
        raise ValueError("Publication directory must contain only book.tex and publication.json")
    tex = (directory / "book.tex").read_bytes()
    metadata = json.loads((directory / "publication.json").read_bytes())
    if (set(metadata) != {"format_version", "tex_sha256", "active_series", "semantic_surface_counts"}
            or metadata["format_version"] != 1 or metadata["tex_sha256"] != sha256(tex).hexdigest()):
        raise ValueError("Invalid publication metadata or TeX digest")
    series = metadata["active_series"]
    if not isinstance(series, list) or not all(isinstance(sid, str) and re.fullmatch(r"[0-9]{2}-[0-9]{2}", sid)
                                               for sid in series) or series != sorted(set(series)):
        raise ValueError("Invalid publication series list")
    return tex.decode("utf-8"), metadata


def export_publication(tex: bytes, metadata: dict, directory: Path, approved_sha256: str) -> None:
    if sha256(tex).hexdigest() != approved_sha256:
        raise ValueError("Publication approval does not match this TeX; review a fresh preview")
    if directory.exists():
        raise FileExistsError(directory)
    with TemporaryDirectory(prefix=".editorial-export-", dir=directory.parent) as tmp:
        stage = Path(tmp) / "publication"
        stage.mkdir()
        (stage / "book.tex").write_bytes(tex)
        (stage / "publication.json").write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n",
                                               encoding="utf-8")
        load_publication(stage)
        stage.rename(directory)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, required=True, help="authoritative private store")
    destination = parser.add_mutually_exclusive_group(required=True)
    destination.add_argument("--preview", type=Path, help="new TeX file in a private review directory")
    destination.add_argument("--publication-dir", type=Path, help="new directory for approved public build input")
    parser.add_argument("--approved-sha256", help="SHA-256 of the manually reviewed preview")
    args = parser.parse_args()
    if bool(args.publication_dir) != bool(args.approved_sha256):
        parser.error("--publication-dir and --approved-sha256 must be used together")
    registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_bytes())
    tex, metadata = publication_payload(load_inventory(args.inventory), registry)
    if args.preview:
        with args.preview.open("xb") as preview:
            preview.write(tex)
        print(metadata["tex_sha256"])
    else:
        export_publication(tex, metadata, args.publication_dir, args.approved_sha256)


if __name__ == "__main__":
    main()
