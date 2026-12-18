from wyrdcraeft.models.palatalization import Spelling, WiktionarySnapshot
from wyrdcraeft.services.palatalization.compounds import CompoundSplitter
from wyrdcraeft.services.palatalization.lexicon import PalatalizationLexicon
from wyrdcraeft.services.palatalization.rules import PalatalizationRules


def _forms(*words):
    return {Spelling.from_text(w).key: Spelling.from_text(w).dots for w in words}


def _lexicon(snapshot=(), known=(), word_list=(), overrides=(), index_keys=()):
    snap = WiktionarySnapshot(
        forms=_forms(*snapshot),
        known_words=frozenset(known),
        spellings=len(snapshot),
        conflicting=0,
        retrieved="2026-12-17",
    )
    return PalatalizationLexicon(
        snap, _forms(*word_list), _forms(*overrides), index_keys
    )


def test_settled_segments_match_exactly():
    lex = _lexicon(snapshot=["sīge"], word_list=["sīge"])
    assert lex.match(Spelling.from_text("sige"), settled=True) is None
    assert lex.match(Spelling.from_text("sīge"), settled=True) == (
        (False,),
        "word_list",
    )


def test_unsettled_bare_match_needs_agreement_over_snapshot_and_overrides():
    lex = _lexicon(snapshot=["ġæst", "sēċan"], overrides=["gǣst"])
    assert lex.match(Spelling.from_text("gæst"), settled=False) is None
    assert lex.match(Spelling.from_text("gǣst"), settled=False) == (
        (False,),
        "override",
    )
    assert lex.match(Spelling.from_text("secan"), settled=False) == (
        (True,),
        "snapshot",
    )
    assert lex.match(Spelling.from_text("gæst"), settled=True) is None


def test_compound_split_uses_snapshot_final_element():
    lex = _lexicon(snapshot=["ġeard"], known=["middan"])
    split = CompoundSplitter(lex, PalatalizationRules())
    assert split.dots(Spelling.from_text("middangeard")) == (True,)
    lex = _lexicon(snapshot=["ċeaster", "ġerēfa"], known=["hūs", "wīc", "lēod"])
    split = CompoundSplitter(lex, PalatalizationRules())
    assert split.dots(Spelling.from_text("lēodceaster")) == (True,)
    assert split.dots(Spelling.from_text("hūsceaster")) == (False,)
    assert split.dots(Spelling.from_text("wīcgerēfa")) == (False, False)


def test_compound_split_exclusions_and_first_element_sources():
    lex = _lexicon(
        snapshot=["licuma", "ċende"], known=["fōr", "þen"], word_list=["dæġ"]
    )
    split = CompoundSplitter(lex, PalatalizationRules())
    assert split.dots(Spelling.from_text("fōrlicuma")) is None
    assert split.dots(Spelling.from_text("þencende")) is None


def test_packaged_compound_examples():
    from wyrdcraeft.services.palatalization.snapshot import WiktionarySnapshotFiles

    lex = PalatalizationLexicon(WiktionarySnapshotFiles().read(), {}, {}, ())
    split = CompoundSplitter(lex, PalatalizationRules())
    for expected in ["bēoċeorl", "ūhtċearu"]:
        plain = Spelling.from_text(expected)
        assert plain.render(split.dots(plain)) == expected
