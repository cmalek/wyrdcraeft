"""Everything the export asks of the dictionary database."""

from __future__ import annotations

import hashlib
import sqlite3
from contextlib import closing
from typing import TYPE_CHECKING, Final

from sqlalchemy.exc import SQLAlchemyError

from wyrdcraeft.models.palatalization_export import DatabaseFingerprint
from wyrdcraeft.services.dictionary.query import (
    MARK_DIACRITICS_REQUIRED_TABLES,
    DictionaryIndexNotPopulated,
    require_populated_dictionary_index,
)
from wyrdcraeft.services.latin.known_old_english import FormsTableLookup
from wyrdcraeft.services.palatalization.export.errors import ExportError

if TYPE_CHECKING:
    from pathlib import Path

#: ``forms`` columns the lexicon matches exactly.
_KEY_COLUMNS: Final[tuple[str, str]] = ("form_key", "formi_key")
#: How to fill the database.
_BUILD_ADVICE: Final[str] = "Run `wyrdcraeft dictionary build --with-morphology`."


class FormKeyList:
    """
    The form keys as ``form_keys.txt.gz`` lists them, and their fingerprint.

    Args:
        keys: Distinct non-empty ``form_key`` and ``formi_key`` values.

    """

    def __init__(self, keys: frozenset[str]) -> None:
        """
        Sort and encode the keys, then hash those bytes.

        Args:
            keys: Distinct non-empty ``form_key`` and ``formi_key`` values.

        """
        #: One key per line in code point order, as UTF-8.
        self.lines: bytes = "".join(f"{key}\n" for key in sorted(keys)).encode()
        #: The manifests' ``database`` block for these keys.
        self.fingerprint = DatabaseFingerprint(
            hashlib.sha256(self.lines).hexdigest(), len(keys)
        )


class ExportDatabase:
    """
    Check the dictionary database and fingerprint what the export reads of it.

    No data is changed.

    Args:
        db_path: Canonical SQLite database that holds the ``forms`` table.

    """

    def __init__(self, db_path: Path) -> None:
        """
        Remember the database.

        Args:
            db_path: Canonical SQLite database that holds the ``forms`` table.

        """
        #: SQLite database that holds the ``forms`` table.
        self._db_path = db_path

    def check(self) -> None:
        """
        Require what the export needs of the database.

        Raises:
            ExportError: The database is missing, unreadable or unpopulated, or
                a key column is not ``BINARY``.

        """
        self._check_tables()
        self._check_collation()

    def fingerprint(self) -> DatabaseFingerprint:
        """
        Check the database and fingerprint its form keys.

        Raises:
            ExportError: A check fails, or the keys cannot be read.

        Returns:
            The block an export of this database records.

        """
        self.check()
        try:
            with closing(FormsTableLookup(self._db_path)) as lookup:
                return FormKeyList(lookup.all_keys()).fingerprint
        except SQLAlchemyError as error:
            msg = f"Cannot read dictionary database {self._db_path}: {error}"
            raise ExportError(msg) from error

    def _check_tables(self) -> None:
        """
        Require the tables the lexicon and detector read.

        Raises:
            ExportError: The database is missing, unreadable or unpopulated.

        """
        db_path = self._db_path
        try:
            require_populated_dictionary_index(
                db_path, tables=MARK_DIACRITICS_REQUIRED_TABLES
            )
        except FileNotFoundError as error:
            msg = f"Dictionary database not found: {db_path}. {_BUILD_ADVICE}"
            raise ExportError(msg) from error
        except DictionaryIndexNotPopulated as error:
            msg = (
                f"Dictionary database {error.db_path} is missing required tables: "
                f"{', '.join(error.empty_tables)}. {_BUILD_ADVICE}"
            )
            raise ExportError(msg) from error
        except SQLAlchemyError as error:
            msg = f"Cannot read dictionary database {db_path}: {error}"
            raise ExportError(msg) from error

    def _check_collation(self) -> None:
        """
        Require that ``forms`` keys compare byte for byte.

        SQLite does not report a column's collation, but an index inherits it,
        so the table is recreated in memory and a probe index is inspected.

        Raises:
            ExportError: A key column is not ``BINARY``, or cannot be checked.

        """
        uri = self._db_path.expanduser().resolve().as_uri() + "?mode=ro"
        try:
            with closing(sqlite3.connect(uri, uri=True)) as database:
                row = database.execute(
                    "SELECT sql FROM sqlite_master "
                    "WHERE type = 'table' AND name = 'forms'"
                ).fetchone()
            if row is None:
                msg = f"No forms table to check collation in. {_BUILD_ADVICE}"
                raise ExportError(msg)
            with closing(sqlite3.connect(":memory:")) as scratch:
                scratch.execute(row[0])
                for column in _KEY_COLUMNS:
                    scratch.execute(f"CREATE INDEX probe_{column} ON forms({column})")
                    info = scratch.execute(f"PRAGMA index_xinfo(probe_{column})")
                    collation = info.fetchone()[4]
                    if collation.upper() != "BINARY":
                        msg = (
                            f"forms.{column} declares collation {collation}; "
                            "the export needs BINARY."
                        )
                        raise ExportError(msg)
        except sqlite3.Error as error:
            msg = f"Cannot check the collation of the forms keys: {error}"
            raise ExportError(msg) from error
