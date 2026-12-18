.. _api_client:

Client API
==========

Converting documents to JSON
----------------------------

:class:`wyrdcraeft.DocumentIngestor` is the primary entrypoint for converting documents into the :class:`~wyrdcraeft.models.OldEnglishText` model, specifically in its :meth:`~wyrdcraeft.DocumentIngestor.ingest` method.  This is a factory class that will choose the appropriate converter based on the source type.

.. autoclass:: wyrdcraeft.DocumentIngestor
    :members:
    :undoc-members:
    :show-inheritance:

Heuristic Ingestor
^^^^^^^^^^^^^^^^^^

:class:`wyrdcraeft.services.ingest.pipeline.HeuristicDocumentIngestor` is a converter that uses deterministic heuristics to convert local ``.txt`` documents into the :class:`~wyrdcraeft.models.OldEnglishText` model, specifically in its :meth:`~wyrdcraeft.HeuristicDocumentIngestor.ingest` method.

.. autoclass:: wyrdcraeft.services.ingest.pipeline.HeuristicDocumentIngestor
    :members:
    :undoc-members:
    :show-inheritance:

TEI Ingestor
^^^^^^^^^^^^

:class:`wyrdcraeft.services.ingest.pipeline.TEIDocumentIngestor` is an ingestor that will use the `TEI <https://tei-c.org/>`_ XML format to ingest documents.   It will load the document from the source path and then use the TEI XML parser to parse the document, with minimal or no additional processing.

.. autoclass:: wyrdcraeft.services.ingest.pipeline.TEIDocumentIngestor
    :members:
    :undoc-members:
    :show-inheritance:

Diacritical Marking
-------------------

These classes are used to mark diacritical marks in Old English text that lack them, based on a pre-built index of attested forms from the Bosworth-Toller Old English Dictionary and the palatalization pipeline of ADR 0029. ``Palatalizer`` tries an override, then the word list, then a compound split, then the ``g`` and ``c`` rules on each word part. ``LatinRunDetector`` finds Latin runs that ``mark-diacritics`` leaves unmarked (ADR 0030).

.. autoclass:: wyrdcraeft.services.markup.MacronApplicator
    :members:
    :undoc-members:
    :show-inheritance:

.. autoclass:: wyrdcraeft.services.palatalization.palatalizer.Palatalizer
    :members:
    :undoc-members:
    :show-inheritance:

.. autoclass:: wyrdcraeft.services.latin.detector.LatinRunDetector
    :members:
    :undoc-members:
    :show-inheritance:

Morphology Generation
---------------------

:class:`wyrdcraeft.services.morphology.GeneratorSession` is a service that will generate morphology forms with an input of the words in the Bosworth-Toller Old English Dictionary, and an output of all inflected forms of those words.

.. important::
    Not all the forms that will be generated are attested in extant Old English corpora.

.. autoclass:: wyrdcraeft.services.morphology.GeneratorSession
    :members:
    :undoc-members:
    :show-inheritance:


Utilities
---------

.. autofunction:: wyrdcraeft.services.markup.normalize_old_english

.. autoclass:: wyrdcraeft.services.morphology.text_utils.OENormalizer
    :members:
    :undoc-members:
    :show-inheritance: