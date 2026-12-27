"""Tests for the leak check."""

from __future__ import annotations

import gzip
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
    other = "an two three four five"
    assert LeakCheck(iter([other, _TEXT])).scan(tmp_path) == ["a.txt"]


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
