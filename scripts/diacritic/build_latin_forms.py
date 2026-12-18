"""Build the packaged Wiktionary Latin form list from a JSONL extract."""

from __future__ import annotations

import argparse
from pathlib import Path

from wyrdcraeft.services.latin.forms import (
    DEFAULT_LATIN_FORMS_PATH,
    LatinFormListBuilder,
)


def main() -> None:
    """Stream the JSONL extract, write the form list, and print the count."""
    parser = argparse.ArgumentParser(
        description="Build the Wiktionary Latin form list.",
    )
    parser.add_argument("jsonl", type=Path, help="kaikki.org Latin JSONL extract")
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_LATIN_FORMS_PATH,
        help="Destination latin_forms.txt.xz path",
    )
    args = parser.parse_args()
    with args.jsonl.open(encoding="utf-8") as handle:
        forms = LatinFormListBuilder().build(handle)
    LatinFormListBuilder().write(forms, args.output)
    print(f"forms={len(forms)}")


if __name__ == "__main__":
    main()
