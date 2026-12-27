"""Tests for the leak check."""

from __future__ import annotations

import gzip
import json
from typing import TYPE_CHECKING

import pytest

from wyrdcraeft.services.palatalization.export.leaks import LeakCheck

if TYPE_CHECKING:
    from pathlib import Path

#: Invented sentence that stands in for an accuracy text.
_TEXT: str = "se cyning cwæð to his"


def test_leak_found_across_lines_and_marks(tmp_path: Path) -> None:
    (tmp_path / "a.gz").write_bytes(
        gzip.compress("x Se cýning cwæð\nto his mannum y".encode())
    )
    (tmp_path / "b.txt").write_text("se cyning cwæð to\n", encoding="utf-8")
    assert LeakCheck([_TEXT]).scan(tmp_path) == ["a.gz"]


def test_text_is_normalized_like_the_files(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text(f"{_TEXT}\n", encoding="utf-8")
    text = "SE cy\u0301ning, cwæð:\n\nto his."
    assert LeakCheck([text]).scan(tmp_path) == ["a.txt"]


def test_hits_are_sorted_relative_paths_from_the_whole_tree(tmp_path: Path) -> None:
    for name in ("z.txt", "a/b/c.jsonl", ".hidden", "a/clean.txt"):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        content = "nothing here" if name.endswith("clean.txt") else _TEXT
        path.write_text(f'{{"line":"{content}"}}\n', encoding="utf-8")
    assert LeakCheck([_TEXT]).scan(tmp_path) == [".hidden", "a/b/c.jsonl", "z.txt"]


def test_every_text_is_checked(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text(_TEXT, encoding="utf-8")
    others = ["an two three four five", "six seven eight nine ten"]
    for position in range(3):
        texts = [*others[:position], _TEXT, *others[position:]]
        assert LeakCheck(iter(texts)).scan(tmp_path) == ["a.txt"]


@pytest.mark.parametrize("separator", ["\t", "\n", "\r", "\f", "\b", "\x0b"])
def test_json_escapes_do_not_hide_a_run(tmp_path: Path, separator: str) -> None:
    record = {"line": _TEXT.replace(" ", separator)}
    data = f"{json.dumps(record, ensure_ascii=False)}\n".encode()
    (tmp_path / "a.json").write_bytes(data)
    (tmp_path / "b.jsonl").write_bytes(data)
    (tmp_path / "c.jsonl.gz").write_bytes(gzip.compress(data))
    assert LeakCheck([_TEXT]).scan(tmp_path) == ["a.json", "b.jsonl", "c.jsonl.gz"]


def test_the_literal_text_is_still_scanned(tmp_path: Path) -> None:
    # Read as an escape, the backslash would eat the "t" of "to".
    for name in ("a.txt", "b.jsonl"):
        (tmp_path / name).write_text("se cyning cwæð \\to his\n", encoding="utf-8")
    assert LeakCheck([_TEXT]).scan(tmp_path) == ["a.txt", "b.jsonl"]


def test_a_corrupt_gzip_file_fails(tmp_path: Path) -> None:
    (tmp_path / "a.gz").write_bytes(b"not gzip")
    with pytest.raises(gzip.BadGzipFile):
        LeakCheck([_TEXT]).scan(tmp_path)


def test_window_does_not_cross_files_or_skip_words(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("se cyning cwæð", encoding="utf-8")
    (tmp_path / "b.txt").write_text("to his", encoding="utf-8")
    (tmp_path / "c.txt").write_text("se cyning cwæð eft to his", encoding="utf-8")
    assert LeakCheck([_TEXT]).scan(tmp_path) == []


def test_size_sets_the_run_length(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("se cyning cwæð", encoding="utf-8")
    assert LeakCheck([_TEXT], size=3).scan(tmp_path) == ["a.txt"]
    assert LeakCheck([_TEXT], size=4).scan(tmp_path) == []


def test_a_file_that_cannot_be_read_as_text_fails(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_bytes(b"\xff")
    with pytest.raises(UnicodeDecodeError):
        LeakCheck([_TEXT]).scan(tmp_path)
