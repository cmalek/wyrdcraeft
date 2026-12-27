"""Checks that must all pass before the export writes anything."""

from __future__ import annotations

import os
import re
import sqlite3
import subprocess
from contextlib import closing
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Final

from sqlalchemy.exc import SQLAlchemyError

from wyrdcraeft.models.palatalization_export import GitState
from wyrdcraeft.services.dictionary.query import (
    MARK_DIACRITICS_REQUIRED_TABLES,
    DictionaryIndexNotPopulated,
    require_populated_dictionary_index,
)
from wyrdcraeft.services.palatalization.export.errors import ExportError
from wyrdcraeft.services.palatalization.export.staging import STAGING_MARKER

if TYPE_CHECKING:
    from wyrdcraeft.models.palatalization_export import ExportRequest, ExportSources
    from wyrdcraeft.services.palatalization.catalog import AccuracyCatalog

#: Variables that would make git answer for a repository other than the one asked.
_GIT_REDIRECTS: Final[tuple[str, ...]] = (
    "GIT_CEILING_DIRECTORIES",
    "GIT_COMMON_DIR",
    "GIT_DIR",
    "GIT_INDEX_FILE",
    "GIT_NAMESPACE",
    "GIT_WORK_TREE",
)
#: What git says when a directory belongs to no repository at all.
_NO_REPOSITORY: Final[str] = "not a git repository (or any"
#: A full SHA-1 or SHA-256 commit hash.
_COMMIT_HASH: Final[re.Pattern[str]] = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
#: Number of dirty paths the error names.
_DIRTY_SHOWN: Final[int] = 10
#: ``forms`` columns the lexicon matches exactly.
_KEY_COLUMNS: Final[tuple[str, str]] = ("form_key", "formi_key")
#: How to fill the database.
_BUILD_ADVICE: Final[str] = "Run `wyrdcraeft dictionary build --with-morphology`."


def _git(path: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """
    Run git in a directory, with untranslated messages.

    Args:
        path: Directory to run in.
        *args: Git arguments.

    Raises:
        ExportError: Git cannot be started.

    Returns:
        The finished process, whatever its exit status.

    """
    env = {k: v for k, v in os.environ.items() if k not in _GIT_REDIRECTS}
    env["LC_ALL"] = "C"
    try:
        return subprocess.run(
            ["git", "-C", str(path), *args],
            check=False,
            capture_output=True,
            text=True,
            env=env,
        )
    except OSError as error:
        msg = f"Cannot run git in {path}: {error}"
        raise ExportError(msg) from error


class ExportPreflight:
    """
    Refuse an export that would destroy files, leak text or misname its commit.

    Nothing is created or changed by these checks.

    Args:
        sources: Files and database the export reads.

    Keyword Args:
        package_dir: Directory of the running ``wyrdcraeft`` package.
        catalog: Accuracy texts to require.

    """

    def __init__(
        self,
        sources: ExportSources,
        *,
        package_dir: Path,
        catalog: AccuracyCatalog,
    ) -> None:
        """
        Remember what to check.

        Args:
            sources: Files and database the export reads.

        Keyword Args:
            package_dir: Directory of the running ``wyrdcraeft`` package.
            catalog: Accuracy texts to require.

        """
        #: Files and database the export reads.
        self._sources = sources
        #: Directory of the running package.
        self._package_dir = package_dir
        #: Accuracy texts to require.
        self._catalog = catalog

    def check(self, request: ExportRequest) -> tuple[GitState, dict[str, str]]:
        """
        Run every check.

        Args:
            request: What the export was asked to write.

        Raises:
            ExportError: A check fails.

        Returns:
            The commit being exported, and the raw accuracy texts by slug
            (empty without a texts directory).

        """
        if (request.texts_dir is None) != (request.local_out is None):
            msg = "Give --texts-dir and --local-out together, or neither."
            raise ExportError(msg)
        self._check_destinations(request)
        if request.local_out is not None:
            self._check_ignored(request.local_out.resolve())
        state = self._git_state()
        texts = self._read_texts(request.texts_dir)
        self._check_database()
        self._check_collation()
        return state, texts

    def _check_destinations(self, request: ExportRequest) -> None:
        """
        Require absent or empty destinations that do not overlap.

        Args:
            request: What the export was asked to write.

        Raises:
            ExportError: A destination is in use or contains the other.

        """
        targets = [("--out", request.out.resolve())]
        if request.local_out is not None:
            targets.append(("--local-out", request.local_out.resolve()))
        for option, target in targets:
            if not target.exists():
                continue
            if not target.is_dir():
                msg = f"{option} {target} is not a directory."
                raise ExportError(msg)
            if any(target.iterdir()):
                msg = f"{option} {target} is not empty."
                raise ExportError(msg)
        if len(targets) == 1:
            return
        out, local = targets[0][1], targets[1][1]
        if local.is_relative_to(out) or out.is_relative_to(local):
            msg = f"--out {out} and --local-out {local}: one is inside the other."
            raise ExportError(msg)

    def _check_ignored(self, local_out: Path) -> None:
        """
        Require that no git checkout could commit the local-only text.

        A run that is killed leaves its staging sibling behind, so that name
        must be ignored too.

        Args:
            local_out: Resolved local-only destination.

        Raises:
            ExportError: Git would not ignore a path, or cannot say.

        """
        parent = next(p for p in local_out.parents if p.exists())
        inside = _git(parent, "rev-parse", "--is-inside-work-tree")
        if inside.returncode != 0:
            if _NO_REPOSITORY in inside.stderr:
                return
            msg = f"git cannot tell whether {parent} is a checkout: {inside.stderr}"
            raise ExportError(msg)
        if inside.stdout.strip() != "true":
            return
        staging = local_out.parent / f".{local_out.name}{STAGING_MARKER}x"
        for probe in (local_out, staging):
            if _git(parent, "check-ignore", "-q", f"{probe}/").returncode == 0:
                continue
            msg = (
                f"--local-out {local_out} is in a git checkout that does not "
                f"ignore {probe}/. Ignore it and its staging sibling "
                f"(.{local_out.name}{STAGING_MARKER}*), or choose a path "
                "outside any checkout."
            )
            raise ExportError(msg)

    def _git_state(self) -> GitState:
        """
        Identify the clean commit the running package comes from.

        Raises:
            ExportError: The package is not tracked by a checkout, or the work
                tree is dirty.

        Returns:
            Commit and committer date.

        """
        package = self._package_dir.resolve()
        top = _git(package, "rev-parse", "--show-toplevel")
        tracked = _git(
            package, "ls-files", "--error-unmatch", str(package / "__init__.py")
        )
        if top.returncode != 0 or tracked.returncode != 0:
            msg = (
                f"{package} is not tracked by a git checkout; run the export "
                "from a wyrdcraeft source checkout."
            )
            raise ExportError(msg)
        root = Path(top.stdout.removesuffix("\n"))
        status = _git(root, "status", "--porcelain", "--untracked-files=all")
        if status.returncode != 0:
            msg = f"git status failed in {root}: {status.stderr}"
            raise ExportError(msg)
        dirty = [line[3:] for line in status.stdout.splitlines()]
        if dirty:
            shown = "\n".join(dirty[:_DIRTY_SHOWN])
            msg = f"{root} has {len(dirty)} uncommitted paths:\n{shown}"
            raise ExportError(msg)
        return self._head(root)

    def _head(self, root: Path) -> GitState:
        """
        Read the commit that the work tree is at.

        Args:
            root: Top of the work tree.

        Raises:
            ExportError: Git fails or prints no full commit hash.

        Returns:
            Commit, and committer date with a numeric UTC offset.

        """
        # log.showSignature would print the signature check before the hash.
        log = _git(root, "log", "-1", "--no-show-signature", "--format=%H%x00%cI")
        if log.returncode != 0:
            msg = f"git log failed in {root}: {log.stderr}"
            raise ExportError(msg)
        commit, _, committed_at = log.stdout.removesuffix("\n").partition("\0")
        if not _COMMIT_HASH.fullmatch(commit):
            msg = f"git log printed no full commit hash in {root}: {commit!r}"
            raise ExportError(msg)
        # Git versions write a zero offset as "Z" or "+00:00"; the manifest
        # must not depend on which.
        return GitState(commit, datetime.fromisoformat(committed_at).isoformat())

    def _read_texts(self, texts_dir: Path | None) -> dict[str, str]:
        """
        Read every catalog text.

        Args:
            texts_dir: Directory that holds them, if given.

        Raises:
            ExportError: A text is missing, unreadable or not UTF-8.

        Returns:
            Raw contents by slug; empty without a directory.

        """
        if texts_dir is None:
            return {}
        texts: dict[str, str] = {}
        for entry in self._catalog.entries:
            path = texts_dir / entry.filename
            if not path.is_file():
                msg = f"Catalog text not found: {path}"
                raise ExportError(msg)
            try:
                texts[entry.slug] = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as error:
                msg = f"Cannot read catalog text {path}: {error}"
                raise ExportError(msg) from error
        return texts

    def _check_database(self) -> None:
        """
        Require the tables the lexicon and detector read.

        Raises:
            ExportError: The database is missing, unreadable or unpopulated.

        """
        db_path = self._sources.db_path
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
        uri = self._sources.db_path.expanduser().resolve().as_uri() + "?mode=ro"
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
