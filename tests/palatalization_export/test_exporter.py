"""The exporter assembles the whole tree, or nothing."""

from __future__ import annotations

import gzip
import inspect
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

from wyrdcraeft.models.palatalization_export import ExportRequest
from wyrdcraeft.services.palatalization.export.errors import ExportError
from wyrdcraeft.services.palatalization.export.exporter import PalatalizationExporter
from wyrdcraeft.services.palatalization.export.leaks import LeakCheck

from . import sources as tiny

if TYPE_CHECKING:
    from collections.abc import Callable

    from wyrdcraeft.models.palatalization_export import ExportResult, ExportSources

#: Checkout the subprocess imports the tests from.
_REPO: Path = Path(__file__).resolve().parents[2]

#: Every file of the committed tree, from the export contract.
EXPECTED_FILES: list[str] = [
    "fixtures/golden/compounds.jsonl.gz",
    "fixtures/golden/inputs/edge_tokens.txt",
    "fixtures/golden/inputs/latin_mixed_lines.txt",
    "fixtures/golden/inputs/latin_tokens.txt",
    "fixtures/golden/inputs/spellings.txt",
    "fixtures/golden/latin_classify.jsonl.gz",
    "fixtures/golden/latin_skip.jsonl.gz",
    "fixtures/golden/lexicon.jsonl.gz",
    "fixtures/golden/manifest.json",
    "fixtures/golden/palatalizer.jsonl.gz",
    "fixtures/golden/rules.jsonl.gz",
    "fixtures/golden/spelling.jsonl.gz",
    "fixtures/golden/word_parts.jsonl.gz",
    "packages/latin-detector-data/data/ATTRIBUTION.md",
    "packages/latin-detector-data/data/form_keys.txt.gz",
    "packages/latin-detector-data/data/latin_forms.txt.gz",
    "packages/latin-detector-data/data/macron_index_keys.txt",
    "packages/prica-data/data/ATTRIBUTION.md",
    "packages/prica-data/data/macron_index_keys.txt",
    "packages/prica-data/data/overrides.txt",
    "packages/prica-data/data/wiktionary_forms.txt",
    "packages/prica-data/data/wiktionary_known_words.txt",
    "packages/prica-data/data/word_list.txt",
]

#: Field names of the first record of each record file, from the contract.
_FIELDS: dict[str, list[str]] = {
    "spelling": [
        "input",
        "letters",
        "bare",
        "has_macron",
        "cg_positions",
        "dots",
        "rendered",
    ],
    "word_parts": ["input", "starts", "is_prefix"],
    "rules": ["input", "decisions", "dots"],
    "lexicon": [
        "input",
        "settled",
        "match",
        "first_element",
        "final_element",
        "is_known_word",
    ],
    "compounds": ["input", "dots"],
    "palatalizer": ["input", "settled", "output", "segments"],
    "latin_classify": [
        "input",
        "latin_fold",
        "latin_variants",
        "index_key",
        "form_key",
        "in_latin_forms",
        "in_known_old_english",
        "class",
    ],
    "latin_skip": ["line_no", "line", "tokens", "spans", "classes", "skipped"],
}

#: A line of the tiny mixed fixture, so it is in the committed tree.
_LEAKED_LINE: str = "Dominus dixit and discipulis suis.\n"


@pytest.fixture
def source_dir(tmp_path: Path) -> Path:
    """
    Built tiny sources.

    Args:
        tmp_path: Per-test directory.

    Returns:
        Their directory.

    """
    root = tmp_path / "sources"
    root.mkdir()
    tiny.build(root)
    return root


@pytest.fixture
def sources(source_dir: Path) -> ExportSources:
    """
    Tiny sources.

    Args:
        source_dir: Built source directory.

    Returns:
        Sources that point into it.

    """
    return tiny.layout(source_dir)


@pytest.fixture
def exporter_with(sources: ExportSources) -> Callable[..., PalatalizationExporter]:
    """
    Exporters whose preflight returns chosen texts.

    Args:
        sources: Tiny sources.

    Returns:
        Factory that takes overrides of the invented texts by slug.

    """

    def make(**texts: str) -> PalatalizationExporter:
        return PalatalizationExporter(
            sources, tiny.StubPreflight({**tiny.TEXTS, **texts})
        )

    return make


def _request(tmp_path: Path) -> ExportRequest:
    """
    Ask for both trees.

    Args:
        tmp_path: Per-test directory.

    Returns:
        Request with texts.

    """
    return ExportRequest(tmp_path / "out", tmp_path / "texts", tmp_path / "local")


def _nothing_left(tmp_path: Path) -> bool:
    """
    Tell whether neither destination nor any staging directory exists.

    Args:
        tmp_path: Per-test directory.

    Returns:
        Whether the failed run left nothing.

    """
    return not (
        (tmp_path / "out").exists()
        or (tmp_path / "local").exists()
        or list(tmp_path.glob(".*wyrdcraeft-export*"))
    )


def _text(path: Path) -> str:
    """
    Read an output file, decompressing ``.gz``.

    Args:
        path: File of an export tree.

    Returns:
        Its text.

    """
    data = path.read_bytes()
    return (gzip.decompress(data) if path.suffix == ".gz" else data).decode()


def _records(out: Path, name: str) -> list[dict[str, Any]]:
    """
    Read one golden record file.

    Args:
        out: Committed tree.
        name: Record file name without suffixes.

    Returns:
        Its records.

    """
    text = _text(out / f"fixtures/golden/{name}.jsonl.gz")
    return [json.loads(line) for line in text.split("\n") if line]


def test_two_runs_are_identical_and_complete(source_dir, tmp_path):
    for name, seed in (("a", "1"), ("b", "2")):  # separate processes: set order
        subprocess.run(
            [
                sys.executable,
                "-m",
                "tests.palatalization_export.sources",
                str(source_dir),
                str(tmp_path / name),
            ],
            check=True,
            cwd=_REPO,
            env={**os.environ, "PYTHONHASHSEED": seed},
        )
    files = sorted(
        p.relative_to(tmp_path / "a").as_posix()
        for p in (tmp_path / "a").rglob("*")
        if p.is_file()
    )
    assert files == EXPECTED_FILES
    assert all(
        (tmp_path / "a" / f).read_bytes() == (tmp_path / "b" / f).read_bytes()
        for f in files
    )
    manifest = json.loads((tmp_path / "a/fixtures/golden/manifest.json").read_text())
    assert set(manifest["files"]) == set(files) - {"fixtures/golden/manifest.json"}
    assert manifest["wyrdcraeft"] == {
        "commit": "a" * 40,
        "committed_at": "2026-01-02T03:04:05+00:00",
    }
    for rel, entry in manifest["files"].items():
        if rel.endswith("ATTRIBUTION.md"):
            assert entry["records"] is None
            continue
        lines = _text(tmp_path / "a" / rel).removesuffix("\n").split("\n")
        assert entry["records"] == sum(not line.startswith("#") for line in lines)


def test_each_file_holds_its_own_records(sources, tmp_path):
    out = tmp_path / "out"
    PalatalizationExporter(sources, tiny.StubPreflight()).run(
        ExportRequest(out, None, None)
    )
    for name, fields in _FIELDS.items():
        assert list(_records(out, name)[0]) == fields, name

    inputs = out / "fixtures/golden/inputs"
    spellings = (inputs / "spellings.txt").read_text(encoding="utf-8").splitlines()
    tokens = (inputs / "latin_tokens.txt").read_text(encoding="utf-8").splitlines()
    dashed = "Se\u0304c\u0307an-gear"
    assert dashed not in spellings
    assert "gear" in spellings
    assert "vigesimus" in tokens
    for name in ("spelling", "word_parts", "rules", "compounds"):
        assert [r["input"] for r in _records(out, name)] == spellings, name
    assert [r["input"] for r in _records(out, "lexicon")][::2] == spellings
    assert [r["input"] for r in _records(out, "palatalizer")][::2] == sorted(
        [*spellings, dashed]
    )
    assert [r["input"] for r in _records(out, "latin_classify")] == tokens
    assert [r["line_no"] for r in _records(out, "latin_skip")] == [2]
    for name in ("edge_tokens.txt", "latin_mixed_lines.txt"):
        assert (inputs / name).read_bytes() == (
            sources.fixtures_dir / name
        ).read_bytes()


def test_run_with_texts_publishes_both_trees(exporter_with, tmp_path):
    result = exporter_with().run(_request(tmp_path))
    manifest = json.loads((tmp_path / "local/manifest.json").read_text())
    assert set(manifest["files"]) == set(result.local)
    assert manifest["files"]["beowulf/report.on.json"]["records"] is None
    assert "institutes/skipscan.txt" in result.local
    assert sorted(result.golden) == [
        name for name in EXPECTED_FILES if name != "fixtures/golden/manifest.json"
    ]
    assert not list((tmp_path / "out").rglob("scored.txt"))


def test_progress_names_every_file(sources, tmp_path):
    seen: list[str] = []
    PalatalizationExporter(sources, tiny.StubPreflight(), progress=seen.append).run(
        ExportRequest(tmp_path / "out", None, None)
    )
    assert sorted(seen) == EXPECTED_FILES


def test_over_limit_leaves_nothing(sources, tmp_path):
    exporter = PalatalizationExporter(
        sources, tiny.StubPreflight(), max_golden_bytes=10
    )
    with pytest.raises(ExportError) as caught:
        exporter.run(ExportRequest(tmp_path / "out", None, None))
    message = str(caught.value)
    for name in EXPECTED_FILES:
        golden = name.startswith("fixtures/golden/") and "manifest" not in name
        assert (f"{name}: " in message) is golden, name
    assert _nothing_left(tmp_path)


@pytest.mark.parametrize(
    ("slug", "text"),
    [
        ("boethius", _LEAKED_LINE),
        ("sermo-lupi", _LEAKED_LINE),
        # Only the raw text holds the line: it is past the 84 gold lines.
        ("institutes", tiny.TEXTS["institutes"] + _LEAKED_LINE),
        # Only the prepared text holds it: preparing folds the subscript.
        ("beowulf", _LEAKED_LINE.replace("Do", "D\u2092")),
    ],
)
def test_leaked_text_fails_both_trees(exporter_with, tmp_path, slug, text):
    with pytest.raises(ExportError) as caught:
        exporter_with(**{slug: text}).run(_request(tmp_path))
    message = str(caught.value)
    assert "fixtures/golden/latin_skip.jsonl.gz" in message
    words = {"dominus", "dixit", "and", "discipulis", "suis"}
    assert not words & set(re.findall(r"[^\W_]+", message.lower()))
    assert _nothing_left(tmp_path)


def test_leak_through_a_data_bundle_fails(sources, exporter_with, tmp_path):
    # A comment of a copied file: no golden file holds these words.
    words = "alpha beta gamma delta epsilon"
    overrides = sources.palatalization_dir / "overrides.txt"
    with overrides.open("a", encoding="utf-8") as handle:
        handle.write(f"# {words}\n")
    with pytest.raises(ExportError) as caught:
        exporter_with(boethius=f"{words}\n").run(_request(tmp_path))
    assert str(caught.value) == (
        "Accuracy text wording found in: packages/prica-data/data/overrides.txt"
    )
    assert _nothing_left(tmp_path)


def test_size_limit_is_the_exact_golden_total(sources, tmp_path):
    def run(name: str, limit: int = 50_000_000) -> ExportResult:
        exporter = PalatalizationExporter(
            sources, tiny.StubPreflight(), max_golden_bytes=limit
        )
        return exporter.run(ExportRequest(tmp_path / name, None, None))

    total = sum(
        entry.bytes
        for name, entry in run("measure").golden.items()
        if name.startswith("fixtures/golden/")
    )
    run("exact", total)
    with pytest.raises(ExportError):
        run("over", total - 1)
    assert not (tmp_path / "over").exists()
    parameters = inspect.signature(PalatalizationExporter).parameters
    assert parameters["max_golden_bytes"].default == 50_000_000


def test_failing_leak_check_publishes_nothing(exporter_with, tmp_path, monkeypatch):
    def scan(_self: LeakCheck, _root: Path) -> list[str]:
        encoding, reason = "utf-8", "invalid start byte"
        raise UnicodeDecodeError(encoding, b"\xff", 0, 1, reason)

    monkeypatch.setattr(LeakCheck, "scan", scan)
    with pytest.raises(UnicodeDecodeError):
        exporter_with().run(_request(tmp_path))
    assert _nothing_left(tmp_path)
