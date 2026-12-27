"""Tests for the data bundles and their attribution."""

from __future__ import annotations

import gzip
import lzma
from itertools import takewhile
from typing import TYPE_CHECKING

import pytest

from tests.palatalization_export import sources as tiny
from wyrdcraeft.services.palatalization.export.bundles import DataBundles
from wyrdcraeft.services.palatalization.export.writer import TreeWriter
from wyrdcraeft.services.palatalization.wiring import PalatalizationServices

if TYPE_CHECKING:
    from pathlib import Path

    from wyrdcraeft.models.palatalization_export import ExportSources


#: Expected URL, date bullet and license URL of the Old English Wiktionary files.
_WIKTIONARY: tuple[str, str, str] = (
    (
        "https://kaikki.org/dictionary/Old%20English/"
        "kaikki.org-dictionary-OldEnglish.jsonl"
    ),
    "Retrieved: 2026-12-17",
    "https://creativecommons.org/licenses/by-sa/4.0/",
)

#: Expected URL, date bullet and license URL of every data file.
_CREDITS: dict[str, tuple[str, str, str]] = {
    "wiktionary_forms.txt": _WIKTIONARY,
    "wiktionary_known_words.txt": _WIKTIONARY,
    "word_list.txt": _WIKTIONARY,
    "overrides.txt": (
        "https://github.com/cmalek/wyrdcraeft",
        "In wyrdcraeft since: 2026-12-17",
        "https://creativecommons.org/licenses/by-sa/4.0/",
    ),
    "macron_index_keys.txt": (
        "https://www.germanic-lexicon-project.org/",
        "In wyrdcraeft since: 2026-02-28",
        "https://creativecommons.org/publicdomain/mark/1.0/",
    ),
    "latin_forms.txt.gz": (
        "https://kaikki.org/dictionary/Latin/kaikki.org-dictionary-Latin.jsonl",
        "Retrieved: 2026-12-17",
        "https://creativecommons.org/licenses/by-sa/4.0/",
    ),
    "form_keys.txt.gz": (
        "https://github.com/madeleineth/tichy_oe_generator",
        "In wyrdcraeft since: 2026-03-01",
        "https://creativecommons.org/licenses/by/4.0/",
    ),
}

#: Data files of each package, without ``ATTRIBUTION.md``.
_FILES: dict[str, tuple[str, ...]] = {
    "packages/prica-data/data": (
        "wiktionary_forms.txt",
        "wiktionary_known_words.txt",
        "word_list.txt",
        "overrides.txt",
        "macron_index_keys.txt",
    ),
    "packages/latin-detector-data/data": (
        "latin_forms.txt.gz",
        "form_keys.txt.gz",
        "macron_index_keys.txt",
    ),
}

#: Header block of the macron index key file.
_MACRON_HEADER: list[str] = [
    "# Keys of the Bosworth-Toller macron index (oe_bt_macron_index.json)",
    "# Source: Germanic Lexicon Project Bosworth-Toller text (public domain)",
    "# https://www.germanic-lexicon-project.org/",
]

#: Header block of the form key file.
_FORM_HEADER: list[str] = [
    "# Distinct form_key and formi_key values of the wyrdcraeft forms table",
    "# Derived from Ondřej Tichý's Old English morphology generator data",
    "# https://github.com/madeleineth/tichy_oe_generator",
    "# CC BY 4.0 https://creativecommons.org/licenses/by/4.0/",
]


@pytest.fixture
def sources(tmp_path: Path) -> ExportSources:
    """
    Tiny export sources.

    Args:
        tmp_path: Per-test directory.

    Returns:
        Sources under ``tmp_path``.

    """
    return tiny.build(tmp_path)


@pytest.fixture
def bundle_dir(tmp_path: Path, sources: ExportSources) -> Path:
    """
    Tree holding the data bundles written from the tiny sources.

    Args:
        tmp_path: Per-test directory.
        sources: Tiny export sources.

    Returns:
        Root of the written tree.

    """
    root = tmp_path / "out"
    with PalatalizationServices.load(
        sources.db_path,
        palatalization_dir=sources.palatalization_dir,
        macron_index=sources.macron_index,
        latin_forms=sources.latin_forms,
    ) as services:
        DataBundles(sources, services).write(TreeWriter(root))
    return root


def test_copies_are_byte_identical_and_latin_bytes_survive(
    bundle_dir: Path, sources: ExportSources
) -> None:
    data = bundle_dir / "packages/prica-data/data"
    for name in [
        "wiktionary_forms.txt",
        "wiktionary_known_words.txt",
        "word_list.txt",
        "overrides.txt",
    ]:
        assert (data / name).read_bytes() == (
            sources.palatalization_dir / name
        ).read_bytes()
    latin = bundle_dir / "packages/latin-detector-data/data"
    assert gzip.decompress(
        (latin / "latin_forms.txt.gz").read_bytes()
    ) == lzma.decompress(sources.latin_forms.read_bytes())
    assert (latin / "macron_index_keys.txt").read_bytes() == (
        data / "macron_index_keys.txt"
    ).read_bytes()


def test_key_files_have_headers_then_sorted_distinct_keys(bundle_dir: Path) -> None:
    packages = bundle_dir / "packages"
    macron = (packages / "prica-data/data/macron_index_keys.txt").read_bytes()
    forms = gzip.decompress(
        (packages / "latin-detector-data/data/form_keys.txt.gz").read_bytes()
    )
    for data, header, keys in (
        (macron, _MACRON_HEADER, ["ac", "godes"]),
        (forms, _FORM_HEADER, ["cyning"]),
    ):
        lines = data.decode().splitlines()
        assert list(takewhile(lambda x: x.startswith("#"), lines)) == header
        assert lines[len(header) :] == keys


def test_each_data_directory_holds_exactly_the_contract_files(
    bundle_dir: Path,
) -> None:
    for directory, names in _FILES.items():
        written = {p.name for p in (bundle_dir / directory).iterdir()}
        assert written == {*names, "ATTRIBUTION.md"}


def test_every_data_file_is_attributed_to_its_own_source(bundle_dir: Path) -> None:
    for directory, names in _FILES.items():
        text = (bundle_dir / directory / "ATTRIBUTION.md").read_text(encoding="utf-8")
        for name in names:
            url, date, license_url = _CREDITS[name]
            section = text.split(f"## {name}\n", 1)[1].split("\n## ")[0]
            bullets = dict(
                line.removeprefix("- ").split(": ", 1)
                for line in section.splitlines()
                if line.startswith("- ")
            )
            label, day = date.split(": ")
            assert set(bullets) == {"Source", "URL", label, "License", "Changes"}
            assert bullets["URL"] == url
            assert bullets[label] == day
            assert license_url in bullets["License"].split()
