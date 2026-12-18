import re

from wyrdcraeft.services.latin.detector import LatinRunDetector
from wyrdcraeft.services.latin.forms import LatinFormList
from wyrdcraeft.services.latin.known_old_english import KnownOldEnglishForms

TOKEN = re.compile(r"(?:[^\W\d_][\u0300-\u036f]*)+")
LATIN = {
    "in",
    "nomine",
    "domini",
    "gloria",
    "deo",
    "patri",
    "excelsis",
    "oratores",
    "fennas",
    "moras",
    "iustitia",
    "et",
    "equitas",
    "sermo",
    "lupi",
    "ad",
    "anglos",
}
KNOWN_OE = {
    "in",
    "he",
    "to",
    "him",
    "ond",
    "is",
    "god",
    "wæron",
    "lærde",
    "ælce",
    "dæge",
}


class NoForms:
    def has_form_key(self, key):  # noqa: ARG002
        return False


def _detector():
    known = KnownOldEnglishForms(frozenset(KNOWN_OE), NoForms())
    return LatinRunDetector(LatinFormList(frozenset(LATIN)), known)


def skipped(line):
    spans = [m.span() for m in TOKEN.finditer(line)]
    words = [line[a:b] for a, b in spans]
    return [words[i] for i in sorted(_detector().skipped_indexes(line, spans))]


def test_classify():
    d = _detector()
    assert d.classify("cwæð") == "oe_certain"
    assert d.classify("ǣr") == "oe_certain"
    assert d.classify("wäs") == "oe_certain"
    assert d.classify("ċild") == "oe_certain"
    assert d.classify("a") == "neutral"
    assert d.classify("him") == "known_oe"
    assert d.classify("domini") == "latin"
    assert d.classify("blah") == "neutral"


def test_latin_sentence_without_oe_certain_token_is_skipped_whole():
    assert skipped("In nomine domini") == ["In", "nomine", "domini"]
    assert skipped("Sermo Lupi ad Anglos") == ["Sermo", "Lupi", "ad", "Anglos"]


def test_single_latin_word_in_old_english_is_marked():
    assert skipped("Þā cwæð he oratores to him") == []


def test_neutral_and_latin_known_tokens_between_latin_join_the_run():
    assert skipped("Þæt cwæð gloria a deo patri") == ["gloria", "a", "deo", "patri"]
    assert skipped("Þæt cwæð gloria in excelsis") == ["gloria", "in", "excelsis"]


def test_known_old_english_word_that_is_not_latin_breaks_a_run():
    assert skipped("Þǣr wæron fennas ond moras") == []


def test_sentences_split_at_punctuation():
    assert skipped("Þæt is god. Gloria patri") == ["Gloria", "patri"]


def test_parentheses_start_a_new_sentence():
    assert skipped("Hē lærde(iustitia et equitas)ælce dæge") == [
        "iustitia",
        "et",
        "equitas",
    ]


def test_repo_old_english_fixtures_skip_nothing():
    from pathlib import Path

    from wyrdcraeft.services.markup import (
        DEFAULT_MACRON_INDEX_PATH,
        LEXICAL_TOKEN_RE,
        MacronApplicator,
    )

    fixtures = Path(__file__).parent / "fixtures"
    keys = set(
        (fixtures / "latin" / "known_form_keys.txt").read_text(encoding="utf-8").split()
    )

    class FixtureForms:
        def has_form_key(self, key):
            return key in keys

    index = MacronApplicator.load_index(DEFAULT_MACRON_INDEX_PATH)
    known = KnownOldEnglishForms(
        frozenset(index.unique) | frozenset(index.ambiguous), FixtureForms()
    )
    detector = LatinRunDetector(LatinFormList.load(), known)
    for name in [
        "beowulf.txt",
        "seafarer.txt",
        "caedmon.txt",
        "alfred-gregory-pastoral-care.txt",
    ]:
        for line in (fixtures / name).read_text(encoding="utf-8").splitlines():
            spans = [m.span() for m in LEXICAL_TOKEN_RE.finditer(line)]
            assert detector.skipped_indexes(line, spans) == frozenset(), (name, line)
