"""Score palatalization against local held-out and tuning texts."""

from __future__ import annotations

import argparse
import sys
import unicodedata
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Final

import wyrdcraeft

if TYPE_CHECKING:
    from wyrdcraeft.models.palatalization import TextAccuracy
from wyrdcraeft.paths import get_canonical_db_path
from wyrdcraeft.services.dictionary.query import (
    MARK_DIACRITICS_REQUIRED_TABLES,
    DictionaryIndexNotPopulated,
    require_populated_dictionary_index,
)
from wyrdcraeft.services.latin.detector import LatinRunDetector
from wyrdcraeft.services.latin.forms import LatinFormList
from wyrdcraeft.services.latin.known_old_english import (
    FormsTableLookup,
    KnownOldEnglishForms,
)
from wyrdcraeft.services.markup import (
    DEFAULT_MACRON_INDEX_PATH,
    LEXICAL_TOKEN_RE,
    MacronApplicator,
)
from wyrdcraeft.services.palatalization.accuracy import PalatalizationAccuracy
from wyrdcraeft.services.palatalization.lexicon import PalatalizationLexicon
from wyrdcraeft.services.palatalization.palatalizer import Palatalizer
from wyrdcraeft.services.palatalization.rules import PalatalizationRules
from wyrdcraeft.services.palatalization.snapshot import WiktionarySnapshotFiles

#: Default directory of local held-out and tuning texts.
_DEFAULT_TEXTS_DIR: Final[Path] = Path("data/sources/.exclude")
#: Retrieval date shared by the catalog texts.
_RETRIEVED: Final[str] = "2026-12-17"
#: Combining circumflex dropped from Beowulf ``g``.
_CIRCUMFLEX: Final[str] = "\u0302"
#: Institutes gold ends at the last user-corrected line.
_INSTITUTES_GOLD_LINES: Final[int] = 84
#: Subscript vowels CLASP uses for non-metrical letters.
_BEOWULF_SUBSCRIPTS: Final[dict[str, str]] = {"ₒ": "o", "ₑ": "e", "ᵤ": "u"}


@dataclass(frozen=True)
class _CatalogText:
    """One catalog row: file, citation, role and normalization."""

    #: File name under ``--texts-dir``.
    filename: str
    #: Report title.
    title: str
    #: Edition or site citation.
    source: str
    #: ``held out`` or ``tuning``.
    role: str
    #: Text preparation and scoring extents declared in the RST sources section.
    normalization: str


#: Texts scored by this script, in report order.
_CATALOG: Final[tuple[_CatalogText, ...]] = (
    _CatalogText(
        filename="boetheus.txt",
        title="Boethius on Fame",
        source=(
            "Peter S. Baker, *Old English Aerobics*, "
            "https://www.oldenglishaerobics.net/boethius.php"
        ),
        role="held out",
        normalization="none",
    ),
    _CatalogText(
        filename="sermo lupi ad anglos.txt",
        title="Sermo Lupi ad Anglos",
        source=(
            "Peter S. Baker, *Old English Aerobics*, "
            "https://www.oldenglishaerobics.net/sermo.php"
        ),
        role="held out",
        normalization="none",
    ),
    _CatalogText(
        filename="beowulf.txt",
        title="Beowulf",
        source=(
            "CLASP, University of Oxford, poem A.4.1, "
            "https://clasp.ell.ox.ac.uk/db-latest/poem/A.4.1"
        ),
        role="held out",
        normalization="drop U+0302 on `g`; `ₒ`→`o`, `ₑ`→`e`, `ᵤ`→`u`",
    ),
    _CatalogText(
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


def main() -> None:
    """Score the catalog texts and optionally write RST or print misses."""
    args = _parse_args()
    db_path = get_canonical_db_path()
    _require_database(db_path)
    applicator = MacronApplicator(DEFAULT_MACRON_INDEX_PATH)
    lookup = FormsTableLookup(db_path)
    try:
        detector = LatinRunDetector(
            LatinFormList.load(),
            KnownOldEnglishForms(
                frozenset(applicator.index.unique)
                | frozenset(applicator.index.ambiguous),
                lookup,
            ),
        )
        results = _score_catalog(args.texts_dir, applicator, detector)
    finally:
        lookup.close()
    if args.misses is not None:
        _print_misses(results, args.misses)
    if args.output is not None:
        args.output.write_text(_render_rst(results), encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    """
    Parse catalog, output and misses options.

    Returns:
        Parsed command-line arguments.

    """
    parser = argparse.ArgumentParser(
        description="Score palatalization against local held-out texts.",
    )
    parser.add_argument(
        "--texts-dir",
        type=Path,
        default=_DEFAULT_TEXTS_DIR,
        help="Directory that holds the catalog text files",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Write the RST accuracy fragment to this path",
    )
    parser.add_argument(
        "--misses",
        type=int,
        default=None,
        help="Print each text's top N pipeline misses",
    )
    return parser.parse_args()


def _require_database(db_path: Path) -> None:
    """
    Fail unless the dictionary database has the tables scoring needs.

    Args:
        db_path: Canonical SQLite path to inspect.

    Raises:
        SystemExit: The database file is missing or required tables are empty.

    """
    try:
        require_populated_dictionary_index(
            db_path, tables=MARK_DIACRITICS_REQUIRED_TABLES
        )
    except FileNotFoundError:
        print(
            f"Dictionary database not found: {db_path}. "
            "Run `wyrdcraeft dictionary build --with-morphology`.",
            file=sys.stderr,
        )
        raise SystemExit(1) from None
    except DictionaryIndexNotPopulated as exc:
        missing = ", ".join(exc.empty_tables)
        print(
            f"Dictionary database {exc.db_path} is missing required tables: "
            f"{missing}. Run `wyrdcraeft dictionary build --with-morphology`.",
            file=sys.stderr,
        )
        raise SystemExit(1) from exc


def _score_catalog(
    texts_dir: Path,
    applicator: MacronApplicator,
    detector: LatinRunDetector,
) -> list[tuple[_CatalogText, TextAccuracy]]:
    """
    Score every catalog text in ``texts_dir``.

    Args:
        texts_dir: Directory that holds the catalog files.
        applicator: Macron applicator whose index keys feed the lexicon.
        detector: Latin-run detector built the way the CLI builds it.

    Returns:
        Catalog rows paired with their accuracy results.

    Raises:
        SystemExit: A catalog file is missing.

    """
    index = applicator.index
    lexicon = PalatalizationLexicon.load(
        index_keys=list(index.unique) + list(index.ambiguous)
    )
    scorer = PalatalizationAccuracy(
        Palatalizer(lexicon), PalatalizationRules(), detector
    )
    results: list[tuple[_CatalogText, TextAccuracy]] = []
    for entry in _CATALOG:
        path = texts_dir / entry.filename
        if not path.is_file():
            print(f"Catalog text not found: {path}", file=sys.stderr)
            raise SystemExit(1)
        raw = path.read_text(encoding="utf-8")
        text = _prepare_text(entry, raw)
        result = scorer.score(text, title=entry.title)
        if entry.role == "tuning":
            result = replace(result, latin_skipped=_latin_skipped(raw, detector))
        results.append((entry, result))
    return results


def _prepare_text(entry: _CatalogText, text: str) -> str:
    """
    Apply the catalog normalization and Institutes gold-line limit.

    Args:
        entry: Catalog row describing the text.
        text: Raw file contents.

    Returns:
        Text ready to score.

    """
    if entry.filename == "beowulf.txt":
        return _normalize_beowulf(text)
    if entry.role == "tuning":
        return "\n".join(text.splitlines()[:_INSTITUTES_GOLD_LINES])
    return text


def _latin_skipped(text: str, detector: LatinRunDetector) -> int:
    """
    Count Latin-run skips across every line of ``text``.

    Args:
        text: Full source text.
        detector: Latin-run detector built the way the CLI builds it.

    Returns:
        Number of skipped lexical tokens.

    """
    skipped = 0
    for line in text.splitlines():
        matches = list(LEXICAL_TOKEN_RE.finditer(line))
        skipped += len(
            detector.skipped_indexes(line, [match.span() for match in matches])
        )
    return skipped


def _normalize_beowulf(text: str) -> str:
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


def _print_misses(results: list[tuple[_CatalogText, TextAccuracy]], limit: int) -> None:
    """
    Print each text's top ``limit`` pipeline misses.

    Args:
        results: Catalog rows paired with accuracy results.
        limit: Maximum misses to print per text.

    """
    for entry, result in results:
        print(f"== {entry.title}")
        for (expected, got, source), count in result.misses.most_common(limit):
            print(f"   {count:3}x editor {expected} ours {got} ({source})")


def _render_rst(results: list[tuple[_CatalogText, TextAccuracy]]) -> str:
    """
    Render the RST accuracy fragment with no words from the texts.

    Args:
        results: Catalog rows paired with accuracy results.

    Returns:
        RST fragment for the documentation include.

    """
    snapshot = WiktionarySnapshotFiles().read()
    held_out = [
        (entry, result) for entry, result in results if entry.role == "held out"
    ]
    tuning = [(entry, result) for entry, result in results if entry.role == "tuning"]
    lines = [
        (
            f"Measured on {datetime.now(UTC).astimezone().date().isoformat()} "
            f"with wyrdcraeft "
            f"{wyrdcraeft.__version__}. Wiktionary snapshot retrieved "
            f"{snapshot.retrieved}."
        ),
        "",
        "Held-out texts",
        "==============",
        "",
        *_accuracy_table(held_out),
        "",
        "Tuning text",
        "===========",
        "",
        *_accuracy_table(tuning),
        "",
        "Errors by source and by rule",
        "============================",
        "",
        *_error_sections(held_out),
        "",
        "Tuning-text errors",
        "==================",
        "",
        *_error_sections(tuning),
        "",
        "Sources",
        "=======",
        "",
        *_source_sections(results),
    ]
    return "\n".join(lines) + "\n"


def _accuracy_table(
    rows: list[tuple[_CatalogText, TextAccuracy]],
) -> list[str]:
    """
    Render one RST list-table of accuracy figures.

    Args:
        rows: Catalog rows paired with accuracy results.

    Returns:
        RST lines for the table.

    """
    lines = [
        ".. list-table::",
        "   :header-rows: 1",
        "",
        "   * - Text",
        "     - c/g words",
        "     - Rules alone",
        "     - Full pipeline",
        "     - c precision",
        "     - c recall",
        "     - g precision",
        "     - g recall",
        "     - Latin skipped",
    ]
    for entry, result in rows:
        lines.extend(
            [
                f"   * - {entry.title}",
                f"     - {result.words}",
                f"     - {result.rules_accuracy:.1%}",
                f"     - {result.pipeline_accuracy:.1%}",
                f"     - {result.c.precision:.1%}",
                f"     - {result.c.recall:.1%}",
                f"     - {result.g.precision:.1%}",
                f"     - {result.g.recall:.1%}",
                f"     - {result.latin_skipped}",
            ]
        )
    return lines


def _error_sections(
    rows: list[tuple[_CatalogText, TextAccuracy]],
) -> list[str]:
    """
    Render per-text error counts by source and by rule.

    Args:
        rows: Catalog rows paired with accuracy results.

    Returns:
        RST lines for the error sections.

    """
    lines: list[str] = []
    for entry, result in rows:
        lines.extend(
            [
                entry.title,
                "-" * len(entry.title),
                "",
                "By source: " + _counter_text(result.errors_by_source),
                "",
                "By rule: " + _counter_text(result.errors_by_rule),
                "",
            ]
        )
    return lines


def _counter_text(counts: dict[str, int]) -> str:
    """
    Format a counter as ``key n`` pairs, or ``none``.

    Args:
        counts: Counts keyed by source or rule id.

    Returns:
        A comma-separated summary.

    """
    if not counts:
        return "none"
    return ", ".join(f"{key} {counts[key]}" for key in sorted(counts))


def _source_sections(
    results: list[tuple[_CatalogText, TextAccuracy]],
) -> list[str]:
    """
    Render each text's source, role and normalization from the catalog.

    Args:
        results: Catalog rows paired with accuracy results.

    Returns:
        RST lines citing the catalog, with no words from the texts.

    """
    lines: list[str] = []
    for entry, _result in results:
        lines.extend(
            [
                entry.title,
                "-" * len(entry.title),
                "",
                f"Source: {entry.source}",
                "",
                f"Role: {entry.role}",
                "",
                f"Normalization: {entry.normalization}",
                "",
                *(
                    [
                        (
                            "Palatalization is scored on lines 1-84. "
                            "Latin skipped is counted on the full file."
                        ),
                        "",
                    ]
                    if entry.role == "tuning"
                    else []
                ),
                f"Retrieved: {_RETRIEVED}",
                "",
            ]
        )
    return lines


if __name__ == "__main__":
    main()
