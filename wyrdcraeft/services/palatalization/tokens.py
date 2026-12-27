"""Lexical tokens and their dash-separated segments."""

from __future__ import annotations

import re
from typing import Final

#: Letters with combining marks, optionally joined by hyphens or dashes.
LEXICAL_TOKEN_RE: Final[re.Pattern[str]] = re.compile(
    r"(?:[^\W\d_][\u0300-\u036f]*)+"
    r"(?:[-\u2013\u2014](?:[^\W\d_][\u0300-\u036f]*)+)*",
    re.UNICODE,
)
#: Hyphen, en dash and em dash that split a token into segments.
_DASH_SPLIT_RE: Final[re.Pattern[str]] = re.compile(r"[-\u2013\u2014]")


def split_segments(token: str) -> list[str]:
    """
    Split ``token`` on hyphens, en dashes and em dashes.

    Args:
        token: Lexical token.

    Returns:
        Non-empty segments in order, without the separators.

    """
    return [segment for segment in _DASH_SPLIT_RE.split(token) if segment]
