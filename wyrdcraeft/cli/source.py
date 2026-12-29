from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import click
from rich.progress import (
    BarColumn,
    Progress,
    SpinnerColumn,
    TaskProgressColumn,
    TextColumn,
)

from ..models import TextMetadata
from ..paths import get_canonical_db_path
from ..services.dictionary.query import (
    MARK_DIACRITICS_REQUIRED_TABLES,
    DictionaryIndexNotPopulated,
    require_populated_dictionary_index,
)
from ..services.ingest.pipeline import DocumentIngestor
from ..services.latin.detector import LatinRunDetector
from ..services.latin.forms import LatinFormList
from ..services.latin.known_old_english import FormsTableLookup, KnownOldEnglishForms
from ..services.markup import DiacriticRestorer, MacronApplicator
from .utils import console, print_error, print_info

if TYPE_CHECKING:
    from collections.abc import Sequence

    from pydantic import BaseModel

    from ..models.diacritics import AmbiguityPolicy, DiacriticRestorationResult
    from ..settings import Settings


@click.group(name="source", help="OE Source text-related commands.")
@click.pass_context
def reading_group(ctx: click.Context) -> None:
    """
    OE Source text-related commands.

    Args:
        ctx: Click context of the command.

    """


@reading_group.command(name="convert", help="Convert a source document to JSON.")
@click.argument("source", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.argument("output", type=click.Path(path_type=Path))
@click.option("--title", type=str, help="Title of the text")
@click.pass_context
def reading_convert(
    ctx: click.Context,
    source: Path,
    output: Path,
    title: str | None,
) -> None:
    """
    Convert a source document to JSON.

    Args:
        ctx: Click context with CLI runtime options.
        source: Existing local source file path.
        output: Destination path for the JSON document.
        title: Optional title override for the text metadata.

    """
    metadata = TextMetadata(
        title=title or source.stem,
        source=str(source),
    )

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        TextColumn("{task.fields[phase]}"),
        console=console,
    ) as progress:
        task = progress.add_task("Processing...", total=1, phase="")

        def progress_callback(
            current: int, total: int, message: str | None = None
        ) -> None:
            phase_label = ""
            if message:
                m_lower = message.lower()
                if any(
                    x in m_lower
                    for x in [
                        "loading",
                        "normalizing",
                        "filtering",
                        "parsing",
                        "pre-parsing",
                    ]
                ):
                    phase_label = "[bold blue]Analyzing[/bold blue]"
                elif "found" in m_lower and "chunks" in m_lower:
                    phase_label = "[bold cyan]Planning[/bold cyan]"
                elif "extracting" in m_lower or "extraction" in m_lower:
                    phase_label = "[bold green]Extracting[/bold green]"
                elif "complete" in m_lower:
                    phase_label = "[bold green]Complete[/bold green]"
                else:
                    phase_label = f"[dim]{message}[/dim]"

            progress.update(
                task,
                total=total,
                completed=current,
                description=message or "Processing...",
                phase=f" {phase_label}" if phase_label else "",
            )

        try:
            doc = DocumentIngestor().ingest(
                source_path=source,
                metadata=metadata,
                progress_callback=progress_callback,
            )

            output.write_text(doc.model_dump_json(indent=2), encoding="utf-8")

            if not ctx.obj.get("quiet"):
                print_info(f"Successfully converted {source} to {output}")
        except Exception as e:
            if ctx.obj.get("verbose"):
                raise
            print_error(f"Conversion failed: {e}")
            sys.exit(1)


def _mark_diacritics_derived_path(source: Path, infix: str) -> Path:
    """
    Derive output path from source: stem + infix + suffix (e.g. poem.fixed.txt).

    Args:
        source: Input text path.
        infix: Filename infix inserted before the suffix.

    Returns:
        Derived output path in the same directory as ``source``.

    """
    return source.parent / (source.stem + infix + source.suffix)


def _canonical_mark_diacritics_db_path(ctx: click.Context) -> Path:
    """
    Resolve the canonical dictionary database path for mark-diacritics.

    Args:
        ctx: Click context holding loaded settings.

    Returns:
        Canonical SQLite path under the configured app data directory.

    """
    settings: Settings | None = ctx.obj.get("settings")
    return get_canonical_db_path(
        app_data_dir=settings.app_data_dir if settings is not None else None
    )


def _require_mark_diacritics_database(db_path: Path) -> None:
    """
    Fail unless the dictionary database has the tables mark-diacritics needs.

    Args:
        db_path: Canonical SQLite path to inspect.

    Raises:
        click.ClickException: The database file is missing or required tables
            are empty.

    """
    try:
        require_populated_dictionary_index(
            db_path, tables=MARK_DIACRITICS_REQUIRED_TABLES
        )
    except FileNotFoundError as exc:
        msg = (
            f"Dictionary database not found: {db_path}. "
            "Run `wyrdcraeft dictionary build --with-morphology`."
        )
        raise click.ClickException(msg) from exc
    except DictionaryIndexNotPopulated as exc:
        missing = ", ".join(exc.empty_tables)
        msg = (
            f"Dictionary database {exc.db_path} is missing required tables: "
            f"{missing}. Run `wyrdcraeft dictionary build --with-morphology`."
        )
        raise click.ClickException(msg) from exc


def _latin_run_detector(
    applicator: MacronApplicator, db_path: Path
) -> tuple[LatinRunDetector, FormsTableLookup]:
    """
    Build a Latin-run detector bound to the macron index and forms table.

    Args:
        applicator: Macron applicator whose index keys count as known OE.
        db_path: Canonical SQLite path that holds the ``forms`` table.

    Returns:
        Detector and the open forms lookup. The caller must close the lookup.

    """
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
    except Exception:
        lookup.close()
        raise
    return detector, lookup


def _resolve_mark_diacritics_paths(
    source: Path,
    *,
    output: Path | None,
    ambiguities_output: Path | None,
    unknown_output: Path | None,
    unaligned_output: Path | None,
) -> tuple[Path, Path, Path, Path]:
    """
    Resolve mark-diacritics output paths, filling omitted ones from ``source``.

    Args:
        source: Input text file path.

    Keyword Args:
        output: Marked output text file path, or ``None`` for the default.
        ambiguities_output: Ambiguity report path, or ``None`` for the default.
        unknown_output: Unknown-words report path, or ``None`` for the default.
        unaligned_output: Unaligned-words report path, or ``None`` for the default.

    Returns:
        ``(output, ambiguities, unknown, unaligned)`` paths.

    """
    resolved_output = (
        output
        if output is not None
        else _mark_diacritics_derived_path(source, ".fixed")
    )
    resolved_ambiguities = (
        ambiguities_output
        if ambiguities_output is not None
        else _mark_diacritics_derived_path(source, ".anomalies")
    )
    resolved_unknown = (
        unknown_output
        if unknown_output is not None
        else _mark_diacritics_derived_path(source, ".unknown")
    )
    resolved_unaligned = (
        unaligned_output
        if unaligned_output is not None
        else _mark_diacritics_derived_path(source, ".unaligned")
    )
    return resolved_output, resolved_ambiguities, resolved_unknown, resolved_unaligned


def _read_mark_diacritics_source(source: Path) -> str:
    """
    Read the mark-diacritics source file as UTF-8 text.

    Args:
        source: Input text file path.

    Raises:
        click.ClickException: The source file cannot be read.

    Returns:
        The source text.

    """
    try:
        return source.read_text(encoding="utf-8")
    except OSError as e:
        msg = f"Failed to read source file {source}: {e}"
        raise click.ClickException(msg) from e


def _restore_mark_diacritics(
    text: str,
    *,
    db_path: Path,
    ambiguity_policy: AmbiguityPolicy,
    no_latin_detection: bool,
) -> DiacriticRestorationResult:
    """
    Restore diacritics in ``text``, optionally skipping Latin runs.

    Args:
        text: Source text to restore.

    Keyword Args:
        db_path: Canonical SQLite path that holds the ``forms`` table.
        ambiguity_policy: ``auto``, ``leave`` or ``union``.
        no_latin_detection: Mark Latin runs as if they were Old English.

    Returns:
        The restoration result, including reports and the Latin skip count.

    """
    applicator = MacronApplicator(policy=ambiguity_policy)
    lookup: FormsTableLookup | None = None
    detector: LatinRunDetector | None = None
    try:
        if not no_latin_detection:
            detector, lookup = _latin_run_detector(applicator, db_path)
        restorer = DiacriticRestorer(
            macron_applicator=applicator, latin_detector=detector
        )
        return restorer.restore_text(text)
    finally:
        if lookup is not None:
            lookup.close()


def _write_json_report(path: Path, records: Sequence[BaseModel]) -> None:
    """
    Write ``records`` as indented JSON to ``path``.

    Args:
        path: Destination JSON path.
        records: Pydantic models to dump.

    Side Effects:
        Creates the parent directory when needed and overwrites ``path``.

    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            [item.model_dump() for item in records],
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def _write_mark_diacritics_outputs(
    result: DiacriticRestorationResult,
    *,
    output: Path,
    ambiguities: Path,
    unknown: Path,
    unaligned: Path,
) -> None:
    """
    Write the marked text and the three JSON reports.

    Args:
        result: Restoration result to persist.

    Keyword Args:
        output: Marked output text file path.
        ambiguities: Ambiguity report JSON path.
        unknown: Unknown-words report JSON path.
        unaligned: Unaligned-words report JSON path.

    Side Effects:
        Creates parent directories when needed and overwrites the four paths.

    """
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(result.marked_text, encoding="utf-8")
    _write_json_report(ambiguities, result.ambiguities)
    _write_json_report(unknown, result.unknowns)
    _write_json_report(unaligned, result.unaligned)


@reading_group.command(
    name="mark-diacritics",
    help=(
        "Add macrons and dot diacritics to an Old English text file, "
        "never altering existing characters."
    ),
)
@click.argument("source", type=click.Path(exists=True, path_type=Path))
@click.argument(
    "output",
    required=False,
    default=None,
    type=click.Path(path_type=Path),
)
@click.option(
    "--ambiguities-output",
    type=click.Path(path_type=Path),
    default=None,
    help="Ambiguity report JSON path. Default: stem.anomalies + input extension.",
)
@click.option(
    "--unknown-output",
    type=click.Path(path_type=Path),
    default=None,
    help="Unrecognized-words JSON path. Default: stem.unknown + input extension.",
)
@click.option(
    "--unaligned-output",
    type=click.Path(path_type=Path),
    default=None,
    help=(
        "Unaligned-words JSON path (index form could not be matched to the "
        "source; token left unchanged). Default: stem.unaligned + input extension."
    ),
)
@click.option(
    "--ambiguity-policy",
    type=click.Choice(["auto", "leave", "union"]),
    default="auto",
    show_default=True,
    help=(
        "How to treat ambiguous words. auto: mark the likely ones (hyphenated or "
        "long words) and report them; leave: change nothing; union: mark every "
        "one with all the marks its options have (a guess)."
    ),
)
@click.option(
    "--no-latin-detection",
    is_flag=True,
    help="Mark Latin runs as if they were Old English.",
)
@click.pass_context
def reading_mark_diacritics(  # noqa: PLR0913, PLR0917
    ctx: click.Context,
    source: Path,
    output: Path | None,
    ambiguities_output: Path | None,
    unknown_output: Path | None,
    unaligned_output: Path | None,
    ambiguity_policy: AmbiguityPolicy,
    no_latin_detection: bool,
) -> None:
    """
    Restore diacritics in a source text and emit ambiguity and unknown-word reports.

    Omitted output paths default to the input directory using the input
    filename stem and extension (e.g. poem.txt -> poem.fixed.txt).

    Args:
        ctx: Click context with CLI runtime options.
        source: Input text file path.
        output: Marked output text file path. Default: stem + '.fixed' + extension.
        ambiguities_output: Output path for ambiguity report JSON.
        unknown_output: Output path for unrecognized-words report JSON.
        unaligned_output: Output path for unaligned-words report JSON.
        ambiguity_policy: ``auto``, ``leave`` or ``union``; guessed tokens stay in
            the ambiguity report with the form written and the policy.
        no_latin_detection: Mark Latin runs as if they were Old English.

    """
    resolved_output, resolved_ambiguities, resolved_unknown, resolved_unaligned = (
        _resolve_mark_diacritics_paths(
            source,
            output=output,
            ambiguities_output=ambiguities_output,
            unknown_output=unknown_output,
            unaligned_output=unaligned_output,
        )
    )
    db_path = _canonical_mark_diacritics_db_path(ctx)
    _require_mark_diacritics_database(db_path)
    text = _read_mark_diacritics_source(source)
    result = _restore_mark_diacritics(
        text,
        db_path=db_path,
        ambiguity_policy=ambiguity_policy,
        no_latin_detection=no_latin_detection,
    )
    _write_mark_diacritics_outputs(
        result,
        output=resolved_output,
        ambiguities=resolved_ambiguities,
        unknown=resolved_unknown,
        unaligned=resolved_unaligned,
    )
    print_info(
        f"Successfully marked diacritics for {source} -> {resolved_output}. "
        f"Ambiguities: {len(result.ambiguities)}, Unknowns: {len(result.unknowns)}, "
        f"Unaligned: {len(result.unaligned)}, "
        f"Guessed: {sum(1 for a in result.ambiguities if a.policy)}, "
        f"Latin skipped: {result.latin_skipped}"
    )
