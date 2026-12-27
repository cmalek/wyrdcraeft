"""Spelling models for Old English palatalization."""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from collections import Counter
    from collections.abc import Mapping

#: Base letter plus length flag, one pair per letter.
SpellingKey = tuple[tuple[str, bool], ...]
#: One dotted flag per ``c``/``g``, in spelling order.
DotPattern = tuple[bool, ...]
#: Where a palatalization decision came from.
PalatalizationSource = Literal["override", "word_list", "snapshot", "compound", "rules"]
#: Whether an accuracy text is held out or used to tune the rules.
CatalogRole = Literal["held out", "tuning"]

#: Combining macron.
_MACRON = "\u0304"
#: Combining acute accent.
_ACUTE = "\u0301"
#: Combining circumflex accent.
_CIRCUMFLEX = "\u0302"
#: Combining dot above, the palatalization mark.
_DOT_ABOVE = "\u0307"
#: Marks that count as vowel length.
_LONG_MARKS = frozenset({_MACRON, _ACUTE, _CIRCUMFLEX})


@dataclass(frozen=True)
class SpelledLetter:
    """One letter of an Old English spelling, with length and marks."""

    #: Base letter after lowercasing and reading ``ð`` as ``þ``.
    base: str
    #: Whether a macron, acute or circumflex was present.
    long: bool
    #: Whether a combining dot above was present.
    dotted: bool
    #: Whether any combining mark was present.
    marked: bool


@dataclass(frozen=True)
class Spelling:
    """
    A parsed Old English spelling: one letter per base character.

    ``from_text`` lowercases, reads ``ð`` as ``þ``, NFD-decomposes, and
    records length, palatal dots and other combining marks on each letter.
    """

    #: Letters in spelling order.
    letters: tuple[SpelledLetter, ...]

    @classmethod
    def from_text(cls, text: str) -> Spelling:
        """
        Parse ``text`` into one letter per base character.

        Args:
            text: Old English spelling, with or without macrons and dots.

        Returns:
            The parsed spelling.

        """
        folded = text.lower().replace("ð", "þ")
        letters: list[SpelledLetter] = []
        for char in unicodedata.normalize("NFD", folded):
            if unicodedata.combining(char):
                if letters:
                    letters[-1] = _apply_mark(letters[-1], char)
                continue
            letters.append(
                SpelledLetter(base=char, long=False, dotted=False, marked=False)
            )
        return cls(tuple(letters))

    @property
    def key(self) -> SpellingKey:
        """
        Base letters and length flags, ignoring dots and other marks.

        Returns:
            One ``(base, long)`` pair per letter.

        """
        return tuple((letter.base, letter.long) for letter in self.letters)

    @property
    def bare(self) -> str:
        """
        Base letters with no macrons or dots.

        Returns:
            The concatenated base letters.

        """
        return "".join(letter.base for letter in self.letters)

    @property
    def has_macron(self) -> bool:
        """
        Whether any letter is long.

        Returns:
            ``True`` when a macron, acute or circumflex was present.

        """
        return any(letter.long for letter in self.letters)

    @property
    def cg_positions(self) -> tuple[int, ...]:
        """
        Indexes of ``c`` and ``g`` letters.

        Returns:
            Letter indexes in spelling order.

        """
        return tuple(
            index
            for index, letter in enumerate(self.letters)
            if letter.base in {"c", "g"}
        )

    @property
    def dots(self) -> DotPattern:
        """
        Dotted flags for each ``c`` and ``g``, with sc and cg cleared.

        Returns:
            One flag per ``c``/``g``. The ``c`` after ``s``, and both
            letters of ``cg``, are ``False``.

        """
        flags: list[bool] = []
        for position in self.cg_positions:
            dotted = self.letters[position].dotted
            if _clears_dot(self.letters, position):
                dotted = False
            flags.append(dotted)
        return tuple(flags)

    def render(self, dots: DotPattern) -> str:
        """
        Write lowercase NFC with macrons and the given palatal dots.

        Args:
            dots: One flag per ``c``/``g``, in spelling order.

        Returns:
            The rendered spelling.

        """
        pieces: list[str] = []
        dot_iter = iter(dots)
        cg_positions = set(self.cg_positions)
        for index, letter in enumerate(self.letters):
            piece = letter.base
            if letter.long:
                piece += _MACRON
            if index in cg_positions and next(dot_iter, False):
                piece += _DOT_ABOVE
            pieces.append(piece)
        return unicodedata.normalize("NFC", "".join(pieces))

    def slice(self, start: int, stop: int | None = None) -> Spelling:
        """
        Return the letters in ``[start:stop]``.

        Args:
            start: First letter index.
            stop: One past the last letter index, or the end when omitted.

        Returns:
            A spelling covering that slice.

        """
        return Spelling(self.letters[start:stop])


@dataclass(frozen=True)
class RuleDecision:
    """One rule's decision for a ``c`` or ``g`` at a letter position."""

    #: Index of the letter in the spelling.
    position: int
    #: Whether the rule dots the letter.
    dotted: bool
    #: Rule identifier that produced the decision.
    rule: str


@dataclass(frozen=True)
class WiktionarySnapshot:
    """
    Consensus Wiktionary palatal dots and the known Old English word set.

    ``forms`` maps each non-conflicting spelling key from a dotted entry to
    its palatal-dot pattern. ``known_words`` holds bare spellings of every
    all-letter headword and form.
    """

    #: Spelling key to consensus palatal-dot pattern.
    forms: Mapping[SpellingKey, DotPattern]
    #: Bare spellings of every all-letter Wiktionary headword and form.
    known_words: frozenset[str]
    #: Spelling keys seen in dotted entries, including conflicts.
    spellings: int
    #: Keys dropped because Wiktionary entries disagreed on dots.
    conflicting: int
    #: Retrieval date of the kaikki.org extract, ``YYYY-MM-DD``.
    retrieved: str


@dataclass(frozen=True)
class LineSkips:
    """One text line, its lexical-token spans and the tokens left unmarked."""

    #: Line number, counted from 1.
    line_no: int
    #: Line text without its line break.
    line: str
    #: ``(start, stop)`` of each lexical token in :attr:`line`.
    spans: tuple[tuple[int, int], ...]
    #: Indexes into :attr:`spans` of tokens in a Latin run.
    skipped: frozenset[int]


@dataclass(frozen=True)
class ScoredSegment:
    """One dash segment with ``c`` or ``g``, its gold dots and predictions."""

    #: Index of the containing token in the line's spans.
    token_index: int
    #: Gold spelling of the segment as it appears in the line.
    segment: str
    #: Gold dotted flags.
    gold: DotPattern
    #: Dotted flags from the full pipeline.
    pipeline: DotPattern
    #: Pipeline step that decided the segment.
    source: PalatalizationSource
    #: Dotted flags from the rules alone.
    rules: DotPattern


@dataclass(frozen=True)
class ScoredLine:
    """One text line's skips and its scored segments."""

    #: Line text, token spans and skipped tokens.
    skips: LineSkips
    #: Scored segments in line order.
    segments: tuple[ScoredSegment, ...]


@dataclass(frozen=True)
class CatalogText:
    """One accuracy-catalog row: file, citation, role and normalization."""

    #: Short stable identifier of the text.
    slug: str
    #: File name under the local texts directory.
    filename: str
    #: Report title.
    title: str
    #: Edition or site citation.
    source: str
    #: ``held out`` or ``tuning``.
    role: CatalogRole
    #: Text preparation and scoring extents declared in the report.
    normalization: str


@dataclass
class DotCounts:
    """Per-letter palatal-dot true positives, false positives and false negatives."""

    #: Gold dotted and pipeline dotted.
    true_positive: int = 0
    #: Gold plain and pipeline dotted.
    false_positive: int = 0
    #: Gold dotted and pipeline plain.
    false_negative: int = 0

    @property
    def precision(self) -> float:
        """
        Share of pipeline dots that the gold text also dots.

        Returns:
            ``true_positive / (true_positive + false_positive)``, or ``1.0``
            when that denominator is 0.

        """
        denom = self.true_positive + self.false_positive
        if denom == 0:
            return 1.0
        return self.true_positive / denom

    @property
    def recall(self) -> float:
        """
        Share of gold dots that the pipeline also dots.

        Returns:
            ``true_positive / (true_positive + false_negative)``, or ``1.0``
            when that denominator is 0.

        """
        denom = self.true_positive + self.false_negative
        if denom == 0:
            return 1.0
        return self.true_positive / denom


@dataclass(frozen=True)
class TextAccuracy:
    """Palatalization scores for one titled text."""

    #: Title used in reports.
    title: str
    #: Dash segments with ``c`` or ``g`` that were scored.
    words: int
    #: Scored segments whose rule dots match gold.
    rules_correct: int
    #: Scored segments whose pipeline dots match gold.
    pipeline_correct: int
    #: Per-letter counts for ``c``.
    c: DotCounts
    #: Per-letter counts for ``g``.
    g: DotCounts
    #: Pipeline misses grouped by deciding source.
    errors_by_source: Counter[str]
    #: Wrong letters on rule-sourced misses, grouped by rule id.
    errors_by_rule: Counter[str]
    #: Pipeline misses as ``(expected, got, source)``.
    misses: Counter[tuple[str, str, str]]
    #: Lexical tokens the Latin-run detector skipped.
    latin_skipped: int

    @property
    def rules_accuracy(self) -> float:
        """
        Share of scored segments the rules alone get right.

        Returns:
            ``rules_correct / words``, or ``1.0`` when ``words`` is 0.

        """
        if self.words == 0:
            return 1.0
        return self.rules_correct / self.words

    @property
    def pipeline_accuracy(self) -> float:
        """
        Share of scored segments the full pipeline gets right.

        Returns:
            ``pipeline_correct / words``, or ``1.0`` when ``words`` is 0.

        """
        if self.words == 0:
            return 1.0
        return self.pipeline_correct / self.words


def _apply_mark(letter: SpelledLetter, mark: str) -> SpelledLetter:
    """
    Record one combining mark on ``letter``.

    Args:
        letter: Letter the mark belongs to.
        mark: Combining character.

    Returns:
        The letter with length, dot and marked flags updated.

    """
    return SpelledLetter(
        base=letter.base,
        long=letter.long or mark in _LONG_MARKS,
        dotted=letter.dotted or mark == _DOT_ABOVE,
        marked=True,
    )


def _clears_dot(letters: tuple[SpelledLetter, ...], position: int) -> bool:
    """
    Whether sc or cg notation clears a palatal dot at ``position``.

    Args:
        letters: Parsed letters.
        position: Index of a ``c`` or ``g``.

    Returns:
        ``True`` for the ``c`` after ``s`` and for both letters of ``cg``.

    """
    base = letters[position].base
    previous = letters[position - 1].base if position else ""
    following = letters[position + 1].base if position + 1 < len(letters) else ""
    if base == "c" and previous == "s":
        return True
    if base == "c" and following == "g":
        return True
    return base == "g" and previous == "c"
