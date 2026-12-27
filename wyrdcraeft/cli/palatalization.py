"""Palatalization CLI commands."""

from __future__ import annotations

from pathlib import Path

import click

import wyrdcraeft
from wyrdcraeft.models.palatalization_export import ExportRequest, ExportSources
from wyrdcraeft.paths import get_canonical_db_path
from wyrdcraeft.services.palatalization.catalog import AccuracyCatalog
from wyrdcraeft.services.palatalization.export.errors import ExportError
from wyrdcraeft.services.palatalization.export.exporter import PalatalizationExporter
from wyrdcraeft.services.palatalization.export.preflight import ExportPreflight


@click.group("palatalization")
def palatalization_group() -> None:
    """Work with the Old English c/g palatalization data."""


@palatalization_group.command(
    "export", help="Write the answer key that the TypeScript port is tested against."
)
@click.option(
    "--out",
    type=click.Path(path_type=Path),
    required=True,
    help="Empty or absent directory for the committed tree.",
)
@click.option(
    "--texts-dir",
    type=click.Path(path_type=Path),
    help="Directory that holds the accuracy texts; needs --local-out.",
)
@click.option(
    "--local-out",
    type=click.Path(path_type=Path),
    help="Empty or absent directory for the local-only tree; needs --texts-dir.",
)
def export_command(out: Path, texts_dir: Path | None, local_out: Path | None) -> None:
    """
    Write the answer key that the TypeScript port is tested against.

    Args:
        out: Destination of the committed tree.
        texts_dir: Directory that holds the accuracy texts, if given.
        local_out: Destination of the local-only tree, if given.

    """
    package_dir = Path(wyrdcraeft.__file__).parent
    sources = ExportSources.default(
        repo_root=package_dir.parent, db_path=get_canonical_db_path()
    )
    exporter = PalatalizationExporter(
        sources,
        ExportPreflight(sources, package_dir=package_dir, catalog=AccuracyCatalog()),
        progress=lambda name: click.echo(name, err=True),
    )
    try:
        exporter.run(ExportRequest(out, texts_dir, local_out))
    except ExportError as exc:
        click.echo(f"Error: {exc}", err=True)
        # Cleanup names what it could not delete, perhaps leaked wording, in notes.
        for note in getattr(exc, "__notes__", ()):
            click.echo(note, err=True)
        raise click.exceptions.Exit(1) from exc
