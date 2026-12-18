import sqlite3

from wyrdcraeft.services.latin.known_old_english import (
    FormsTableLookup,
    KnownOldEnglishForms,
)


class SetLookup:
    def __init__(self, keys):
        self.keys = set(keys)

    def has_form_key(self, key):
        return key in self.keys


def test_known_old_english_checks_index_then_forms():
    known = KnownOldEnglishForms(
        frozenset({"cyning"}), SetLookup({KnownOldEnglishForms.form_key("Bōca")})
    )
    assert known.contains("Cyning")
    assert known.contains("bōca")
    assert not known.contains("domini")


def test_forms_table_lookup_reads_both_key_columns(tmp_path):
    db = tmp_path / "w.sqlite3"
    with sqlite3.connect(db) as con:
        con.execute("CREATE TABLE forms (form_key TEXT, formi_key TEXT)")
        con.execute("INSERT INTO forms VALUES ('boca', 'bocai')")
    lookup = FormsTableLookup(db)
    try:
        assert lookup.has_form_key("boca") and lookup.has_form_key("bocai")  # noqa: PT018
        assert not lookup.has_form_key("domini")
    finally:
        lookup.close()
