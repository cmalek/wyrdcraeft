"""Preflight stops an export before it can destroy or publish anything."""

from __future__ import annotations

import sqlite3
import subprocess
from pathlib import Path

import pytest

from wyrdcraeft.models.palatalization_export import ExportRequest, ExportSources
from wyrdcraeft.services.dictionary.query import DictionaryIndexNotPopulated
from wyrdcraeft.services.palatalization.catalog import AccuracyCatalog
from wyrdcraeft.services.palatalization.export import database, preflight
from wyrdcraeft.services.palatalization.export.errors import ExportError

from . import sources as tiny

#: Author date of the fixture commit, which the export must not report.
_AUTHORED: str = "2020-01-01T00:00:00+00:00"
#: Committer date of the fixture commit.
_COMMITTED: str = "2021-02-03T04:05:06+00:00"


def git(path: Path, *args: str) -> str:
    """
    Run git in a directory under ``tmp_path``.

    Args:
        path: Directory to run in.
        *args: Git arguments.

    Returns:
        Standard output, stripped.

    """
    done = subprocess.run(
        ["git", "-C", str(path), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return done.stdout.strip()


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """
    Make a checkout with one committed package.

    Args:
        tmp_path: Test directory.
        monkeypatch: Isolates git from the maintainer's configuration.

    Returns:
        The work tree.

    """
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg"))
    monkeypatch.setenv("GIT_AUTHOR_DATE", _AUTHORED)
    monkeypatch.setenv("GIT_COMMITTER_DATE", _COMMITTED)
    root = tmp_path / "repo"
    (root / "pkg").mkdir(parents=True)
    (root / "pkg" / "__init__.py").write_text("")
    git(root, "init", "-q")
    git(root, "config", "user.name", "Test")
    git(root, "config", "user.email", "test@example.invalid")
    commit(root)
    return root


def commit(repo: Path) -> None:
    """
    Commit everything in the work tree.

    Args:
        repo: Work tree.

    """
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "fixture")


def ignore(repo: Path, pattern: str) -> None:
    """
    Commit a ``.gitignore``.

    Args:
        repo: Work tree.
        pattern: Its single line.

    """
    (repo / ".gitignore").write_text(pattern + "\n")
    commit(repo)


@pytest.fixture
def data(tmp_path: Path) -> ExportSources:
    """
    Write tiny export sources outside the checkout.

    Args:
        tmp_path: Test directory.

    Returns:
        Sources with a populated ``forms`` table.

    """
    (tmp_path / "src").mkdir()
    return tiny.build(tmp_path / "src")


@pytest.fixture
def texts(tmp_path: Path) -> Path:
    """
    Write the stand-in accuracy texts.

    Args:
        tmp_path: Test directory.

    Returns:
        The texts directory.

    """
    directory = tmp_path / "texts"
    directory.mkdir()
    for entry in AccuracyCatalog.entries:
        (directory / entry.filename).write_text(
            tiny.TEXTS[entry.slug], encoding="utf-8"
        )
    return directory


@pytest.fixture
def stub_database(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Accept any database as populated.

    Args:
        monkeypatch: Replaces the database check.

    """
    monkeypatch.setattr(
        database, "require_populated_dictionary_index", lambda *_a, **_k: None
    )


def check(
    data: ExportSources,
    repo: Path,
    request: ExportRequest,
    package: str = "pkg",
) -> tuple[object, dict[str, str]]:
    """
    Run preflight against the fixture checkout.

    Args:
        data: Export sources.
        repo: Work tree.
        request: What to export.
        package: Package folder inside the work tree.

    Returns:
        Whatever preflight returns.

    """
    guard = preflight.ExportPreflight(
        data, package_dir=repo / package, catalog=AccuracyCatalog()
    )
    return guard.check(request)


def refused(
    data: ExportSources,
    repo: Path,
    request: ExportRequest,
    words: str,
    package: str = "pkg",
) -> str:
    """
    Expect a refusal that leaves the destinations as they were.

    Args:
        data: Export sources.
        repo: Work tree.
        request: What to export.
        words: Text the message must contain.
        package: Package folder inside the work tree.

    Returns:
        The error message.

    """
    destinations = [p for p in (request.out, request.local_out) if p is not None]
    existed = [path.exists() for path in destinations]
    with pytest.raises(ExportError) as caught:
        check(data, repo, request, package)
    assert words in str(caught.value)
    assert [path.exists() for path in destinations] == existed
    return str(caught.value)


def test_texts_without_local_out(data, repo, texts, tmp_path):
    request = ExportRequest(tmp_path / "out", texts, None)
    refused(data, repo, request, "--local-out")


def test_local_out_without_texts(data, repo, tmp_path):
    request = ExportRequest(tmp_path / "out", None, tmp_path / "local")
    refused(data, repo, request, "--texts-dir")


def test_non_empty_out(data, repo, tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (out / "f").write_text("keep")
    refused(data, repo, ExportRequest(out, None, None), "not empty")
    assert (out / "f").read_text() == "keep"


def test_out_is_a_file(data, repo, tmp_path):
    out = tmp_path / "out"
    out.write_text("keep")
    refused(data, repo, ExportRequest(out, None, None), "not a directory")


def test_local_inside_out_via_symlink(data, repo, texts, tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (tmp_path / "link").symlink_to(out)
    request = ExportRequest(out, texts, tmp_path / "link" / "local")
    refused(data, repo, request, "inside")


@pytest.mark.parametrize("pair", [("same", "same"), ("local/out", "local")])
def test_overlapping_destinations(data, repo, texts, tmp_path, pair):
    request = ExportRequest(tmp_path / pair[0], texts, tmp_path / pair[1])
    refused(data, repo, request, "inside")


def test_local_in_unignored_checkout(data, repo, texts, tmp_path, monkeypatch):
    monkeypatch.chdir(repo)
    request = ExportRequest(tmp_path / "out", texts, Path("local"))
    refused(data, repo, request, "git")


def test_staging_sibling_not_ignored(data, repo, texts, tmp_path):
    ignore(repo, "local-out/")
    request = ExportRequest(tmp_path / "out", texts, repo / "local-out")
    message = refused(data, repo, request, "ignore")
    assert ".local-out.wyrdcraeft-export-x" in message


def test_broken_checkout_fails_closed(data, repo, texts, tmp_path):
    broken = tmp_path / "broken"
    broken.mkdir()
    (broken / ".git").write_text("gitdir: /nonexistent\n")
    request = ExportRequest(tmp_path / "out", texts, broken / "local")
    refused(data, repo, request, "git")


def test_git_dir_variable_is_not_trusted(data, repo, texts, tmp_path, monkeypatch):
    other = tmp_path / "other"
    other.mkdir()
    git(other, "init", "-q")
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(other))
    request = ExportRequest(tmp_path / "out", texts, repo / "local")
    refused(data, repo, request, "ignore")


@pytest.mark.usefixtures("stub_database")
def test_ignored_local_out_is_allowed(data, repo, texts, tmp_path):
    ignore(repo, "ignored/")
    request = ExportRequest(tmp_path / "out", texts, repo / "ignored" / "local")
    _, raw = check(data, repo, request)
    assert raw == tiny.TEXTS


def test_empty_forms_table(data, repo, tmp_path, monkeypatch):
    def empty(db_path: Path, **_kwargs: object) -> None:
        raise DictionaryIndexNotPopulated(db_path, ("forms",))

    monkeypatch.setattr(database, "require_populated_dictionary_index", empty)
    request = ExportRequest(tmp_path / "out", None, None)
    message = refused(data, repo, request, "forms")
    assert "wyrdcraeft dictionary build --with-morphology" in message


def test_dirty_tree_lists_paths(data, repo, tmp_path):
    git(repo, "config", "status.showUntrackedFiles", "no")
    (repo / "new.txt").write_text("x")
    refused(data, repo, ExportRequest(tmp_path / "out", None, None), "new.txt")


def test_dirty_tree_lists_ten_paths(data, repo, tmp_path):
    for number in range(12):
        (repo / f"new{number:02}.txt").write_text("x")
    request = ExportRequest(tmp_path / "out", None, None)
    message = refused(data, repo, request, "new09.txt")
    assert "new10.txt" not in message


def test_package_not_tracked(data, repo, tmp_path):
    ignore(repo, "installed/")
    (repo / "installed").mkdir()
    (repo / "installed" / "__init__.py").write_text("")
    request = ExportRequest(tmp_path / "out", None, None)
    refused(data, repo, request, "checkout", package="installed")


def test_missing_text(data, repo, texts, tmp_path):
    (texts / "beowulf.txt").unlink()
    request = ExportRequest(tmp_path / "out", texts, tmp_path / "local")
    refused(data, repo, request, "beowulf.txt")


def test_non_utf8_text(data, repo, texts, tmp_path):
    (texts / "boetheus.txt").write_bytes(b"\xff")
    request = ExportRequest(tmp_path / "out", texts, tmp_path / "local")
    refused(data, repo, request, "boetheus.txt")


def test_missing_database_stays_missing(data, repo, tmp_path):
    data.db_path.unlink()
    request = ExportRequest(tmp_path / "out", None, None)
    refused(data, repo, request, "dictionary build")
    assert not data.db_path.exists()


@pytest.mark.usefixtures("stub_database")
@pytest.mark.parametrize("column", ["form_key", "formi_key"])
def test_nocase_collation(data, repo, tmp_path, column):
    data.db_path.unlink()
    columns = ", ".join(
        f"{name} text" + (" collate nocase" if name == column else "")
        for name in ("form_key", "formi_key")
    )
    connection = sqlite3.connect(data.db_path)
    with connection:
        connection.execute(f"CREATE TABLE forms ({columns})")
    connection.close()
    request = ExportRequest(tmp_path / "out", None, None)
    message = refused(data, repo, request, "collat")
    assert column in message


@pytest.mark.usefixtures("stub_database")
def test_clean_state(data, repo, tmp_path):
    state, raw = check(data, repo, ExportRequest(tmp_path / "out", None, None))
    assert state.commit == git(repo, "rev-parse", "HEAD")
    assert state.committed_at == _COMMITTED
    assert raw == {}
    assert not (tmp_path / "out").exists()


@pytest.mark.usefixtures("stub_database")
@pytest.mark.parametrize(
    "output",
    [
        "gpg: Good signature\n" + "a" * 40 + "\0" + _COMMITTED,
        "A" * 40 + "\0" + _COMMITTED,
        "a" * 41 + "\0" + _COMMITTED,
    ],
)
def test_unreadable_commit_hash(data, repo, tmp_path, monkeypatch, output):
    real = preflight._git

    def fake(path: Path, *args: str) -> subprocess.CompletedProcess[str]:
        if args[0] == "log":
            return subprocess.CompletedProcess(args, 0, output + "\n", "")
        return real(path, *args)

    monkeypatch.setattr(preflight, "_git", fake)
    refused(
        data, repo, ExportRequest(tmp_path / "out", None, None), "no full commit hash"
    )
