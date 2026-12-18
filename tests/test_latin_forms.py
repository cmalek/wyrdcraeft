import json

from wyrdcraeft.services.latin.forms import LatinFormList, LatinFormListBuilder


def test_fold_and_variants():
    assert LatinFormList.fold("Iūstitia") == "iustitia"
    assert LatinFormList.fold("Vivo") == "uiuo"
    assert LatinFormList.fold("Jesus") == "iesus"
    assert LatinFormList.variants("aequitas") == frozenset({"aequitas", "equitas"})
    assert "iusticia" in LatinFormList.variants("iustitia")


def test_contains_matches_medieval_spellings():
    forms = LatinFormList(frozenset({"equitas", "iudicii"}))
    assert forms.contains("Aequitas") and forms.contains("iudicii")  # noqa: PT018
    assert not forms.contains("cyning")


def test_builder_folds_and_adds_variants():
    lines = [
        json.dumps(
            {
                "word": "aequitas",
                "forms": [
                    {"form": "aequitātis", "tags": ["genitive"]},
                    {"form": "x y", "tags": []},
                ],
            }
        )
    ]
    built = LatinFormListBuilder().build(lines)
    assert {"aequitas", "equitas", "aequitatis", "equitatis"} <= built
    assert "x y" not in built


def test_packaged_latin_list():
    # The 2026-12-17 pin includes non-letter kaikki forms that the current
    # builder's all-letter filter would drop. See ADR 0030.
    forms = LatinFormList.load()
    assert len(forms) == 1117359
    assert forms.contains("domini") and forms.contains("iudicii")  # noqa: PT018
