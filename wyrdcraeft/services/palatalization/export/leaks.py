"""Find accuracy-text wording in an output tree."""

from __future__ import annotations

import gzip
import unicodedata
from collections import deque
from typing import TYPE_CHECKING

from wyrdcraeft.services.palatalization.tokens import LEXICAL_TOKEN_RE

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path


class LeakCheck:
    """
    Detect runs of consecutive words shared with the given texts.

    Words are the production lexical tokens, lowercased and without combining
    marks, so case, accents, punctuation and line breaks do not hide a run.

    Args:
        texts: Texts whose wording must not appear.

    Keyword Args:
        size: Number of consecutive words that counts as a leak.

    """

    def __init__(self, texts: Iterable[str], *, size: int = 5) -> None:
        """
        Collect every run of ``size`` words of each text.

        Args:
            texts: Texts whose wording must not appear.

        Keyword Args:
            size: Number of consecutive words that counts as a leak.

        """
        #: Number of consecutive words that counts as a leak.
        self._size = size
        #: Every run of that many words found in a text.
        self._runs: set[tuple[str, ...]] = set()
        for text in texts:
            self._runs.update(self._windows([text]))

    def scan(self, root: Path) -> list[str]:
        """
        Search every file under ``root``; ``.gz`` files are decompressed.

        Args:
            root: Directory of the tree.

        Returns:
            Sorted POSIX paths, relative to ``root``, of the files that share a
            run with a text.

        Raises:
            UnicodeDecodeError: A file is not UTF-8, so it cannot be cleared.

        """
        return sorted(
            path.relative_to(root).as_posix()
            for path in root.rglob("*")
            if path.is_file() and self._leaks(path)
        )

    def _leaks(self, path: Path) -> bool:
        """
        Stream one file and look for a known run.

        Args:
            path: File to read.

        Returns:
            Whether the file shares a run with a text.

        """
        opener = gzip.open if path.suffix == ".gz" else open
        with opener(path, "rt", encoding="utf-8") as lines:
            return any(window in self._runs for window in self._windows(lines))

    def _windows(self, lines: Iterable[str]) -> Iterator[tuple[str, ...]]:
        """
        Slide a window of words over ``lines``, carrying it across line breaks.

        Args:
            lines: Text in order.

        Yields:
            Each run of consecutive words.

        """
        window: deque[str] = deque(maxlen=self._size)
        for line in lines:
            decomposed = unicodedata.normalize("NFD", line)
            for match in LEXICAL_TOKEN_RE.finditer(decomposed):
                window.append(
                    "".join(
                        char
                        for char in match.group().lower()
                        if not unicodedata.category(char).startswith("M")
                    )
                )
                if len(window) == self._size:
                    yield tuple(window)
