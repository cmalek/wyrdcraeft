"""Generate the packaged palatalization word list from the snapshot."""

from __future__ import annotations

from wyrdcraeft.services.markup import DEFAULT_MACRON_INDEX_PATH, MacronApplicator
from wyrdcraeft.services.palatalization.rules import PalatalizationRules
from wyrdcraeft.services.palatalization.snapshot import (
    DEFAULT_PALATALIZATION_DIR,
    WiktionarySnapshotFiles,
)
from wyrdcraeft.services.palatalization.word_list import PalatalizationWordListGenerator

#: Packaged word-list file name.
_WORD_LIST_NAME = "word_list.txt"


def main() -> None:
    """Generate the word list, write it, and print the snapshot scores."""
    snapshot = WiktionarySnapshotFiles().read()
    index = MacronApplicator.load_index(DEFAULT_MACRON_INDEX_PATH)
    keys = list(index.unique) + list(index.ambiguous)
    generator = PalatalizationWordListGenerator(
        snapshot,
        PalatalizationRules(),
        keys,
    )
    entries = generator.generate()
    generator.write(entries, DEFAULT_PALATALIZATION_DIR / _WORD_LIST_NAME)
    rules_alone, with_compounds = generator.score()
    print(
        f"entries={len(entries)} rules={rules_alone:.2%} "
        f"rules+compounds={with_compounds:.2%}"
    )


if __name__ == "__main__":
    main()
