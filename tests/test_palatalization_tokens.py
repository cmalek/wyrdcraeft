"""Public readers and the shared lexical-token module."""

from __future__ import annotations

import lzma
import sqlite3
from typing import TYPE_CHECKING

from wyrdcraeft.services import markup
from wyrdcraeft.services.latin.forms import LatinFormList
from wyrdcraeft.services.latin.known_old_english import FormsTableLookup
from wyrdcraeft.services.palatalization import accuracy, tokens
from wyrdcraeft.services.palatalization.lexicon import PalatalizationLexicon
from wyrdcraeft.services.palatalization.tokens import split_segments

if TYPE_CHECKING:
    from pathlib import Path


def test_split_segments_drops_dashes_and_empties():
    assert split_segments("ge-cēas\u2013þæt\u2014") == ["ge", "cēas", "þæt"]


def test_markup_and_accuracy_share_one_token_regex():
    assert markup.LEXICAL_TOKEN_RE is tokens.LEXICAL_TOKEN_RE
    assert accuracy.LEXICAL_TOKEN_RE is tokens.LEXICAL_TOKEN_RE


def test_lexicon_data_lines_strip_comments(tmp_path: Path):
    path = tmp_path / "o.txt"
    path.write_text("# head\niċ  # why\n\n", encoding="utf-8")
    assert PalatalizationLexicon.read_data_lines(path) == ["iċ"]


def test_latin_iter_lines_keeps_file_order(tmp_path: Path):
    path = tmp_path / "f.xz"
    path.write_bytes(lzma.compress(b"# h\nzeta\n\nalpha\n"))
    assert list(LatinFormList.iter_lines(path)) == ["zeta", "alpha"]


def test_all_keys_merges_both_columns_without_blanks(tmp_path: Path):
    db = tmp_path / "f.sqlite3"
    with sqlite3.connect(db) as con:
        con.execute("create table forms (form_key text, formi_key text)")
        con.executemany(
            "insert into forms values (?, ?)",
            [("a", "b"), ("b", ""), ("c", "a"), (None, "c")],
        )
    lookup = FormsTableLookup(db)
    assert lookup.all_keys() == frozenset({"a", "b", "c"})
    lookup.close()
