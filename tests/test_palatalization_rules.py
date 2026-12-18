import pytest

from wyrdcraeft.models.palatalization import Spelling
from wyrdcraeft.services.palatalization.rules import PalatalizationRules

#: ADR 0029 rule examples, written as the rules must produce them.
RULE_EXAMPLES = [
    "ġiefan",
    "ġeard",
    "ġeong",
    "ġyldan",
    "ġyft",
    "gēs",
    "gǣten",
    "gærsum",
    "gōd",
    "glæd",
    "ġe",
    "strenġ",
    "enġel",
    "singan",
    "þing",
    "cyning",
    "cyng",
    "fēng",
    "mōdġeþanc",
    "gūþġewǣde",
    "dæġ",
    "hāliġ",
    "weġ",
    "dæġes",
    "stīġ",
    "stiġen",
    "līġes",
    "byrġe",
    "fylġe",
    "herġe",
    "dagas",
    "swīgian",
    "stīgan",
    "belgan",
    "mearg",
    "plōg",
    "dogga",
    "fisc",
    "licgan",
    "wicg",
    "ċild",
    "ċīese",
    "ċierran",
    "ċeaster",
    "ċēap",
    "beċeorfan",
    "cēne",
    "cempa",
    "cwic",
    "benċ",
    "benċe",
    "drynċ",
    "drincan",
    "þanc",
    "swincen",
    "hwylcne",
    "rīcne",
    "līcnes",
    "rīcsian",
    "macian",
    "lōcian",
    "wīciġe",
    "līċ",
    "ġelīċe",
    "eġeslīċan",
    "orsorglīċo",
    "rīċe",
    "sēċe",
    "tǣċe",
    "myċel",
    "bryċe",
    "wyrċe",
    "ċiriċe",
    "wiċċe",
    "reċċan",
    "wiċċan",
    "dīċ",
    "ǣlċ",
    "blæc",
    "mec",
    "sprecan",
    "wicu",
    "folc",
    "weorc",
]


@pytest.mark.parametrize("expected", RULE_EXAMPLES)
def test_rules_reproduce_adr_examples(expected):
    plain = Spelling.from_text(expected)
    assert plain.render(PalatalizationRules().dots(plain)) == expected


def test_rules_name_the_deciding_rule():
    rules = PalatalizationRules()
    assert [d.rule for d in rules.decide(Spelling.from_text("dagas"))] == ["g6"]
    assert [d.rule for d in rules.decide(Spelling.from_text("fisc"))] == ["c1"]
    assert [d.rule for d in rules.decide(Spelling.from_text("fēng"))] == ["g3"]
    assert [
        (d.position, d.dotted) for d in rules.decide(Spelling.from_text("wiccan"))
    ] == [
        (2, True),
        (3, True),
    ]
