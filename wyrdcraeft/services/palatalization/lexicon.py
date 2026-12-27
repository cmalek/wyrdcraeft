"""Settled and unsettled palatalization lexicon matching."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING

from wyrdcraeft.models.palatalization import (
    DotPattern,
    PalatalizationSource,
    Spelling,
    SpellingKey,
    WiktionarySnapshot,
)
from wyrdcraeft.services.palatalization.snapshot import (
    DEFAULT_PALATALIZATION_DIR,
    WiktionarySnapshotFiles,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from pathlib import Path

#: Packaged palatalization word-list file name.
_WORD_LIST_NAME = "word_list.txt"
#: Packaged palatalization override file name.
_OVERRIDES_NAME = "overrides.txt"


def _bare_of_key(key: SpellingKey) -> str:
    """
    Bare spelling of a key: base letters with no length flags.

    Args:
        key: Base letters and length flags.

    Returns:
        Concatenated base letters.

    """
    return "".join(base for base, _long in key)


def _key_has_macron(key: SpellingKey) -> bool:
    """
    Whether any letter in ``key`` carries a length flag.

    Args:
        key: Base letters and length flags.

    Returns:
        ``True`` when at least one letter is long.

    """
    return any(long for _base, long in key)


def _index_by_bare(
    forms: Mapping[SpellingKey, DotPattern],
) -> dict[str, set[DotPattern]]:
    """
    Group palatal-dot patterns by the bare spelling of each key.

    Args:
        forms: Spelling key to palatal-dot pattern.

    Returns:
        Bare spelling to the set of patterns observed for it.

    """
    indexed: dict[str, set[DotPattern]] = defaultdict(set)
    for key, dots in forms.items():
        indexed[_bare_of_key(key)].add(dots)
    return indexed


class PalatalizationLexicon:
    """
    Match a spelling against overrides, the word list and the snapshot.

    Exact matching is used when the segment has a macron or is settled.
    Otherwise bare matching requires agreement over snapshot forms and
    overrides.

    Args:
        snapshot: Wiktionary consensus forms and known words.
        word_list: Generated palatalization word list.
        overrides: Hand-edited palatalization overrides.
        index_keys: Macron-index keys whose bare spellings are known words.

    """

    def __init__(
        self,
        snapshot: WiktionarySnapshot,
        word_list: Mapping[SpellingKey, DotPattern],
        overrides: Mapping[SpellingKey, DotPattern],
        index_keys: Iterable[str],
    ) -> None:
        """
        Bind snapshot, word list, overrides and index keys.

        Args:
            snapshot: Wiktionary consensus forms and known words.
            word_list: Generated palatalization word list.
            overrides: Hand-edited palatalization overrides.
            index_keys: Macron-index keys whose bare spellings are known words.

        """
        #: Wiktionary consensus forms and known words.
        self._snapshot = snapshot
        #: Generated palatalization word list.
        self._word_list = word_list
        #: Hand-edited palatalization overrides.
        self._overrides = overrides
        #: Bare spellings from the snapshot and the macron index.
        self._known_words = frozenset(
            Spelling.from_text(word).bare for word in snapshot.known_words
        ) | frozenset(Spelling.from_text(key).bare for key in index_keys)
        #: Snapshot patterns grouped by bare spelling.
        self._snapshot_by_bare = _index_by_bare(snapshot.forms)
        #: Override patterns grouped by bare spelling.
        self._overrides_by_bare = _index_by_bare(overrides)
        #: Macronless override patterns grouped by bare spelling.
        self._bare_overrides = _index_by_bare(
            {key: dots for key, dots in overrides.items() if not _key_has_macron(key)}
        )

    @classmethod
    def load(
        cls,
        *,
        index_keys: Iterable[str],
        directory: Path = DEFAULT_PALATALIZATION_DIR,
    ) -> PalatalizationLexicon:
        """
        Read the snapshot, word list and overrides from ``directory``.

        Keyword Args:
            index_keys: Macron-index keys whose bare spellings are known words.
            directory: Directory that holds the four palatalization files.

        Returns:
            A lexicon loaded from those files.

        """
        snapshot = WiktionarySnapshotFiles(directory).read()
        word_list = cls.read_forms(directory / _WORD_LIST_NAME)
        overrides = cls.read_forms(directory / _OVERRIDES_NAME)
        return cls(snapshot, word_list, overrides, index_keys)

    @staticmethod
    def read_data_lines(path: Path) -> list[str]:
        """
        Read the data lines of a word-list or override file.

        ``#`` starts a comment. Lines are stripped and blank lines dropped.

        Args:
            path: Word-list or override file.

        Returns:
            Data lines in file order.

        """
        stripped = (
            raw.split("#", 1)[0].strip()
            for raw in path.read_text(encoding="utf-8").splitlines()
        )
        return [line for line in stripped if line]

    @staticmethod
    def read_forms(path: Path) -> dict[SpellingKey, DotPattern]:
        """
        Read rendered forms from ``path`` into spelling keys and dots.

        ``#`` starts a comment. Blank lines are skipped.

        Args:
            path: Word-list or override file.

        Returns:
            Spelling key to palatal-dot pattern.

        """
        forms: dict[SpellingKey, DotPattern] = {}
        for line in PalatalizationLexicon.read_data_lines(path):
            spelling = Spelling.from_text(line)
            forms[spelling.key] = spelling.dots
        return forms

    def match(
        self,
        spelling: Spelling,
        *,
        settled: bool,
    ) -> tuple[DotPattern, PalatalizationSource] | None:
        """
        Look up palatal dots for ``spelling``.

        Args:
            spelling: Parsed segment to match.

        Keyword Args:
            settled: Whether the token is settled.

        Returns:
            Dots and source, or ``None`` when no unique match exists.

        """
        if spelling.has_macron or settled:
            return self._match_exact(spelling)
        return self._match_bare(spelling)

    def first_element(self, spelling: Spelling) -> DotPattern | None:
        """
        Word-list dots for a compound's first element, by exact key.

        Args:
            spelling: Parsed first element.

        Returns:
            The word-list pattern, or ``None`` when the key is absent.

        """
        return self._word_list.get(spelling.key)

    def final_element(self, spelling: Spelling) -> DotPattern | None:
        """
        Snapshot dots for a compound's final element, by exact key.

        Args:
            spelling: Parsed final element.

        Returns:
            The snapshot pattern, or ``None`` when the key is absent.

        """
        return self._snapshot.forms.get(spelling.key)

    def is_known_word(self, bare: str) -> bool:
        """
        Whether ``bare`` is a snapshot or macron-index known word.

        Args:
            bare: Spelling without macrons or dots.

        Returns:
            ``True`` when the bare spelling is known.

        """
        return Spelling.from_text(bare).bare in self._known_words

    def _match_exact(
        self,
        spelling: Spelling,
    ) -> tuple[DotPattern, PalatalizationSource] | None:
        """
        Match ``spelling`` by exact key: override, then word list.

        Args:
            spelling: Parsed segment to match.

        Returns:
            Dots and source, or ``None`` when neither table has the key.

        """
        key = spelling.key
        if key in self._overrides:
            return self._overrides[key], "override"
        if key in self._word_list:
            return self._word_list[key], "word_list"
        return None

    def _match_bare(
        self,
        spelling: Spelling,
    ) -> tuple[DotPattern, PalatalizationSource] | None:
        """
        Match an unsettled macronless segment by bare spelling.

        Args:
            spelling: Parsed segment to match.

        Returns:
            Dots and source. A macronless override wins over any snapshot
            form (ADR 0029 order). Otherwise snapshot forms and overrides
            must agree on one pattern, else ``None``.

        """
        bare = spelling.bare
        bare_override = self._bare_overrides.get(bare, set())
        if bare_override:
            if len(bare_override) != 1:
                return None
            return next(iter(bare_override)), "override"
        override_patterns = self._overrides_by_bare.get(bare, set())
        patterns = self._snapshot_by_bare.get(bare, set()) | override_patterns
        if len(patterns) != 1:
            return None
        dots = next(iter(patterns))
        if override_patterns:
            return dots, "override"
        return dots, "snapshot"
