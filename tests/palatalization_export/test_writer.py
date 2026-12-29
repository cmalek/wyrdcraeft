"""Tests for the deterministic export writer and the staged output trees."""

from __future__ import annotations

import gzip
import hashlib
import json
import os
import shutil

import pytest

from wyrdcraeft.models.palatalization_export import DatabaseFingerprint, GitState
from wyrdcraeft.services.palatalization.export import staging
from wyrdcraeft.services.palatalization.export.errors import ExportError
from wyrdcraeft.services.palatalization.export.staging import StagedTrees
from wyrdcraeft.services.palatalization.export.writer import TreeWriter


def test_gzip_is_reproducible_and_nameless(tmp_path):
    a, b = TreeWriter(tmp_path / "a"), TreeWriter(tmp_path / "b")
    for w in (a, b):
        w.write_jsonl_gz("x/y.jsonl.gz", [{"input": "ċ"}])
    data = (tmp_path / "a/x/y.jsonl.gz").read_bytes()
    assert data == (tmp_path / "b/x/y.jsonl.gz").read_bytes()
    assert data[3] == 0
    assert data[4:8] == b"\x00\x00\x00\x00"  # no FNAME flag, mtime 0
    assert data[8] == 2  # level 9
    assert gzip.decompress(data) == '{"input":"ċ"}\n'.encode()
    assert a.entries["x/y.jsonl.gz"].records == 1
    assert a.entries["x/y.jsonl.gz"].bytes == len(data)
    assert a.entries["x/y.jsonl.gz"].sha256 == hashlib.sha256(data).hexdigest()


def test_records_skip_headers_and_count_an_unterminated_line(tmp_path):
    w = TreeWriter(tmp_path)
    w.write_bytes("t.txt", b"# h\none\ntwo")
    w.write_bytes("A.md", b"# t\n", counted=False)
    w.write_gzip("g.gz", b"# h\none\n\n")
    assert (w.entries["t.txt"].records, w.entries["A.md"].records) == (2, None)
    assert w.entries["g.gz"].records == 2


def test_manifest_shape(tmp_path):
    w = TreeWriter(tmp_path)
    w.write_lines("b.txt", ["x"])
    w.write_lines("a.txt", ["y"])
    w.write_json("c.json", {"k": "ġ"})
    w.write_manifest(
        "manifest.json",
        GitState("f" * 40, "2026-01-01T00:00:00+00:00"),
        DatabaseFingerprint("0" * 64, 0),
    )
    text = (tmp_path / "manifest.json").read_text(encoding="utf-8")
    body = json.loads(text)
    assert list(body) == [
        "schema_version",
        "wyrdcraeft",
        "python",
        "unicodedata_version",
        "database",
        "files",
    ]
    assert list(body["files"]) == ["a.txt", "b.txt", "c.json"]
    assert list(body["files"]["c.json"]) == ["sha256", "bytes", "records"]
    assert body["files"]["c.json"]["records"] is None
    assert text.count("\n") == 1


def test_publish_replaces_empty_and_symlinked_destinations(tmp_path):
    (tmp_path / "real").mkdir()
    (tmp_path / "link").symlink_to(tmp_path / "real")
    with StagedTrees([tmp_path / "link", tmp_path / "new" / "out"]) as staged:
        assert all(".wyrdcraeft-export-" in root.name for root in staged.roots)
        for root in staged.roots:
            (root / "f").write_text("x")
        staged.publish()
        with pytest.raises(ExportError):
            staged.publish()
    assert (tmp_path / "link").is_symlink()
    assert (tmp_path / "real" / "f").read_text() == "x"
    assert (tmp_path / "new" / "out" / "f").read_text() == "x"
    assert (tmp_path / "real").stat().st_mode & 0o777 == 0o755
    assert sorted(p.name for p in tmp_path.iterdir()) == ["link", "new", "real"]


@pytest.mark.parametrize("error", [ValueError, KeyboardInterrupt])
def test_failure_leaves_nothing(tmp_path, error):
    destinations = [tmp_path / "out", tmp_path / "deep" / "er" / "local"]
    with pytest.raises(error), StagedTrees(destinations) as staged:  # noqa: PT012
        (staged.roots[0] / "f").write_text("x")
        raise error
    assert list(tmp_path.iterdir()) == []


def test_non_empty_destination_is_kept(tmp_path):
    (tmp_path / "local").mkdir()
    (tmp_path / "local" / "mine").write_text("keep")
    with (
        pytest.raises(OSError),  # noqa: PT011
        StagedTrees([tmp_path / "out", tmp_path / "local"]) as staged,
    ):
        staged.publish()
    assert [p.name for p in tmp_path.iterdir()] == ["local"]
    assert (tmp_path / "local" / "mine").read_text() == "keep"


@pytest.mark.parametrize("error", [OSError, KeyboardInterrupt])
def test_second_rename_failure_undoes_the_first(tmp_path, monkeypatch, error):
    (tmp_path / "out").mkdir()
    real, calls = os.rename, []

    def fail_second(src, dst):
        calls.append(dst)
        if len(calls) == 2:
            raise error("boom")  # noqa: EM101
        real(src, dst)

    monkeypatch.setattr(os, "rename", fail_second)
    with (  # noqa: PT012
        pytest.raises(error),
        StagedTrees([tmp_path / "out", tmp_path / "local"]) as staged,
    ):
        (staged.roots[0] / "f").write_text("x")
        staged.publish()
    assert [p.name for p in tmp_path.iterdir()] == ["out"]
    assert list((tmp_path / "out").iterdir()) == []


def _fail_first_rmtree(monkeypatch):
    real, calls = shutil.rmtree, []

    def rmtree(path):
        calls.append(path)
        if len(calls) == 1:
            msg = "stuck"
            raise OSError(msg)
        real(path)

    monkeypatch.setattr(shutil, "rmtree", rmtree)
    return calls


def test_cleanup_failure_keeps_the_original_error(tmp_path, monkeypatch):
    calls = _fail_first_rmtree(monkeypatch)
    destinations = [tmp_path / "out", tmp_path / "deep" / "local"]
    with (  # noqa: PT012
        pytest.raises(ValueError, match="original") as caught,
        StagedTrees(destinations),
    ):
        msg = "original"
        raise ValueError(msg)
    assert len(calls) == 2
    assert list(tmp_path.iterdir()) == [calls[0]]
    assert str(calls[0]) in caught.value.__notes__[0]


def test_cleanup_failure_surfaces_without_another_error(tmp_path, monkeypatch):
    calls = _fail_first_rmtree(monkeypatch)
    with (
        pytest.raises(ExportError, match="left behind"),
        StagedTrees([tmp_path / "out", tmp_path / "local"]),
    ):
        pass
    assert list(tmp_path.iterdir()) == [calls[0]]


def test_failed_undo_still_restores_the_other_trees(tmp_path, monkeypatch):
    destinations = [tmp_path / name for name in ("out", "local", "third")]
    for destination in destinations:
        destination.mkdir()
    real, calls = os.rename, []

    def fail_third_and_first_undo(src, dst):
        calls.append(dst)
        if len(calls) in (3, 4):
            msg = f"boom {len(calls)}"
            raise OSError(msg)
        real(src, dst)

    monkeypatch.setattr(os, "rename", fail_third_and_first_undo)
    with (  # noqa: PT012
        pytest.raises(OSError, match="boom 3") as caught,
        StagedTrees(destinations) as staged,
    ):
        for root in staged.roots:
            (root / "f").write_text("x")
        staged.publish()
    assert sorted(p.name for p in tmp_path.iterdir()) == ["local", "out", "third"]
    assert (destinations[0] / "f").exists()  # could not be moved back, so named
    assert list(destinations[1].iterdir()) == []
    assert list(destinations[2].iterdir()) == []
    assert str(destinations[0].resolve()) in caught.value.__notes__[0]


@pytest.mark.parametrize("call", [1, 2])
def test_interrupt_while_staging_leaves_nothing(tmp_path, monkeypatch, call):
    real, calls = staging._identity, []

    def interrupt(path):
        calls.append(path)
        if len(calls) == call:
            raise KeyboardInterrupt
        return real(path)

    monkeypatch.setattr(staging, "_identity", interrupt)
    with (
        pytest.raises(KeyboardInterrupt),
        StagedTrees([tmp_path / "out", tmp_path / "local"]),
    ):
        pass
    assert list(tmp_path.iterdir()) == []
