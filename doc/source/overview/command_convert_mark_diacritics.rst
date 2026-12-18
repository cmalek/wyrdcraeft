``wyrdcraeft source mark-diacritics``
=====================================

This page documents the diacritic-restoration workflow requested as
``wyrdcraeft source mark-diacritics``.

Compatibility note
------------------

In this codebase, the currently shipped command path is:

.. code-block:: bash

    wyrdcraeft source mark-diacritics INPUT [OUTPUT] [OPTIONS]

All output paths are optional. When omitted, they default to the input
directory using the input filename stem and extension:

- **OUTPUT** (marked text): default ``stem.fixed.extension`` (e.g. ``poem.txt`` → ``poem.fixed.txt``).
- **--ambiguities-output**: default ``stem.anomalies.extension`` (e.g. ``poem.anomalies.txt``).
- **--unknown-output**: default ``stem.unknown.extension`` (e.g. ``poem.unknown.txt``).
- **--unaligned-output**: default ``stem.unaligned.extension`` (e.g. ``poem.unaligned.txt``).
- **--no-latin-detection**: mark Latin runs as if they were Old English.
  The database check still runs.

Example with defaults (only input required):

.. code-block:: bash

    wyrdcraeft source mark-diacritics source.txt

Example with explicit paths:

.. code-block:: bash

    wyrdcraeft source mark-diacritics source.txt output.txt --ambiguities-output source.anomalies.json --unknown-output source.unknown.json

The workflow and data pipeline described below are the same ones used by that
command path.

Requirements
------------

``mark-diacritics`` needs the dictionary database built with
``wyrdcraeft dictionary build --with-morphology``. At startup it fails,
before reading the source, when the database file is missing or any of
``bt_entries``, ``bt_senses``, ``bt_variants`` or ``forms`` is empty. The
message names the database path and that command. The check runs even with
``--no-latin-detection``, so the command behaves the same way on every run.

The database comes from a flawed Bosworth-Toller OCR still being cleaned
up in ``boslexicon``. Morphology covers only part of the lemmas, and late
Old English spelling varies, so the detector never treats a missing word
as Latin by itself. Latin forms come from the packaged list
``wyrdcraeft/etc/diacritic/latin/latin_forms.txt.xz``, never from the
database, which is built for an Old English dictionary.

Purpose
-------

The command adds diacritics to Old English text while changing the source as
little as possible. It only ever *adds* combining marks: it never removes or
replaces a character, never converts ``ð`` to ``þ`` (or back), never adds or
removes a hyphen, and never changes case. Marks already in the source are kept
even when they disagree with the index. It adds:

- macrons (and the few other marks) from a Bosworth-Toller-derived canonical
  index, copied onto the matching source letters
- palatalization dots for ``g`` (``ġ``) and ``c`` (``ċ``)

It also emits:

- an **ambiguity report** when a token has multiple valid macron candidates that differ in their marks (with part-of-speech and definitions per option when available in the index);
- an **unknown-words report** listing lexical tokens that were not found in the macron index;
- an **unaligned-words report** listing tokens that are in the index but whose index form cannot be matched letter-for-letter to the source (``ð``/``þ``, case, and hyphens/dashes are ignored when matching). These tokens are left unchanged. The usual cause is an index entry that maps a variant spelling to a different headword.

Runtime processing flow
-----------------------

The command first checks the dictionary database, then works through the
text one line at a time. On each line it finds Latin runs and leaves those
tokens unchanged. See :ref:`mark-diacritics-latin`. Remaining tokens are
lexical: a run of letters and their combining marks, which may contain
hyphens or en/em dashes between its parts. For each remaining token:

1. Normalize the token to get its lookup key. See
   :ref:`mark-diacritics-normalization`.
2. Look the key up in the macron index and copy the marks of the index form
   onto the source letters. See :ref:`mark-diacritics-lookup`. A key that is
   not in the index goes to the unknown-words report, an index form that
   cannot be lined up with the source goes to the unaligned-words report, and
   an ambiguous key that the ambiguity policy does not resolve goes to the
   ambiguity report. Those tokens leave this step unchanged.
3. Add palatal dots to ``c`` and ``g``. See
   :ref:`mark-diacritics-palatalization`. This step runs on every token that
   was not skipped as Latin, including the ones step 2 left unchanged.

Tokens keep their combining marks, so text in decomposed (NFD) form is handled
without being split, and en/em dashes between word parts are treated like
hyphens. The files the command writes are described in
:ref:`mark-diacritics-outputs`.

.. _mark-diacritics-normalization:

Normalization rules
-------------------

Normalization is intentionally conservative and stable:

- lowercase input
- replace ``ð`` with ``þ``
- decompose Unicode and remove combining marks
- remove internal hyphen/dash characters
- preserve core Old English letters such as ``æ`` and ``þ``

These rules are used both while building the canonical list and while
normalizing input tokens at runtime for lookup.

.. _mark-diacritics-lookup:

Index lookup and mark transfer
------------------------------

The macron index maps each normalized key either to one form (``unique``) or
to several candidate forms (``ambiguous``).

Copying marks onto the source
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

For a key in ``unique``, the command aligns the index form with the source
token and copies its marks onto the source letters. The index form never
replaces the source token. If the letters cannot be aligned, the source token
is kept and an unaligned row is written.

A diphthong (``ea``, ``eo``, ``ie``, ``io``, not separated by a hyphen in the
index form) is treated as one unit whose macron goes on the first vowel. A
source that already marks either vowel of the diphthong gets nothing added to
it.

Standard element forms
~~~~~~~~~~~~~~~~~~~~~~

Some prefixes and compound elements have one standard spelling, because
Bosworth-Toller's mark variants (``ā-``/``a-``, ``fōr-``/``for-``) are an
editorial or scribal choice and not a difference in meaning. The list lives in
``wyrdcraeft/etc/diacritic/standard_elements.txt`` and is edited by hand:

- spelled plain: ``a-``, ``for-``, ``fore-``, ``ge-``, ``bonde``
- spelled marked: ``hīrēd-``, ``bēacen-``, ``ōþ-``

An element counts only where the Bosworth-Toller form writes a hyphen after it
(a prefix such as ``for-beran``) or around it (a compound element such as
``hūs-bonde``). Forms with no such hyphen (``fōr``, ``fōrþ``, ``gēon``,
``gēan``) are never changed, so ``ge-an`` and ``gēan`` stay apart. Before the
marks are copied, the listed elements in the index form are replaced by their
standard spelling. This applies to every index form, unique or ambiguous, and
ambiguous keys whose options then agree are applied without an ambiguity row.
A source that already writes ``ā-`` or ``fōr-`` keeps it: the command only adds
marks.

Ambiguous keys
~~~~~~~~~~~~~~

For a key in ``ambiguous`` whose options all have the same letters and marks
(ignoring hyphens, case, ``ð``/``þ`` and diphthong style), the key collapses:
it is applied like a unique entry and no ambiguity row is written. A key the
user marked completed with ``diacritic-disambiguate`` never collapses.

Any other ambiguous key is handled by the ambiguity policy below. A token the
policy does not resolve is kept as written and gets an ambiguity row listing
its options.

Ambiguity policy
~~~~~~~~~~~~~~~~

An ambiguous key that does not collapse is handled by ``--ambiguity-policy``:

- ``auto`` (default): apply the union of the options' marks when some option
  is hyphenated or the key has 8 or more letters. Not when the marks differ only
  before the first hyphen of at least one option (``an-``/``ān-``, ``ge-an``/``gēan``): that may be a real
  difference in meaning, so the token is left unchanged and reported.
- ``leave``: change nothing; report every ambiguous token.
- ``union``: apply the union of the marks to every key it can; a key whose
  options cannot be lined up letter for letter stays reported and unchanged. It
  is a guess. A letter
  where the options put two of macron, breve and diaeresis gets no mark.

A key that was marked completed with ``diacritic-disambiguate`` is never
guessed. A token written by ``auto`` or ``union`` still appears in the ambiguity
report, with ``applied_form`` (what was written) and ``policy`` set, so you can
review exactly the guesses. Tokens left unchanged have both ``null``. To veto a
key, edit the index file directly. The command's summary line counts them as
``Guessed``.

.. _mark-diacritics-palatalization:

Palatalization rules
--------------------

After the index step, every remaining token is palatalized one
dash-separated segment at a time. The palatalizer tries a palatalization
override, then the palatalization word list, then a compound split, then
the ``g`` and ``c`` rules on each word part. It only adds a dot above an
existing ``c`` or ``g``, keeps the case of the source (*GECYNDE* becomes
*ĠECYNDE*), and leaves a ``ġ`` or ``ċ`` that is already in the source as
it is. A token that contains hyphens or en/em dashes is handled one part
at a time, so *ge-bed* becomes *ġe-bed*.

A token is settled when the macron step found it in the index and wrote
one form. Settled segments, and any segment that already has macrons,
match override and word-list entries exactly. An unsettled macronless
segment matches by bare spelling only when every snapshot form and
override with that spelling agrees.

The full rules, the prefix and onset lists, the word list, the overrides
and the measured accuracy are on :doc:`palatalization`.

.. _mark-diacritics-latin:

Latin runs
----------

Some texts mix Latin into Old English. ``mark-diacritics`` finds runs of
Latin words and leaves them exactly as written: no macrons, no dots. A
word counts as Latin only when the macron index and the ``forms`` table
do not know it and the packaged Latin form list has it. The packaged
2026-12-17 list includes non-letter kaikki forms that the current
builder's all-letter filter would drop; lexical-token lookup is
unaffected. A missing dictionary word is never treated as Latin for
that reason alone. A token
whose letters include ``þ``, ``ð``, ``æ`` or ``ƿ``, or ``ä``, or that
already dots a ``c`` or ``g``, is Old English for certain. A one-letter
token, and any other token that is neither known Old English nor a Latin
form, is neutral.

A line is split into sentences at ``.``, ``;``, ``:``, ``!`` or ``?``
followed by whitespace, and at ``(`` and ``)``. Within each sentence the
detector applies three rules, the same rules ADR 0030 states:

1. A neutral token, or a known Old English token that is also in the
   Latin form list, becomes Latin when the nearest non-neutral tokens on
   both sides are Latin. A known Old English word that is not a Latin
   form stays Old English.
2. If the sentence has at least two Latin tokens and no token that is
   Old English for certain, every token in it becomes Latin.
3. A Latin token is skipped only if a neighboring token is also Latin.
   A single Latin word in an Old English sentence is marked as usual.

Skipped tokens keep their word numbers in the reports and are not listed
as unknown words.

The command's summary line prints ``Latin skipped: N``.
``--no-latin-detection`` turns detection off and marks those tokens as
Old English. The database requirement still applies.

.. _mark-diacritics-outputs:

Output files
------------

The command writes four files:

- The marked text, to ``stem.fixed.extension`` by default.
- The ambiguity report, to ``stem.anomalies.extension`` by default. It is a
  JSON array of objects with ``line_number``, ``word_number``, ``word``,
  ``options``, ``applied_form`` and ``policy``. Each option has ``form`` (the
  candidate marked form) and, when the index has them, ``part_of_speech`` and
  ``definitions``, so each choice carries its part of speech and meaning.
  ``applied_form`` and ``policy`` are described in the ambiguity policy
  section above.
- The unknown-words report, to ``stem.unknown.extension`` by default. It is a
  JSON array of objects with ``line_number``, ``word_number`` and ``word`` for
  each token not found in the macron index.
- The unaligned-words report, to ``stem.unaligned.extension`` by default. It
  is a JSON array of objects with ``line_number``, ``word_number``, ``word``
  and ``index_form`` for each token left unchanged because the index form
  could not be aligned to it.
