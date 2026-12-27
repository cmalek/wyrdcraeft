"""Tests for the accuracy catalog and the shared palatalization wiring."""

import pytest

from wyrdcraeft.services.palatalization.accuracy import PalatalizationAccuracy
from wyrdcraeft.services.palatalization.catalog import AccuracyCatalog
from wyrdcraeft.services.palatalization.wiring import PalatalizationServices


class _SkipFirstToken:
    """Stub Latin detector that skips the first token of every line."""

    def skipped_indexes(self, _line, _spans):
        return frozenset({0})


@pytest.fixture(scope="module")
def services(tmp_path_factory):
    db_path = tmp_path_factory.mktemp("wiring") / "forms.db"
    with PalatalizationServices.load(db_path) as loaded:
        yield loaded


def test_catalog_order_and_slugs():
    assert [e.slug for e in AccuracyCatalog().entries] == [
        "boethius",
        "sermo-lupi",
        "beowulf",
        "institutes",
    ]


def test_institutes_is_cut_at_line_84():
    entry = AccuracyCatalog().entries[3]
    raw = "\n".join(str(n) for n in range(100))
    assert AccuracyCatalog().prepare(entry, raw).splitlines()[-1] == "83"


def test_beowulf_folds_subscripts_and_g_circumflex():
    entry = AccuracyCatalog().entries[2]
    assert AccuracyCatalog().prepare(entry, "ĝₒd ĉ") == "god ĉ"


def test_only_tuning_counts_latin_skips_on_the_full_text(services):
    scorer = PalatalizationAccuracy(
        services.palatalizer, services.rules, _SkipFirstToken()
    )
    catalog = AccuracyCatalog()
    raw = "\n".join(["dæġ"] * 100)
    held_out = catalog.score(catalog.entries[0], raw, scorer)
    tuning = catalog.score(catalog.entries[3], raw, scorer)
    assert (held_out.latin_skipped, tuning.latin_skipped) == (100, 100)
    assert tuning.title == "Institutes of Polity"


def test_services_scorers_differ_only_by_detector(services):
    (with_detector,) = services.scorer.skips("et")
    (without,) = services.scorer_without_detector.skips("et")
    assert without.skipped == frozenset()
    assert with_detector.skipped == services.detector.skipped_indexes("et", [(0, 2)])
