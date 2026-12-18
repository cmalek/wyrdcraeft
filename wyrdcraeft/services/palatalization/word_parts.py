"""Prefix-based word-part splitting for palatalization."""

from __future__ import annotations

from typing import Final

from wyrdcraeft.models.palatalization import SpelledLetter, Spelling

#: Old English vowels used when checking what follows a prefix.
_VOWELS: Final[frozenset[str]] = frozenset("aeiouyæ")


class WordPartSplitter:
    """
    Split a spelling into prefix word parts.

    Prefixes stack, the longest fitting prefix is tried first, a macronless
    prefix matches either vowel length, and a macroned prefix matches only a
    long vowel. What follows must start with a vowel, a consonant plus a
    vowel, or a legal onset plus a vowel.
    """

    #: Known prefixes, written with the macrons that constrain matching.
    PREFIXES: Final[tuple[str, ...]] = (
        "ā",
        "æf",
        "æt",
        "and",
        "be",
        "bī",
        "ed",
        "for",
        "fore",
        "ge",
        "geond",
        "in",
        "mid",
        "mis",
        "of",
        "ofer",
        "on",
        "or",
        "oþ",
        "sam",
        "tō",
        "þurh",
        "un",
        "under",
        "ūp",
        "ūt",
        "ūþ",
        "wan",
        "wiþ",
        "ymb",
    )
    #: Clusters that may follow a prefix when a vowel follows the cluster.
    PREFIX_ONSETS: Final[frozenset[str]] = frozenset(
        {
            "bl",
            "br",
            "cl",
            "cn",
            "cr",
            "cw",
            "dr",
            "dw",
            "fl",
            "fr",
            "gl",
            "gn",
            "gr",
            "hl",
            "hn",
            "hr",
            "hw",
            "pl",
            "pr",
            "sc",
            "scr",
            "sl",
            "sm",
            "sn",
            "sp",
            "spr",
            "st",
            "str",
            "sw",
            "tr",
            "tw",
            "wl",
            "wr",
            "þr",
            "þw",
        }
    )

    def __init__(self) -> None:
        """Parse the prefix list, longest first."""
        parsed = [Spelling.from_text(prefix) for prefix in self.PREFIXES]
        #: Prefix spellings ordered by letter count, longest first.
        self._prefixes: tuple[Spelling, ...] = tuple(
            sorted(parsed, key=lambda spelling: len(spelling.letters), reverse=True)
        )
        #: Bare prefix spellings, for :meth:`is_prefix`.
        self._prefix_bares: frozenset[str] = frozenset(
            spelling.bare for spelling in parsed
        )

    def starts(self, spelling: Spelling) -> tuple[int, ...]:
        """
        Return word-part start indexes, always beginning with 0.

        Args:
            spelling: Parsed word to split.

        Returns:
            Start index of each word part.

        """
        starts = [0]
        index = 0
        while True:
            matched = self._match_prefix(spelling, index)
            if matched is None:
                return tuple(starts)
            index += matched
            starts.append(index)

    def is_prefix(self, bare: str) -> bool:
        """
        Whether ``bare`` is a known prefix spelling.

        Args:
            bare: Prefix candidate without macrons or dots.

        Returns:
            ``True`` when the bare spelling is in :attr:`PREFIXES`.

        """
        return Spelling.from_text(bare).bare in self._prefix_bares

    def _match_prefix(self, spelling: Spelling, index: int) -> int | None:
        """
        Length of the longest prefix that fits at ``index``, if any.

        Args:
            spelling: Parsed word.
            index: Letter index to try.

        Returns:
            Prefix length in letters, or ``None`` when none fits.

        """
        letters = spelling.letters
        for prefix in self._prefixes:
            length = len(prefix.letters)
            end = index + length
            if end > len(letters):
                continue
            if not _prefix_matches(letters[index:end], prefix.letters):
                continue
            if _onset_ok(letters[end:]):
                return length
        return None


def _prefix_matches(
    word: tuple[SpelledLetter, ...], prefix: tuple[SpelledLetter, ...]
) -> bool:
    """
    Whether ``word`` matches ``prefix`` under the macron rule.

    Args:
        word: Candidate letters.
        prefix: Parsed prefix letters.

    Returns:
        ``True`` when bases match and any macroned prefix vowel is long.

    """
    for word_letter, prefix_letter in zip(word, prefix, strict=True):
        if word_letter.base != prefix_letter.base:
            return False
        if prefix_letter.long and not word_letter.long:
            return False
    return True


def _onset_ok(rest: tuple[SpelledLetter, ...]) -> bool:
    """
    Whether ``rest`` may follow a prefix.

    Args:
        rest: Letters after the candidate prefix.

    Returns:
        ``True`` when ``rest`` starts with a vowel, a consonant plus a
        vowel, or a legal onset plus a vowel.

    """
    if not rest:
        return False
    bases = tuple(letter.base for letter in rest)
    if bases[0] in _VOWELS:
        return True
    if len(bases) > 1 and bases[1] in _VOWELS:
        return True
    return any(
        len(bases) > len(onset)
        and bases[: len(onset)] == tuple(onset)
        and bases[len(onset)] in _VOWELS
        for onset in WordPartSplitter.PREFIX_ONSETS
    )
