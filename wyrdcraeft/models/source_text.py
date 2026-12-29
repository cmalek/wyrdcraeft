"""
Pydantic v2 schema models for canonical Old English text representation.

Design goals:

- Strict validation (no silent acceptance of unknown fields)
- Lossless structure representation without embedding editorial markers in text
- Optional confidence metadata for downstream tooling (e.g., highlighting
  uncertain parses)
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator

# -----------------------------------------------------------------------------
# Types
# -----------------------------------------------------------------------------

#: A number (integer or string) for metadata.
Number = int | str
#: Confidence score for an extraction (0.0-1.0 recommended, but not enforced to
#: #allow upstream variance).
Confidence = float | None

# -----------------------------------------------------------------------------
# Models
# -----------------------------------------------------------------------------


class Sentence(BaseModel):
    """
    A sentence in an Old English text.
    """

    #: Reject unknown fields.
    model_config = ConfigDict(extra="forbid")

    #: Old English sentence text only.
    text: str = Field(..., description="Old English sentence text only.")
    #: Sentence or verse number.
    number: Number | None = Field(None, description="Sentence/verse number (metadata).")
    #: Source page or folio identifier.
    source_page: Number | None = Field(
        None, description="Source page/folio identifier."
    )
    #: Extraction confidence score, if known.
    confidence: Confidence = Field(
        None,
        description=(
            "Optional confidence score for this sentence extraction "
            "(0.0-1.0 recommended)."
        ),
    )


class Paragraph(BaseModel):
    """
    A paragraph in an Old English text.

    Invariant:
        - A paragraph must contain only one speaker.
        - A paragraph must contain at least one sentence.
        - A paragraph cannot contain both prose and verse.

    Returns:
        A paragraph.

    """

    #: Reject unknown fields.
    model_config = ConfigDict(extra="forbid")

    #: Speaker label, for dialogue.
    speaker: str | None = Field(None, description="Speaker label if dialogue.")
    #: Sentences of the paragraph, at least one.
    sentences: list[Sentence] = Field(..., min_length=1)
    #: Source page or folio where the paragraph begins.
    source_page: Number | None = Field(
        None, description="Source page/folio where paragraph begins."
    )
    #: Extraction confidence score, if known.
    confidence: Confidence = Field(
        None,
        description=(
            "Optional confidence score for this paragraph extraction "
            "(0.0-1.0 recommended)."
        ),
    )


class Line(BaseModel):
    """
    A line in an Old English poem.

    Returns:
        A line.

    """

    #: Reject unknown fields.
    model_config = ConfigDict(extra="forbid")

    #: Old English poetic line text only.
    text: str = Field(..., description="Old English poetic line text only.")
    #: Poem line number.
    number: int | None = Field(None, description="Poem line number (metadata).")
    #: Speaker label, for dialogue poetry.
    speaker: str | None = Field(None, description="Speaker label for dialogue poetry.")
    #: Source page or folio identifier.
    source_page: Number | None = Field(
        None, description="Source page/folio identifier."
    )
    #: Extraction confidence score, if known.
    confidence: Confidence = Field(
        None,
        description=(
            "Optional confidence score for this line extraction (0.0-1.0 recommended)."
        ),
    )


class Section(BaseModel):
    """
    A recursive container for structural divisions:
    book/chapter/section/year-entry/etc.

    Invariant:
        - A single Section should not mix prose (`paragraphs`) and verse (`lines`)
          at the same level.  If a source interleaves prose+verse, represent as
          subsections.
    """

    #: Reject unknown fields.
    model_config = ConfigDict(extra="forbid")

    #: Title or heading of the section.
    title: str | None = Field(None, description="Title or heading of the section.")
    #: Section or chapter number or identifier.
    number: Number | None = Field(
        None, description="Section/chapter number or identifier."
    )
    #: Nested subsections.
    sections: list[Section] | None = Field(None, description="Nested subsections.")
    #: Prose content.
    paragraphs: list[Paragraph] | None = Field(None, description="Prose content.")
    #: Verse content.
    lines: list[Line] | None = Field(None, description="Verse content.")
    #: Source page or folio where the section begins.
    source_page: Number | None = Field(
        None, description="Source page/folio where section begins."
    )
    #: Extraction confidence score, if known.
    confidence: Confidence = Field(
        None, description="Optional confidence score for section extraction."
    )

    @model_validator(mode="after")
    def _no_mixed_prose_and_verse(self) -> Section:
        """
        Validate that a section does not contain both prose and verse.
        Also ensure that if lines are present, paragraphs are null and vice versa.

        Raises:
            ValueError: The section has both paragraphs and lines.

        Returns:
            The section, unchanged.

        """
        if self.paragraphs and self.lines:
            msg = (
                "Section cannot contain both paragraphs and lines; "
                "use subsections instead."
            )
            raise ValueError(msg)
        return self


Section.model_rebuild()


class TextMetadata(BaseModel):
    """
    Metadata for an Old English text.
    """

    #: Reject unknown fields.
    model_config = ConfigDict(extra="forbid")

    #: Title of the text.
    title: str = Field(..., description="Title of the text.")
    #: Author of the text.
    author: str | None = Field(None, description="Author of the text.")
    #: Bibliographic source or URL.
    source: str | None = Field(None, description="Bibliographic source or URL.")
    #: Date or period of composition.
    year: str | None = Field(None, description="Date/period of composition.")
    #: Language of the text.
    language: str = Field("Old English", description="Language of the text.")
    #: Editor of the text.
    editor: str | None = Field(None, description="Editor of the text.")
    #: License of the text.
    license: str | None = Field(None, description="License of the text.")


class OldEnglishText(BaseModel):
    """
    A whole Old English text in the canonical schema: metadata and content.
    """

    #: The current canonical schema version of our models.
    schema_version: str = "1.5"

    #: Reject unknown fields.
    model_config = ConfigDict(extra="forbid")

    #: Metadata for the text.
    metadata: TextMetadata = Field(..., description="Metadata for the text.")
    #: Root section that holds the text's content.
    content: Section = Field(..., description="Content of the text.")

    def all_sentences(self) -> list[Sentence]:
        """
        Get all sentences in the text.

        Returns:
            A list of sentences.

        """
        out: list[Sentence] = []

        def walk(sec: Section) -> None:
            if sec.paragraphs:
                for p in sec.paragraphs:
                    out.extend(p.sentences)
            if sec.sections:
                for s in sec.sections:
                    walk(s)

        walk(self.content)
        return out

    def all_lines(self) -> list[Line]:
        """
        Get all lines in the text.

        Returns:
            A list of lines.

        """
        out: list[Line] = []

        def walk(sec: Section) -> None:
            if sec.lines:
                out.extend(sec.lines)
            if sec.sections:
                for s in sec.sections:
                    walk(s)

        walk(self.content)
        return out
