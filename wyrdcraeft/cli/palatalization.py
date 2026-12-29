"""Palatalization CLI commands."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

import click

import wyrdcraeft
from wyrdcraeft.models.palatalization_export import ExportRequest, ExportSources
from wyrdcraeft.paths import get_canonical_db_path
from wyrdcraeft.services.palatalization.catalog import AccuracyCatalog
from wyrdcraeft.services.palatalization.export.database import ExportDatabase
from wyrdcraeft.services.palatalization.export.errors import ExportError
from wyrdcraeft.services.palatalization.export.exporter import PalatalizationExporter
from wyrdcraeft.services.palatalization.export.preflight import ExportPreflight
from wyrdcraeft.services.palatalization.export.writer import encode_record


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


@palatalization_group.command(
    "fingerprint", help="Print what an export would record about the database."
)
@click.option("--json", "as_json", is_flag=True, help="Print the manifest block.")
def fingerprint_command(as_json: bool) -> None:
    """
    Print what an export would record about the database.

    Args:
        as_json: Whether to print the manifests' ``database`` block.

    """
    try:
        fingerprint = ExportDatabase(get_canonical_db_path()).fingerprint()
    except ExportError as exc:
        click.echo(f"Error: {exc}", err=True)
        raise click.exceptions.Exit(1) from exc
    if as_json:
        click.echo(encode_record(asdict(fingerprint)), nl=False)
        return
    click.echo(f"forms_keys: {fingerprint.forms_keys}")
    click.echo(f"forms_keys_sha256: {fingerprint.forms_keys_sha256}")
