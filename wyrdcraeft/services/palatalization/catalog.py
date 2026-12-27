"""The texts palatalization accuracy is measured on, and how to score them."""

from __future__ import annotations

import unicodedata
from dataclasses import replace
from typing import TYPE_CHECKING, Final

from wyrdcraeft.models.palatalization import CatalogText

if TYPE_CHECKING:
    from wyrdcraeft.models.palatalization import TextAccuracy
    from wyrdcraeft.services.palatalization.accuracy import PalatalizationAccuracy

#: Combining circumflex dropped from Beowulf ``g``.
_CIRCUMFLEX: Final[str] = "\u0302"
#: Institutes gold ends at the last user-corrected line.
_INSTITUTES_GOLD_LINES: Final[int] = 84
#: Subscript vowels CLASP uses for non-metrical letters.
_BEOWULF_SUBSCRIPTS: Final[dict[str, str]] = {"ₒ": "o", "ₑ": "e", "ᵤ": "u"}


class AccuracyCatalog:
    """
    The accuracy texts, their normalization and how each one is scored.

    A tuning text is scored on its gold lines only, while its Latin skips are
    counted on the whole file.
    """

    #: Catalog texts in report order.
    entries: Final[tuple[CatalogText, ...]] = (
        CatalogText(
            slug="boethius",
            filename="boetheus.txt",
            title="Boethius on Fame",
            source=(
                "Peter S. Baker, *Old English Aerobics*, "
                "https://www.oldenglishaerobics.net/boethius.php"
            ),
            role="held out",
            normalization="none",
        ),
        CatalogText(
            slug="sermo-lupi",
            filename="sermo lupi ad anglos.txt",
            title="Sermo Lupi ad Anglos",
            source=(
                "Peter S. Baker, *Old English Aerobics*, "
                "https://www.oldenglishaerobics.net/sermo.php"
            ),
            role="held out",
            normalization="none",
        ),
        CatalogText(
            slug="beowulf",
            filename="beowulf.txt",
            title="Beowulf",
            source=(
                "CLASP, University of Oxford, poem A.4.1, "
                "https://clasp.ell.ox.ac.uk/db-latest/poem/A.4.1"
            ),
            role="held out",
            normalization="drop U+0302 on `g`; `ₒ`→`o`, `ₑ`→`e`, `ᵤ`→`u`",
        ),
        CatalogText(
            slug="institutes",
            filename="The_Institutes_of_Polity_(2)-oe.txt",
            title="Institutes of Polity",
            source=(
                "Andrew Rabin (ed.), *Old English Legal Writings: Wulfstan*, "
                "Dumbarton Oaks Medieval Library 66, 2020, pp. 60–99"  # noqa: RUF001
            ),
            role="tuning",
            normalization=("palatalization gold: lines 1-84; Latin skipped: full file"),
        ),
    )

    def prepare(self, entry: CatalogText, raw: str) -> str:
        """
        Apply the catalog normalization and Institutes gold-line limit.

        Args:
            entry: Catalog row describing the text.
            raw: Raw file contents.

        Returns:
            Text ready to score.

        """
        if entry.slug == "beowulf":
            return self._normalize_beowulf(raw)
        if entry.role == "tuning":
            return "\n".join(raw.splitlines()[:_INSTITUTES_GOLD_LINES])
        return raw

    def score(
        self, entry: CatalogText, raw: str, scorer: PalatalizationAccuracy
    ) -> TextAccuracy:
        """
        Prepare and score one catalog text.

        Args:
            entry: Catalog row describing the text.
            raw: Raw file contents.
            scorer: Scorer that supplies the scores and Latin skips.

        Returns:
            Scores for the prepared text. For a tuning text ``latin_skipped``
            counts the skips on the whole of ``raw``.

        """
        result = scorer.score(self.prepare(entry, raw), title=entry.title)
        if entry.role != "tuning":
            return result
        skipped = sum(len(line.skipped) for line in scorer.skips(raw))
        return replace(result, latin_skipped=skipped)

    def _normalize_beowulf(self, text: str) -> str:
        """
        Drop CLASP circumflex on ``g`` and fold subscript vowels.

        Args:
            text: CLASP Beowulf text.

        Returns:
            The text with ``ĝ`` and subscript vowels folded to plain letters.

        """
        for source, target in _BEOWULF_SUBSCRIPTS.items():
            text = text.replace(source, target)
        pieces: list[str] = []
        base = ""
        for char in unicodedata.normalize("NFD", text):
            if unicodedata.combining(char):
                if char == _CIRCUMFLEX and base.lower() == "g":
                    continue
                pieces.append(char)
                continue
            base = char
            pieces.append(char)
        return unicodedata.normalize("NFC", "".join(pieces))
