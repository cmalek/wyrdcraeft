"""Known Old English forms from the macron index and morphology ``forms`` table."""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

from sqlalchemy import text

from wyrdcraeft.db.runtime import create_engine as create_sqlalchemy_engine
from wyrdcraeft.services.morphology.text_utils import OENormalizer
from wyrdcraeft.services.oe_normalize import normalize_old_english

if TYPE_CHECKING:
    from pathlib import Path

    from sqlalchemy.engine import Connection, Engine

#: Morphology lookup against ``forms.form_key`` and ``forms.formi_key``.
_FORM_KEY_SQL: str = (
    "SELECT 1 FROM forms WHERE form_key = :key OR formi_key = :key LIMIT 1"
)
#: Every ``form_key`` and ``formi_key`` value, one per row.
_ALL_KEYS_SQL: str = "SELECT form_key FROM forms UNION SELECT formi_key FROM forms"


class FormKeyLookup(Protocol):
    """Lookup that reports whether a morphology form key is known."""

    def has_form_key(self, key: str) -> bool:
        """
        Return whether ``key`` is a known morphology form key.

        Args:
            key: Folded morphology lookup key.

        Returns:
            ``True`` when the key is present.

        """
        ...


class FormsTableLookup:
    """
    Cached ``forms`` table lookup for known Old English morphology keys.

    Args:
        db_path: Canonical SQLite database that holds the ``forms`` table.

    """

    def __init__(self, db_path: Path) -> None:
        """
        Open one connection to ``db_path`` for repeated form-key lookups.

        Args:
            db_path: Canonical SQLite database that holds the ``forms`` table.

        """
        #: SQLAlchemy engine bound to the forms database.
        self._engine: Engine = create_sqlalchemy_engine(db_path)
        #: Open connection reused for every lookup.
        self._connection: Connection = self._engine.connect()
        #: Cached lookup results keyed by form key.
        self._cache: dict[str, bool] = {}

    def has_form_key(self, key: str) -> bool:
        """
        Return whether ``key`` matches ``form_key`` or ``formi_key``.

        Args:
            key: Folded morphology lookup key.

        Returns:
            ``True`` when a matching ``forms`` row exists.

        """
        cached = self._cache.get(key)
        if cached is not None:
            return cached
        row = self._connection.execute(text(_FORM_KEY_SQL), {"key": key}).first()
        found = row is not None
        self._cache[key] = found
        return found

    def all_keys(self) -> frozenset[str]:
        """
        Return every non-empty ``form_key`` and ``formi_key``.

        Returns:
            The keys that :meth:`has_form_key` accepts, except empty ones.

        """
        rows = self._connection.execute(text(_ALL_KEYS_SQL))
        return frozenset(key for (key,) in rows if key)

    def close(self) -> None:
        """
        Close the lookup connection and dispose the engine.

        Side Effects:
            Closes the open SQLAlchemy connection and disposes the engine.

        """
        self._connection.close()
        self._engine.dispose()


class KnownOldEnglishForms:
    """
    Known Old English tokens from the macron index and a forms lookup.

    Args:
        index_keys: Macron-index keys from the unique and ambiguous maps.
        forms: Lookup for morphology ``form_key`` values.

    """

    def __init__(self, index_keys: frozenset[str], forms: FormKeyLookup) -> None:
        """
        Bind the macron-index keys and the forms lookup.

        Args:
            index_keys: Macron-index keys from the unique and ambiguous maps.
            forms: Lookup for morphology ``form_key`` values.

        """
        #: Macron-index keys treated as known Old English.
        self._index_keys = index_keys
        #: Morphology form-key lookup used after an index miss.
        self._forms = forms

    def contains(self, token: str) -> bool:
        """
        Return whether ``token`` is a known Old English form.

        The macron index is checked first with :meth:`index_key`. An index miss
        then checks the forms lookup with :meth:`form_key`.

        Args:
            token: Lexical token from the source text.

        Returns:
            ``True`` when the index or the forms table knows the token.

        """
        if self.index_key(token) in self._index_keys:
            return True
        return self._forms.has_form_key(self.form_key(token))

    @staticmethod
    def index_key(token: str) -> str:
        """
        Fold ``token`` the same way the macron applicator looks it up.

        Args:
            token: Lexical token from the source text.

        Returns:
            The ``normalize_old_english`` key, or an empty string when
            normalization yields empty.

        """
        normalized = normalize_old_english(token)
        return "" if normalized is None else normalized

    @staticmethod
    def form_key(token: str) -> str:
        """
        Fold ``token`` the same way morphology ``form_key`` values are stored.

        Args:
            token: Lexical token from the source text.

        Returns:
            ``OENormalizer.normalize_output(token.lower()).casefold()``.

        """
        return OENormalizer.normalize_output(token.lower()).casefold()
