"""Failures of the palatalization export."""

from __future__ import annotations


class ExportError(RuntimeError):
    """The export cannot run or finish; the message is meant for the maintainer."""
