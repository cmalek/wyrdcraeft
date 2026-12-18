"""Build the packaged Wiktionary palatalization snapshot from a JSONL extract."""

from __future__ import annotations

import argparse
from pathlib import Path

from wyrdcraeft.services.palatalization.snapshot import (
    DEFAULT_PALATALIZATION_DIR,
    WiktionarySnapshotBuilder,
    WiktionarySnapshotFiles,
)


def main() -> None:
    """Stream the JSONL extract, write the snapshot, and print counts."""
    parser = argparse.ArgumentParser(
        description="Build the Wiktionary palatalization snapshot.",
    )
    parser.add_argument("jsonl", type=Path, help="kaikki.org Old English JSONL extract")
    parser.add_argument(
        "--retrieved",
        required=True,
        help="Retrieval date, YYYY-MM-DD",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_PALATALIZATION_DIR,
        help="Directory for the snapshot text files",
    )
    args = parser.parse_args()
    with args.jsonl.open(encoding="utf-8") as handle:
        snapshot = WiktionarySnapshotBuilder().build(
            handle,
            retrieved=args.retrieved,
        )
    WiktionarySnapshotFiles(args.output_dir).write(snapshot)
    print(
        f"spellings={snapshot.spellings} conflicting={snapshot.conflicting} "
        f"forms={len(snapshot.forms)} known_words={len(snapshot.known_words)}"
    )


if __name__ == "__main__":
    main()
