"""Old English spelling normalization shared by markup and Latin lookup."""

from __future__ import annotations

import re
import unicodedata
from typing import Final

#: Internal dash matcher for normalization.
INTERNAL_DASH_RE: Final[re.Pattern[str]] = re.compile(r"(?<=\S)[-\u2013\u2014](?=\S)")


def normalize_old_english(text: str | None) -> str | None:
    """
    A simple Old English word normalizer for stable matching.

    Rules:
        - Lowercase
        - Replace ``ð`` with ``þ``
        - Remove combining-mark diacritics
        - Remove internal hyphen/dash characters
        - Preserve OE letters like ``æ`` and ``þ``

    Args:
        text: Source text.

    Returns:
        Normalized text, or ``None`` when input is ``None``.

    """
    if text is None:
        return None
    lowered = text.strip().lower().replace("ð", "þ")
    decomposed = unicodedata.normalize("NFD", lowered)
    without_marks = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    stripped_internal_hyphen = INTERNAL_DASH_RE.sub("", without_marks)
    return unicodedata.normalize("NFC", stripped_internal_hyphen)
