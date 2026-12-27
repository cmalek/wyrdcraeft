"""Tiny export sources shared by the palatalization export tests."""

from __future__ import annotations

import json
import lzma
import sqlite3
from typing import TYPE_CHECKING

from wyrdcraeft.models.palatalization_export import ExportSources

if TYPE_CHECKING:
    from pathlib import Path

#: Header of the tiny Wiktionary files.
_HEADER: str = "# Retrieved: 2026-12-17\n"


#: Invented stand-ins for the four accuracy texts, keyed by catalog slug. The
#: Boethius one misses in three sources and holds a Latin line; Beowulf needs
#: normalizing; the Institutes one is longer than its 84 gold lines.
TEXTS: dict[str, str] = {
    "boethius": (
        "On dæg sēċan wolde se ċēne cyning þæt ċild and cild.\n"
        "Aqua vigesimus quadragesimus lux.\n"
        "Se ċēne gā, and ic ne wat.\n"
    ),
    "sermo-lupi": "Leofan menn, gecnawað þæt soð nu.\nAqua lux.\n",
    "beowulf": "Hwæt, ĝₒd cyning geaf gold.\n",
    "institutes": (
        "Se cyning sceal ċild lufian.\n" * 84
        + "Aqua vigesimus quadragesimus lux.\n" * 6
    ),
}


def _latin_lines() -> list[str]:
    """
    Data lines of the tiny Latin form list, with markers at lines 20 and 40.

    Returns:
        Forty-five lines.

    """
    lines = ["aqua", "lux", *(f"forma{number}" for number in range(3, 46))]
    lines[19] = "vigesimus"
    lines[39] = "quadragesimus"
    return lines


def _write(path: Path, text: str) -> None:
    """
    Write ``text`` to ``path`` as UTF-8, creating parent directories.

    Args:
        path: Destination file.
        text: File content.

    Side Effects:
        Creates directories and writes the file.

    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_database(path: Path) -> None:
    """
    Create a ``forms`` table that holds one Old English key.

    Args:
        path: SQLite database to create.

    Side Effects:
        Writes the database file.

    """
    connection = sqlite3.connect(path)
    with connection:
        connection.execute("CREATE TABLE forms (form_key text, formi_key text)")
        connection.execute("INSERT INTO forms VALUES ('cyning', 'cyning')")
    connection.close()


def build(tmp_path: Path) -> ExportSources:
    """
    Write tiny export sources under ``tmp_path``.

    Args:
        tmp_path: Empty directory to fill.

    Side Effects:
        Writes the data files, fixtures and database.

    Returns:
        Sources that point at the written files.

    """
    sources = ExportSources(
        repo_root=tmp_path,
        db_path=tmp_path / "forms.sqlite",
        palatalization_dir=tmp_path / "palatalization",
        macron_index=tmp_path / "macron_index.json",
        latin_forms=tmp_path / "latin_forms.txt.xz",
        wright_fixture=tmp_path / "wright.json",
        fixtures_dir=tmp_path / "fixtures",
    )
    data = sources.palatalization_dir
    _write(
        data / "wiktionary_forms.txt",
        f"{_HEADER}# Spellings: 2\n# Conflicting spellings dropped: 0\nċild\nsēċan\n",
    )
    _write(data / "wiktionary_known_words.txt", f"{_HEADER}cild\ndæg\n")
    _write(data / "word_list.txt", "dæġ\n")
    _write(data / "overrides.txt", "iċ  # test\n")
    index = {
        "meta": {},
        "unique": {"godes": "gōdes"},
        "ambiguous": {"ac": ["āc", "ac"]},
    }
    _write(sources.macron_index, json.dumps(index, ensure_ascii=False))
    with lzma.open(sources.latin_forms, "wt", encoding="utf-8") as handle:
        handle.write("\n".join(["# tiny", *_latin_lines()]) + "\n")
    wright = [{"word": "cyning", "expected": "cyning"}]
    _write(sources.wright_fixture, json.dumps(wright))
    _write(sources.fixtures_dir / "edge_tokens.txt", "Se\u0304c\u0307an-gear  # nfd\n")
    _write(
        sources.fixtures_dir / "latin_mixed_lines.txt",
        "# c\nDominus dixit and discipulis suis.\n",
    )
    _write_database(sources.db_path)
    return sources
