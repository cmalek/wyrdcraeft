"""The ``palatalization export`` command."""

from __future__ import annotations

from pathlib import Path

import pytest

import wyrdcraeft
from wyrdcraeft.cli import palatalization
from wyrdcraeft.cli.cli import cli, should_run_database_readiness_gate
from wyrdcraeft.models.palatalization_export import ExportRequest, ExportResult
from wyrdcraeft.services.palatalization.export.errors import ExportError


@pytest.fixture(autouse=True)
def database(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """
    Keep the command away from the real app data directory.

    Args:
        tmp_path: Per-test directory.
        monkeypatch: Replaces the path lookup.

    Returns:
        The path the command is given.

    """
    path = tmp_path / "wyrdcraeft.sqlite3"
    monkeypatch.setattr(palatalization, "get_canonical_db_path", lambda: path)
    return path


def test_palatalization_skips_the_database_gate():
    assert not should_run_database_readiness_gate("palatalization")


def test_cli_reports_export_error(runner, tmp_path):
    (tmp_path / "out").mkdir()
    (tmp_path / "out/f").write_text("x")
    result = runner.invoke(
        cli, ["palatalization", "export", "--out", str(tmp_path / "out")]
    )
    assert result.exit_code == 1
    assert result.stderr == f"Error: --out {tmp_path.resolve() / 'out'} is not empty.\n"


def test_cli_exports_the_running_checkout(runner, monkeypatch, database):
    seen = {}

    class Exporter:
        def __init__(self, sources, preflight, *, progress):
            seen.update(sources=sources, preflight=preflight, progress=progress)

        def run(self, request):
            seen["request"] = request
            seen["progress"]("fixtures/golden/rules.jsonl.gz")
            return ExportResult({}, {})

    monkeypatch.setattr(palatalization, "PalatalizationExporter", Exporter)
    result = runner.invoke(
        cli,
        [
            "palatalization",
            "export",
            "--out",
            "o",
            "--texts-dir",
            "t",
            "--local-out",
            "l",
        ],
    )
    assert result.exit_code == 0, result.output
    assert result.stderr == "fixtures/golden/rules.jsonl.gz\n"
    root = Path(wyrdcraeft.__file__).parent.parent
    assert seen["sources"].repo_root == root
    assert seen["preflight"]._package_dir == root / "wyrdcraeft"
    assert seen["sources"].db_path == database
    assert seen["request"] == ExportRequest(Path("o"), Path("t"), Path("l"))


def test_cli_reports_what_cleanup_left_behind(runner, monkeypatch):
    class Exporter:
        def __init__(self, sources, preflight, *, progress):
            pass

        def run(self, _request):
            msg = "leak"
            error = ExportError(msg)
            error.add_note("left behind: a")
            error.add_note("left behind: b")
            raise error

    monkeypatch.setattr(palatalization, "PalatalizationExporter", Exporter)
    result = runner.invoke(cli, ["palatalization", "export", "--out", "o"])
    assert result.exit_code == 1
    assert result.stderr == "Error: leak\nleft behind: a\nleft behind: b\n"
