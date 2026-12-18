from wyrdcraeft.services.markup import DEFAULT_MACRON_INDEX_PATH, MacronApplicator
from wyrdcraeft.services.palatalization.accuracy import PalatalizationAccuracy
from wyrdcraeft.services.palatalization.lexicon import PalatalizationLexicon
from wyrdcraeft.services.palatalization.palatalizer import Palatalizer
from wyrdcraeft.services.palatalization.rules import PalatalizationRules


def test_score_counts_words_dots_and_sources():
    index = MacronApplicator.load_index(DEFAULT_MACRON_INDEX_PATH)
    lexicon = PalatalizationLexicon.load(
        index_keys=list(index.unique) + list(index.ambiguous)
    )
    scorer = PalatalizationAccuracy(Palatalizer(lexicon), PalatalizationRules())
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
