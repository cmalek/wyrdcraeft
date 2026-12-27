"""The local-only output for the copyrighted accuracy texts."""

from __future__ import annotations

from dataclasses import asdict
from typing import TYPE_CHECKING

from wyrdcraeft.services.palatalization.export.writer import encode_record

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Mapping

    from wyrdcraeft.models.palatalization import CatalogText, TextAccuracy
    from wyrdcraeft.services.palatalization.accuracy import PalatalizationAccuracy
    from wyrdcraeft.services.palatalization.catalog import AccuracyCatalog
    from wyrdcraeft.services.palatalization.export.writer import TreeWriter
    from wyrdcraeft.services.palatalization.wiring import PalatalizationServices


class LocalOutput:
    """
    Write what the production scorers return for each accuracy text.

    Everything written here holds or derives from copyrighted text, so the
    writer's tree must never be the committed one.

    Args:
        services: Wired production services, kept open by the caller.
        catalog: Accuracy texts, their normalization and scoring.

    """

    def __init__(
        self, services: PalatalizationServices, catalog: AccuracyCatalog
    ) -> None:
        """
        Bind the production services and the catalog.

        Args:
            services: Wired production services.
            catalog: Accuracy texts, their normalization and scoring.

        """
        #: Production services that own the scorers.
        self._services = services
        #: Accuracy texts and how each one is scored.
        self._catalog = catalog

    def write(self, writer: TreeWriter, texts: Mapping[str, str]) -> None:
        """
        Write one directory per catalog text.

        Side Effects:
            Writes files into the writer's tree.

        Args:
            writer: Writer of the local tree.
            texts: Raw file content of every catalog text, keyed by slug.

        Raises:
            KeyError: A catalog text is missing from ``texts``.

        """
        for entry in self._catalog.entries:
            self._write_text(writer, entry, texts[entry.slug])

    def _write_text(self, writer: TreeWriter, entry: CatalogText, raw: str) -> None:
        """
        Write the texts, reports, segments and skips of one catalog text.

        Side Effects:
            Writes files into the writer's tree.

        Args:
            writer: Writer of the local tree.
            entry: Catalog row describing the text.
            raw: Raw file content.

        """
        slug = entry.slug
        scored = self._catalog.prepare(entry, raw)
        writer.write_bytes(f"{slug}/scored.txt", scored.encode())
        # A tuning text's Latin skips are counted on the whole file.
        scanned = [scored]
        if entry.role == "tuning":
            writer.write_bytes(f"{slug}/skipscan.txt", raw.encode())
            scanned.append(raw)

        on = self._services.scorer
        off = self._services.scorer_without_detector
        reports = {
            "on": self._catalog.score(entry, raw, on),
            "off": off.score(scored, title=entry.title),
        }
        for mode, scorer in (("on", on), ("off", off)):
            writer.write_json(f"{slug}/report.{mode}.json", _report(reports[mode]))
            _write_jsonl(
                writer, f"{slug}/segments.{mode}.jsonl", _segments(scorer, scored)
            )
        _write_jsonl(writer, f"{slug}/skips.jsonl", _skips(on, scanned))


def _write_jsonl(
    writer: TreeWriter, rel: str, records: Iterable[Mapping[str, object]]
) -> None:
    """
    Write records as an uncompressed JSONL file.

    Side Effects:
        Writes the file into the writer's tree.

    Args:
        writer: Writer of the local tree.
        rel: Path relative to the tree.
        records: Records in file order.

    """
    writer.write_lines(
        rel, (encode_record(record).removesuffix("\n") for record in records)
    )


def _report(result: TextAccuracy) -> dict[str, object]:
    """
    Spell one text's counts in the contract's field order.

    Args:
        result: Scores of one text.

    Returns:
        The report object, without the derived ratios.

    """
    misses = sorted(result.misses.items(), key=lambda item: (-item[1], item[0]))
    return {
        "title": result.title,
        "words": result.words,
        "rules_correct": result.rules_correct,
        "pipeline_correct": result.pipeline_correct,
        "c": asdict(result.c),
        "g": asdict(result.g),
        "errors_by_source": dict(sorted(result.errors_by_source.items())),
        "errors_by_rule": dict(sorted(result.errors_by_rule.items())),
        "misses": [[*miss, count] for miss, count in misses],
        "latin_skipped": result.latin_skipped,
    }


def _segments(scorer: PalatalizationAccuracy, text: str) -> Iterator[dict[str, object]]:
    """
    List every segment a scorer scores.

    Args:
        scorer: Scorer with or without the Latin detector.
        text: Prepared text.

    Yields:
        One record per segment, in text order.

    """
    for line in scorer.lines(text):
        for segment in line.segments:
            yield {
                "line_no": line.skips.line_no,
                "token_index": segment.token_index,
                "segment": segment.segment,
                "gold": list(segment.gold),
                "pipeline": list(segment.pipeline),
                "source": segment.source,
                "rules": list(segment.rules),
            }


def _skips(
    scorer: PalatalizationAccuracy, texts: Iterable[str]
) -> Iterator[dict[str, object]]:
    """
    List the token spans and Latin skips of every line.

    Args:
        scorer: Scorer with the Latin detector.
        texts: Texts in file order; ``line_no`` restarts with each one.

    Yields:
        One record per line.

    """
    for text in texts:
        for skips in scorer.skips(text):
            yield {
                "line_no": skips.line_no,
                "spans": [list(span) for span in skips.spans],
                "skipped": sorted(skips.skipped),
            }
