"""The answer records that the export writes, taken from production services."""

from __future__ import annotations

from dataclasses import asdict
from typing import TYPE_CHECKING, Final

from wyrdcraeft.models.palatalization import Spelling
from wyrdcraeft.services.latin.forms import LatinFormList
from wyrdcraeft.services.latin.known_old_english import KnownOldEnglishForms
from wyrdcraeft.services.palatalization.tokens import split_segments

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from wyrdcraeft.services.palatalization.wiring import PalatalizationServices

#: Lexicon and palatalizer matching modes, in record order.
_SETTLED: Final[tuple[bool, bool]] = (False, True)


class GoldenRecords:
    """
    Turn inputs into the export contract's records.

    Every value comes from the production services. Each record's key order is
    the contract's field order.

    Args:
        services: Wired production services. The caller keeps them open while
            consuming the records.

    """

    def __init__(self, services: PalatalizationServices) -> None:
        """
        Bind the production services.

        Args:
            services: Wired production services.

        """
        #: Production services that answer every record.
        self._services = services

    def spelling(self, inputs: Iterable[str]) -> Iterator[dict[str, object]]:
        """
        Parse each input into its spelling record.

        Args:
            inputs: Sorted spellings.

        Yields:
            One ``spelling`` record per input.

        """
        for text in inputs:
            spelling = Spelling.from_text(text)
            yield {
                "input": text,
                "letters": [asdict(letter) for letter in spelling.letters],
                "bare": spelling.bare,
                "has_macron": spelling.has_macron,
                "cg_positions": list(spelling.cg_positions),
                "dots": list(spelling.dots),
                "rendered": spelling.render(spelling.dots),
            }

    def word_parts(self, inputs: Iterable[str]) -> Iterator[dict[str, object]]:
        """
        Split each input into word parts.

        Args:
            inputs: Sorted spellings.

        Yields:
            One ``word_parts`` record per input.

        """
        splitter = self._services.splitter
        for text in inputs:
            yield {
                "input": text,
                "starts": list(splitter.starts(Spelling.from_text(text))),
                "is_prefix": splitter.is_prefix(text),
            }

    def rules(self, inputs: Iterable[str]) -> Iterator[dict[str, object]]:
        """
        Apply the palatalization rules to each input.

        Args:
            inputs: Sorted spellings.

        Yields:
            One ``rules`` record per input.

        """
        rules = self._services.rules
        for text in inputs:
            spelling = Spelling.from_text(text)
            yield {
                "input": text,
                "decisions": [asdict(item) for item in rules.decide(spelling)],
                "dots": list(rules.dots(spelling)),
            }

    def lexicon(self, inputs: Iterable[str]) -> Iterator[dict[str, object]]:
        """
        Look each input up, unsettled and then settled.

        Args:
            inputs: Sorted spellings.

        Yields:
            Two ``lexicon`` records per input, ``settled`` false first.

        """
        lexicon = self._services.lexicon
        for text in inputs:
            spelling = Spelling.from_text(text)
            first = lexicon.first_element(spelling)
            final = lexicon.final_element(spelling)
            for settled in _SETTLED:
                match = lexicon.match(spelling, settled=settled)
                yield {
                    "input": text,
                    "settled": settled,
                    "match": None
                    if match is None
                    else {"dots": list(match[0]), "source": match[1]},
                    "first_element": None if first is None else list(first),
                    "final_element": None if final is None else list(final),
                    "is_known_word": lexicon.is_known_word(spelling.bare),
                }

    def compounds(self, inputs: Iterable[str]) -> Iterator[dict[str, object]]:
        """
        Try a compound split of each input.

        Args:
            inputs: Sorted spellings.

        Yields:
            One ``compounds`` record per input.

        """
        for text in inputs:
            dots = self._services.compounds.dots(Spelling.from_text(text))
            yield {"input": text, "dots": None if dots is None else list(dots)}

    def palatalizer(self, inputs: Iterable[str]) -> Iterator[dict[str, object]]:
        """
        Run the full pipeline on each input, unsettled and then settled.

        Args:
            inputs: Sorted spellings and dashed wholes.

        Yields:
            Two ``palatalizer`` records per input, ``settled`` false first.

        """
        palatalizer = self._services.palatalizer
        for text in inputs:
            for settled in _SETTLED:
                yield {
                    "input": text,
                    "settled": settled,
                    "output": palatalizer.palatalize(text, settled=settled),
                    "segments": [
                        self._segment(segment, settled=settled)
                        for segment in split_segments(text)
                    ],
                }

    def latin_classify(self, inputs: Iterable[str]) -> Iterator[dict[str, object]]:
        """
        Classify each token for Latin-run detection.

        Args:
            inputs: Sorted tokens.

        Yields:
            One ``latin_classify`` record per input.

        """
        services = self._services
        for text in inputs:
            fold = LatinFormList.fold(text)
            yield {
                "input": text,
                "latin_fold": fold,
                "latin_variants": sorted(LatinFormList.variants(fold)),
                "index_key": KnownOldEnglishForms.index_key(text),
                "form_key": KnownOldEnglishForms.form_key(text),
                "in_latin_forms": services.latin_forms.contains(text),
                "in_known_old_english": services.known.contains(text),
                "class": services.detector.classify(text),
            }

    def latin_skips(self, text: str) -> Iterator[dict[str, object]]:
        """
        Mark the Latin-run tokens of each data line of ``text``.

        Blank lines, whitespace-only lines and ``#`` lines get no record, but
        they still count towards ``line_no``.

        Args:
            text: Mixed Latin and Old English text.

        Yields:
            One ``latin_skip`` record per data line, in file order.

        """
        classify = self._services.detector.classify
        for skips in self._services.scorer.skips(text):
            if not skips.line.strip() or skips.line.startswith("#"):
                continue
            tokens = [skips.line[start:stop] for start, stop in skips.spans]
            yield {
                "line_no": skips.line_no,
                "line": skips.line,
                "tokens": tokens,
                "spans": [list(span) for span in skips.spans],
                "classes": [classify(token) for token in tokens],
                "skipped": sorted(skips.skipped),
            }

    def _segment(self, segment: str, *, settled: bool) -> dict[str, object]:
        """
        Decide one dash-free segment.

        Args:
            segment: Dash-free spelling.

        Keyword Args:
            settled: Whether the token is settled.

        Returns:
            The segment with its dots and deciding source.

        """
        dots, source = self._services.palatalizer.decide(segment, settled=settled)
        return {"segment": segment, "dots": list(dots), "source": source}
