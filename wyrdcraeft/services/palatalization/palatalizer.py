"""Palatalizer facade: lexicon match, compound split, then rules."""

from __future__ import annotations

import re
import unicodedata
from typing import TYPE_CHECKING, Final

from wyrdcraeft.models.palatalization import (
    DotPattern,
    PalatalizationSource,
    Spelling,
)
from wyrdcraeft.services.palatalization.compounds import CompoundSplitter
from wyrdcraeft.services.palatalization.rules import PalatalizationRules

if TYPE_CHECKING:
    from wyrdcraeft.services.palatalization.lexicon import PalatalizationLexicon

#: Letter-plus-combining-mark clusters of a source segment.
_CLUSTER_RE: Final[re.Pattern[str]] = re.compile(r"[^\W\d_][\u0300-\u036f]*")
#: Hyphen, en dash and em dash, kept when a token is split.
_DASH_SPLIT_RE: Final[re.Pattern[str]] = re.compile(r"([-\u2013\u2014])")
#: Combining dot above, the palatalization mark.
_DOT_ABOVE: Final[str] = "\u0307"
#: Dash characters that separate palatalizer segments.
_DASHES: Final[frozenset[str]] = frozenset({"-", "\u2013", "\u2014"})


class Palatalizer:
    """
    Decide and write palatal dots for one lexical token.

    ``decide`` runs the ADR 0029 order: lexicon match, then compound
    split, then the rules. ``palatalize`` applies those dots to the
    source clusters and never changes letters, case or existing marks.

    Args:
        lexicon: Lexicon used for override, word-list and snapshot lookup.
        rules: Palatalization rules, or ``None`` for a default rule set.

    """

    def __init__(
        self,
        lexicon: PalatalizationLexicon,
        rules: PalatalizationRules | None = None,
    ) -> None:
        """
        Bind the lexicon, rules and compound splitter.

        Args:
            lexicon: Lexicon used for override, word-list and snapshot lookup.
            rules: Palatalization rules, or a default :class:`PalatalizationRules`.

        """
        #: Lexicon used for override, word-list and snapshot lookup.
        self._lexicon = lexicon
        #: Palatalization rules used when lookup and compounds do not decide.
        self._rules = rules if rules is not None else PalatalizationRules()
        #: Compound splitter used after a lexicon miss.
        self._compounds = CompoundSplitter(lexicon, self._rules)

    def palatalize(self, token: str, *, settled: bool) -> str:
        """
        Add palatal dots to ``token``, keeping dashes and source letters.

        Args:
            token: Lexical token, possibly hyphenated.

        Keyword Args:
            settled: Whether the token is settled.

        Returns:
            The token with palatal dots added.

        """
        pieces: list[str] = []
        for part in _DASH_SPLIT_RE.split(token):
            if part in _DASHES or not part:
                pieces.append(part)
                continue
            pieces.append(self._palatalize_segment(part, settled=settled))
        return "".join(pieces)

    def decide(
        self, segment: str, *, settled: bool
    ) -> tuple[DotPattern, PalatalizationSource]:
        """
        Return the palatal-dot pattern and the step that decided it.

        Args:
            segment: Dash-free spelling to classify.

        Keyword Args:
            settled: Whether the token is settled.

        Returns:
            Dots for each ``c``/``g`` and the deciding source.

        """
        spelling = Spelling.from_text(segment)
        matched = self._lexicon.match(spelling, settled=settled)
        if matched is not None:
            return matched
        compound = self._compounds.dots(spelling)
        if compound is not None:
            return compound, "compound"
        return self._rules.dots(spelling), "rules"

    def _palatalize_segment(self, segment: str, *, settled: bool) -> str:
        """
        Apply decided dots to one dash-free source segment.

        Args:
            segment: Dash-free source spelling.

        Keyword Args:
            settled: Whether the token is settled.

        Returns:
            The segment with palatal dots added.

        """
        dots, _source = self.decide(segment, settled=settled)
        spelling = Spelling.from_text(segment)
        return _graft_dots(segment, spelling, dots)


def _graft_dots(segment: str, spelling: Spelling, dots: DotPattern) -> str:
    """
    Append a palatal dot to unmarked source ``c``/``g`` clusters.

    Args:
        segment: Source spelling whose clusters keep case and marks.
        spelling: Parsed form of ``segment``.
        dots: One flag per ``c``/``g``.

    Returns:
        The segment with dots added to unmarked clusters.

    """
    clusters = list(_CLUSTER_RE.finditer(segment))
    flags = dict(zip(spelling.cg_positions, dots, strict=True))
    pieces: list[str] = []
    last = 0
    for index, match in enumerate(clusters):
        pieces.append(segment[last : match.start()])
        cluster = match.group(0)
        letter = spelling.letters[index]
        if flags.get(index) and not letter.marked:
            cluster = unicodedata.normalize("NFC", cluster + _DOT_ABOVE)
        pieces.append(cluster)
        last = match.end()
    pieces.append(segment[last:])
    return "".join(pieces)
