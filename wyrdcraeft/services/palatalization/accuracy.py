"""Score palatalization dots against editor gold in running text."""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from typing import TYPE_CHECKING, Final

from wyrdcraeft.models.palatalization import (
    DotCounts,
    DotPattern,
    PalatalizationSource,
    Spelling,
    TextAccuracy,
)

if TYPE_CHECKING:
    from wyrdcraeft.services.latin.detector import LatinRunDetector
    from wyrdcraeft.services.palatalization.palatalizer import Palatalizer
    from wyrdcraeft.services.palatalization.rules import PalatalizationRules

#: Same lexical-token pattern as markup, kept local so this package
#: does not import ``wyrdcraeft.services.markup``.
LEXICAL_TOKEN_RE: Final[re.Pattern[str]] = re.compile(
    r"(?:[^\W\d_][\u0300-\u036f]*)+"
    r"(?:[-\u2013\u2014](?:[^\W\d_][\u0300-\u036f]*)+)*",
    re.UNICODE,
)
#: Hyphen, en dash and em dash that split a token into segments.
_DASH_SPLIT_RE: Final[re.Pattern[str]] = re.compile(r"[-\u2013\u2014]")
#: Combining dot above, stripped from gold ``c``/``g`` before deciding.
_DOT_ABOVE: Final[str] = "\u0307"
#: Base letters whose palatal dots are removed from the scorer input.
_CG_BASES: Final[frozenset[str]] = frozenset({"c", "g"})


class PalatalizationAccuracy:
    """
    Score palatal dots in running text against the editor's gold marks.

    Each dash segment of a lexical token that the Latin detector does not
    skip, and that contains ``c`` or ``g``, is scored with settled matching.

    Args:
        palatalizer: Full pipeline used for ``decide``.
        rules: Rule set used for the rules-alone score.
        latin_detector: Optional Latin-run detector; ``None`` skips nothing.

    """

    def __init__(
        self,
        palatalizer: Palatalizer,
        rules: PalatalizationRules,
        latin_detector: LatinRunDetector | None = None,
    ) -> None:
        """
        Bind the pipeline, rules and optional Latin detector.

        Args:
            palatalizer: Full pipeline used for ``decide``.
            rules: Rule set used for the rules-alone score.
            latin_detector: Optional Latin-run detector; ``None`` skips nothing.

        """
        #: Full pipeline used for ``decide``.
        self._palatalizer = palatalizer
        #: Rule set used for the rules-alone score.
        self._rules = rules
        #: Latin-run detector; ``None`` leaves every token eligible.
        self._latin_detector = latin_detector

    def score(self, text: str, *, title: str) -> TextAccuracy:
        """
        Score ``text`` and return per-text accuracy counts.

        Args:
            text: Gold text with editor dots and settled vowel length.

        Keyword Args:
            title: Title stored on the result.

        Returns:
            Word, pipeline, rule, dot and Latin-skip counts for ``title``.

        """
        accum = _ScoreAccum(title)
        for line in text.splitlines():
            self._score_line(line, accum)
        return accum.freeze()

    def _score_line(self, line: str, accum: _ScoreAccum) -> None:
        """
        Score every eligible dash segment on ``line``.

        Args:
            line: One line of gold text.
            accum: Running counts for the current text.

        """
        matches = list(LEXICAL_TOKEN_RE.finditer(line))
        skipped = self._skipped_indexes(line, matches)
        for index, match in enumerate(matches):
            if index in skipped:
                accum.latin_skipped += 1
                continue
            for segment in _DASH_SPLIT_RE.split(match.group(0)):
                if segment:
                    self._score_segment(segment, accum)

    def _skipped_indexes(
        self, line: str, matches: list[re.Match[str]]
    ) -> frozenset[int]:
        """
        Indexes of ``matches`` that belong to a Latin run.

        Args:
            line: Source line that the matches index into.
            matches: Lexical-token matches from ``LEXICAL_TOKEN_RE``.

        Returns:
            Indexes into ``matches`` that should stay unmarked.

        """
        if self._latin_detector is None:
            return frozenset()
        return self._latin_detector.skipped_indexes(
            line, [match.span() for match in matches]
        )

    def _score_segment(self, segment: str, accum: _ScoreAccum) -> None:
        """
        Score one dash-free gold segment when it contains ``c`` or ``g``.

        Args:
            segment: Dash-free gold spelling.
            accum: Running counts for the current text.

        """
        gold_spelling = Spelling.from_text(segment)
        if not gold_spelling.cg_positions:
            return
        gold = gold_spelling.dots
        undotted = _without_cg_dots(segment)
        input_spelling = Spelling.from_text(undotted)
        pipeline, source = self._palatalizer.decide(undotted, settled=True)
        rules = self._rules.dots(input_spelling)
        accum.words += 1
        accum.rules_correct += rules == gold
        accum.pipeline_correct += pipeline == gold
        _count_letters(gold_spelling, gold, pipeline, accum)
        if pipeline != gold:
            self._record_miss(
                (gold_spelling, input_spelling),
                (gold, pipeline),
                source,
                accum,
            )

    def _record_miss(
        self,
        spellings: tuple[Spelling, Spelling],
        patterns: tuple[DotPattern, DotPattern],
        source: PalatalizationSource,
        accum: _ScoreAccum,
    ) -> None:
        """
        Record one pipeline miss by source, rule and rendered forms.

        Args:
            spellings: Parsed gold segment and undotted input segment.
            patterns: Gold dotted flags and pipeline dotted flags.
            source: Pipeline step that decided the segment.
            accum: Running counts for the current text.

        """
        gold_spelling, input_spelling = spellings
        gold, pipeline = patterns
        accum.errors_by_source[source] += 1
        expected = gold_spelling.render(gold)
        got = input_spelling.render(pipeline)
        accum.misses[(expected, got, source)] += 1
        if source != "rules":
            return
        decisions = self._rules.decide(input_spelling)
        for decision, gold_dot, got_dot in zip(decisions, gold, pipeline, strict=True):
            if gold_dot != got_dot:
                accum.errors_by_rule[decision.rule] += 1


class _ScoreAccum:
    """
    Mutable counts collected while scoring one text.

    Args:
        title: Title stored on the frozen result.

    """

    def __init__(self, title: str) -> None:
        """
        Start empty counts for ``title``.

        Args:
            title: Title stored on the frozen result.

        """
        #: Title used in reports.
        self.title = title
        #: Dash segments with ``c`` or ``g`` that were scored.
        self.words = 0
        #: Scored segments whose rule dots match gold.
        self.rules_correct = 0
        #: Scored segments whose pipeline dots match gold.
        self.pipeline_correct = 0
        #: Per-letter counts for ``c``.
        self.c = DotCounts()
        #: Per-letter counts for ``g``.
        self.g = DotCounts()
        #: Pipeline misses grouped by deciding source.
        self.errors_by_source: Counter[str] = Counter()
        #: Wrong letters on rule-sourced misses, grouped by rule id.
        self.errors_by_rule: Counter[str] = Counter()
        #: Pipeline misses as ``(expected, got, source)``.
        self.misses: Counter[tuple[str, str, str]] = Counter()
        #: Lexical tokens the Latin-run detector skipped.
        self.latin_skipped = 0

    def freeze(self) -> TextAccuracy:
        """
        Return an immutable snapshot of the collected counts.

        Returns:
            Accuracy counts for :attr:`title`.

        """
        return TextAccuracy(
            title=self.title,
            words=self.words,
            rules_correct=self.rules_correct,
            pipeline_correct=self.pipeline_correct,
            c=self.c,
            g=self.g,
            errors_by_source=self.errors_by_source,
            errors_by_rule=self.errors_by_rule,
            misses=self.misses,
            latin_skipped=self.latin_skipped,
        )


def _without_cg_dots(segment: str) -> str:
    """
    Return ``segment`` with U+0307 removed from ``c`` and ``g`` only.

    Args:
        segment: Gold spelling that may already carry palatal dots.

    Returns:
        The spelling with palatal dots stripped from ``c``/``g``.

    """
    pieces: list[str] = []
    base = ""
    for char in unicodedata.normalize("NFD", segment):
        if unicodedata.combining(char):
            if char == _DOT_ABOVE and base.lower() in _CG_BASES:
                continue
            pieces.append(char)
            continue
        base = char
        pieces.append(char)
    return unicodedata.normalize("NFC", "".join(pieces))


def _count_letters(
    spelling: Spelling,
    gold: DotPattern,
    pipeline: DotPattern,
    accum: _ScoreAccum,
) -> None:
    """
    Add per-letter true/false positives and false negatives.

    Args:
        spelling: Parsed gold segment.
        gold: Gold dotted flags.
        pipeline: Pipeline dotted flags.
        accum: Running counts for the current text.

    """
    for position, gold_dot, got_dot in zip(
        spelling.cg_positions, gold, pipeline, strict=True
    ):
        counts = accum.c if spelling.letters[position].base == "c" else accum.g
        if gold_dot and got_dot:
            counts.true_positive += 1
        elif got_dot:
            counts.false_positive += 1
        elif gold_dot:
            counts.false_negative += 1
