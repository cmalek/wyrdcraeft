from __future__ import annotations

import re
from typing import TYPE_CHECKING

from ..text_utils import OENormalizer

if TYPE_CHECKING:
    from collections.abc import Callable

    from ..session import WordPool


def _wright_rule_425(stem: str) -> str:
    """
    Resolve the Wright 425 adjective paradigm using vowel-sensitive matching.

    Args:
        stem: Adjective stem.

    Returns:
        ``glæd`` for a stem with ``æ`` or ``ea``, otherwise ``til``.

    """
    return "glæd" if re.search(r"[\u00E6\u00C6]|ea", stem) else "til"


#: Ordered, parity-preserving Wright token rules for adjective paradigms.
ADJ_WRIGHT_RULES: tuple[tuple[str, str | Callable[[str], str]], ...] = (
    ("425", _wright_rule_425),
    ("426", "blind"),
    ("428", "héah"),
    ("430", "manig"),
    ("431", "hálig"),
    ("434", "wilde"),
    ("436", "gearu"),
    ("437", "blind"),
)


def _assign_by_wright(word_stem: str, wright: str) -> str | None:
    """
    Apply ordered Wright-token rules and return the first matching paradigm.

    Args:
        word_stem: Adjective stem.
        wright: Wright paragraph references of the word.

    Returns:
        The paradigm of the first matching rule, or None.

    """
    for token, resolver in ADJ_WRIGHT_RULES:
        if token not in wright:
            continue
        if callable(resolver):
            return resolver(word_stem)
        return resolver
    return None


def set_adj_paradigm(word_pool: WordPool) -> None:  # noqa: PLR0912
    """
    Set the adjective paradigm.

    Side Effects:
        Sets each word's paradigm and the pool's adjective list.

    Args:
        word_pool: Words to assign paradigms to.

    """
    # Perl ``set_adj_paradigm`` iterates over the full word list and returns it.
    # Keep a dedicated mutable pool (separate list, same objects) for
    # ``generate_adjforms`` so verb-generated participles can be appended there.
    adjectives = word_pool.words
    word_pool.adjectives = list(adjectives)

    for word in adjectives:
        word.adj_paradigm = []
        if "feald" in word.stem:
            word.numeral = 0

        matched = _assign_by_wright(word.stem, word.wright)
        if matched is not None:
            word.adj_paradigm.append(matched)

        if "\u00fe" + "weorh" in word.stem:  # þweorh
            word.adj_paradigm = ["\u00fe" + "weorh"]

    stem_to_paradigm: dict[str, str] = {}
    for word in adjectives:
        if word.adj_paradigm:
            stem_to_paradigm.setdefault(word.stem, word.adj_paradigm[0])

    for word in adjectives:
        if word.adj_paradigm:
            continue
        matched_paradigm = stem_to_paradigm.get(word.stem)
        if matched_paradigm is not None:
            word.adj_paradigm = [matched_paradigm]

    # Heuristics
    for word in adjectives:
        if not word.adj_paradigm:
            if re.search(r"(sum|lic|l\u00EDc|isc|ig)$", word.stem):
                word.adj_paradigm.append("til")
            elif re.search(r"(cund|feald|f\u00E6st|l\u00E9as|full|iht)$", word.stem):
                word.adj_paradigm.append("blind")
            elif re.search(r"(ihte|b\u01FDre|ede|wende)$", word.stem):
                word.adj_paradigm.append("wilde")
            elif word.syllables < 2:  # noqa: PLR2004
                if not OENormalizer.stem_length(word.stem):
                    if re.search(r"[\u00E6\u00C6]|ea", word.stem):
                        word.adj_paradigm.append("gl\u00e6d")
                    else:
                        word.adj_paradigm.append("til")
                elif re.search(f"{OENormalizer.VOWEL}h$", word.stem):
                    word.adj_paradigm.append("h\u00e9ah")
                elif re.search(f"{OENormalizer.CONSONANT}h$", word.stem):
                    word.adj_paradigm.append("\u00fe" + "weorh")
                else:
                    word.adj_paradigm.append("blind")
            elif word.stem.endswith(("u", "o")):
                word.adj_paradigm.append("gearu")
            elif word.stem.endswith("e"):
                word.adj_paradigm.append("wilde")
            elif OENormalizer.stem_length(word.stem):
                word.adj_paradigm.append("h\u00e1lig")
            else:
                word.adj_paradigm.append("manig")
