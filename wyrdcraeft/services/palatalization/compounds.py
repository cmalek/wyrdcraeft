"""Compound splitting for palatalization dots."""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

from wyrdcraeft.models.palatalization import DotPattern, Spelling
from wyrdcraeft.services.palatalization.word_parts import WordPartSplitter

if TYPE_CHECKING:
    from wyrdcraeft.services.palatalization.lexicon import PalatalizationLexicon
    from wyrdcraeft.services.palatalization.rules import PalatalizationRules

#: Shortest first element tried by the compound split.
_MIN_FIRST: Final[int] = 2
#: Shortest final element tried by the compound split.
_MIN_FINAL: Final[int] = 5
#: Final-element bare spellings that are never split off.
_EXCLUDED_FINALS: Final[frozenset[str]] = frozenset({"cenne", "cende"})


class CompoundSplitter:
    """
    Split a spelling into a known first element and a snapshot final element.

    Args:
        lexicon: Lexicon that supplies known words and element dots.
        rules: Fallback palatalization rules for the first element.
        splitter: Prefix splitter, or ``None`` for a default splitter.

    """

    def __init__(
        self,
        lexicon: PalatalizationLexicon,
        rules: PalatalizationRules,
        splitter: WordPartSplitter | None = None,
    ) -> None:
        """
        Bind the lexicon, rules and prefix splitter.

        Args:
            lexicon: Lexicon that supplies known words and element dots.
            rules: Fallback palatalization rules for the first element.
            splitter: Prefix splitter, or a default :class:`WordPartSplitter`.

        """
        #: Lexicon that supplies known words and element dots.
        self._lexicon = lexicon
        #: Fallback palatalization rules for the first element.
        self._rules = rules
        #: Prefix splitter used when the first element is a prefix.
        self._splitter = splitter if splitter is not None else WordPartSplitter()

    def dots(self, spelling: Spelling) -> DotPattern | None:
        """
        Return compound-split dots, or ``None`` when no split holds.

        Split points run left to right. The first split whose first
        element is a known word, whose final element is allowed, and
        whose final element is in the snapshot wins. sc and cg dots are
        cleared across the boundary.

        Args:
            spelling: Parsed word to split.

        Returns:
            Combined palatal-dot pattern, or ``None``.

        """
        length = len(spelling.letters)
        for split_at in range(_MIN_FIRST, length - _MIN_FINAL + 1):
            combined = self._split_at(spelling, split_at)
            if combined is not None:
                return combined
        return None

    def _split_at(self, spelling: Spelling, split_at: int) -> DotPattern | None:
        """
        Try one split point and return the cleared combined pattern.

        Args:
            spelling: Parsed word to split.
            split_at: Letter index of the final element.

        Returns:
            Combined dots when the split holds, otherwise ``None``.

        """
        first = spelling.slice(0, split_at)
        final = spelling.slice(split_at)
        if not self._lexicon.is_known_word(first.bare):
            return None
        if final.bare.startswith("lic") or final.bare in _EXCLUDED_FINALS:
            return None
        final_dots = self._lexicon.final_element(final)
        if final_dots is None:
            return None
        combined = self._first_dots(first) + final_dots
        return Spelling.from_text(spelling.render(combined)).dots

    def _first_dots(self, first: Spelling) -> DotPattern:
        """
        Dots for the first element: rules for a prefix, else list or rules.

        Args:
            first: Parsed first element.

        Returns:
            Palatal-dot pattern for the first element.

        """
        if self._splitter.is_prefix(first.bare):
            return self._rules.dots(first)
        listed = self._lexicon.first_element(first)
        if listed is not None:
            return listed
        return self._rules.dots(first)
