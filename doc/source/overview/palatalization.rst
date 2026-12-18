.. _palatalization:

Palatalization dots
===================

``wyrdcraeft source mark-diacritics`` adds a palatalization dot to ``c`` and
``g`` (``ċ``, ``ġ``) after the macron step. The rules follow ADR 0029. The
dot is U+0307 and is only ever added: source letters, case and existing
marks stay as written (ADR 0015). A ``c`` or ``g`` that already carries a
mark, including CLASP's ``ĝ``, is left as it is.

This page lists the rules, the word list, the overrides, matching, measured
accuracy and the bibliography. The command itself is documented on
:doc:`command_convert_mark_diacritics`.

.. important::
    That command needs the dictionary database built with ``wyrdcraeft dictionary
    build --with-morphology``.

What a dot means
----------------

A palatalization dot marks the sound the letter ended up with in Old
English as the grammars describe it, not where a given edition puts dots.
Sources disagree about many words, so they are ranked:

1. Wiktionary's Old English forms (headwords, inflected forms and
   alternative spellings), taken only from entries that dot at least one
   letter, apart from their dots on ``sċ`` and ``ċġ``.
2. Wright and Wright, *Old English Grammar*, §§309–324.
3. The other grammars (Marsden, Mitchell and Robinson, Hasenfratz and
   Jambeck, Campbell).
4. A Modern English descendant (``bæc`` gives "back"), except where Norse
   influence restored a hard sound (``ġæst`` gives "guest").

Wiktionary comes first because it is the only source large enough to check
the rules against. Where it has a word both ways, Wright decides through
an override: Wiktionary has both ``cēne`` and ``ċēne``, and both ``bæc``
and ``bæċ``, and Wright §310 puts both words, and ``sticca``, among the
hard ``c`` words.

An entry with no dots anywhere makes no claim: its plain letters may only
mean nobody dotted the page. The rules decide those words.

The rules assume the text is in the West Saxon dialect. In West Saxon a front
vowel after a palatal ``g`` or ``c`` became a diphthong (``ġiefan``, ``ġeat``,
``ċeaster``), so a stressed ``ge``, ``gæ``, ``ce`` or ``cæ`` that is still
written that way usually comes from i-mutation and is hard (``gēs``, ``gǣten``,
``cēne``).

Two spellings are never dotted, as a writing convention rather than a claim
about sound: ``sc`` (the sc exception) and ``cg`` (the cg exception).  Modern
convention already takes ``sc`` as the ``sh`` of "ship" and ``cg`` as the "dge"
of "edge".  Thus dotted ``sc`` and ``cg`` do not appear in the editions this
project follows.

Wiktionary was last used on 2026-12-17 to spot-check words.

Order of work
-------------

For each dash-separated segment of a token:

1. If the segment matches a palatalization override, its ``c`` and ``g``
   dots come from the override.
2. Otherwise, if it matches a palatalization word list entry, its dots
   come from the entry.
3. Otherwise, if it splits into compound elements, a prefix first
   element's dots come from the rules only, any other first element's
   dots come from the word list or the rules, and the final element's
   from the Wiktionary snapshot.
4. Otherwise the segment is split into word parts and the rules run on
   each part.

Every step only adds dots. No entry or override contains ``sċ`` or ``ċġ``,
and the sc and cg exceptions apply across a compound boundary too.

Matching
--------

Matching lowercases, reads ``ð`` as ``þ`` and ``ę`` as ``e``, ignores
``c`` and ``g`` dots, and treats an acute or circumflex as a macron.

A token is settled when the macron step found it in the index and wrote
one form: not unknown, not unaligned, and not an unresolved ambiguity.
In the restorer that is ``not is_unknown``, ``index_form is None``, and
(``ambiguity is None`` or ``ambiguity.applied_form is not None``). A
segment with macrons, or of a settled token, matches an override and then
the word list by exact spelling. An unsettled macronless segment uses
bare matching: the agreement check runs over every Wiktionary snapshot
form and override with that bare spelling, and a match is used only when
those forms all have the same dots. Otherwise the segment falls through
to the compound split and the rules. ``sige``, which the index knows as
short, is settled and does not take the dots of ``sīge``. Unsettled
``gæst`` disagrees across ``gǣst`` and ``ġæst``, so it falls to the rules.

On the snapshot, every form of a settled token comes out as the snapshot
has it except ``ċēne`` and ``bæċ``, which overrides change on purpose
(52,958 of 52,960). Macronless copies of the snapshot forms whose spelling
is unanimous come out 100% right (51,998), against 97.70% under the
earlier rule that checked agreement only among word-list entries.

Word parts
----------

A word part is a known prefix or the rest of the word after its prefixes.
``WordPartSplitter`` holds the prefixes:

``ā``, ``æf``, ``æt``, ``and``, ``be``, ``bī``, ``ed``, ``for``, ``fore``,
``ge``, ``geond``, ``in``, ``mid``, ``mis``, ``of``, ``ofer``, ``on``,
``or``, ``oþ``, ``sam``, ``tō``, ``þurh``, ``un``, ``under``, ``ūp``,
``ūt``, ``ūþ``, ``wan``, ``wiþ``, ``ymb``.

- Prefixes stack (``un|ġe|līc``), and the longest prefix that fits is
  tried first (``fore`` before ``for``).
- A prefix written without a macron matches with or without one; a prefix
  written with a macron (``ā``, ``bī``, ``tō``, ``ūp``, ``ūt``, ``ūþ``)
  matches only a long vowel, so unmarked ``a`` and ``to`` are never split
  off.
- A prefix is split off only if what follows starts with a vowel, a
  single consonant and a vowel, or a legal onset and a vowel. The legal
  onsets on ``WordPartSplitter`` are ``bl``, ``br``, ``cl``, ``cn``,
  ``cr``, ``cw``, ``dr``, ``dw``, ``fl``, ``fr``, ``gl``, ``gn``, ``gr``,
  ``hl``, ``hn``, ``hr``, ``hw``, ``pl``, ``pr``, ``sc``, ``scr``, ``sl``,
  ``sm``, ``sn``, ``sp``, ``spr``, ``st``, ``str``, ``sw``, ``tr``,
  ``tw``, ``wl``, ``wr``, ``þr`` and ``þw``.
- Wrong prefix splits (``āġen`` read as ``ā|ġen``, ``ætgædere`` as
  ``æt|ġædere``, ``ġeġnum`` as ``ġe|gnum``) are left to the word list.

Compound split
--------------

A compound split is tried only when no override or word list entry
matches the segment. Split points are tried from the left, and the first
that fits is used:

- The first element has at least 2 letters, and its bare spelling is a
  known word: a key in the macron index or any Wiktionary Old English
  form.
- The final element has at least 5 letters and matches a snapshot form
  by exact key: the same letters and vowel lengths. A macronless final
  element therefore matches only a macronless snapshot spelling, and does
  not take snapshot dots through the bare matching an unsettled word-list
  lookup would use. It may not start with ``lic`` or ``līc`` (the
  ``-līċ`` suffix is the rules' job) and may not be ``cenne`` or
  ``cende``, which would split ``þenċende`` and ``sēċende`` wrongly.
- A prefix first element takes its dots from the rules only. Any other
  first element takes its dots from the word list or, failing that,
  from the rules. The final element takes the snapshot form's dots.

Examples: ``middan|ġeard``, ``bēo|ċeorl``, ``ūht|ċearu``,
``siġe|hrēþiġum``. A segment never splits against itself, so a snapshot
form is not measured against its own entry.

Vowel classes
-------------

Vowels are classified by base letter: an acute, circumflex, grave or
macron is ignored, and ``ę`` counts as ``e``. Length matters only where a
rule says so.

- Front: ``e``, ``i``, ``y``, ``æ``.
- Back: ``a``, ``o``, ``u``.

A diphthong is judged by the letter on the side being checked: ``ea``,
``eo``, ``ie``, ``io`` after a ``c`` or ``g`` start with a front letter,
and ``ēa``, ``ēo`` before a ``c`` or ``g`` end with a back letter, so
``ēage`` and ``bēag`` stay plain.

The ``g`` rules
---------------

A doubled ``gg`` is one unit: both letters get a dot or neither does,
decided by the letters around the pair. The first rule that applies
decides.

1. A ``g`` after ``c`` stays plain (cg exception).
2. A ``g`` at the start of a word part gets a dot before ``i`` (including
   ``ie``, ``io``), before ``ea`` or ``eo``, and before ``y``: ``ġiefan``,
   ``ġeard``, ``ġeong``, ``ġyldan``, ``ġyft``. Before ``e``, ``ē``, ``æ``
   or ``ǣ`` otherwise it gets a dot only when the word part is the prefix
   ``ġe`` or the whole word is ``ġe`` or ``ġē``; ``gēs``, ``gǣten``,
   ``gærsum`` stay plain. Before back vowels and consonants it stays
   plain: ``gōd``, ``glæd``.
3. A ``g`` after ``n`` gets a dot when the letter before the ``n`` is a
   short ``e`` and a front vowel follows or the word ends, unless ``i``
   plus another vowel follows: ``strenġ``, ``enġel``. Otherwise it stays
   plain: ``singan``, ``þing``, ``cyning``, ``cyng``, and the past tense
   ``fēng``.
4. A ``g`` that follows a consonant other than ``n``, ``c``, ``g``, ``l``
   or ``r``, and is followed by ``e`` and then a consonant, gets a dot.
   This is the ``ġe`` inside a compound: ``mōdġeþanc``, ``gūþġewǣde``.
5. A ``g`` after a front vowel in the same word part, or after ``l`` or
   ``r`` that follows a front vowel in the same word part, gets a dot
   unless a back vowel follows or ``i`` plus another vowel follows:
   ``dæġ``, ``hāliġ``, ``weġ``, ``dæġes``, ``stīġ``, ``stiġen``,
   ``līġes``, ``byrġe``, ``fylġe``, ``herġe``; but ``dagas``,
   ``swīgian``, ``stīgan``, ``belgan``. ``byrġan`` and ``fylġan``, where
   the ``g`` comes from ``gj``, are in the word list.
6. Any other ``g`` stays plain: ``mearg``, ``plōg``, ``dogga``.

The ``c`` rules
---------------

A doubled ``cc`` is one unit, as for ``gg``. The first rule that applies
decides.

1. A ``c`` after ``s`` (sc exception) or before ``g`` (cg exception)
   stays plain: ``fisc``, ``licgan``, ``wicg``.
2. A ``c`` at the start of a word part gets a dot before ``i`` (including
   ``ie``, ``io``) and before ``ea`` or ``eo``: ``ċild``, ``ċīese``,
   ``ċierran``, ``ċeaster``, ``ċēap``, ``be|ċeorfan``. Before any other
   ``e`` or ``ē``, and before ``y`` or ``ȳ``, ``æ``, back vowels and
   consonants, it stays plain: ``cēne``, ``cempa``, ``cyning``, ``cwic``.

   The plain default before ``e``/``ē`` and ``y``/``ȳ`` is conservative,
   not a sound law. Whether such a ``c`` is palatal depends on where the
   vowel came from, which the spelling does not show: it is palatal when
   the vowel goes back to an older ``i`` (``ċyld`` beside ``ċild``,
   ``ċēgan`` beside ``ċīeġan``) and hard when ``y`` comes from the
   i-mutation of a back vowel (``cyning``, ``cynn`` "kin"). The rule
   cannot separate the two from spelling, so it defaults to plain and
   lets the word list and overrides carry the palatal exceptions:
   ``ċild`` dots by rule, but its late variant ``ċyld`` does not and is an
   override. ``ċynn`` "chin" (beside ``ċinn``) is a true homograph of
   ``cynn`` "kin"; the rule leaves both plain, and only sense, not
   spelling, tells them apart.
3. A ``c`` after ``n`` gets a dot when the letter before the ``n`` is
   ``e`` or ``y`` and a front vowel follows or the word ends, unless
   ``i`` plus another vowel follows: ``benċ``, ``benċe``, ``drynċ``.
   Otherwise it stays plain: ``drincan``, ``þanc``, ``swincen``.
   ``þenċan`` is in the word list.
4. A ``c`` before a consonant stays plain: ``hwylcne``, ``rīcne``,
   ``līcnes``, ``rīcsian``.
5. A ``c`` before ``i`` plus another vowel, or before ``i``, ``g`` and a
   vowel, stays plain: ``macian``, ``lōcian``, ``wīciġe``.
6. A single ``c`` after ``li`` or ``lī`` gets a dot: ``līċ``, ``ġelīċe``,
   ``eġeslīċan``, ``orsorglīċo``.
7. A ``c`` after a front vowel in the same word part, or after ``l`` or
   ``r`` that follows a front vowel in the same word part:

   - gets a dot when a front vowel follows: ``rīċe``, ``sēċe``, ``tǣċe``,
     ``myċel``, ``bryċe``, ``wyrċe``, ``ċiriċe``;
   - as a doubled ``cc`` after a front vowel, gets a dot before any
     vowel: ``wiċċe``, ``reċċan``, ``wiċċan``;
   - at the end of a word, gets a dot only after a long vowel: ``dīċ``,
     ``ǣlċ``; after a short one it stays plain: ``blæc``, ``mec``,
     ``cwic``;
   - before a back vowel, stays plain: ``sprecan``, ``wicu``.

   ``sēċan`` and ``swelċ`` are in the word list, ``sprecen`` and
   ``ġebrecen`` are in it as plain forms, and ``iċ``, ``bæc`` and
   ``sticca`` are overrides.
8. Any other ``c`` stays plain: ``folc``, ``weorc``.

The palatalization word list
----------------------------

``wyrdcraeft/etc/diacritic/palatalization/word_list.txt`` holds the
snapshot forms that the compound split and the rules together get wrong,
written exactly as they should come out. A script generates it; nobody
edits it by hand.

The snapshot is built from kaikki.org's Wiktextract extract of
Wiktionary's Old English entries. Forms tagged as table headers,
templates, classes or romanizations are dropped. Only entries that dot
at least one letter are used. A spelling whose entries disagree on dots
is dropped. Dots on ``sċ`` and ``ċġ`` are removed.

The snapshot is kept in the repository as
``wyrdcraeft/etc/diacritic/palatalization/wiktionary_forms.txt`` and
``wyrdcraeft/etc/diacritic/palatalization/wiktionary_known_words.txt``,
with the download date 2026-12-17, so the list can be rebuilt offline.
The known-words file carries the bare spellings of every Wiktionary Old
English form, which the compound split uses as known words.

The snapshot has 53,399 spellings with ``c`` or ``g``; 439 whose entries
disagree are dropped, leaving 52,960 forms. With these rules the list
has 5,352 entries. Entries are single forms, not lemmas: ``sēċan`` does
not cover ``sēcþ``. A test rebuilds the list from the snapshot and the
current rules and fails if it differs from the file.

Regenerate the snapshot from a local copy of the extract:

.. code-block:: bash

    .venv/bin/python scripts/diacritic/build_palatalization_snapshot.py \
        data/sources/.exclude/wiktionary/kaikki.org-dictionary-OldEnglish-2026-12-17.jsonl \
        --retrieved 2026-12-17

Then regenerate the word list:

.. code-block:: bash

    .venv/bin/python scripts/diacritic/build_palatalization_word_list.py

The palatalization overrides
----------------------------

``wyrdcraeft/etc/diacritic/palatalization/overrides.txt`` is hand-edited.
Each entry is a form written as it should come out, with a comment naming
its source. Overrides win over both the word list and the rules. The
file's current contents:

.. literalinclude:: ../../../wyrdcraeft/etc/diacritic/palatalization/overrides.txt
   :language: text

Measured accuracy
-----------------

Three texts with editors' dots were held out of the tuning and scored
once. Wulfstan's **The Institutes of Polity (2)** is listed apart as a tuning text:
palatalization is scored on lines 1–84, and Latin skipped is counted on
the full file. None of these texts is committed. The accuracy script
reads them from a local directory, by default ``data/sources/.exclude``.
The tables below record the measurement date, the wyrdcraeft version and
the snapshot date.

.. include:: palatalization_accuracy.inc

Bibliography
------------

- Joseph Wright and Elizabeth Mary Wright, *Old English Grammar*, 3rd
  ed., Oxford University Press, 1925, pp. 162–169.
- Richard Marsden, *The Cambridge Old English Reader*, 2nd ed.,
  Cambridge University Press, 2015, pp. 405, 407.
- Bruce Mitchell and Fred C. Robinson, *A Guide to Old English*, 8th
  ed., Wiley-Blackwell, 2012, p. 16.
- Robert J. Hasenfratz and Thomas Jambeck, *Reading Old English: A
  Primer and First Reader*, rev. ed., West Virginia University Press,
  2011, pp. 21–23.
- A. Campbell, *Old English Grammar*, Clarendon Press, 1959,
  pp. 173–178.
- A. Kijak, "What Do Affrication and Vowel Unrounding Have in Common?
  The Case of Velar Palatalization in Old English", *Studia Anglica
  Posnaniensia* 57(1):315–336, 2023, doi:10.14746/stap.2022.57.13. The
  DOI carries 2022.
- "Old English phonology", liquisearch,
  https://www.liquisearch.com/old_english_phonology/distribution_of_velars_and_palatals,
  retrieved 2026-12-10.
- *An account of Old English palatalization based on secondary and
  tertiary sources* (PDF, strikingly.com),
  https://uploads.strikinglycdn.com/files/d5df860a-9b06-465b-83d2-fa2436902e00/An%20account%20of%20Old%20English%20palatalization%20based%20on%20some%20secondary%20and%20tertiary%20sources.pdf?id=166735,
  retrieved 2026-12-17.
- Andrew Rabin (ed.), *Old English Legal Writings: Wulfstan*, Dumbarton
  Oaks Medieval Library 66, Harvard University Press, 2020.
- CLASP, University of Oxford, Beowulf, poem A.4.1,
  https://clasp.ell.ox.ac.uk/db-latest/poem/A.4.1, retrieved 2026-12-17.
- Peter S. Baker, *Old English Aerobics*, "Boethius on Fame",
  https://www.oldenglishaerobics.net/boethius.php, retrieved 2026-12-17.
  The page states: "The standard edition of King Alfred's Boethius is
  Godden and Irvine 2009; the metres have been edited separately in
  Krapp and Dobbie 1931, vol. 5, and, with commentary and glossary, in
  Griffiths 1994."
- Peter S. Baker, *Old English Aerobics*, "Sermo Lupi ad Anglos",
  https://www.oldenglishaerobics.net/sermo.php, retrieved 2026-12-17.
  The page states: "For editions of this homily, see Bethurum 1957, pp.
  255-75 (which presents three different versions) and Whitelock 1963
  (especially valuable for its very full annotations)".
- Wiktionary Old English and Latin entries via kaikki.org Wiktextract,
  https://kaikki.org/dictionary/Old%20English/kaikki.org-dictionary-OldEnglish.jsonl
  and
  https://kaikki.org/dictionary/Latin/kaikki.org-dictionary-Latin.jsonl,
  retrieved 2026-12-17.

License
-------

Wiktionary content used in the palatalization snapshot, the
palatalization word list and the Latin form list is taken from kaikki.org
Wiktextract and is licensed under Creative Commons Attribution-ShareAlike
4.0 International (CC BY-SA 4.0),
https://creativecommons.org/licenses/by-sa/4.0/.
