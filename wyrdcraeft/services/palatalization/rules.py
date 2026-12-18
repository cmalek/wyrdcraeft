"""ADR 0029 palatalization rules for ``c`` and ``g``."""

from __future__ import annotations

from typing import Final

from wyrdcraeft.models.palatalization import (
    DotPattern,
    RuleDecision,
    SpelledLetter,
    Spelling,
)
from wyrdcraeft.services.palatalization.word_parts import WordPartSplitter

#: Front vowels, classified by base letter.
_FRONT: Final[frozenset[str]] = frozenset("eiyæ")
#: Back vowels, classified by base letter.
_BACK: Final[frozenset[str]] = frozenset("aou")
#: Vowels used when a rule asks whether a letter is a vowel.
_VOWELS: Final[frozenset[str]] = _FRONT | _BACK
#: Consonants that keep g4 from treating an interior ``ge`` as palatal.
_G4_SKIP: Final[frozenset[str]] = frozenset("ncglr")
#: Liquids that carry a preceding front vowel into g5 and c7.
_LIQUIDS: Final[frozenset[str]] = frozenset("lr")
#: Index of the letter before ``n`` in an ``ng`` or ``nc`` cluster.
_BEFORE_N: Final[int] = 2


class PalatalizationRules:
    """
    Decide palatal dots for ``c`` and ``g`` from ADR 0029.

    The first matching rule wins. ``gg`` and ``cc`` are one unit: both
    letters receive the same decision.

    Args:
        splitter: Word-part splitter, or ``None`` for a default splitter.

    """

    def __init__(self, splitter: WordPartSplitter | None = None) -> None:
        """
        Bind the word-part splitter used by the rules.

        Args:
            splitter: Prefix splitter, or a default :class:`WordPartSplitter`.

        """
        #: Splitter that supplies word-part starts.
        self._splitter = splitter if splitter is not None else WordPartSplitter()

    def decide(self, spelling: Spelling) -> tuple[RuleDecision, ...]:
        """
        Return one decision per ``c`` and ``g`` in spelling order.

        Args:
            spelling: Parsed word to classify.

        Returns:
            Decisions aligned with :attr:`Spelling.cg_positions`.

        """
        letters = spelling.letters
        starts = self._splitter.starts(spelling)
        decisions: list[RuleDecision] = []
        index = 0
        while index < len(letters):
            base = letters[index].base
            if base in {"c", "g"}:
                unit_end = _unit_end(letters, index)
                start = max(part for part in starts if part <= index)
                if base == "g":
                    decision = self._g_rule(letters, index, unit_end, start, starts)
                else:
                    decision = self._c_rule(letters, index, unit_end, start)
                decisions.extend(
                    RuleDecision(
                        position=position,
                        dotted=decision.dotted,
                        rule=decision.rule,
                    )
                    for position in range(index, unit_end + 1)
                )
                index = unit_end
            index += 1
        return tuple(decisions)

    def dots(self, spelling: Spelling) -> DotPattern:
        """
        Return the dotted flags produced by :meth:`decide`.

        Args:
            spelling: Parsed word to classify.

        Returns:
            One flag per ``c``/``g``, in spelling order.

        """
        return tuple(decision.dotted for decision in self.decide(spelling))

    def _g_rule(
        self,
        letters: tuple[SpelledLetter, ...],
        index: int,
        unit_end: int,
        start: int,
        starts: tuple[int, ...],
    ) -> RuleDecision:
        """
        Apply g1-g6 to the ``g`` unit at ``index``.

        Args:
            letters: Parsed letters of the word.
            index: First letter of the ``g`` unit.
            unit_end: Last letter of the ``g`` unit.
            start: Start index of the word part that contains ``index``.
            starts: All word-part starts.

        Returns:
            The first matching g-rule decision for ``index``.

        """
        view, view_starts, view_start = _g_view(letters, index, unit_end, start, starts)
        prev = _base_at(view, index - 1)
        nxt = _base_at(view, index + 1)
        nxt2 = _base_at(view, index + 2)
        dotted, rule = False, "g6"
        if prev == "c":
            dotted, rule = False, "g1"
        elif index == view_start:
            dotted, rule = _g2_dots(view, index, view_start, view_starts), "g2"
        elif prev == "n":
            dotted, rule = _g3_dots(view, index, nxt, nxt2), "g3"
        elif _g4_applies(prev, nxt, nxt2):
            dotted, rule = True, "g4"
        elif _after_front_or_liquid(view, index, view_start):
            blocked = nxt in _BACK or (nxt == "i" and nxt2 in _VOWELS)
            dotted, rule = not blocked, "g5"
        return RuleDecision(position=index, dotted=dotted, rule=rule)

    def _c_rule(
        self,
        letters: tuple[SpelledLetter, ...],
        index: int,
        unit_end: int,
        start: int,
    ) -> RuleDecision:
        """
        Apply c1-c8 to the ``c`` unit at ``index``.

        Args:
            letters: Parsed letters of the word.
            index: First letter of the ``c`` unit.
            unit_end: Last letter of the ``c`` unit.
            start: Start index of the word part that contains ``index``.

        Returns:
            The first matching c-rule decision for ``index``.

        """
        prev = _base_at(letters, index - 1)
        nxt = _base_at(letters, unit_end + 1)
        nxt2 = _base_at(letters, unit_end + 2)
        nxt3 = _base_at(letters, unit_end + 3)
        dotted, rule = False, "c8"
        if prev == "s" or nxt == "g":
            dotted, rule = False, "c1"
        elif index == start:
            dotted = nxt == "i" or (nxt == "e" and nxt2 in {"a", "o"})
            rule = "c2"
        elif prev == "n":
            dotted, rule = _c3_dots(letters, index, nxt, nxt2), "c3"
        elif nxt is not None and nxt not in _VOWELS:
            dotted, rule = False, "c4"
        elif nxt == "i" and (nxt2 in _VOWELS or (nxt2 == "g" and nxt3 in _VOWELS)):
            dotted, rule = False, "c5"
        elif unit_end == index and prev == "i" and _base_at(letters, index - 2) == "l":
            dotted, rule = True, "c6"
        elif _after_front_or_liquid(letters, index, start):
            dotted, rule = _c7_dots(letters, index, unit_end, start, nxt), "c7"
        return RuleDecision(position=index, dotted=dotted, rule=rule)


def _unit_end(letters: tuple[SpelledLetter, ...], index: int) -> int:
    """
    Last index of a doubled ``cc`` or ``gg`` unit, otherwise ``index``.

    Args:
        letters: Parsed letters.
        index: First letter of a ``c`` or ``g``.

    Returns:
        ``index + 1`` when the next letter is the same, else ``index``.

    """
    if index + 1 < len(letters) and letters[index + 1].base == letters[index].base:
        return index + 1
    return index


def _g_view(
    letters: tuple[SpelledLetter, ...],
    index: int,
    unit_end: int,
    start: int,
    starts: tuple[int, ...],
) -> tuple[tuple[SpelledLetter, ...], frozenset[int], int]:
    """
    Letters and starts as g-rules see a ``gg`` unit.

    Args:
        letters: Parsed letters of the word.
        index: First letter of the ``g`` unit.
        unit_end: Last letter of the ``g`` unit.
        start: Start index of the containing word part.
        starts: All word-part starts.

    Returns:
        View letters, remapped starts, and the view part start.

    """
    if unit_end == index:
        return letters, frozenset(starts), start
    view = letters[: index + 1] + letters[unit_end + 1 :]
    shift = unit_end - index
    view_starts = frozenset(part - shift if part > index else part for part in starts)
    return view, view_starts, start


def _base_at(letters: tuple[SpelledLetter, ...], index: int) -> str | None:
    """
    Base letter at ``index``, or ``None`` when the index is outside the word.

    Args:
        letters: Parsed letters.
        index: Letter index to read.

    Returns:
        The base letter, or ``None``.

    """
    if 0 <= index < len(letters):
        return letters[index].base
    return None


def _g2_dots(
    letters: tuple[SpelledLetter, ...],
    index: int,
    start: int,
    starts: frozenset[int],
) -> bool:
    """
    Whether part-initial g2 dots this ``g``.

    Args:
        letters: Letters as the g-rules see them.
        index: Index of the ``g``.
        start: Start of the containing word part.
        starts: Word-part starts in the same view.

    Returns:
        ``True`` when g2 dots the letter.

    """
    nxt = _base_at(letters, index + 1)
    nxt2 = _base_at(letters, index + 2)
    if nxt == "i" or (nxt == "e" and nxt2 in {"a", "o"}) or nxt == "y":
        return True
    if nxt not in {"e", "æ"}:
        return False
    return (
        _base_at(letters, start) == "g"
        and _base_at(letters, start + 1) == "e"
        and index == start
        and (start + 2 == len(letters) or start + 2 in starts)
    )


def _g3_dots(
    letters: tuple[SpelledLetter, ...],
    index: int,
    nxt: str | None,
    nxt2: str | None,
) -> bool:
    """
    Whether g3 dots a ``g`` after ``n``.

    Args:
        letters: Letters as the g-rules see them.
        index: Index of the ``g``.
        nxt: Letter after the ``g``.
        nxt2: Letter after ``nxt``.

    Returns:
        ``True`` when the letter before ``n`` is a short ``e`` and a
        front vowel follows or the word ends, unless ``i`` plus another
        vowel follows.

    """
    if index < _BEFORE_N:
        return False
    before = letters[index - _BEFORE_N]
    if before.base != "e" or before.long:
        return False
    if nxt == "i" and nxt2 in _VOWELS:
        return False
    return nxt is None or nxt in _FRONT


def _g4_applies(prev: str | None, nxt: str | None, nxt2: str | None) -> bool:
    """
    Whether g4's interior ``ge`` pattern matches.

    Args:
        prev: Letter before the ``g``.
        nxt: Letter after the ``g``.
        nxt2: Letter after ``nxt``.

    Returns:
        ``True`` when g4 dots the ``g``.

    """
    if prev is None or prev in _VOWELS or prev in _G4_SKIP:
        return False
    return nxt == "e" and nxt2 is not None and nxt2 not in _VOWELS


def _c3_dots(
    letters: tuple[SpelledLetter, ...],
    index: int,
    nxt: str | None,
    nxt2: str | None,
) -> bool:
    """
    Whether c3 dots a ``c`` after ``n``.

    Args:
        letters: Parsed letters.
        index: Index of the first ``c``.
        nxt: Letter after the ``c`` unit.
        nxt2: Letter after ``nxt``.

    Returns:
        ``True`` when the letter before ``n`` is ``e`` or ``y`` and a
        front vowel follows or the word ends, unless ``i`` plus another
        vowel follows.

    """
    before = _base_at(letters, index - 2)
    if before not in {"e", "y"}:
        return False
    if nxt == "i" and nxt2 in _VOWELS:
        return False
    return nxt is None or nxt in _FRONT


def _after_front_or_liquid(
    letters: tuple[SpelledLetter, ...], index: int, start: int
) -> bool:
    """
    Whether ``index`` follows a same-part front vowel, or ``l``/``r`` after one.

    Args:
        letters: Parsed letters.
        index: Index of the ``c`` or ``g``.
        start: Start of the containing word part.

    Returns:
        ``True`` when g5 or c7 may apply.

    """
    prev_index = index - 1
    if prev_index < start:
        return False
    prev = letters[prev_index].base
    if prev in _FRONT:
        return True
    liquid_vowel = index - 2
    return (
        prev in _LIQUIDS
        and liquid_vowel >= start
        and letters[liquid_vowel].base in _FRONT
    )


def _c7_dots(
    letters: tuple[SpelledLetter, ...],
    index: int,
    unit_end: int,
    start: int,
    nxt: str | None,
) -> bool:
    """
    Whether c7 dots a ``c`` after a same-part front vowel or liquid.

    Args:
        letters: Parsed letters.
        index: First letter of the ``c`` unit.
        unit_end: Last letter of the ``c`` unit.
        start: Start of the containing word part.
        nxt: Letter after the ``c`` unit.

    Returns:
        ``True`` when c7 dots the unit.

    """
    front = index - 1 >= start and letters[index - 1].base in _FRONT
    if nxt in _FRONT:
        return True
    if front and unit_end > index and nxt in _VOWELS:
        return True
    if nxt is None:
        vowel_index = index - 1 if front else index - 2
        return letters[vowel_index].long
    return False
