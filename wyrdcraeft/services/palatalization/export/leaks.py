"""Find accuracy-text wording in an output tree."""

from __future__ import annotations

import gzip
import re
import unicodedata
from collections import deque
from typing import TYPE_CHECKING, Final

from wyrdcraeft.services.palatalization.tokens import LEXICAL_TOKEN_RE

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Iterator
    from pathlib import Path

#: One JSON string escape: a ``\\uXXXX`` code or a backslash and one character.
_JSON_ESCAPE_RE: Final[re.Pattern[str]] = re.compile(r"\\(u[0-9a-fA-F]{4}|.)")
#: Suffixes, before any ``.gz``, of the files whose escapes are also decoded.
_JSON_SUFFIXES: Final[tuple[str, ...]] = (".json", ".jsonl")


def _unescape(line: str) -> str:
    """
    Undo the JSON escapes of one line, so that none of them joins two words.

    Args:
        line: Line of a JSON or JSONL file.

    Returns:
        The line with control escapes as spaces and other escapes as their
        character.

    """
    return _JSON_ESCAPE_RE.sub(_escaped_character, line)


def _escaped_character(match: re.Match[str]) -> str:
    """
    Decode one matched JSON escape.

    Args:
        match: Match of :data:`_JSON_ESCAPE_RE`.

    Returns:
        The escaped character, or a space for ``b``, ``f``, ``n``, ``r`` and
        ``t``.

    """
    body = match.group(1)
    if len(body) > 1:
        return chr(int(body[1:], 16))
    return " " if body in "bfnrt" else body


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

        JSON and JSONL files are searched as written and again with their
        string escapes decoded.

        Args:
            root: Directory of the tree.

        Returns:
            Sorted POSIX paths, relative to ``root``, of the files that share a
            run with a text.

        Raises:
            UnicodeDecodeError: A file is not UTF-8, so it cannot be cleared.
            gzip.BadGzipFile: A ``.gz`` file is not gzip data.
            EOFError: A ``.gz`` file is truncated.
            zlib.error: The compressed data of a ``.gz`` file is damaged.

        """
        return sorted(
            path.relative_to(root).as_posix()
            for path in root.rglob("*")
            if path.is_file() and self._leaks(path)
        )

    def _leaks(self, path: Path) -> bool:
        """
        Stream one file, once per reading of it, and look for a known run.

        Args:
            path: File to read.

        Returns:
            Whether the file shares a run with a text.

        """
        opener = gzip.open if path.suffix == ".gz" else open
        readings: list[Callable[[str], str]] = [str]  # the text exactly as written
        if path.name.removesuffix(".gz").endswith(_JSON_SUFFIXES):
            readings.append(_unescape)
        for reading in readings:
            with opener(path, "rt", encoding="utf-8") as lines:
                windows = self._windows(map(reading, lines))
                if any(window in self._runs for window in windows):
                    return True
        return False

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
