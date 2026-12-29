"""Tests for the database fingerprint and the manifests that record it."""

from __future__ import annotations

import gzip
import hashlib
import json
import sqlite3
from dataclasses import asdict
from typing import TYPE_CHECKING

import pytest

from tests.palatalization_export import sources as tiny
from wyrdcraeft.models.palatalization_export import (
    DatabaseFingerprint,
    ExportRequest,
)
from wyrdcraeft.services.palatalization.export import database
from wyrdcraeft.services.palatalization.export.errors import ExportError
from wyrdcraeft.services.palatalization.export.exporter import PalatalizationExporter

if TYPE_CHECKING:
    from pathlib import Path


def test_fingerprint_hashes_distinct_non_empty_keys_in_code_point_order(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        database, "require_populated_dictionary_index", lambda *_a, **_k: None
    )
    path = tmp_path / "forms.sqlite"
    connection = sqlite3.connect(path)
    with connection:
        connection.execute("CREATE TABLE forms (form_key text, formi_key text)")
        connection.executemany(
            "INSERT INTO forms VALUES (?, ?)",
            [("ċild", "cild"), ("cild", ""), ("þæt", None)],
        )
    connection.close()
    # U+0063, U+00FE, U+010B: not the order a locale would give.
    expected = "cild\nþæt\nċild\n".encode()
    assert database.ExportDatabase(path).fingerprint() == DatabaseFingerprint(
        hashlib.sha256(expected).hexdigest(), 3
    )


def test_a_file_that_is_not_a_database_is_an_export_error(tmp_path: Path) -> None:
    path = tmp_path / "forms.sqlite"
    path.write_bytes(b"not a database" * 100)
    with pytest.raises(ExportError, match=r"forms\.sqlite"):
        database.ExportDatabase(path).fingerprint()


def test_both_manifests_record_the_keys_that_were_written(tmp_path: Path) -> None:
    sources = tiny.build(tmp_path / "sources")
    out, local = tmp_path / "out", tmp_path / "local"
    PalatalizationExporter(sources, tiny.StubPreflight(tiny.TEXTS)).run(
        ExportRequest(out, tmp_path / "texts", local)
    )
    data = gzip.decompress(
        (out / "packages/latin-detector-data/data/form_keys.txt.gz").read_bytes()
    )
    keys = [x for x in data.splitlines(keepends=True) if not x.startswith(b"#")]
    block = asdict(
        DatabaseFingerprint(hashlib.sha256(b"".join(keys)).hexdigest(), len(keys))
    )
    for path in (out / "fixtures/golden/manifest.json", local / "manifest.json"):
        manifest = json.loads(path.read_text(encoding="utf-8"))
        assert manifest["schema_version"] == 2
        assert list(manifest) == [
            "schema_version",
            "wyrdcraeft",
            "python",
            "unicodedata_version",
            "database",
            "files",
        ]
        assert list(manifest["database"].items()) == list(block.items())
