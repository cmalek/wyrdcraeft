from wyrdcraeft.models.palatalization import Spelling
from wyrdcraeft.services.palatalization.word_parts import WordPartSplitter


def test_spelling_folds_letters_and_marks():
    s = Spelling.from_text("Ðǣġ")
    assert s.key == (("þ", False), ("æ", True), ("g", False))
    assert s.bare == "þæg"
    assert s.dots == (True,)
    assert Spelling.from_text("cêne").key == Spelling.from_text("cēne").key
    assert Spelling.from_text("céne").key == Spelling.from_text("cēne").key
    assert Spelling.from_text("ęge").bare == "ege"
    assert not Spelling.from_text("sige").has_macron


def test_spelling_clears_sc_and_cg_dots():
    assert Spelling.from_text("sċip").dots == (False,)
    assert Spelling.from_text("hryċġ").dots == (False, False)


def test_spelling_marks_and_render():
    assert Spelling.from_text("ĝeard").letters[0].marked
    s = Spelling.from_text("sēcan")
    assert s.render((True,)) == "sēċan"
    again = Spelling.from_text(s.render((True,)))
    assert again.key == s.key
    assert again.dots == (True,)


def test_word_part_starts():
    split = WordPartSplitter()
    cases = {
        "ungelīc": (0, 2, 4),
        "forebēodan": (0, 4, 6),
        "forgiefan": (0, 3),
        "agen": (0,),
        "āgen": (0, 1),
        "ætgædere": (0, 2),
        "onstellan": (0, 2),
        "andswaru": (0, 3),
        "unwlite": (0, 2),
        "oncnāwan": (0, 2),
        "ofst": (0,),
    }
    for word, starts in cases.items():
        assert split.starts(Spelling.from_text(word)) == starts, word
    assert split.is_prefix("ge")
    assert not split.is_prefix("middan")
