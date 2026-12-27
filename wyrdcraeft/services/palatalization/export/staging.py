"""Build output trees beside their destinations and publish them together."""

from __future__ import annotations

import shutil
import tempfile
from contextlib import suppress
from pathlib import Path
from typing import TYPE_CHECKING, Final, Self

from wyrdcraeft.services.palatalization.export.errors import ExportError

if TYPE_CHECKING:
    from collections.abc import Sequence
    from types import TracebackType

#: Part of every staging directory name, so leftovers are recognizable.
STAGING_MARKER: Final[str] = ".wyrdcraeft-export-"


def _identity(path: Path) -> tuple[int, int] | None:
    """
    Identify the directory at a path, whatever its name.

    Args:
        path: Path to look at; a symlink is not followed.

    Returns:
        Device and inode, or ``None`` when nothing is there.

    """
    try:
        status = path.lstat()
    except FileNotFoundError:
        return None
    return status.st_dev, status.st_ino


class StagedTrees:
    """
    All-or-nothing output directories.

    Entering creates one staging sibling per destination. :meth:`publish` renames
    them all into place. Leaving the context without a successful publish removes
    the staging directories and any parent directories created for them. Only
    directories this object created are ever deleted with content. A process
    that is killed outright gets no cleanup.

    Args:
        destinations: Output directories, each absent or empty.

    """

    def __init__(self, destinations: Sequence[Path]) -> None:
        """
        Remember the destinations; nothing is created yet.

        Args:
            destinations: Output directories.

        """
        #: Destinations as given.
        self._requested = tuple(destinations)
        #: Staging directories, in destination order.
        self.roots: list[Path] = []
        #: Destinations with symlinks resolved, in the same order.
        self._targets: list[Path] = []
        #: Device and inode of each staging directory, in the same order.
        self._identities: list[tuple[int, int] | None] = []
        #: Parent directories this object created, outermost first.
        self._parents: list[Path] = []
        #: Whether every tree has been renamed into place.
        self._published = False

    def __enter__(self) -> Self:
        """
        Create the staging directories.

        Side Effects:
            Creates staging directories and missing destination parents.

        Returns:
            This object, with :attr:`roots` filled.

        """
        try:
            for destination in self._requested:
                self._stage(destination.resolve())
        except BaseException:
            self._discard()
            raise
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """
        Remove everything unpublished.

        Side Effects:
            Deletes staging directories unless they were published.

        Args:
            exc_type: Type of the exception that ended the block, if any.
            exc: That exception.
            traceback: Its traceback.

        """
        if not self._published:
            self._discard()

    def publish(self) -> None:
        """
        Rename every staging directory to its destination, or none of them.

        Side Effects:
            Replaces empty destination directories with the staged trees.

        Raises:
            ExportError: The trees are already published.
            OSError: A destination is not empty or a rename fails.

        """
        if self._published:
            msg = "The export trees are already published."
            raise ExportError(msg)
        removed: list[Path] = []
        try:
            for root, target in zip(self.roots, self._targets, strict=True):
                if target.is_dir():
                    removed.append(target)
                    target.rmdir()
                root.rename(target)
            self._published = True
        except BaseException:
            self._unpublish(removed)
            raise

    def _stage(self, target: Path) -> None:
        """
        Create the staging sibling of one destination.

        Side Effects:
            Creates the staging directory and missing parents.

        Args:
            target: Resolved destination.

        """
        missing = [parent for parent in target.parents if not parent.exists()]
        for parent in reversed(missing):
            parent.mkdir()
            self._parents.append(parent)
        root = Path(
            tempfile.mkdtemp(
                prefix=f".{target.name}{STAGING_MARKER}", dir=target.parent
            )
        )
        self.roots.append(root)
        self._targets.append(target)
        self._identities.append(_identity(root))
        root.chmod(0o755)

    def _unpublish(self, removed: Sequence[Path]) -> None:
        """
        Undo a partial publish.

        The file system, not a log, tells which renames happened, so an
        interrupt right after a rename is undone too.

        Side Effects:
            Renames published trees back and recreates removed destinations.

        Args:
            removed: Empty destinations that publishing removed.

        """
        for root, target, identity in zip(
            self.roots, self._targets, self._identities, strict=True
        ):
            if _identity(target) == identity:
                target.rename(root)
        for target in removed:
            target.mkdir(exist_ok=True)

    def _discard(self) -> None:
        """
        Delete what this object created.

        Side Effects:
            Deletes staging directories and the empty parents made for them.

        """
        for root, identity in zip(self.roots, self._identities, strict=True):
            if _identity(root) == identity:
                shutil.rmtree(root)
        for parent in reversed(self._parents):
            # rmdir only removes empty directories; keep one that gained content.
            with suppress(OSError):
                parent.rmdir()
