"""Token classes for Latin-run detection."""

from __future__ import annotations

from typing import Literal

#: Class assigned to one token before Latin-run rules run.
TokenClass = Literal["oe_certain", "known_oe", "latin", "neutral"]
