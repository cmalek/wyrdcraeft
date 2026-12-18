from __future__ import annotations

import json
import logging
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Final, Literal

from pydantic import ValidationError

from ..models.diacritics import (
    POS_CODE_LABELS,
    AmbiguityOption,
    AmbiguityPolicy,
    DiacriticRestorationResult,
    MacronAmbiguity,
    MacronIndexPayload,
    UnalignedToken,
    UnknownToken,
)
from ..models.macron_index import MacronIndex
from .oe_normalize import INTERNAL_DASH_RE, normalize_old_english
from .palatalization.lexicon import PalatalizationLexicon
from .palatalization.palatalizer import Palatalizer
from .standard_elements import StandardElements

if TYPE_CHECKING:
    from collections.abc import Iterable

    from .latin.detector import LatinRunDetector

#: Module logger.
LOGGER = logging.getLogger(__name__)

#: Root directory of this repository.
PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
#: Default package data directory used by diacritic tools.
DEFAULT_DIACRITIC_DIR: Final[Path] = PROJECT_ROOT / "wyrdcraeft" / "etc" / "diacritic"
#: Default macron index path.
DEFAULT_MACRON_INDEX_PATH: Final[Path] = (
    DEFAULT_DIACRITIC_DIR / "oe_bt_macron_index.json"
)
#: Regex used to split lexical tokens while preserving separators.
LEXICAL_TOKEN_RE: Final[re.Pattern[str]] = re.compile(
    r"(?:[^\W\d_][\u0300-\u036f]*)+"
    r"(?:[-\u2013\u2014](?:[^\W\d_][\u0300-\u036f]*)+)*",
    re.UNICODE,
)
#: Regex splitting text into letter+combining-mark clusters and single others.
CLUSTER_RE: Final[re.Pattern[str]] = re.compile(
    r"[^\W\d_][\u0300-\u036f]*|.", re.UNICODE | re.DOTALL
)
#: Hyphen and dash characters treated as word-internal joiners.
DASH_CHARS: Final[str] = "-\u2013\u2014"
#: Adjacent vowel pairs (first, second) that count as one diphthong.
DIPHTHONGS: Final[frozenset[tuple[str, str]]] = frozenset(
    {("e", "a"), ("e", "o"), ("i", "e"), ("i", "o")}
)
#: Combining macron, the only mark that is shared between a diphthong's vowels.
MACRON: Final[str] = "\u0304"
#: Marks that exclude each other on one letter: macron, breve, diaeresis.
EXCLUSIVE_MARKS: Final[frozenset[str]] = frozenset({MACRON, "\u0306", "\u0308"})
#: Keys of at least this many letters are guessed by the ``auto`` policy.
AUTO_MIN_KEY_LENGTH: Final[int] = 8
#: Regex for extracting first bold headword from Bosworth-Toller lines.
BOLD_HEADWORD_RE: Final[re.Pattern[str]] = re.compile(r"<B>(.*?)</B>")
#: Trailing punctuation to trim from extracted headwords.
TRAILING_HEADWORD_PUNCT_RE: Final[re.Pattern[str]] = re.compile(r"[;,.]+$")
#: Expected number of fields when splitting Bosworth-Toller lines by ``@``.
BT_SPLIT_PART_COUNT: Final[int] = 3


def normalize_morphology_title(text: str | None) -> str:
    """
    Normalize a morphology lemma title while preserving macrons and dot letters.

    Rules:
        - Lowercase
        - Replace ``ð`` with ``þ``
        - Remove internal hyphen/dash characters
        - Correct BT-style long diphthong marks (for example ``beōn`` -> ``bēon``)
        - Preserve macrons, dotted ``c``/``g``, and OE letters like ``æ`` and ``þ``

    Args:
        text: Source lemma title text.

    Returns:
        Normalized title text, or an empty string when input is ``None``/blank.

    """
    if text is None:
        return ""
    lowered = text.strip().lower().replace("ð", "þ")
    if not lowered:
        return ""
    stripped_internal_hyphen = INTERNAL_DASH_RE.sub("", lowered)
    nfc = unicodedata.normalize("NFC", stripped_internal_hyphen)
    from .morphology.text_utils import OENormalizer  # noqa: PLC0415

    return OENormalizer.normalize_bt_display_spelling(nfc)


def _apply_case_pattern(source: str, target: str) -> str:
    """
    Apply source casing pattern to target text.

    Args:
        source: Original text to mirror case from.
        target: Replacement text.

    Returns:
        Cased replacement text.

    """
    if not source:
        return target
    if source.isupper():
        return target.upper()
    if source[0].isupper() and source[1:].islower():
        return target[:1].upper() + target[1:]
    return target


def _is_oe_wordlike(form: str) -> bool:
    """
    Determine whether a form looks like a lexical OE token.

    Args:
        form: Candidate form.

    Returns:
        ``True`` when form is a single lexical token.

    """
    return bool(LEXICAL_TOKEN_RE.fullmatch(form))


@dataclass(frozen=True)
class _Letter:
    """
    One letter of a token together with its combining marks.
    """

    #: Letter plus combining marks, exactly as written.
    cluster: str
    #: Case-folded base letter, with ``ð`` as ``þ``.
    base: str
    #: Combining marks on the letter, as decomposed characters.
    marks: frozenset[str]
    #: Whether no hyphen or dash separates this letter from the previous one.
    joined: bool


class DiacriticTransfer:
    """
    Copy combining marks from a macron-index form onto a source token.

    The index form never replaces the source token: its letters are aligned
    one-to-one with the source letters (case, ``ð``≡``þ`` and hyphens/dashes
    ignored) and only marks missing from the source are added. A diphthong
    (``ea``, ``eo``, ``ie``, ``io``, with no hyphen between the vowels in the
    index form and only macrons on them) is one unit whose macron always sits on
    the first vowel, whichever vowel the index form or the source marked.
    """

    @staticmethod
    def _parse(text: str) -> list[_Letter]:
        """
        Split text into letters, dropping hyphens and dashes.

        Args:
            text: Token text.

        Returns:
            The letters in order, each noting whether it is joined to the
            previous letter without a hyphen or dash between them.

        """
        letters: list[_Letter] = []
        joined = False
        for cluster in CLUSTER_RE.findall(text):
            if cluster in DASH_CHARS:
                joined = False
                continue
            decomposed = unicodedata.normalize("NFD", cluster)
            letters.append(
                _Letter(
                    cluster=cluster,
                    base=decomposed[0].lower().replace("ð", "þ"),
                    marks=frozenset(decomposed[1:]),
                    joined=joined,
                )
            )
            joined = True
        return letters

    @staticmethod
    def _diphthong_starts(letters: list[_Letter]) -> list[int]:
        """
        Find the diphthongs of a form.

        A diphthong is an adjacent pair from :data:`DIPHTHONGS` with no hyphen
        between the vowels and no mark other than a macron on either (a breve in
        a loanword such as ``ēliŏtrŏpus`` marks a hiatus, not a diphthong).
        Pairs do not overlap; the first one wins.

        Args:
            letters: Letters of the form that defines the word, the index form.

        Returns:
            The index of the first vowel of each diphthong, in order.

        """
        starts: list[int] = []
        i = 0
        while i + 1 < len(letters):
            first, second = letters[i], letters[i + 1]
            if (
                second.joined
                and (first.base, second.base) in DIPHTHONGS
                and (first.marks | second.marks) <= {MACRON}
            ):
                starts.append(i)
                i += 2
            else:
                i += 1
        return starts

    @staticmethod
    def _merge_diphthongs(
        letters: list[_Letter], starts: list[int]
    ) -> list[frozenset[str]]:
        """
        Return each letter's marks with diphthong marks moved to the first vowel.

        Args:
            letters: Letters of one form.
            starts: First-vowel indexes of the diphthongs, from the index form.

        Returns:
            One mark set per letter; the second vowel of a diphthong has none.

        """
        marks = [letter.marks for letter in letters]
        for i in starts:
            marks[i] = marks[i] | marks[i + 1]
            marks[i + 1] = frozenset()
        return marks

    @classmethod
    def mark_pattern(cls, form: str) -> tuple[tuple[str, frozenset[str]], ...]:
        """
        Describe a form as its letters and marks, independent of spelling noise.

        Case, hyphens, dashes and ``ð``/``þ`` do not matter, and a diphthong's
        macron is always on its first vowel, so ``leāst`` and ``lēast`` have the
        same pattern.

        Args:
            form: A source word or an index display form.

        Returns:
            One ``(base letter, marks)`` pair per letter.

        """
        letters = cls._parse(form)
        marks = cls._merge_diphthongs(letters, cls._diphthong_starts(letters))
        return tuple(
            (letter.base, mark_set)
            for letter, mark_set in zip(letters, marks, strict=True)
        )

    @classmethod
    def diphthong_count(cls, form: str) -> int:
        """
        Count the diphthongs of a form.

        Args:
            form: An index display form.

        Returns:
            The number of diphthong units (see :meth:`_diphthong_starts`).

        """
        return len(cls._diphthong_starts(cls._parse(form)))

    @classmethod
    def same_marks(
        cls, forms: Iterable[str], elements: StandardElements | None = None
    ) -> bool:
        """
        Tell whether every form has the same letters and marks.

        Hyphens, case, ``ð``/``þ`` and diphthong marking style do not count
        (see :meth:`mark_pattern`).

        Args:
            forms: Index display forms for one key.
            elements: Standard element list applied to each form first, or
                ``None`` to compare the forms as they are.

        Returns:
            ``True`` when ``forms`` is non-empty and all share one mark pattern.

        """
        if elements is not None:
            forms = [elements.standardize(form) for form in forms]
        patterns = {cls.mark_pattern(form) for form in forms}
        return len(patterns) == 1

    @classmethod
    def mark_relation(
        cls,
        existing: str,
        candidate: str,
        elements: StandardElements | None = None,
    ) -> Literal["same", "fewer", "more", "conflict"]:
        """
        Compare the marks of a candidate form with an existing form of one key.

        Hyphens, case, ``ð``/``þ`` and diphthong style do not count, and standard
        elements are applied first when ``elements`` is given.

        Args:
            existing: The form already in the index.
            candidate: The form being considered.
            elements: Standard element list, or ``None``.

        Returns:
            ``same``; ``fewer`` when every mark of the candidate is in the
            existing form; ``more`` when every mark of the existing form is in the
            candidate; else ``conflict`` (also when the letters differ).

        """
        if elements is not None:
            existing = elements.standardize(existing)
            candidate = elements.standardize(candidate)
        old = cls.mark_pattern(existing)
        new = cls.mark_pattern(candidate)
        if old == new:
            return "same"
        if [base for base, _ in old] != [base for base, _ in new]:
            return "conflict"
        old_marks = [marks for _, marks in old]
        new_marks = [marks for _, marks in new]
        if all(n <= o for n, o in zip(new_marks, old_marks, strict=True)):
            return "fewer"
        if all(o <= n for o, n in zip(old_marks, new_marks, strict=True)):
            return "more"
        return "conflict"

    @classmethod
    def union_form(cls, forms: Iterable[str]) -> str | None:
        """
        Combine the marks of several forms of one word.

        A letter gets every mark any form puts on it, unless the forms put two
        of macron, breve and diaeresis on it, in which case it gets none.

        Args:
            forms: Index display forms for one key.

        Returns:
            A hyphen-free form carrying the union, or ``None`` when the forms
            do not have the same number of letters.

        """
        patterns = [cls.mark_pattern(form) for form in forms]
        if not patterns or len({len(p) for p in patterns}) != 1:
            return None
        out: list[str] = []
        for column in zip(*patterns, strict=True):
            marks: frozenset[str] = frozenset().union(*(m for _, m in column))
            if len(marks & EXCLUSIVE_MARKS) > 1:
                marks = frozenset()
            out.append(
                unicodedata.normalize("NFC", column[0][0] + "".join(sorted(marks)))
            )
        return "".join(out)

    @classmethod
    def differs_only_before_hyphen(cls, forms: Iterable[str]) -> bool:
        """
        Tell whether every mark difference sits before a hyphen of some form.

        Such a difference is on a prefix or first compound element
        (``an-weald``/``ānweald``), which may be a real lexical distinction.

        Args:
            forms: Index display forms for one key.

        Returns:
            ``True`` when the forms differ in marks and all differing letters
            come before the first hyphen of at least one form.

        """
        forms = list(forms)
        patterns = [cls.mark_pattern(form) for form in forms]
        if len({len(p) for p in patterns}) != 1:
            return False
        differing = [
            n
            for n, column in enumerate(zip(*patterns, strict=True))
            if len({marks for _, marks in column}) > 1
        ]
        if not differing:
            return False
        for form in forms:
            letters = cls._parse(form)
            cut = next(
                (n for n, letter in enumerate(letters) if n and not letter.joined),
                None,
            )
            if cut is not None and max(differing) < cut:
                return True
        return False

    @classmethod
    def transfer(cls, source: str, marked: str) -> str | None:
        """
        Add the index form's marks to the matching letters of ``source``.

        Args:
            source: Verbatim source token.
            marked: Macron-index display form for the same word.

        Returns:
            The source token with missing marks added, or ``None`` when the
            letters of the two forms cannot be aligned.

        """
        source_letters = cls._parse(source)
        index_letters = cls._parse(marked)
        if len(source_letters) != len(index_letters) or any(
            s.base != i.base for s, i in zip(source_letters, index_letters, strict=True)
        ):
            return None
        starts = cls._diphthong_starts(index_letters)
        source_marks = cls._merge_diphthongs(source_letters, starts)
        index_marks = cls._merge_diphthongs(index_letters, starts)
        additions = {
            n: index_marks[n]
            for n in range(len(source_letters))
            if index_marks[n] and not source_marks[n]
        }
        out: list[str] = []
        letter_index = 0
        for cluster in CLUSTER_RE.findall(source):
            if cluster in DASH_CHARS:
                out.append(cluster)
                continue
            if letter_index in additions:
                marks = "".join(sorted(additions[letter_index]))
                out.append(unicodedata.normalize("NFC", cluster + marks))
            else:
                out.append(cluster)
            letter_index += 1
        return "".join(out)


class MacronApplicator:
    """
    Apply dictionary-backed macrons to lexical tokens.

    Args:
        index_path: Path to macron index JSON.

    Keyword Args:
        standard_elements: Standard element spellings; the packaged list when
            omitted.
        policy: How ambiguous keys that do not collapse are treated: ``leave``
            (default), ``auto`` or ``union``.

    """

    def __init__(
        self,
        index_path: Path = DEFAULT_MACRON_INDEX_PATH,
        *,
        standard_elements: StandardElements | None = None,
        policy: AmbiguityPolicy = "leave",
    ):
        """
        Initialize applicator from a prebuilt index.

        Args:
            index_path: Path to macron index JSON.

        Keyword Args:
            standard_elements: Standard element spellings; the packaged list
                when omitted.
            policy: How ambiguous keys that do not collapse are treated.

        """
        #: Path to the prebuilt macron index.
        self.index_path = index_path
        #: Parsed in-memory index.
        self.index = self.load_index(index_path)
        #: Standard element spellings applied to reference forms.
        self.standard_elements = standard_elements or StandardElements.load()
        #: How ambiguous keys that do not collapse are treated.
        self.policy = policy

    @classmethod
    def load_index(cls, index_path: Path) -> MacronIndex:
        """
        Load a prebuilt macron index from disk.

        Args:
            index_path: Path to JSON index.

        Raises:
            FileNotFoundError: If the index file does not exist.
            ValueError: If the index file format is invalid.

        Returns:
            Loaded :class:`MacronIndex`.

        """
        if not index_path.exists():
            msg = (
                f"Macron index not found at {index_path}. "
                "Build it with data/tools/build_macron_index.py."
            )
            raise FileNotFoundError(msg)

        try:
            payload = MacronIndexPayload.model_validate(
                json.loads(index_path.read_text(encoding="utf-8"))
            )
        except (TypeError, ValidationError, ValueError) as e:
            msg = (
                "Invalid macron index format; expected object with unique/ambiguous "
                "and optional ambiguous_metadata."
            )
            raise TypeError(msg) from e

        LOGGER.debug(
            "Loaded macron index from %s (unique=%d, ambiguous=%d, metadata=%d)",
            index_path,
            len(payload.unique),
            len(payload.ambiguous),
            len(payload.ambiguous_metadata),
        )
        return MacronIndex(
            unique=payload.unique,
            ambiguous=payload.ambiguous,
            ambiguous_metadata=payload.ambiguous_metadata,
            ambiguous_completed=frozenset(payload.ambiguous_completed),
        )

    @staticmethod
    def _headword_forms(bold_text: str) -> dict[str, set[str]]:
        """
        Extract the lexical forms spelled out in a bold heading.

        Args:
            bold_text: Text of the first ``<B>`` heading of an entry.

        Returns:
            Mapping of normalized key to the lowercase marked forms.

        """
        forms: dict[str, set[str]] = {}
        for raw in bold_text.split(","):
            form = TRAILING_HEADWORD_PUNCT_RE.sub("", raw.strip())
            key = normalize_old_english(form)
            if key and _is_oe_wordlike(form):
                forms.setdefault(key, set()).add(form.lower())
        return forms

    @staticmethod
    def _variant_keys(normalized_part: str) -> list[str]:
        """
        Normalize the comma-separated variant list of an entry.

        Args:
            normalized_part: Third ``@`` field of a Bosworth-Toller line.

        Returns:
            Normalized keys of the usable (non-affix, lexical) variants.

        """
        keys: list[str] = []
        for raw in normalized_part.split(","):
            form = raw.strip()
            if (
                not form
                or not _is_oe_wordlike(form)
                or form.startswith("-")
                or form.endswith("-")
            ):
                continue
            key = normalize_old_english(form)
            if key is not None:
                keys.append(key)
        return keys

    @classmethod
    def build_index_from_bt(
        cls, source_path: Path, output_path: Path | None = None
    ) -> MacronIndex:
        """
        Build a macron index from Bosworth-Toller source data.

        Args:
            source_path: Path to ``oe_bt.txt``.
            output_path: Optional destination JSON path.

        Raises:
            FileNotFoundError: If source file is missing.

        Returns:
            Built :class:`MacronIndex`.

        """
        if not source_path.exists():
            msg = f"Bosworth-Toller source not found: {source_path}"
            raise FileNotFoundError(msg)

        candidates: dict[str, set[str]] = {}
        line_count = 0
        parsed_count = 0

        with source_path.open("r", encoding="utf-8") as handle:
            for raw_line in handle:
                line_count += 1
                line = raw_line.rstrip("\n")
                parts = line.split("@", maxsplit=2)
                if len(parts) != BT_SPLIT_PART_COUNT:
                    continue

                normalized_part = parts[2]
                headword_match = BOLD_HEADWORD_RE.search(parts[1])
                if headword_match is None:
                    continue
                headword_forms = cls._headword_forms(headword_match.group(1))
                if not headword_forms:
                    continue

                parsed_count += 1
                for key in cls._variant_keys(normalized_part):
                    # A variant gets its own entry only when the heading
                    # spells it out; otherwise there are no marks to record.
                    if key in headword_forms:
                        candidates.setdefault(key, set()).update(headword_forms[key])

        unique: dict[str, str] = {}
        ambiguous: dict[str, list[str]] = {}

        for key, forms in candidates.items():
            sorted_forms = sorted(forms)
            if len(sorted_forms) == 1:
                unique[key] = sorted_forms[0]
            else:
                ambiguous[key] = sorted_forms

        index = MacronIndex(
            unique=unique,
            ambiguous=ambiguous,
            ambiguous_metadata={},
        )

        if output_path is not None:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_payload = {
                "meta": {
                    "source_path": str(source_path),
                    "line_count": line_count,
                    "parsed_entry_count": parsed_count,
                    "unique_count": len(unique),
                    "ambiguous_count": len(ambiguous),
                },
                "unique": unique,
                "ambiguous": ambiguous,
                "ambiguous_metadata": {},
            }
            output_path.write_text(
                json.dumps(output_payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            LOGGER.debug(
                "Wrote macron index to %s (unique=%d, ambiguous=%d)",
                output_path,
                len(unique),
                len(ambiguous),
            )

        LOGGER.debug(
            "Built macron index from %s (lines=%d, parsed=%d, unique=%d, ambiguous=%d)",
            source_path,
            line_count,
            parsed_count,
            len(unique),
            len(ambiguous),
        )
        return index

    def _ambiguity_row(
        self, word: str, normalized: str, line_number: int, word_number: int
    ) -> MacronAmbiguity:
        """
        Build the ambiguity report row for a token whose key is ambiguous.

        Args:
            word: Verbatim lexical token.
            normalized: Normalized key, present in ``index.ambiguous``.
            line_number: 1-based line number.
            word_number: 1-based lexical token number within line.

        Returns:
            Row listing every option with its part of speech and meanings.

        """
        raw_options = self.index.ambiguous[normalized]
        metadata_by_form = self.index.ambiguous_metadata.get(normalized, {})
        options_list: list[AmbiguityOption] = []
        for opt in raw_options:
            cased_form = _apply_case_pattern(word, opt)
            annotation = metadata_by_form.get(opt)
            if annotation and annotation.senses:
                pos_labels = sorted(
                    dict.fromkeys(
                        POS_CODE_LABELS.get(
                            s.part_of_speech_code, s.part_of_speech_code
                        )
                        for s in annotation.senses
                    )
                )
                part_of_speech = ", ".join(pos_labels) if pos_labels else None
                definitions = [s.modern_english_meaning for s in annotation.senses]
                options_list.append(
                    AmbiguityOption(
                        form=cased_form,
                        part_of_speech=part_of_speech,
                        definitions=definitions,
                    )
                )
            else:
                options_list.append(
                    AmbiguityOption(
                        form=cased_form,
                        part_of_speech=None,
                        definitions=[],
                    )
                )
        ambiguity = MacronAmbiguity(
            line_number=line_number,
            word_number=word_number,
            word=word,
            options=options_list,
        )
        LOGGER.debug(
            "Macron ambiguous token='%s' line=%d word=%d options=%s",
            word,
            line_number,
            word_number,
            [o.form for o in options_list],
        )
        return ambiguity

    def _standardized_options(self, normalized: str) -> list[str]:
        """
        Return an ambiguous key's options with standard elements applied.

        Args:
            normalized: Normalized key, present in ``index.ambiguous``.

        Returns:
            The options, in index order, each passed through
            :meth:`StandardElements.standardize`.

        """
        return [
            self.standard_elements.standardize(option)
            for option in self.index.ambiguous[normalized]
        ]

    def _collapsed_form(self, normalized: str) -> str | None:
        """
        Pick the form to apply when an ambiguous key is not really ambiguous.

        A key collapses when every option has the same letters and marks
        (ADR 0019). A key the user marked completed never collapses.

        Args:
            normalized: Normalized key, present in ``index.ambiguous``.

        Returns:
            The option with the most diphthongs (first on ties) when the options
            agree on marks, else ``None``.

        """
        options = self._standardized_options(normalized)
        if normalized in self.index.ambiguous_completed:
            return None
        if not DiacriticTransfer.same_marks(options):
            return None
        # A form that already reads ea/eo/ie/io as one unit cannot double-mark a
        # source that put the macron on the second vowel; ties go to the first.
        return max(options, key=DiacriticTransfer.diphthong_count)

    def _policy_form(self, normalized: str) -> str | None:
        """
        Pick the form to write for an ambiguous key under the active policy.

        Args:
            normalized: Normalized key, present in ``index.ambiguous``.

        Returns:
            A hyphen-free form carrying the union of the options' marks, or
            ``None`` when the policy is ``leave``, the key is completed, the
            ``auto`` rule does not apply, or the options cannot be lined up.

        """
        if self.policy == "leave" or normalized in self.index.ambiguous_completed:
            return None
        options = self._standardized_options(normalized)
        if self.policy == "auto":
            guessable = len(normalized) >= AUTO_MIN_KEY_LENGTH or any(
                "-" in option for option in options
            )
            if not guessable or DiacriticTransfer.differs_only_before_hyphen(options):
                return None
        return DiacriticTransfer.union_form(options)

    def apply(
        self, word: str, line_number: int, word_number: int
    ) -> tuple[str, MacronAmbiguity | None, bool, str | None]:
        """
        Add index diacritics to a single lexical token, preserving its letters.

        An ambiguous key whose options all share one mark pattern (after standard
        elements are applied, ADR 0019) is applied like a unique key and writes
        no ambiguity row. Reference forms have their standard elements spelled
        as listed before the transfer.

        An ambiguous key that does not collapse is resolved by :attr:`policy`.
        A token it writes still gets an ambiguity row, with ``applied_form`` and
        ``policy`` set, so the guess can be reviewed.

        Args:
            word: Verbatim lexical token.
            line_number: 1-based line number.
            word_number: 1-based lexical token number within line.

        Returns:
            Tuple of (transformed token, optional ambiguity row, is_unknown,
            unaligned index form). is_unknown is True when the token normalized
            but was not in the index. The last item is the index display form
            when it could not be aligned to the source (token returned
            unchanged, also for a guess, which then keeps its plain ambiguity
            row), else ``None``.

        """
        normalized = normalize_old_english(word)
        LOGGER.debug(
            "Macron lookup token='%s' normalized='%s' line=%d word=%d",
            word,
            normalized,
            line_number,
            word_number,
        )
        if not normalized:
            return word, None, False, None

        marked = self.index.unique.get(normalized)
        guessed: Literal["auto", "union"] | None = None
        if normalized in self.index.ambiguous:
            marked = self._collapsed_form(normalized)
            if marked is None:
                marked = self._policy_form(normalized)
                if marked is not None:
                    guessed = "auto" if self.policy == "auto" else "union"
            if marked is None:
                row = self._ambiguity_row(word, normalized, line_number, word_number)
                return word, row, False, None
        if marked is None:
            LOGGER.debug(
                "Macron no-match token='%s' line=%d word=%d",
                word,
                line_number,
                word_number,
            )
            return word, None, True, None

        return self._transfer_token(
            word, marked, guessed, (normalized, line_number, word_number)
        )

    def _transfer_token(
        self,
        word: str,
        marked: str,
        guessed: Literal["auto", "union"] | None,
        where: tuple[str, int, int],
    ) -> tuple[str, MacronAmbiguity | None, bool, str | None]:
        """
        Copy the marks of a chosen index form onto a token.

        Args:
            word: Verbatim lexical token.
            marked: Index form (or policy union) chosen for the token.
            guessed: Policy that chose ``marked`` for an ambiguous key, else ``None``.
            where: Normalized key, 1-based line number and word number.

        Returns:
            The same tuple as :meth:`apply`. A guessed token carries its ambiguity
            row with ``applied_form`` and ``policy`` set; when the form cannot be
            aligned it returns the plain row and the unaligned index form.

        """
        normalized, line_number, word_number = where
        marked = self.standard_elements.standardize(marked)
        transformed = DiacriticTransfer.transfer(word, marked)
        LOGGER.debug(
            "Macron transfer token='%s' index_form='%s' -> %r line=%d word=%d",
            word,
            marked,
            transformed,
            line_number,
            word_number,
        )
        if guessed is None:
            if transformed is None:
                return word, None, False, marked
            return transformed, None, False, None
        row = self._ambiguity_row(word, normalized, line_number, word_number)
        if transformed is None:
            # Report the row and why the guess could not be written.
            return word, row, False, marked
        row = row.model_copy(update={"applied_form": transformed, "policy": guessed})
        return transformed, row, False, None


class DiacriticRestorer:
    """
    Composite Old English diacritic restoration pipeline.

    Args:
        macron_applicator: Optional preconfigured macron applicator.
        palatalizer: Optional preconfigured palatalizer.
        latin_detector: Optional Latin-run detector; ``None`` skips nothing.
        macron_index_path: Macron index path used when applicator is omitted.

    """

    def __init__(
        self,
        macron_applicator: MacronApplicator | None = None,
        palatalizer: Palatalizer | None = None,
        latin_detector: LatinRunDetector | None = None,
        macron_index_path: Path = DEFAULT_MACRON_INDEX_PATH,
    ):
        """
        Initialize restorer with component services.

        Args:
            macron_applicator: Optional preconfigured macron applicator.
            palatalizer: Optional preconfigured palatalizer.
            latin_detector: Optional Latin-run detector; ``None`` skips nothing.
            macron_index_path: Macron index path used when applicator is omitted.

        """
        #: Macron component.
        self.macron_applicator = macron_applicator or MacronApplicator(
            macron_index_path
        )
        if palatalizer is None:
            index = self.macron_applicator.index
            palatalizer = Palatalizer(
                PalatalizationLexicon.load(
                    index_keys=list(index.unique) + list(index.ambiguous)
                )
            )
        #: Palatalization component.
        self.palatalizer = palatalizer
        #: Latin-run detector; ``None`` leaves every token eligible for marking.
        self.latin_detector = latin_detector

    def _skipped_latin_indexes(
        self, line: str, matches: list[re.Match[str]]
    ) -> frozenset[int]:
        """
        Indexes of ``matches`` that belong to a Latin run on ``line``.

        Args:
            line: Source line that the matches index into.
            matches: Lexical-token matches from ``LEXICAL_TOKEN_RE``.

        Returns:
            Indexes into ``matches`` that should stay unmarked.

        """
        if self.latin_detector is None:
            return frozenset()
        return self.latin_detector.skipped_indexes(
            line, [match.span() for match in matches]
        )

    def restore_text(self, text: str) -> DiacriticRestorationResult:
        """
        Add diacritics across a full input text without altering its letters.

        Args:
            text: Input text without (or with partial) diacritics.

        Returns:
            Restoration result containing transformed text and reports.

        """
        result = DiacriticRestorationResult(marked_text="")
        output_lines = [
            self._restore_line(line, line_idx, result)
            for line_idx, line in enumerate(text.splitlines(keepends=True), start=1)
        ]
        result.marked_text = "".join(output_lines)
        LOGGER.debug(
            "Diacritic restoration complete "
            "(lines=%d, ambiguities=%d, unknowns=%d, unaligned=%d)",
            len(output_lines),
            len(result.ambiguities),
            len(result.unknowns),
            len(result.unaligned),
        )
        return result

    def _restore_line(
        self, line: str, line_idx: int, result: DiacriticRestorationResult
    ) -> str:
        """
        Restore diacritics on one line, keeping separators verbatim.

        Side Effects:
            Appends ambiguity, unknown and unaligned rows to ``result``, and
            increments ``result.latin_skipped`` for each skipped Latin token.

        Args:
            line: Line of text including its line ending.
            line_idx: 1-based line number.
            result: Result accumulating report rows.

        Returns:
            The marked line.

        """
        segments: list[str] = []
        last_end = 0
        matches = list(LEXICAL_TOKEN_RE.finditer(line))
        skipped = self._skipped_latin_indexes(line, matches)
        for word_counter, match in enumerate(matches, start=1):
            start, end = match.span()
            token = match.group(0)
            segments.append(line[last_end:start])
            if word_counter - 1 in skipped:
                result.latin_skipped += 1
                segments.append(token)
                last_end = end
                continue

            macroned, ambiguity, is_unknown, index_form = self.macron_applicator.apply(
                token, line_number=line_idx, word_number=word_counter
            )
            position = {"line_number": line_idx, "word_number": word_counter}
            if ambiguity is not None:
                result.ambiguities.append(ambiguity)
            if is_unknown:
                result.unknowns.append(UnknownToken(word=token, **position))
            if index_form is not None:
                result.unaligned.append(
                    UnalignedToken(word=token, index_form=index_form, **position)
                )

            settled = (
                not is_unknown
                and index_form is None
                and (ambiguity is None or ambiguity.applied_form is not None)
            )
            written = self.palatalizer.palatalize(macroned, settled=settled)
            if ambiguity is not None and ambiguity.applied_form is not None:
                # Report the text actually written, after the palatalizers.
                ambiguity.applied_form = written
            segments.append(written)
            last_end = end
        segments.append(line[last_end:])
        return "".join(segments)
