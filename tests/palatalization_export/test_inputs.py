"""Tests for the export input sets."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.palatalization_export import sources as tiny
from wyrdcraeft.models.palatalization_export import ExportSources
from wyrdcraeft.services.latin.forms import DEFAULT_LATIN_FORMS_PATH
from wyrdcraeft.services.markup import DEFAULT_MACRON_INDEX_PATH, MacronApplicator
from wyrdcraeft.services.palatalization.export.inputs import InputSets
from wyrdcraeft.services.palatalization.lexicon import PalatalizationLexicon
from wyrdcraeft.services.palatalization.snapshot import (
    DEFAULT_PALATALIZATION_DIR,
    data_lines,
    read_lines,
)
from wyrdcraeft.services.palatalization.wiring import PalatalizationServices

#: Repository checkout that holds the committed fixtures.
_REPO_ROOT: Path = Path(__file__).resolve().parents[2]


@pytest.fixture
def inputs(tmp_path: Path) -> InputSets:
    """
    Input sets over the tiny sources.

    Args:
        tmp_path: Per-test directory.

    Returns:
        Input sets.

    """
    sources = tiny.build(tmp_path)
    return InputSets(sources, MacronApplicator.load_index(sources.macron_index))


def test_spellings_emit_three_variants(inputs: InputSets) -> None:
    s = inputs.spellings()
    assert {"ċild", "cild"} <= set(s)
    assert {"sēċan", "sēcan", "secan"} <= set(s)
    assert s == sorted(set(s))


def test_every_input_source_contributes(inputs: InputSets) -> None:
    s = set(inputs.spellings())
    expected = {"godes", "gōdes", "ac", "āc", "cyning", "dæg", "dæġ", "iċ", "sēċan"}
    assert expected <= s
    assert s <= set(inputs.latin_tokens())


def test_edge_piece_stays_unnormalized_and_variants_are_nfc(
    inputs: InputSets,
) -> None:
    s = set(inputs.spellings())
    assert "Se\u0304c\u0307an" in s  # as written
    assert "S\u0113can" in s  # stripped, NFC
    assert "Secan" in s
    assert "gear" in s
    assert "Se\u0304c\u0307an-gear" not in s


def test_dashed_wholes_go_to_palatalizer_inputs(inputs: InputSets) -> None:
    values = inputs.palatalizer_inputs()
    assert "Se\u0304c\u0307an-gear" in values
    assert set(inputs.spellings()) <= set(values)
    assert values == sorted(set(values))


def test_latin_tokens_take_every_20th_data_line(inputs: InputSets) -> None:
    tokens = inputs.latin_tokens()
    expected = {"vigesimus", "quadragesimus", "Dominus", "Se\u0304c\u0307an-gear"}
    assert expected <= set(tokens)
    assert "aqua" not in tokens
    assert tokens == sorted(set(tokens))


def test_tiny_sources_load_the_services(tmp_path: Path) -> None:
    sources = tiny.build(tmp_path)
    with PalatalizationServices.load(
        sources.db_path,
        palatalization_dir=sources.palatalization_dir,
        macron_index=sources.macron_index,
        latin_forms=sources.latin_forms,
    ) as services:
        assert services.lookup.has_form_key("cyning")


def test_default_sources_are_the_production_files() -> None:
    sources = ExportSources.default(_REPO_ROOT, Path("forms.sqlite"))
    assert sources.palatalization_dir == DEFAULT_PALATALIZATION_DIR
    assert sources.macron_index == DEFAULT_MACRON_INDEX_PATH
    assert sources.latin_forms == DEFAULT_LATIN_FORMS_PATH
    assert sources.wright_fixture.is_file()
    assert sources.fixtures_dir.is_dir()


def test_committed_fixtures_have_the_expected_size() -> None:
    fixtures = ExportSources.default(_REPO_ROOT, Path("forms.sqlite")).fixtures_dir
    tokens = PalatalizationLexicon.read_data_lines(fixtures / "edge_tokens.txt")
    lines = data_lines(read_lines(fixtures / "latin_mixed_lines.txt"))
    assert 45 <= len(tokens) <= 60
    assert 35 <= len(lines) <= 45


def test_committed_fixtures_keep_their_code_points() -> None:
    fixtures = ExportSources.default(_REPO_ROOT, Path("forms.sqlite")).fixtures_dir
    tokens = PalatalizationLexicon.read_data_lines(fixtures / "edge_tokens.txt")
    expected = {
        "se\u0304c\u0307an",
        "c\u0307ild",
        "dæg\u0307",
        "cyric\u0307e\u0304",
        "C\u0307irice",
        "c\u034fild",
    }
    assert expected <= set(tokens)


def test_acute_and_circumflex_go_only_with_the_length_marks(tmp_path: Path) -> None:
    sources = tiny.build(tmp_path)
    (sources.fixtures_dir / "edge_tokens.txt").write_text(
        "c\u0307\u00f3d\nc\u0307\u00eap\n", encoding="utf-8"
    )
    index = MacronApplicator.load_index(sources.macron_index)
    s = set(InputSets(sources, index).spellings())
    assert {"c\u00f3d", "c\u00eap"} <= s  # dot removed, accent kept
    assert {"cod", "cep"} <= s  # accent removed too
