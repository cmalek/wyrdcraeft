"""The input sets that the export records answers for."""

from __future__ import annotations

import json
import unicodedata
from itertools import islice
from typing import TYPE_CHECKING, Final

from wyrdcraeft.services.latin.forms import LatinFormList
from wyrdcraeft.services.palatalization.lexicon import PalatalizationLexicon
from wyrdcraeft.services.palatalization.snapshot import data_lines, read_lines
from wyrdcraeft.services.palatalization.tokens import LEXICAL_TOKEN_RE, split_segments

if TYPE_CHECKING:
    from collections.abc import Iterable

    from wyrdcraeft.models.macron_index import MacronIndex
    from wyrdcraeft.models.palatalization_export import ExportSources

#: Hyphen, en dash and em dash.
_DASHES: Final[frozenset[str]] = frozenset("-\u2013\u2014")
#: Combining dot above.
_DOT_MARKS: Final[frozenset[str]] = frozenset("\u0307")
#: Combining dot above, macron, acute and circumflex.
_DOT_AND_LENGTH_MARKS: Final[frozenset[str]] = frozenset("\u0307\u0304\u0301\u0302")
#: Every how many Latin form lines one is sampled.
_LATIN_SAMPLE_STEP: Final[int] = 20


class InputSets:
    """
    Build the export's input sets from the source files.

    Args:
        sources: Files the export reads.
        index: Macron index loaded from ``sources``.

    """

    def __init__(self, sources: ExportSources, index: MacronIndex) -> None:
        """
        Bind the sources and the macron index.

        Args:
            sources: Files the export reads.
            index: Macron index loaded from ``sources``.

        """
        #: Files the export reads.
        self._sources = sources
        #: Macron index whose keys and values are inputs.
        self._index = index

    def edge_tokens(self) -> list[str]:
        """
        Read the edge tokens as written, without their reasons.

        Returns:
            Tokens in file order, not normalized.

        """
        return PalatalizationLexicon.read_data_lines(
            self._sources.fixtures_dir / "edge_tokens.txt"
        )

    def raw_strings(self) -> list[str]:
        """
        Collect every string of the palatalization inputs.

        Returns:
            Data files, macron index, Wright fixture and edge tokens, in that
            order, with repeats.

        """
        return [
            *self._data_file_strings(),
            *self._index_strings(),
            *self._wright_strings(),
            *self.edge_tokens(),
        ]

    def spellings(self) -> list[str]:
        """
        Every dash-free piece with its undotted and unmarked variants.

        The piece itself is never normalized, so NFD input stays NFD.

        Returns:
            Sorted, deduplicated spellings.

        """
        pieces = {piece for raw in self.raw_strings() for piece in split_segments(raw)}
        return sorted(
            {
                variant
                for piece in pieces
                for variant in (
                    piece,
                    self._strip(piece, _DOT_MARKS),
                    self._strip(piece, _DOT_AND_LENGTH_MARKS),
                )
            }
        )

    def palatalizer_inputs(self) -> list[str]:
        """
        The spellings plus every raw string that contains a dash.

        Returns:
            Sorted, deduplicated inputs.

        """
        dashed = (raw for raw in self.raw_strings() if _DASHES.intersection(raw))
        return sorted({*self.spellings(), *dashed})

    def latin_tokens(self) -> list[str]:
        """
        The Latin classify input set.

        Returns:
            Sorted, deduplicated spellings, sampled Latin forms, tokens of the
            mixed lines and whole edge tokens.

        """
        forms = LatinFormList.iter_lines(self._sources.latin_forms)
        sample = islice(forms, _LATIN_SAMPLE_STEP - 1, None, _LATIN_SAMPLE_STEP)
        return sorted(
            {
                *self.spellings(),
                *sample,
                *self._mixed_line_tokens(),
                *self.edge_tokens(),
            }
        )

    def _data_file_strings(self) -> list[str]:
        """
        Data lines of the four palatalization files.

        Returns:
            Lines in file order.

        """
        directory = self._sources.palatalization_dir
        strings: list[str] = []
        for name in ("wiktionary_forms.txt", "wiktionary_known_words.txt"):
            strings.extend(data_lines(read_lines(directory / name)))
        for name in ("word_list.txt", "overrides.txt"):
            strings.extend(PalatalizationLexicon.read_data_lines(directory / name))
        return strings

    def _index_strings(self) -> Iterable[str]:
        """
        Keys and values of the unique and ambiguous maps.

        Yields:
            Each key and each value, ambiguous lists flattened.

        """
        for key, value in self._index.unique.items():
            yield key
            yield value
        for key, values in self._index.ambiguous.items():
            yield key
            yield from values

    def _wright_strings(self) -> Iterable[str]:
        """
        Words and expected spellings of the Wright fixture.

        Yields:
            ``word`` and ``expected`` of each entry.

        """
        text = self._sources.wright_fixture.read_text(encoding="utf-8")
        for entry in json.loads(text):
            yield entry["word"]
            yield entry["expected"]

    def _mixed_line_tokens(self) -> Iterable[str]:
        """
        Lexical tokens of the data lines of the mixed Latin fixture.

        Yields:
            Tokens in line order.

        """
        path = self._sources.fixtures_dir / "latin_mixed_lines.txt"
        for line in data_lines(read_lines(path)):
            yield from LEXICAL_TOKEN_RE.findall(line)

    @staticmethod
    def _strip(text: str, marks: frozenset[str]) -> str:
        """
        Remove ``marks`` from the decomposed ``text`` and recompose it.

        Args:
            text: Spelling in any normalization form.
            marks: Combining marks to remove.

        Returns:
            NFC spelling without those marks.

        """
        decomposed = unicodedata.normalize("NFD", text)
        kept = "".join(char for char in decomposed if char not in marks)
        return unicodedata.normalize("NFC", kept)
