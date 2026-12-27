"""Score palatalization dots against editor gold in running text."""

from __future__ import annotations

import unicodedata
from collections import Counter
from typing import TYPE_CHECKING, Final

from wyrdcraeft.models.palatalization import (
    DotCounts,
    DotPattern,
    LineSkips,
    ScoredLine,
    ScoredSegment,
    Spelling,
    TextAccuracy,
)
from wyrdcraeft.services.palatalization.tokens import (
    LEXICAL_TOKEN_RE,
    split_segments,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from wyrdcraeft.services.latin.detector import LatinRunDetector
    from wyrdcraeft.services.palatalization.palatalizer import Palatalizer
    from wyrdcraeft.services.palatalization.rules import PalatalizationRules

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
        for line in self.lines(text):
            accum.latin_skipped += len(line.skips.skipped)
            for segment in line.segments:
                self._count_segment(segment, accum)
        return accum.freeze()

    def skips(self, text: str) -> Iterator[LineSkips]:
        """
        Tokenize each line of ``text`` and mark its Latin-run tokens.

        Args:
            text: Text to split with ``str.splitlines``.

        Yields:
            One record per line, in order. ``skipped`` is empty when there is
            no Latin detector.

        """
        for line_no, line in enumerate(text.splitlines(), start=1):
            spans = tuple(match.span() for match in LEXICAL_TOKEN_RE.finditer(line))
            skipped = (
                frozenset()
                if self._latin_detector is None
                else self._latin_detector.skipped_indexes(line, list(spans))
            )
            yield LineSkips(line_no, line, spans, skipped)

    def lines(self, text: str) -> Iterator[ScoredLine]:
        """
        Score each line of ``text`` segment by segment.

        Args:
            text: Gold text with editor dots and settled vowel length.

        Yields:
            One record per line with the ``c``/``g`` segments of the tokens
            that are not skipped.

        """
        for skips in self.skips(text):
            segments = [
                self._score_segment(index, segment)
                for index, (start, stop) in enumerate(skips.spans)
                if index not in skips.skipped
                for segment in split_segments(skips.line[start:stop])
            ]
            yield ScoredLine(skips, tuple(filter(None, segments)))

    def _score_segment(self, token_index: int, segment: str) -> ScoredSegment | None:
        """
        Decide one dash-free gold segment when it contains ``c`` or ``g``.

        Args:
            token_index: Index of the containing token on its line.
            segment: Dash-free gold spelling.

        Returns:
            The scored segment, or ``None`` when it has no ``c`` or ``g``.

        """
        gold_spelling = Spelling.from_text(segment)
        if not gold_spelling.cg_positions:
            return None
        undotted = _without_cg_dots(segment)
        pipeline, source = self._palatalizer.decide(undotted, settled=True)
        return ScoredSegment(
            token_index=token_index,
            segment=segment,
            gold=gold_spelling.dots,
            pipeline=pipeline,
            source=source,
            rules=self._rules.dots(Spelling.from_text(undotted)),
        )

    def _count_segment(self, segment: ScoredSegment, accum: _ScoreAccum) -> None:
        """
        Add one scored segment to the running counts.

        Args:
            segment: Scored segment.
            accum: Running counts for the current text.

        """
        gold_spelling = Spelling.from_text(segment.segment)
        accum.words += 1
        accum.rules_correct += segment.rules == segment.gold
        accum.pipeline_correct += segment.pipeline == segment.gold
        _count_letters(gold_spelling, segment.gold, segment.pipeline, accum)
        if segment.pipeline != segment.gold:
            self._record_miss(segment, gold_spelling, accum)

    def _record_miss(
        self,
        segment: ScoredSegment,
        gold_spelling: Spelling,
        accum: _ScoreAccum,
    ) -> None:
        """
        Record one pipeline miss by source, rule and rendered forms.

        Args:
            segment: Scored segment whose pipeline dots differ from gold.
            gold_spelling: Parsed gold segment.
            accum: Running counts for the current text.

        """
        input_spelling = Spelling.from_text(_without_cg_dots(segment.segment))
        source = segment.source
        accum.errors_by_source[source] += 1
        expected = gold_spelling.render(segment.gold)
        got = input_spelling.render(segment.pipeline)
        accum.misses[(expected, got, source)] += 1
        if source != "rules":
            return
        decisions = self._rules.decide(input_spelling)
        for decision, gold_dot, got_dot in zip(
            decisions, segment.gold, segment.pipeline, strict=True
        ):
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
