import json

from wyrdcraeft.models.palatalization import Spelling
from wyrdcraeft.services.palatalization.snapshot import (
    WiktionarySnapshotBuilder,
    WiktionarySnapshotFiles,
)


def _line(word, *forms):
    return json.dumps(
        {"word": word, "forms": [{"form": f, "tags": t} for f, t in forms]},
        ensure_ascii=False,
    )


LINES = [
    _line(
        "sēċan",
        ("sēċan", ["canonical"]),
        ("sēcþ", ["present"]),
        ("Table", ["table-tags"]),
    ),
    _line("cin", ("cin", ["canonical"])),
    _line("hring", ("hring", ["canonical"]), ("hrinġ", ["alternative"])),
    _line("sċip", ("sċip", ["canonical"]), ("ġe-", ["prefix"])),
]


def test_builder_keeps_dotted_entries_and_drops_conflicts():
    snap = WiktionarySnapshotBuilder().build(LINES, retrieved="2026-12-17")
    assert snap.forms[Spelling.from_text("sēcan").key] == (True,)
    assert snap.forms[Spelling.from_text("sēcþ").key] == (False,)
    assert snap.forms[Spelling.from_text("scip").key] == (False,)
    assert Spelling.from_text("cin").key not in snap.forms
    assert Spelling.from_text("hring").key not in snap.forms
    assert (snap.spellings, snap.conflicting) == (4, 1)
    assert {"cin", "secan", "hring", "scip"} <= snap.known_words
    assert "table" not in snap.known_words


def test_snapshot_files_round_trip(tmp_path):
    snap = WiktionarySnapshotBuilder().build(LINES, retrieved="2026-12-17")
    files = WiktionarySnapshotFiles(tmp_path)
    files.write(snap)
    assert files.read() == snap
    header = (tmp_path / "wiktionary_forms.txt").read_text(encoding="utf-8")
    assert "CC BY-SA 4.0" in header
    assert "kaikki.org" in header
    assert "2026-12-17" in header


def test_packaged_snapshot_counts():
    snap = WiktionarySnapshotFiles().read()
    assert (snap.spellings, snap.conflicting, len(snap.forms)) == (53399, 439, 52960)
