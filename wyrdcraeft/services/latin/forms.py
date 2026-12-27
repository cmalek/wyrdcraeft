"""Load, fold and build the packaged Wiktionary Latin form list."""

from __future__ import annotations

import json
import lzma
import re
import unicodedata
from pathlib import Path
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

#: Packaged Latin form-list path.
DEFAULT_LATIN_FORMS_PATH: Final[Path] = (
    Path(__file__).resolve().parents[2]
    / "etc"
    / "diacritic"
    / "latin"
    / "latin_forms.txt.xz"
)
#: kaikki.org Latin extract URL named in the file header.
_LATIN_EXTRACT_URL: Final[str] = (
    "https://kaikki.org/dictionary/Latin/kaikki.org-dictionary-Latin.jsonl"
)
#: Retrieval date of the packaged 2026-12-17 Latin list.
_RETRIEVED: Final[str] = "2026-12-17"
#: License line required on every Wiktionary-derived file.
_LICENSE_LINE: Final[str] = (
    "# CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/"
)
#: Wiktextract tags that are not real word forms.
_DROPPED_TAGS: Final[frozenset[str]] = frozenset(
    {"table-tags", "inflection-template", "class", "romanization"}
)
#: All-letter spellings: Unicode letters, no digits or underscore.
_ALL_LETTERS: Final[re.Pattern[str]] = re.compile(r"[^\W\d_]+")
#: Medieval ``ti`` before a vowel, read as ``ci``.
_TI_BEFORE_VOWEL: Final[re.Pattern[str]] = re.compile(r"ti(?=[aeiou])")
#: xz compression preset used when writing the packaged list.
_LZMA_PRESET: Final[int] = 9


def _header_lines() -> list[str]:
    """
    Comment lines that attribute the Wiktionary Latin extract.

    Returns:
        Header comment lines naming Wiktionary, kaikki.org, the extract
        URL, the retrieval date and the license.

    """
    return [
        "# Wiktionary Latin data from the kaikki.org extract.",
        f"# {_LATIN_EXTRACT_URL}",
        f"# Retrieved: {_RETRIEVED}",
        _LICENSE_LINE,
    ]


def _entry_spellings(entry: dict) -> list[str]:
    """
    Headword and kept forms of one JSONL entry.

    Args:
        entry: One JSONL Wiktionary entry.

    Returns:
        NFC, stripped, all-letter spellings.

    """
    spellings: list[str] = []
    _keep_spelling(str(entry.get("word", "")), spellings)
    for item in entry.get("forms", []):
        if _DROPPED_TAGS & set(item.get("tags", [])):
            continue
        _keep_spelling(str(item.get("form", "")), spellings)
    return spellings


def _keep_spelling(text: str, spellings: list[str]) -> None:
    """
    Append ``text`` when it is a non-empty all-letter spelling.

    Args:
        text: Headword or form text.
        spellings: Accumulator of kept spellings.

    """
    form = unicodedata.normalize("NFC", text).strip()
    if form and _ALL_LETTERS.fullmatch(form):
        spellings.append(form)


class LatinFormList:
    """
    Folded Latin forms with medieval spelling variants.

    Args:
        forms: Folded forms and variants already stored in the list.

    """

    def __init__(self, forms: frozenset[str]) -> None:
        """
        Bind the folded form set.

        Args:
            forms: Folded forms and variants already stored in the list.

        """
        #: Folded Latin forms and spelling variants.
        self._forms = forms

    @classmethod
    def load(cls, path: Path = DEFAULT_LATIN_FORMS_PATH) -> LatinFormList:
        """
        Load the xz form list, skipping ``#`` header lines.

        Args:
            path: Compressed form-list file.

        Returns:
            The loaded form list.

        """
        return cls(frozenset(cls.iter_lines(path)))

    @staticmethod
    def iter_lines(path: Path = DEFAULT_LATIN_FORMS_PATH) -> Iterator[str]:
        """
        Read the xz form list in file order, skipping blanks and ``#`` lines.

        Args:
            path: Compressed form-list file.

        Yields:
            Stripped form lines.

        """
        with lzma.open(path, "rt", encoding="utf-8") as handle:
            for raw in handle:
                line = raw.strip()
                if line and not line.startswith("#"):
                    yield line

    @staticmethod
    def fold(token: str) -> str:
        """
        Lowercase ``token``, strip combining marks, and read ``j``/``v``.

        Args:
            token: Surface spelling.

        Returns:
            Folded spelling with ``j`` as ``i`` and ``v`` as ``u``.

        """
        decomposed = unicodedata.normalize("NFD", token.lower())
        stripped = "".join(
            char for char in decomposed if not unicodedata.combining(char)
        )
        return stripped.replace("j", "i").replace("v", "u")

    @staticmethod
    def variants(folded: str) -> frozenset[str]:
        """
        Medieval spelling variants of a folded form.

        Args:
            folded: Already folded spelling.

        Returns:
            The folded form, its ``ae``/``oe`` monophthong, and that
            monophthong with ``ti`` before a vowel read as ``ci``.

        """
        monophthong = folded.replace("ae", "e").replace("oe", "e")
        medieval = _TI_BEFORE_VOWEL.sub("ci", monophthong)
        return frozenset({folded, monophthong, medieval})

    def contains(self, token: str) -> bool:
        """
        Whether any variant of the folded ``token`` is in the list.

        Args:
            token: Surface spelling.

        Returns:
            ``True`` when a folded variant is stored.

        """
        folded = self.fold(token)
        return any(variant in self._forms for variant in self.variants(folded))

    def __len__(self) -> int:
        """
        Number of stored folded forms and variants.

        Returns:
            Size of the form set.

        """
        return len(self._forms)


class LatinFormListBuilder:
    """Build a folded Latin form set from kaikki.org JSONL lines."""

    def build(self, lines: Iterable[str]) -> frozenset[str]:
        """
        Collect folded headwords, forms and spelling variants.

        Args:
            lines: JSONL lines from the kaikki.org Latin extract.

        Returns:
            Folded all-letter forms and their medieval variants.

        """
        forms: set[str] = set()
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            entry = json.loads(stripped)
            for spelling in _entry_spellings(entry):
                folded = LatinFormList.fold(spelling)
                forms.update(LatinFormList.variants(folded))
        return frozenset(forms)

    def write(self, forms: frozenset[str], path: Path) -> None:
        """
        Write sorted ``forms`` to ``path`` with the Wiktionary header.

        Args:
            forms: Folded forms and variants to persist.
            path: Destination ``.xz`` file.

        Side Effects:
            Creates the parent directory when needed and overwrites ``path``.

        """
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [*_header_lines(), *sorted(forms)]
        payload = "\n".join(lines) + "\n"
        with lzma.open(
            path,
            "wt",
            encoding="utf-8",
            preset=_LZMA_PRESET,
        ) as handle:
            handle.write(payload)
