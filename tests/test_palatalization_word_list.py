import pytest

from wyrdcraeft.services.markup import DEFAULT_MACRON_INDEX_PATH, MacronApplicator
from wyrdcraeft.services.palatalization.lexicon import PalatalizationLexicon
from wyrdcraeft.services.palatalization.rules import PalatalizationRules
from wyrdcraeft.services.palatalization.snapshot import (
    DEFAULT_PALATALIZATION_DIR,
    WiktionarySnapshotFiles,
)
from wyrdcraeft.services.palatalization.word_list import PalatalizationWordListGenerator


@pytest.fixture(scope="module")
def generator():
    index = MacronApplicator.load_index(DEFAULT_MACRON_INDEX_PATH)
    keys = list(index.unique) + list(index.ambiguous)
    return PalatalizationWordListGenerator(
        WiktionarySnapshotFiles().read(), PalatalizationRules(), keys
    )


def test_word_list_is_fresh(generator):
    packaged = PalatalizationLexicon.read_forms(
        DEFAULT_PALATALIZATION_DIR / "word_list.txt"
    )
    assert generator.generate() == packaged
    assert len(packaged) == 5352


def test_snapshot_scoreboard(generator):
    rules_alone, with_compounds = generator.score()
    print(f"rules alone {rules_alone:.2%}, with compound split {with_compounds:.2%}")
    assert rules_alone >= 45508 / 52960
    assert with_compounds >= 0.8989
