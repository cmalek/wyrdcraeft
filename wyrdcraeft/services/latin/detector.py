"""Classify tokens and find Latin runs that mark-diacritics should skip."""

from __future__ import annotations

import re
import unicodedata
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Sequence

    from wyrdcraeft.models.latin import TokenClass
    from wyrdcraeft.services.latin.forms import LatinFormList
    from wyrdcraeft.services.latin.known_old_english import KnownOldEnglishForms

#: Base letters that mark a token as Old English for certain.
_OE_CERTAIN_BASES: Final[frozenset[str]] = frozenset("þðæƿ")
#: Combining palatalization dot.
_DOT_ABOVE: Final[str] = "\u0307"
#: Sentence-ending punctuation followed by whitespace.
_SENTENCE_BREAK: Final[re.Pattern[str]] = re.compile(r"[.;:!?]\s")
#: Latin tokens needed before a sentence can be treated as Latin throughout.
_MIN_LATIN_TOKENS: Final[int] = 2


def _base_letters(token: str) -> str:
    """
    Lowercase ``token`` and strip combining marks.

    Args:
        token: Surface spelling.

    Returns:
        Base letters with no combining marks.

    """
    decomposed = unicodedata.normalize("NFD", token.lower())
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def _has_dotted_cg(token: str) -> bool:
    """
    Whether ``token`` already dots a ``c`` or ``g``.

    Args:
        token: Surface spelling.

    Returns:
        ``True`` when a ``c`` or ``g`` carries U+0307.

    """
    base: str | None = None
    dotted = False
    for char in unicodedata.normalize("NFD", token.lower()):
        if unicodedata.combining(char):
            if char == _DOT_ABOVE:
                dotted = True
            continue
        if base in {"c", "g"} and dotted:
            return True
        base = char
        dotted = False
    return base in {"c", "g"} and dotted


def _is_oe_certain(token: str) -> bool:
    """
    Whether ``token`` is Old English for certain.

    Args:
        token: Surface spelling.

    Returns:
        ``True`` for OE-certain letters, ``ä``, or a dotted ``c``/``g``.

    """
    nfc = unicodedata.normalize("NFC", token)
    if "ä" in nfc or "Ä" in nfc:
        return True
    if _OE_CERTAIN_BASES & set(_base_letters(token)):
        return True
    return _has_dotted_cg(token)


def _starts_sentence(gap: str) -> bool:
    """
    Whether the text between two tokens starts a new sentence.

    Args:
        gap: Characters between the previous token and this one.

    Returns:
        ``True`` when ``gap`` has sentence punctuation plus whitespace,
        or a parenthesis.

    """
    return bool(_SENTENCE_BREAK.search(gap)) or "(" in gap or ")" in gap


def _sentence_groups(line: str, spans: Sequence[tuple[int, int]]) -> list[list[int]]:
    """
    Group span indexes into sentences.

    Args:
        line: Source line that ``spans`` index into.
        spans: Token spans in ``line``.

    Returns:
        Lists of indexes into ``spans``, one list per sentence.

    """
    if not spans:
        return []
    groups: list[list[int]] = [[0]]
    for index in range(1, len(spans)):
        gap = line[spans[index - 1][1] : spans[index][0]]
        if _starts_sentence(gap):
            groups.append([index])
        else:
            groups[-1].append(index)
    return groups


def _nearest_non_neutral(
    classes: Sequence[TokenClass], start: int, step: int
) -> TokenClass | None:
    """
    Nearest non-neutral class from ``start`` walking by ``step``.

    Args:
        classes: Token classes in sentence order.
        start: Index to start from, exclusive.
        step: ``-1`` to walk left, ``1`` to walk right.

    Returns:
        The nearest non-neutral class, or ``None`` at the sentence edge.

    """
    index = start + step
    while 0 <= index < len(classes):
        if classes[index] != "neutral":
            return classes[index]
        index += step
    return None


class LatinRunDetector:
    """
    Find Latin runs in a tokenized line of mixed Old English and Latin.

    Args:
        latin_forms: Folded Latin form list used to recognize Latin tokens.
        known_old_english: Known Old English forms from the macron index
            and morphology lookup.

    """

    def __init__(
        self,
        latin_forms: LatinFormList,
        known_old_english: KnownOldEnglishForms,
    ) -> None:
        """
        Bind the Latin form list and known Old English lookup.

        Args:
            latin_forms: Folded Latin form list used to recognize Latin tokens.
            known_old_english: Known Old English forms from the macron index
                and morphology lookup.

        """
        #: Latin form list consulted after known Old English.
        self._latin_forms = latin_forms
        #: Known Old English lookup consulted before the Latin list.
        self._known_old_english = known_old_english

    def classify(self, token: str) -> TokenClass:
        """
        Assign a token class in ADR 0030 order.

        Args:
            token: Lexical token from the source text.

        Returns:
            ``oe_certain``, ``known_oe``, ``latin``, or ``neutral``.

        """
        if _is_oe_certain(token):
            return "oe_certain"
        if len(_base_letters(token)) == 1:
            return "neutral"
        if self._known_old_english.contains(token):
            return "known_oe"
        if self._latin_forms.contains(token):
            return "latin"
        return "neutral"

    def skipped_indexes(
        self, line: str, spans: Sequence[tuple[int, int]]
    ) -> frozenset[int]:
        """
        Indexes of tokens that belong to a Latin run.

        Args:
            line: Source line that ``spans`` index into.
            spans: Token spans in ``line``.

        Returns:
            Indexes into ``spans`` for tokens that should stay unmarked.

        """
        tokens = [line[start:end] for start, end in spans]
        classes = [self.classify(token) for token in tokens]
        skipped: set[int] = set()
        for group in _sentence_groups(line, spans):
            skipped.update(self._skipped_in_sentence(tokens, classes, group))
        return frozenset(skipped)

    def _can_join_run(self, token: str, assigned: TokenClass) -> bool:
        """
        Whether Rule 1 may promote ``token`` to Latin.

        Args:
            token: Lexical token from the source text.
            assigned: Class assigned by :meth:`classify`.

        Returns:
            ``True`` for a neutral token, or a known Old English token
            that is also in the Latin form list.

        """
        if assigned == "neutral":
            return True
        return assigned == "known_oe" and self._latin_forms.contains(token)

    def _promote_latin_context(
        self,
        tokens: Sequence[str],
        classes: Sequence[TokenClass],
        group: Sequence[int],
    ) -> list[TokenClass]:
        """
        Apply Rule 1 inside one sentence.

        Args:
            tokens: Tokens for the whole line.
            classes: Classes for the whole line.
            group: Span indexes that belong to this sentence.

        Returns:
            Sentence classes after contextual promotion.

        """
        local = [classes[index] for index in group]
        promoted = list(local)
        for offset, index in enumerate(group):
            if not self._can_join_run(tokens[index], local[offset]):
                continue
            left = _nearest_non_neutral(local, offset, -1)
            right = _nearest_non_neutral(local, offset, 1)
            if left == "latin" and right == "latin":
                promoted[offset] = "latin"
        return promoted

    def _skipped_in_sentence(
        self,
        tokens: Sequence[str],
        classes: Sequence[TokenClass],
        group: Sequence[int],
    ) -> set[int]:
        """
        Apply the three run rules to one sentence.

        Args:
            tokens: Tokens for the whole line.
            classes: Classes for the whole line.
            group: Span indexes that belong to this sentence.

        Returns:
            Indexes into the line ``spans`` that should be skipped.

        """
        promoted = self._promote_latin_context(tokens, classes, group)
        local = [classes[index] for index in group]
        if promoted.count("latin") >= _MIN_LATIN_TOKENS and "oe_certain" not in local:
            promoted = ["latin"] * len(promoted)
        skipped: set[int] = set()
        for offset, index in enumerate(group):
            if promoted[offset] != "latin":
                continue
            left = offset > 0 and promoted[offset - 1] == "latin"
            right = offset + 1 < len(promoted) and promoted[offset + 1] == "latin"
            if left or right:
                skipped.add(index)
        return skipped
