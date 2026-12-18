"""Build and persist the Wiktionary palatalization snapshot."""

from __future__ import annotations

import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Iterable

from wyrdcraeft.models.palatalization import (
    DotPattern,
    SpelledLetter,
    Spelling,
    SpellingKey,
    WiktionarySnapshot,
)

#: Package directory that holds the palatalization data files.
DEFAULT_PALATALIZATION_DIR: Final[Path] = (
    Path(__file__).resolve().parents[2] / "etc" / "diacritic" / "palatalization"
)

#: Wiktextract tags that are not real word forms.
_DROPPED_TAGS: Final[frozenset[str]] = frozenset(
    {"table-tags", "inflection-template", "class", "romanization"}
)
#: All-letter spellings: Unicode letters, no digits or underscore.
_ALL_LETTERS: Final[re.Pattern[str]] = re.compile(r"[^\W\d_]+")
#: Forms that contain a ``c`` or ``g``, dotted or plain.
_CG_LETTERS: Final[re.Pattern[str]] = re.compile(r"[cgċġCGĊĠ]")
#: Palatal dots that mark an entry as making a palatalization claim.
_PALATAL_DOTS: Final[frozenset[str]] = frozenset("ċġ")
#: Packaged consensus forms file name.
_FORMS_NAME: Final[str] = "wiktionary_forms.txt"
#: Packaged known-words file name.
_KNOWN_WORDS_NAME: Final[str] = "wiktionary_known_words.txt"
#: kaikki.org Old English extract URL named in the file header.
_OE_EXTRACT_URL: Final[str] = (
    "https://kaikki.org/dictionary/Old%20English/kaikki.org-dictionary-OldEnglish.jsonl"
)
#: License line required on every Wiktionary-derived file.
_LICENSE_LINE: Final[str] = (
    "# CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/"
)


class WiktionarySnapshotBuilder:
    """Build a :class:`WiktionarySnapshot` from kaikki.org JSONL lines."""

    def build(self, lines: Iterable[str], *, retrieved: str) -> WiktionarySnapshot:
        """
        Collect consensus forms and known words from ``lines``.

        Args:
            lines: JSONL lines from the kaikki.org extract.

        Keyword Args:
            retrieved: Retrieval date written into the snapshot.

        Returns:
            The snapshot of dotted-entry forms and known words.

        """
        patterns: dict[SpellingKey, set[DotPattern]] = defaultdict(set)
        known_words: set[str] = set()
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            entry = json.loads(stripped)
            self._collect_known_words(entry, known_words)
            self._collect_patterns(entry, patterns)
        forms, spellings, conflicting = _consensus(patterns)
        return WiktionarySnapshot(
            forms=forms,
            known_words=frozenset(known_words),
            spellings=spellings,
            conflicting=conflicting,
            retrieved=retrieved,
        )

    def _collect_known_words(self, entry: dict, known_words: set[str]) -> None:
        """
        Add bare spellings of the headword and kept forms.

        Args:
            entry: One JSONL Wiktionary entry.
            known_words: Accumulator of bare spellings.

        """
        _add_known_word(str(entry.get("word", "")), known_words)
        for item in entry.get("forms", []):
            if _DROPPED_TAGS & set(item.get("tags", [])):
                continue
            _add_known_word(str(item.get("form", "")), known_words)

    def _collect_patterns(
        self,
        entry: dict,
        patterns: dict[SpellingKey, set[DotPattern]],
    ) -> None:
        """
        Record palatal-dot patterns from a dotted entry.

        Args:
            entry: One JSONL Wiktionary entry.
            patterns: Accumulator of observed patterns per spelling key.

        """
        kept = _kept_forms(entry)
        if not any(_has_palatal_dot(form) for form in kept):
            return
        for form in kept:
            spelling = Spelling.from_text(form)
            patterns[spelling.key].add(spelling.dots)


class WiktionarySnapshotFiles:
    """
    Read and write the packaged Wiktionary snapshot files.

    Args:
        directory: Directory that holds ``wiktionary_forms.txt`` and
            ``wiktionary_known_words.txt``.

    """

    def __init__(self, directory: Path = DEFAULT_PALATALIZATION_DIR) -> None:
        """
        Bind the directory that stores the snapshot files.

        Args:
            directory: Directory for the two snapshot text files.

        """
        #: Directory that holds the snapshot text files.
        self._directory = directory

    def read(self) -> WiktionarySnapshot:
        """
        Load the snapshot from the bound directory.

        Returns:
            The snapshot parsed from the two text files.

        """
        forms_lines = _read_lines(self._directory / _FORMS_NAME)
        known_lines = _read_lines(self._directory / _KNOWN_WORDS_NAME)
        retrieved, spellings, conflicting = _parse_forms_header(forms_lines)
        forms: dict[SpellingKey, DotPattern] = {}
        for line in _data_lines(forms_lines):
            spelling = Spelling.from_text(line)
            forms[spelling.key] = spelling.dots
        known_words = frozenset(
            Spelling.from_text(line).bare for line in _data_lines(known_lines)
        )
        return WiktionarySnapshot(
            forms=forms,
            known_words=known_words,
            spellings=spellings,
            conflicting=conflicting,
            retrieved=retrieved,
        )

    def write(self, snapshot: WiktionarySnapshot) -> None:
        """
        Write ``snapshot`` to the bound directory.

        Args:
            snapshot: Snapshot to persist.

        Side Effects:
            Creates the directory when needed and overwrites both files.

        """
        self._directory.mkdir(parents=True, exist_ok=True)
        header = _header_lines(snapshot.retrieved)
        form_lines = [
            *header,
            f"# Spellings: {snapshot.spellings}",
            f"# Conflicting spellings dropped: {snapshot.conflicting}",
            *sorted(_render_form(key, dots) for key, dots in snapshot.forms.items()),
        ]
        known_lines = [*header, *sorted(snapshot.known_words)]
        _write_lines(self._directory / _FORMS_NAME, form_lines)
        _write_lines(self._directory / _KNOWN_WORDS_NAME, known_lines)


def _kept_forms(entry: dict) -> list[str]:
    """
    Return scored ``c``/``g`` forms from ``entry``.

    Args:
        entry: One JSONL Wiktionary entry.

    Returns:
        NFC, stripped, all-letter forms that contain ``c`` or ``g``.

    """
    kept: list[str] = []
    for item in entry.get("forms", []):
        if _DROPPED_TAGS & set(item.get("tags", [])):
            continue
        form = unicodedata.normalize("NFC", str(item.get("form", ""))).strip()
        if form and _ALL_LETTERS.fullmatch(form) and _CG_LETTERS.search(form):
            kept.append(form)
    return kept


def _has_palatal_dot(form: str) -> bool:
    """
    Whether ``form`` contains ``ċ`` or ``ġ``.

    Args:
        form: NFC spelling to inspect.

    Returns:
        ``True`` when a palatal dot is present.

    """
    lowered = form.lower()
    return any(letter in lowered for letter in _PALATAL_DOTS)


def _add_known_word(text: str, known_words: set[str]) -> None:
    """
    Add the bare spelling of ``text`` when it is all letters.

    Args:
        text: Headword or form text.
        known_words: Accumulator of bare spellings.

    """
    form = unicodedata.normalize("NFC", text).strip()
    if form and _ALL_LETTERS.fullmatch(form):
        known_words.add(Spelling.from_text(form).bare)


def _consensus(
    patterns: dict[SpellingKey, set[DotPattern]],
) -> tuple[dict[SpellingKey, DotPattern], int, int]:
    """
    Keep keys with one pattern and count conflicts.

    Args:
        patterns: Observed palatal-dot patterns per spelling key.

    Returns:
        Consensus forms, spelling-key count, and conflict count.

    """
    forms: dict[SpellingKey, DotPattern] = {}
    conflicting = 0
    for key, observed in patterns.items():
        if len(observed) > 1:
            conflicting += 1
            continue
        forms[key] = next(iter(observed))
    return forms, len(patterns), conflicting


def _render_form(key: SpellingKey, dots: DotPattern) -> str:
    """
    Render a spelling key with the given palatal dots.

    Args:
        key: Base letters and length flags.
        dots: One flag per ``c``/``g``.

    Returns:
        Lowercase NFC spelling with macrons and dots.

    """
    letters = tuple(
        SpelledLetter(base=base, long=long, dotted=False, marked=False)
        for base, long in key
    )
    return Spelling(letters).render(dots)


def _header_lines(retrieved: str) -> list[str]:
    """
    Comment lines that attribute the Wiktionary extract.

    Args:
        retrieved: Retrieval date, ``YYYY-MM-DD``.

    Returns:
        Header comment lines.

    """
    return [
        "# Wiktionary Old English data from the kaikki.org extract.",
        f"# {_OE_EXTRACT_URL}",
        f"# Retrieved: {retrieved}",
        _LICENSE_LINE,
    ]


def _read_lines(path: Path) -> list[str]:
    """
    Read ``path`` as stripped UTF-8 lines.

    Args:
        path: Snapshot text file.

    Returns:
        Lines without trailing newlines.

    """
    return path.read_text(encoding="utf-8").splitlines()


def _write_lines(path: Path, lines: list[str]) -> None:
    """
    Write ``lines`` to ``path`` with a trailing newline.

    Args:
        path: Destination file.
        lines: Lines to write.

    Side Effects:
        Overwrites ``path``.

    """
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _data_lines(lines: list[str]) -> list[str]:
    """
    Return non-comment, non-blank lines.

    Args:
        lines: File lines.

    Returns:
        Spelling lines.

    """
    return [line for line in lines if line and not line.startswith("#")]


def _parse_forms_header(lines: list[str]) -> tuple[str, int, int]:
    """
    Read retrieval date and counts from the forms-file header.

    Args:
        lines: Lines of ``wiktionary_forms.txt``.

    Returns:
        Retrieved date, spelling count, and conflict count.

    """
    retrieved = ""
    spellings = 0
    conflicting = 0
    for line in lines:
        if line.startswith("# Retrieved:"):
            retrieved = line.split(":", 1)[1].strip()
        elif line.startswith("# Spellings:"):
            spellings = int(line.split(":", 1)[1].strip())
        elif line.startswith("# Conflicting spellings dropped:"):
            conflicting = int(line.split(":", 1)[1].strip())
    return retrieved, spellings, conflicting
