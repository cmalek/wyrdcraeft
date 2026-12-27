import pytest

from wyrdcraeft.models.palatalization import Spelling
from wyrdcraeft.services.markup import DEFAULT_MACRON_INDEX_PATH, MacronApplicator
from wyrdcraeft.services.palatalization.accuracy import PalatalizationAccuracy
from wyrdcraeft.services.palatalization.lexicon import PalatalizationLexicon
from wyrdcraeft.services.palatalization.palatalizer import Palatalizer
from wyrdcraeft.services.palatalization.rules import PalatalizationRules


class _SkipFirstToken:
    """Stub Latin detector that skips the first token of every line."""

    def skipped_indexes(self, _line, _spans):
        return frozenset({0})


@pytest.fixture(scope="module")
def lexicon():
    index = MacronApplicator.load_index(DEFAULT_MACRON_INDEX_PATH)
    return PalatalizationLexicon.load(
        index_keys=list(index.unique) + list(index.ambiguous)
    )


@pytest.fixture
def scorer(lexicon):
    return PalatalizationAccuracy(Palatalizer(lexicon), PalatalizationRules())


@pytest.fixture
def skipping_scorer(lexicon):
    return PalatalizationAccuracy(
        Palatalizer(lexicon), PalatalizationRules(), _SkipFirstToken()
    )


def test_score_counts_words_dots_and_sources(scorer):
    result = scorer.score("sēċan ċēne, dæġ.", title="t")
    assert (result.words, result.pipeline_correct, result.rules_correct) == (3, 2, 1)
    assert (
        result.c.true_positive,
        result.c.false_negative,
        result.c.false_positive,
    ) == (1, 1, 0)
    assert result.c.recall == 0.5 and result.g.precision == 1.0  # noqa: PT018
    assert result.errors_by_source == {"override": 1}
    assert result.misses == {("ċēne", "cēne", "override"): 1}


def test_lines_report_every_scored_segment(scorer):
    first, second = scorer.lines("sēċan ċēne, dæġ.\nand")
    assert (first.skips.line_no, second.skips.line_no) == (1, 2)
    assert [(s.token_index, s.segment) for s in first.segments] == [
        (0, "sēċan"),
        (1, "ċēne"),
        (2, "dæġ"),
    ]
    assert first.segments[1].source == "override"
    assert first.segments[1].gold == (True,)
    assert first.segments[1].pipeline == (False,)
    assert second.segments == ()


def test_skips_report_every_line_without_a_detector(scorer):
    first, blank = scorer.skips("dæġ ċēne\n\n")
    assert (first.line_no, first.line, first.spans) == (
        1,
        "dæġ ċēne",
        ((0, 3), (4, 8)),
    )
    assert (blank.line_no, blank.spans, blank.skipped) == (2, (), frozenset())


def test_skipped_tokens_keep_their_index_and_hyphens_split(skipping_scorer):
    (line,) = skipping_scorer.lines("dæġ ge-ċēne")
    assert line.skips.skipped == frozenset({0})
    assert [(s.token_index, s.segment) for s in line.segments] == [
        (1, "ge"),
        (1, "ċēne"),
    ]
    assert line.segments[1].rules == PalatalizationRules().dots(
        Spelling.from_text("cēne")
    )
    assert skipping_scorer.score("dæġ ge-ċēne", title="t").latin_skipped == 1
