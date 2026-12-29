"""Write an export tree so that two runs produce the same bytes."""

from __future__ import annotations

import gzip
import hashlib
import json
import platform
import unicodedata
from contextlib import contextmanager
from dataclasses import asdict
from typing import TYPE_CHECKING, Final

from wyrdcraeft.models.palatalization_export import FileEntry

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Iterator, Mapping
    from pathlib import Path

    from wyrdcraeft.models.palatalization_export import (
        DatabaseFingerprint,
        GitState,
    )

#: Version of the export contract, recorded in every manifest.
_SCHEMA_VERSION: Final[int] = 2


def encode_record(record: Mapping[str, object]) -> str:
    """
    Encode one record the way the export contract spells JSON.

    Args:
        record: Record whose key order is the field order.

    Returns:
        Compact JSON on one line, ending with a newline.

    """
    return json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"


def _count_records(data: bytes) -> int:
    r"""
    Count the data lines of a file or of a chunk that holds whole lines.

    Args:
        data: Uncompressed bytes. A line ends at ``\n`` only.

    Returns:
        Number of lines that do not start with ``#``.

    """
    pieces = data.split(b"\n")
    if not pieces[-1]:
        pieces.pop()
    return sum(not piece.startswith(b"#") for piece in pieces)


@contextmanager
def _gzip_stream(path: Path) -> Iterator[gzip.GzipFile]:
    """
    Open a gzip file whose header holds no name and no time.

    Side Effects:
        Creates or overwrites ``path``.

    Args:
        path: Target file.

    Yields:
        Writable stream that compresses into ``path``.

    """
    with (
        path.open("wb") as raw,
        gzip.GzipFile(
            filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=9
        ) as stream,
    ):
        yield stream


class TreeWriter:
    """
    Write files under one directory and remember them for its manifest.

    Args:
        root: Directory of the tree. Missing directories are created on write.

    Keyword Args:
        progress: Told the relative path of each file once it is written.

    """

    def __init__(
        self, root: Path, *, progress: Callable[[str], None] | None = None
    ) -> None:
        """
        Start an empty tree.

        Args:
            root: Directory of the tree.

        Keyword Args:
            progress: Told the relative path of each file once it is written.

        """
        #: Directory of the tree.
        self.root = root
        #: Told the relative path of each written file.
        self._progress = progress
        #: Manifest entry of every file written, keyed by relative POSIX path.
        self.entries: dict[str, FileEntry] = {}

    def write_bytes(self, rel: str, data: bytes, *, counted: bool = True) -> None:
        """
        Write a file exactly as given.

        Side Effects:
            Writes the file and records its manifest entry.

        Args:
            rel: Path relative to the tree.
            data: File content.

        Keyword Args:
            counted: Whether the manifest counts the file's data lines.

        """
        self._path(rel).write_bytes(data)
        self._record(rel, _count_records(data) if counted else None)

    def write_lines(self, rel: str, lines: Iterable[str]) -> None:
        """
        Write a UTF-8 text file, one item per line.

        Side Effects:
            Writes the file and records its manifest entry.

        Args:
            rel: Path relative to the tree.
            lines: Lines without their newline.

        """
        records = 0
        with self._path(rel).open("wb") as stream:
            for line in lines:
                chunk = f"{line}\n".encode()
                records += _count_records(chunk)
                stream.write(chunk)
        self._record(rel, records)

    def write_gzip(self, rel: str, data: bytes) -> None:
        """
        Write bytes as a reproducible gzip file.

        Side Effects:
            Writes the file and records its manifest entry.

        Args:
            rel: Path relative to the tree.
            data: Uncompressed content.

        """
        with _gzip_stream(self._path(rel)) as stream:
            stream.write(data)
        self._record(rel, _count_records(data))

    def write_jsonl_gz(self, rel: str, records: Iterable[Mapping[str, object]]) -> None:
        """
        Stream records into a reproducible gzipped JSONL file.

        Side Effects:
            Writes the file and records its manifest entry.

        Args:
            rel: Path relative to the tree.
            records: Records in file order, consumed one at a time.

        """
        count = 0
        with _gzip_stream(self._path(rel)) as stream:
            for record in records:
                chunk = encode_record(record).encode()
                count += _count_records(chunk)
                stream.write(chunk)
        self._record(rel, count)

    def write_json(self, rel: str, record: Mapping[str, object]) -> None:
        """
        Write one JSON object; the manifest gives it no record count.

        Side Effects:
            Writes the file and records its manifest entry.

        Args:
            rel: Path relative to the tree.
            record: Object whose key order is the field order.

        """
        self.write_bytes(rel, encode_record(record).encode(), counted=False)

    def write_manifest(
        self, rel: str, state: GitState, database: DatabaseFingerprint
    ) -> None:
        """
        Describe every file written so far; the manifest does not list itself.

        Side Effects:
            Writes the manifest file.

        Args:
            rel: Path of the manifest relative to the tree.
            state: Commit that produced the tree.
            database: Fingerprint of what the export read from the database.

        """
        manifest = {
            "schema_version": _SCHEMA_VERSION,
            "wyrdcraeft": asdict(state),
            "python": platform.python_version(),
            "unicodedata_version": unicodedata.unidata_version,
            "database": asdict(database),
            "files": {
                name: asdict(entry) for name, entry in sorted(self.entries.items())
            },
        }
        self._path(rel).write_bytes(encode_record(manifest).encode())
        self._report(rel)

    def _path(self, rel: str) -> Path:
        """
        Resolve a relative path and create its directory.

        Side Effects:
            Creates missing parent directories.

        Args:
            rel: Path relative to the tree.

        Returns:
            Path of the file inside the tree.

        """
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def _record(self, rel: str, records: int | None) -> None:
        """
        Hash a written file into its manifest entry.

        Args:
            rel: Path relative to the tree.
            records: Data line count, or ``None`` when lines are not records.

        """
        path = self.root / rel
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        self.entries[rel] = FileEntry(digest, path.stat().st_size, records)
        self._report(rel)

    def _report(self, rel: str) -> None:
        """
        Tell the progress listener, if any, about a written file.

        Args:
            rel: Path relative to the tree.

        """
        if self._progress is not None:
            self._progress(rel)
