"""Tests for the data bundles and their attribution."""

from __future__ import annotations

import gzip
import lzma
from typing import TYPE_CHECKING

import pytest

from tests.palatalization_export import sources as tiny
from wyrdcraeft.services.palatalization.export.bundles import DataBundles
from wyrdcraeft.services.palatalization.export.writer import TreeWriter
from wyrdcraeft.services.palatalization.wiring import PalatalizationServices

if TYPE_CHECKING:
    from pathlib import Path

    from wyrdcraeft.models.palatalization_export import ExportSources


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
    macron = (
        (bundle_dir / "packages/prica-data/data/macron_index_keys.txt")
        .read_text(encoding="utf-8")
        .splitlines()
    )
    forms = (
        gzip.decompress(
            (
                bundle_dir / "packages/latin-detector-data/data/form_keys.txt.gz"
            ).read_bytes()
        )
        .decode()
        .splitlines()
    )
    for lines, keys in ((macron, ["ac", "godes"]), (forms, ["cyning"])):
        assert lines[0].startswith("# ")
        assert [x for x in lines if not x.startswith("#")] == keys


def test_every_data_file_is_attributed(bundle_dir: Path) -> None:
    for data in bundle_dir.glob("packages/*/data"):
        text = (data / "ATTRIBUTION.md").read_text(encoding="utf-8")
        for path in data.iterdir():
            if path.name != "ATTRIBUTION.md":
                section = text.split(f"## {path.name}\n", 1)[1].split("\n## ")[0]
                for label in ("Source:", "URL:", "License:", "Changes:"):
                    assert label in section
                assert "Retrieved:" in section or "In wyrdcraeft since:" in section
                assert section.count("https://") >= 2
    assert "Retrieved: 2026-02-28" not in "".join(
        p.read_text(encoding="utf-8") for p in bundle_dir.rglob("ATTRIBUTION.md")
    )
