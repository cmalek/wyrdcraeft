import json
from pathlib import Path

import pytest

from wyrdcraeft.models.palatalization import Spelling
from wyrdcraeft.services.markup import DEFAULT_MACRON_INDEX_PATH, MacronApplicator
from wyrdcraeft.services.palatalization.lexicon import PalatalizationLexicon
from wyrdcraeft.services.palatalization.palatalizer import Palatalizer
from wyrdcraeft.services.palatalization.snapshot import WiktionarySnapshotFiles

FIXTURES = Path(__file__).parent / "fixtures" / "palatalization"


@pytest.fixture(scope="module")
def palatalizer():
    index = MacronApplicator.load_index(DEFAULT_MACRON_INDEX_PATH)
    lexicon = PalatalizationLexicon.load(
        index_keys=list(index.unique) + list(index.ambiguous)
    )
    return Palatalizer(lexicon)


def test_palatalizer_keeps_case_and_only_adds_dots(palatalizer):
    cases = {
        "ǢGhwā": "ǢĠhwā",
        "GECYNDE": "ĠECYNDE",
        "Giefan": "Ġiefan",
        "CILD": "ĊILD",
        "Cild": "Ċild",
        "cild—cild": "ċild—ċild",
        "middan-geard": "middan-ġeard",
    }
    for source, expected in cases.items():
        assert palatalizer.palatalize(source, settled=True) == expected


def test_palatalizer_keeps_existing_marks_and_nfd_input(palatalizer):
    import unicodedata

    assert palatalizer.palatalize("ĝeard", settled=True) == "ĝeard"
    assert palatalizer.palatalize("ċyning", settled=True) == "ċyning"
    assert palatalizer.palatalize("sċip", settled=True) == "sċip"
    assert palatalizer.palatalize("ġiefan", settled=True) == "ġiefan"
    nfd = unicodedata.normalize("NFD", "sēcan")
    assert (
        unicodedata.normalize("NFC", palatalizer.palatalize(nfd, settled=True))
        == "sēċan"
    )


def test_decide_reports_the_step_that_decided(palatalizer):
    assert palatalizer.decide("cēne", settled=True) == ((False,), "override")
    assert palatalizer.decide("sēcan", settled=True) == ((True,), "word_list")
    assert palatalizer.decide("dæg", settled=True) == ((True,), "rules")
    assert palatalizer.decide("sige", settled=True) == ((True,), "rules")
    assert palatalizer.palatalize("gæst", settled=False) == "gæst"
    assert palatalizer.palatalize("gǣst", settled=False) == "gǣst"


def test_every_snapshot_form_comes_out_as_the_snapshot_has_it(palatalizer):
    wrong = []
    for key, dots in WiktionarySnapshotFiles().read().forms.items():
        word = Spelling.from_text(
            "".join(a + ("\u0304" if long else "") for a, long in key)
        )
        undotted = word.render(tuple(False for _ in dots))
        expected = word.render(dots)
        if palatalizer.palatalize(undotted, settled=True) != expected:
            wrong.append(expected)
    # These snapshot forms are deliberately overridden: Wiktionary carries
    # them hard, but the overrides restore the palatal reading (ċyld, ċyst)
    # or the hard reading (bæċ, ċēne) that the project treats as correct.
    assert sorted(wrong) == ["bæċ", "cyld", "cyst", "ċēne"]


def test_palatal_ce_cy_variant_overrides(palatalizer):
    # Palatal ċe-/ċy- variants that rule 2 cannot decide from spelling and
    # that are not carried by the word list come from overrides.
    assert palatalizer.palatalize("cyld", settled=False) == "ċyld"
    assert palatalizer.palatalize("cyst", settled=False) == "ċyst"
    assert palatalizer.palatalize("cyrrednysse", settled=False) == "ċyrrednysse"
    assert palatalizer.palatalize("cygdan", settled=False) == "ċyġdan"
    # cynn "chin" is a true homograph of cynn "kin"; it stays plain.
    assert palatalizer.palatalize("cynn", settled=False) == "cynn"
    # Hard cy-/ce- words keep plain c.
    assert palatalizer.palatalize("cyning", settled=False) == "cyning"
    assert palatalizer.palatalize("cene", settled=False) == "cene"


def _undotted(text):
    spelling = Spelling.from_text(text)
    return spelling.render(tuple(False for _ in spelling.cg_positions))


def test_wright_fixture_words_all_pass(palatalizer):
    rows = json.loads((FIXTURES / "wright_309_324.json").read_text(encoding="utf-8"))
    assert len(rows) == 258
    failing = []
    for row in rows:
        got = palatalizer.palatalize(_undotted(row["word"]), settled=True)
        if got != row["expected"]:
            failing.append((row["word"], row["expected"], got))
    assert failing == []
