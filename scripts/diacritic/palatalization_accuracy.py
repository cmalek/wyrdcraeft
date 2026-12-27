"""Score palatalization against local held-out and tuning texts."""

from __future__ import annotations

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Final

import wyrdcraeft
from wyrdcraeft.paths import get_canonical_db_path
from wyrdcraeft.services.dictionary.query import (
    MARK_DIACRITICS_REQUIRED_TABLES,
    DictionaryIndexNotPopulated,
    require_populated_dictionary_index,
)
from wyrdcraeft.services.palatalization.catalog import AccuracyCatalog
from wyrdcraeft.services.palatalization.snapshot import WiktionarySnapshotFiles
from wyrdcraeft.services.palatalization.wiring import PalatalizationServices

if TYPE_CHECKING:
    from wyrdcraeft.models.palatalization import CatalogText, TextAccuracy
    from wyrdcraeft.services.palatalization.accuracy import PalatalizationAccuracy

#: Default directory of local held-out and tuning texts.
_DEFAULT_TEXTS_DIR: Final[Path] = Path("data/sources/.exclude")
#: Retrieval date shared by the catalog texts.
_RETRIEVED: Final[str] = "2026-12-17"


def main() -> None:
    """Score the catalog texts and optionally write RST or print misses."""
    args = _parse_args()
    db_path = get_canonical_db_path()
    _require_database(db_path)
    with PalatalizationServices.load(db_path) as services:
        results = _score_catalog(args.texts_dir, services.scorer)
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
    scorer: PalatalizationAccuracy,
) -> list[tuple[CatalogText, TextAccuracy]]:
    """
    Score every catalog text in ``texts_dir``.

    Args:
        texts_dir: Directory that holds the catalog files.
        scorer: Scorer built the way the CLI builds its pipeline.

    Returns:
        Catalog rows paired with their accuracy results.

    Raises:
        SystemExit: A catalog file is missing.

    """
    catalog = AccuracyCatalog()
    results: list[tuple[CatalogText, TextAccuracy]] = []
    for entry in catalog.entries:
        path = texts_dir / entry.filename
        if not path.is_file():
            print(f"Catalog text not found: {path}", file=sys.stderr)
            raise SystemExit(1)
        raw = path.read_text(encoding="utf-8")
        results.append((entry, catalog.score(entry, raw, scorer)))
    return results


def _print_misses(results: list[tuple[CatalogText, TextAccuracy]], limit: int) -> None:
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


def _render_rst(results: list[tuple[CatalogText, TextAccuracy]]) -> str:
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
    rows: list[tuple[CatalogText, TextAccuracy]],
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
    rows: list[tuple[CatalogText, TextAccuracy]],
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
    results: list[tuple[CatalogText, TextAccuracy]],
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
