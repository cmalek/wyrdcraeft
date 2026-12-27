"""Build the palatalization services the way every caller needs them."""

from __future__ import annotations

from typing import TYPE_CHECKING, Self

from wyrdcraeft.services.latin.detector import LatinRunDetector
from wyrdcraeft.services.latin.forms import DEFAULT_LATIN_FORMS_PATH, LatinFormList
from wyrdcraeft.services.latin.known_old_english import (
    FormsTableLookup,
    KnownOldEnglishForms,
)
from wyrdcraeft.services.markup import DEFAULT_MACRON_INDEX_PATH, MacronApplicator
from wyrdcraeft.services.palatalization.accuracy import PalatalizationAccuracy
from wyrdcraeft.services.palatalization.compounds import CompoundSplitter
from wyrdcraeft.services.palatalization.lexicon import PalatalizationLexicon
from wyrdcraeft.services.palatalization.palatalizer import Palatalizer
from wyrdcraeft.services.palatalization.rules import PalatalizationRules
from wyrdcraeft.services.palatalization.snapshot import DEFAULT_PALATALIZATION_DIR
from wyrdcraeft.services.palatalization.word_parts import WordPartSplitter

if TYPE_CHECKING:
    from pathlib import Path

    from wyrdcraeft.models.macron_index import MacronIndex


class PalatalizationServices:
    """
    The palatalization collaborators, sharing one index, lexicon and database.

    Use it as a context manager so the forms lookup is closed.

    Args:
        index: Macron index whose keys count as known Old English.
        lexicon: Palatalization lexicon loaded with those keys.
        latin_forms: Latin forms the detector matches.
        lookup: Open forms-table lookup, closed with this object.

    """

    def __init__(
        self,
        index: MacronIndex,
        lexicon: PalatalizationLexicon,
        latin_forms: LatinFormList,
        lookup: FormsTableLookup,
    ) -> None:
        """
        Build the pipeline, detector and scorers over the loaded data.

        Args:
            index: Macron index whose keys count as known Old English.
            lexicon: Palatalization lexicon loaded with those keys.
            latin_forms: Latin forms the detector matches.
            lookup: Open forms-table lookup, closed with this object.

        """
        #: Macron index.
        self.index = index
        #: Override, word-list and snapshot lexicon.
        self.lexicon = lexicon
        #: Latin forms the detector matches.
        self.latin_forms = latin_forms
        #: Open forms-table lookup.
        self.lookup = lookup
        #: Prefix splitter.
        self.splitter = WordPartSplitter()
        #: Palatalization rules.
        self.rules = PalatalizationRules(self.splitter)
        #: Compound splitter.
        self.compounds = CompoundSplitter(lexicon, self.rules)
        #: Full palatalization pipeline.
        self.palatalizer = Palatalizer(lexicon)
        #: Known Old English tokens.
        self.known = KnownOldEnglishForms(
            frozenset(index.unique) | frozenset(index.ambiguous), lookup
        )
        #: Latin-run detector.
        self.detector = LatinRunDetector(latin_forms, self.known)
        #: Scorer that leaves Latin runs out.
        self.scorer = PalatalizationAccuracy(
            self.palatalizer, self.rules, self.detector
        )
        #: Scorer that scores every token.
        self.scorer_without_detector = PalatalizationAccuracy(
            self.palatalizer, self.rules
        )

    @classmethod
    def load(
        cls,
        db_path: Path,
        *,
        palatalization_dir: Path = DEFAULT_PALATALIZATION_DIR,
        macron_index: Path = DEFAULT_MACRON_INDEX_PATH,
        latin_forms: Path = DEFAULT_LATIN_FORMS_PATH,
    ) -> Self:
        """
        Read the data files and open the forms lookup.

        Args:
            db_path: Canonical SQLite database that holds the ``forms`` table.

        Keyword Args:
            palatalization_dir: Directory that holds the palatalization files.
            macron_index: Macron index JSON.
            latin_forms: Latin form list.

        Returns:
            The wired services. The caller must close them.

        """
        index = MacronApplicator.load_index(macron_index)
        lexicon = PalatalizationLexicon.load(
            index_keys=list(index.unique) + list(index.ambiguous),
            directory=palatalization_dir,
        )
        forms = LatinFormList.load(latin_forms)
        return cls(index, lexicon, forms, FormsTableLookup(db_path))

    def __enter__(self) -> Self:
        """
        Return the services for a ``with`` block.

        Returns:
            This object.

        """
        return self

    def __exit__(self, *_exc_info: object) -> None:
        """
        Close the forms lookup.

        Side Effects:
            Closes the database connection and disposes the engine.

        Args:
            *_exc_info: Exception details from the ``with`` block, ignored.

        """
        self.lookup.close()
