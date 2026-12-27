"""Build output trees beside their destinations and publish them together."""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING, Final, Self

from wyrdcraeft.models.palatalization_export import StagedTree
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


def _report(leftovers: Sequence[str], error: BaseException | None) -> None:
    """
    Tell the caller what cleanup could not undo, keeping the original failure.

    Side Effects:
        Adds a note to ``error``.

    Args:
        leftovers: One description per path that is left behind.
        error: Exception already on its way to the caller, if any.

    Raises:
        ExportError: Something is left behind and there is no other exception.

    """
    if not leftovers:
        return
    msg = "Export cleanup left behind: " + "; ".join(leftovers)
    if error is None:
        raise ExportError(msg)
    error.add_note(msg)


class StagedTrees:
    """
    All-or-nothing output directories.

    Entering creates one staging sibling per destination. :meth:`publish` renames
    them all into place. Leaving the context without a successful publish removes
    the staging directories and any parent directories created for them. Only
    directories this object created are ever deleted with content. A process
    that is killed outright gets no cleanup. A path that cleanup cannot remove
    or restore is named in a note on the original exception, or in an
    :class:`ExportError` when there is none.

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
        #: One record per staging directory, in destination order.
        self._trees: list[StagedTree] = []
        #: Parent directories this object created, outermost first.
        self._parents: list[Path] = []
        #: Whether every tree has been renamed into place.
        self._published = False

    @property
    def roots(self) -> list[Path]:
        """
        Staging directories to write into.

        Returns:
            One directory per destination, in destination order.

        """
        return [tree.root for tree in self._trees]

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
        except BaseException as error:
            self._discard(error)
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

        Raises:
            ExportError: Cleanup fails and no other exception is pending.

        """
        if not self._published:
            self._discard(exc)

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
            for tree in self._trees:
                if tree.target.is_dir():
                    removed.append(tree.target)
                    tree.target.rmdir()
                tree.root.rename(tree.target)
            self._published = True
        except BaseException as error:
            self._unpublish(removed, error)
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
        try:
            self._trees.append(StagedTree(root, target, _identity(root)))
        except BaseException:
            root.rmdir()  # not recorded yet, so cleanup would miss it
            raise
        root.chmod(0o755)

    def _unpublish(self, removed: Sequence[Path], error: BaseException) -> None:
        """
        Undo a partial publish, trying every tree even after a failure.

        The file system, not a log, tells which renames happened, so an
        interrupt right after a rename is undone too.

        Side Effects:
            Renames published trees back and recreates removed destinations.
            Notes on ``error`` whatever could not be restored.

        Args:
            removed: Empty destinations that publishing removed.
            error: Exception that stopped the publish.

        """
        leftovers: list[str] = []
        for tree in self._trees:
            try:
                if _identity(tree.target) == tree.identity:
                    tree.target.rename(tree.root)
            except OSError as failure:
                leftovers.append(f"published tree {tree.target} ({failure})")
        for target in removed:
            try:
                target.mkdir(exist_ok=True)
            except OSError as failure:
                leftovers.append(f"removed directory {target} ({failure})")
        _report(leftovers, error)

    def _discard(self, error: BaseException | None) -> None:
        """
        Delete what this object created, trying every path even after a failure.

        Side Effects:
            Deletes staging directories and the empty parents made for them.
            Notes on ``error`` whatever could not be deleted.

        Args:
            error: Exception already on its way to the caller, if any.

        Raises:
            ExportError: A deletion fails and there is no other exception.

        """
        leftovers: list[str] = []
        for tree in self._trees:
            try:
                if _identity(tree.root) == tree.identity:
                    shutil.rmtree(tree.root)
            except OSError as failure:
                leftovers.append(f"staging directory {tree.root} ({failure})")
        for parent in reversed(self._parents):
            # rmdir only removes empty directories; one with content stays.
            try:
                parent.rmdir()
            except FileNotFoundError:
                continue
            except OSError as failure:
                leftovers.append(f"created directory {parent} ({failure})")
        _report(leftovers, error)
