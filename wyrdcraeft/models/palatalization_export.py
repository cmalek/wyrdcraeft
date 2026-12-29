"""Records of the palatalization export."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(frozen=True)
class ExportSources:
    """
    Every file and database the export reads.

    Args:
        repo_root: wyrdcraeft source checkout.
        db_path: Canonical SQLite database that holds the ``forms`` table.
        palatalization_dir: Directory that holds the palatalization files.
        macron_index: Macron index JSON.
        latin_forms: Compressed Latin form list.
        wright_fixture: Wright sections 309 to 324 fixture.
        fixtures_dir: Directory that holds the two export fixtures.

    """

    #: wyrdcraeft source checkout.
    repo_root: Path
    #: SQLite database that holds the ``forms`` table.
    db_path: Path
    #: Directory that holds the palatalization files.
    palatalization_dir: Path
    #: Macron index JSON.
    macron_index: Path
    #: Compressed Latin form list.
    latin_forms: Path
    #: Wright sections 309 to 324 fixture.
    wright_fixture: Path
    #: Directory that holds the two export fixtures.
    fixtures_dir: Path

    @classmethod
    def default(cls, repo_root: Path, db_path: Path) -> Self:
        """
        Point at the production files of a source checkout.

        Args:
            repo_root: wyrdcraeft source checkout.
            db_path: Canonical SQLite database.

        Returns:
            Sources for that checkout.

        """
        diacritic = repo_root / "wyrdcraeft" / "etc" / "diacritic"
        fixtures = repo_root / "tests" / "fixtures" / "palatalization"
        return cls(
            repo_root=repo_root,
            db_path=db_path,
            palatalization_dir=diacritic / "palatalization",
            macron_index=diacritic / "oe_bt_macron_index.json",
            latin_forms=diacritic / "latin" / "latin_forms.txt.xz",
            wright_fixture=fixtures / "wright_309_324.json",
            fixtures_dir=fixtures / "export",
        )


@dataclass(frozen=True)
class ExportRequest:
    """
    What one run of the export was asked to write.

    Args:
        out: Destination of the committed tree.
        texts_dir: Directory that holds the accuracy texts, if given.
        local_out: Destination of the local-only tree, if given.

    """

    #: Destination of the committed tree.
    out: Path
    #: Directory that holds the accuracy texts.
    texts_dir: Path | None
    #: Destination of the local-only tree.
    local_out: Path | None


@dataclass(frozen=True)
class GitState:
    """
    Commit that an export was produced from, in manifest field order.

    Args:
        commit: Full commit hash.
        committed_at: Committer date in ISO 8601.

    """

    #: Full commit hash.
    commit: str
    #: Committer date in ISO 8601.
    committed_at: str


@dataclass(frozen=True)
class DatabaseFingerprint:
    """
    What an export read from the database, in manifest field order.

    Args:
        forms_keys_sha256: Hex digest of the sorted form keys, one per line.
        forms_keys: Number of distinct non-empty form keys.

    """

    #: Hex digest of the sorted form keys, one per line.
    forms_keys_sha256: str
    #: Number of distinct non-empty form keys.
    forms_keys: int


@dataclass(frozen=True)
class FileEntry:
    """
    One file of a manifest, in manifest field order.

    Args:
        sha256: Hex digest of the file as written.
        bytes: Size of the file as written.
        records: Data line count, or ``None`` for files without records.

    """

    #: Hex digest of the file as written.
    sha256: str
    #: Size of the file as written.
    bytes: int
    #: Data line count, or ``None`` for files without records.
    records: int | None


@dataclass(frozen=True)
class ExportResult:
    """
    Manifest entries of everything one run published.

    Args:
        golden: Entries of the committed tree, keyed by relative path.
        local: Entries of the local-only tree; empty without accuracy texts.

    """

    #: Entries of the committed tree, keyed by relative path.
    golden: dict[str, FileEntry]
    #: Entries of the local-only tree.
    local: dict[str, FileEntry]


@dataclass(frozen=True)
class Attribution:
    """
    Credit for one file of a data bundle, in bullet order.

    Args:
        source: Who the data comes from.
        url: Where the source lives.
        date_label: ``Retrieved`` or ``In wyrdcraeft since``.
        date: Date in ISO 8601.
        license: License name and URL.
        changes: What was done to the source data.

    """

    #: Who the data comes from.
    source: str
    #: Where the source lives.
    url: str
    #: ``Retrieved`` or ``In wyrdcraeft since``.
    date_label: str
    #: Date in ISO 8601.
    date: str
    #: License name and URL.
    license: str
    #: What was done to the source data.
    changes: str


@dataclass(frozen=True)
class StagedTree:
    """
    One output tree that is being built beside its destination.

    Args:
        root: Staging directory.
        target: Destination with symlinks resolved.
        identity: Device and inode of the staging directory.

    """

    #: Staging directory.
    root: Path
    #: Destination with symlinks resolved.
    target: Path
    #: Device and inode of the staging directory.
    identity: tuple[int, int] | None
