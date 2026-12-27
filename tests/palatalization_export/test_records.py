"""Tests for the golden records."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from tests.palatalization_export import sources as tiny
from wyrdcraeft.services.palatalization.export.records import GoldenRecords
from wyrdcraeft.services.palatalization.wiring import PalatalizationServices

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

#: Contract key order of each record type.
KEYS: dict[str, list[str]] = {
    "spelling": [
        "input",
        "letters",
        "bare",
        "has_macron",
        "cg_positions",
        "dots",
        "rendered",
    ],
    "word_parts": ["input", "starts", "is_prefix"],
    "rules": ["input", "decisions", "dots"],
    "lexicon": [
        "input",
        "settled",
        "match",
        "first_element",
        "final_element",
        "is_known_word",
    ],
    "compounds": ["input", "dots"],
    "palatalizer": ["input", "settled", "output", "segments"],
    "latin_classify": [
        "input",
        "latin_fold",
        "latin_variants",
        "index_key",
        "form_key",
        "in_latin_forms",
        "in_known_old_english",
        "class",
    ],
    "latin_skip": ["line_no", "line", "tokens", "spans", "classes", "skipped"],
}


@pytest.fixture
def services(tmp_path: Path) -> Iterator[PalatalizationServices]:
    """
    Production services over the tiny sources.

    Args:
        tmp_path: Per-test directory.

    Yields:
        Open services.

    """
    sources = tiny.build(tmp_path)
    with PalatalizationServices.load(
        sources.db_path,
        palatalization_dir=sources.palatalization_dir,
        macron_index=sources.macron_index,
        latin_forms=sources.latin_forms,
    ) as loaded:
        yield loaded


@pytest.fixture
def records(services: PalatalizationServices) -> GoldenRecords:
    """
    Records over the tiny services.

    Args:
        services: Open services.

    Returns:
        Golden records.

    """
    return GoldenRecords(services)


def _first(rows: Iterable[dict[str, object]]) -> dict[str, Any]:
    """
    First record of ``rows``, loosely typed so tests can index into it.

    Args:
        rows: Records.

    Returns:
        The first record.

    """
    return next(iter(rows))


@pytest.mark.parametrize("kind", list(KEYS))
def test_key_order(records: GoldenRecords, kind: str) -> None:
    if kind == "latin_skip":
        rows = records.latin_skips("Dominus dixit.\n")
    else:
        rows = getattr(records, kind)(["cild"])
    assert list(_first(rows)) == KEYS[kind]


def test_nested_shapes_and_nulls(records: GoldenRecords) -> None:
    letters = _first(records.spelling(["cild"]))["letters"]
    assert list(letters[0]) == ["base", "long", "dotted", "marked"]
    decisions = _first(records.rules(["cild"]))["decisions"]
    assert list(decisions[0]) == ["position", "dotted", "rule"]
    segments = _first(records.palatalizer(["cild"]))["segments"]
    assert list(segments[0]) == ["segment", "dots", "source"]
    hit = _first(records.lexicon(["iċ"]))
    assert list(hit["match"]) == ["dots", "source"]
    miss = _first(records.lexicon(["zzz"]))
    assert (miss["match"], miss["first_element"], miss["final_element"]) == (
        None,
        None,
        None,
    )
    assert _first(records.compounds(["zzz"]))["dots"] is None


def test_skipped_is_sorted(records: GoldenRecords) -> None:
    row = _first(records.latin_skips("Dominus dixit and discipulis suis.\n"))
    assert row["skipped"] == sorted(row["skipped"])


def test_values_come_from_production(
    records: GoldenRecords, services: PalatalizationServices
) -> None:
    row = _first(records.palatalizer(["ge-ċild"]))
    assert row["settled"] is False
    assert row["output"] == services.palatalizer.palatalize("ge-ċild", settled=False)
    assert [s["segment"] for s in row["segments"]] == ["ge", "ċild"]


def test_lexicon_emits_false_then_true(records: GoldenRecords) -> None:
    assert [r["settled"] for r in records.lexicon(["cild"])] == [False, True]


def test_latin_skip_numbers_physical_lines(records: GoldenRecords) -> None:
    rows = list(records.latin_skips("# c\nDominus dixit and discipulis.\n"))
    assert [r["line_no"] for r in rows] == [2]
    assert _first(rows)["tokens"] == ["Dominus", "dixit", "and", "discipulis"]


def test_latin_skip_drops_blank_and_whitespace_lines(records: GoldenRecords) -> None:
    rows = list(records.latin_skips("\n  \t\n# c\nlux\n"))
    assert [r["line_no"] for r in rows] == [4]
