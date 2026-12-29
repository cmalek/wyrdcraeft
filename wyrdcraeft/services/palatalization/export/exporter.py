"""Assemble the export trees from the export's collaborators."""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

from wyrdcraeft.models.palatalization_export import ExportResult
from wyrdcraeft.services.palatalization.catalog import AccuracyCatalog
from wyrdcraeft.services.palatalization.export.bundles import DataBundles
from wyrdcraeft.services.palatalization.export.errors import ExportError
from wyrdcraeft.services.palatalization.export.inputs import InputSets
from wyrdcraeft.services.palatalization.export.leaks import LeakCheck
from wyrdcraeft.services.palatalization.export.local import LocalOutput
from wyrdcraeft.services.palatalization.export.records import GoldenRecords
from wyrdcraeft.services.palatalization.export.staging import StagedTrees
from wyrdcraeft.services.palatalization.export.writer import TreeWriter
from wyrdcraeft.services.palatalization.wiring import PalatalizationServices

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    from wyrdcraeft.models.palatalization_export import (
        ExportRequest,
        ExportSources,
        FileEntry,
    )
    from wyrdcraeft.services.palatalization.export.preflight import ExportPreflight

#: Directory of the committed golden files.
_GOLDEN: Final[str] = "fixtures/golden"
#: Hand-written fixtures the export copies among its inputs.
_FIXTURES: Final[tuple[str, str]] = ("latin_mixed_lines.txt", "edge_tokens.txt")
#: Largest total size of the committed golden files.
_MAX_GOLDEN_BYTES: Final[int] = 50_000_000


class PalatalizationExporter:
    """
    Run one export: both trees are published complete, or neither is.

    Args:
        sources: Files and database the export reads.
        preflight: Checks that run before anything is written.

    Keyword Args:
        max_golden_bytes: Largest total size of the files under
            ``fixtures/golden/``.
        progress: Told the relative path of each file once it is written.

    """

    def __init__(
        self,
        sources: ExportSources,
        preflight: ExportPreflight,
        *,
        max_golden_bytes: int = _MAX_GOLDEN_BYTES,
        progress: Callable[[str], None] | None = None,
    ) -> None:
        """
        Remember the collaborators.

        Args:
            sources: Files and database the export reads.
            preflight: Checks that run before anything is written.

        Keyword Args:
            max_golden_bytes: Largest total size of the golden files.
            progress: Told the relative path of each written file.

        """
        #: Files and database the export reads.
        self._sources = sources
        #: Checks that run before anything is written.
        self._preflight = preflight
        #: Largest total size of the golden files.
        self._max_golden_bytes = max_golden_bytes
        #: Told the relative path of each written file.
        self._progress = progress
        #: Accuracy texts, their normalization and scoring.
        self._catalog = AccuracyCatalog()

    def run(self, request: ExportRequest) -> ExportResult:
        """
        Build the trees beside their destinations and publish them.

        Side Effects:
            Creates the requested output directories.

        Args:
            request: What to write and where.

        Raises:
            ExportError: A check fails, the golden files are too large, or the
                committed tree repeats accuracy-text wording.

        Returns:
            Manifest entries of both trees.

        """
        state, texts = self._preflight.check(request)
        targets = [request.out]
        if request.local_out is not None:
            targets.append(request.local_out)
        local_entries: dict[str, FileEntry] = {}
        with (
            StagedTrees(targets) as staged,
            PalatalizationServices.load(
                self._sources.db_path,
                palatalization_dir=self._sources.palatalization_dir,
                macron_index=self._sources.macron_index,
                latin_forms=self._sources.latin_forms,
            ) as services,
        ):
            golden = TreeWriter(staged.roots[0], progress=self._progress)
            self._write_golden(golden, services)
            database = DataBundles(self._sources, services).write(golden)
            self._check_size(golden.entries)
            if texts:
                self._check_leaks(golden.root, texts)
                local = TreeWriter(staged.roots[1], progress=self._progress)
                LocalOutput(services, self._catalog).write(local, texts)
                local.write_manifest("manifest.json", state, database)
                local_entries = local.entries
            golden.write_manifest(f"{_GOLDEN}/manifest.json", state, database)
            staged.publish()
        return ExportResult(golden.entries, local_entries)

    def _write_golden(
        self, writer: TreeWriter, services: PalatalizationServices
    ) -> None:
        """
        Write the golden inputs and then the record files.

        Side Effects:
            Writes files into the writer's tree.

        Args:
            writer: Writer of the committed tree.
            services: Wired production services.

        """
        inputs = InputSets(self._sources, services.index)
        records = GoldenRecords(services)
        spellings = inputs.spellings()
        tokens = inputs.latin_tokens()
        writer.write_lines(f"{_GOLDEN}/inputs/spellings.txt", spellings)
        writer.write_lines(f"{_GOLDEN}/inputs/latin_tokens.txt", tokens)
        for name in _FIXTURES:
            data = (self._sources.fixtures_dir / name).read_bytes()
            writer.write_bytes(f"{_GOLDEN}/inputs/{name}", data)
        mixed = (self._sources.fixtures_dir / "latin_mixed_lines.txt").read_text(
            encoding="utf-8"
        )
        # Every iterator is lazy: records are made while their file is written.
        for name, rows in (
            ("spelling", records.spelling(spellings)),
            ("word_parts", records.word_parts(spellings)),
            ("rules", records.rules(spellings)),
            ("lexicon", records.lexicon(spellings)),
            ("compounds", records.compounds(spellings)),
            ("palatalizer", records.palatalizer(inputs.palatalizer_inputs())),
            ("latin_classify", records.latin_classify(tokens)),
            ("latin_skip", records.latin_skips(mixed)),
        ):
            writer.write_jsonl_gz(f"{_GOLDEN}/{name}.jsonl.gz", rows)

    def _check_size(self, entries: Mapping[str, FileEntry]) -> None:
        """
        Require the golden files to fit the contract's limit.

        Args:
            entries: Manifest entries of the committed tree.

        Raises:
            ExportError: The golden files total more than the limit; the
                message gives the size of each.

        """
        sizes = {
            name: entry.bytes
            for name, entry in sorted(entries.items())
            if name.startswith(f"{_GOLDEN}/")
        }
        total = sum(sizes.values())
        if total <= self._max_golden_bytes:
            return
        listing = "\n".join(f"{name}: {size} bytes" for name, size in sizes.items())
        msg = (
            f"The golden files total {total} bytes, over the limit of "
            f"{self._max_golden_bytes}:\n{listing}"
        )
        raise ExportError(msg)

    def _check_leaks(self, root: Path, texts: Mapping[str, str]) -> None:
        """
        Require that the committed tree repeats no accuracy-text wording.

        Both the raw and the prepared form of each text are searched for:
        preparing drops lines and also changes letters.

        Args:
            root: Staged committed tree.
            texts: Raw file content of every catalog text, keyed by slug.

        Raises:
            ExportError: A file shares a run of words with a text.

        """
        forms: list[str] = []
        for entry in self._catalog.entries:
            raw = texts[entry.slug]
            forms.extend((raw, self._catalog.prepare(entry, raw)))
        leaked = LeakCheck(forms).scan(root)
        if leaked:
            msg = "Accuracy text wording found in: " + ", ".join(leaked)
            raise ExportError(msg)
