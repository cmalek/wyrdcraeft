"""Tests for the local-only accuracy output."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest

from tests.palatalization_export import sources as tiny
from wyrdcraeft.services.palatalization.catalog import AccuracyCatalog
from wyrdcraeft.services.palatalization.export.local import LocalOutput
from wyrdcraeft.services.palatalization.export.writer import TreeWriter
from wyrdcraeft.services.palatalization.wiring import PalatalizationServices

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

#: Files of every text; a tuning text adds ``skipscan.txt``.
_FILES: set[str] = {
    "scored.txt",
    "report.on.json",
    "report.off.json",
    "segments.on.jsonl",
    "segments.off.jsonl",
    "skips.jsonl",
}

#: Report of the Boethius stand-in with the detector.
_BOETHIUS_ON: dict[str, Any] = {
    "title": "Boethius on Fame",
    "words": 9,
    "rules_correct": 4,
    "pipeline_correct": 3,
    "c": {"true_positive": 1, "false_positive": 2, "false_negative": 3},
    "g": {"true_positive": 0, "false_positive": 1, "false_negative": 0},
    "errors_by_source": {"override": 1, "rules": 4, "word_list": 1},
    "errors_by_rule": {"c2": 3, "c7": 1},
    "misses": [
        ["ċēne", "cēne", "rules", 2],
        ["cild", "ċild", "rules", 1],
        ["dæg", "dæġ", "word_list", 1],
        ["ic", "iċ", "override", 1],
        ["sēċan", "sēcan", "rules", 1],
    ],
    "latin_skipped": 4,
}


@pytest.fixture
def services(tmp_path: Path) -> Iterator[PalatalizationServices]:
    """
    Production services over the tiny sources.

    Args:
        tmp_path: Per-test directory.

    Yields:
        Open services.

    """
    sources = tiny.build(tmp_path)
    with PalatalizationServices.load(
        sources.db_path,
        palatalization_dir=sources.palatalization_dir,
        macron_index=sources.macron_index,
        latin_forms=sources.latin_forms,
    ) as loaded:
        yield loaded


@pytest.fixture
def local_dir(tmp_path: Path, services: PalatalizationServices) -> Path:
    """
    Local tree written from the invented texts.

    Args:
        tmp_path: Per-test directory.
        services: Production services over the tiny sources.

    Returns:
        Root of the written tree.

    """
    root = tmp_path / "local"
    LocalOutput(services, AccuracyCatalog()).write(TreeWriter(root), tiny.TEXTS)
    return root


def _records(path: Path) -> list[dict[str, Any]]:
    """
    Read a JSONL file.

    Args:
        path: File to read.

    Returns:
        One object per line.

    """
    return [json.loads(line) for line in path.read_text("utf-8").splitlines()]


def _report(path: Path) -> dict[str, Any]:
    """
    Read a report file.

    Args:
        path: File to read.

    Returns:
        The report object.

    """
    return json.loads(path.read_text("utf-8"))


def test_local_tree_layout(local_dir: Path) -> None:
    assert {p.name for p in local_dir.iterdir()} == set(tiny.TEXTS)
    for slug in ("boethius", "sermo-lupi", "beowulf"):
        assert {p.name for p in (local_dir / slug).iterdir()} == _FILES
    assert {p.name for p in (local_dir / "institutes").iterdir()} == {
        *_FILES,
        "skipscan.txt",
    }


def test_scored_is_prepared_and_skipscan_is_raw(local_dir: Path) -> None:
    institutes = local_dir / "institutes"
    raw = tiny.TEXTS["institutes"]
    assert (institutes / "skipscan.txt").read_bytes() == raw.encode()
    assert (institutes / "scored.txt").read_bytes() == "\n".join(
        ["Se cyning sceal ċild lufian."] * 84
    ).encode()
    assert (local_dir / "beowulf/scored.txt").read_bytes() == (
        "Hwæt, god Cyning geaf gold.\n".encode()
    )


def test_institutes_skips_list_scored_then_full(local_dir: Path) -> None:
    records = _records(local_dir / "institutes/skips.jsonl")
    assert [r["line_no"] for r in records] == [*range(1, 85), *range(1, 91)]


def test_skip_record(local_dir: Path) -> None:
    records = _records(local_dir / "boethius/skips.jsonl")
    assert list(records[1]) == ["line_no", "spans", "skipped"]
    assert records[1] == {
        "line_no": 2,
        "spans": [[0, 4], [5, 14], [15, 28], [29, 32]],
        "skipped": [0, 1, 2, 3],
    }
    assert [r["line_no"] for r in records] == [1, 2, 3]


def test_segment_records(local_dir: Path) -> None:
    on = _records(local_dir / "boethius/segments.on.jsonl")
    off = _records(local_dir / "boethius/segments.off.jsonl")
    assert list(on[-1]) == [
        "line_no",
        "token_index",
        "segment",
        "gold",
        "pipeline",
        "source",
        "rules",
    ]
    assert on[-1] == {
        "line_no": 3,
        "token_index": 4,
        "segment": "ic",
        "gold": [False],
        "pipeline": [True],
        "source": "override",
        "rules": [False],
    }
    assert [r["segment"] for r in on if r["line_no"] == 2] == []
    assert [r["segment"] for r in off if r["line_no"] == 2] == [
        "vigesimus",
        "quadragesimus",
    ]
    assert (len(on), len(off)) == (9, 11)


def test_segments_keep_the_spelling_of_the_prepared_text(local_dir: Path) -> None:
    boethius = _records(local_dir / "boethius/segments.on.jsonl")
    assert [r["segment"] for r in boethius] == [
        "dæg",
        "sēċan",
        "ċēne",
        "cyning",
        "ċild",
        "cild",
        "ċēne",
        "gā",
        "ic",
    ]
    for mode in ("on", "off"):
        beowulf = _records(local_dir / f"beowulf/segments.{mode}.jsonl")
        assert [r["segment"] for r in beowulf] == ["god", "Cyning", "geaf", "gold"]


def test_segments_stop_at_the_gold_lines(local_dir: Path) -> None:
    for mode in ("on", "off"):
        records = _records(local_dir / f"institutes/segments.{mode}.jsonl")
        assert records[-1]["line_no"] == 84


def test_report_on(local_dir: Path) -> None:
    report = _report(local_dir / "boethius/report.on.json")
    assert report == _BOETHIUS_ON
    # Equality ignores key order; the contract does not.
    assert list(report) == list(_BOETHIUS_ON)
    for name in ("c", "g", "errors_by_source", "errors_by_rule"):
        assert list(report[name]) == list(_BOETHIUS_ON[name])


def test_report_off_scores_latin_and_skips_nothing(local_dir: Path) -> None:
    report = _report(local_dir / "boethius/report.off.json")
    assert report["title"] == "Boethius on Fame"
    assert (report["words"], report["pipeline_correct"]) == (11, 4)
    assert (report["rules_correct"], report["latin_skipped"]) == (5, 0)
    institutes = _report(local_dir / "institutes/report.off.json")
    assert (institutes["words"], institutes["latin_skipped"]) == (252, 0)


def test_tuning_report_on_counts_skips_in_the_whole_text(local_dir: Path) -> None:
    report = _report(local_dir / "institutes/report.on.json")
    assert (report["words"], report["latin_skipped"]) == (252, 24)


def test_manifest_counts_lines_but_not_reports(
    tmp_path: Path, services: PalatalizationServices
) -> None:
    writer = TreeWriter(tmp_path / "local")
    LocalOutput(services, AccuracyCatalog()).write(writer, tiny.TEXTS)
    records = {name: entry.records for name, entry in writer.entries.items()}
    assert records["boethius/report.on.json"] is None
    assert records["boethius/report.off.json"] is None
    assert records["boethius/segments.on.jsonl"] == 9
    assert records["institutes/skips.jsonl"] == 174
