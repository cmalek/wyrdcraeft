From a printed book to marked diacritics
=========================================

This page describes the complete hand workflow for turning the Old English
text in a printed edition into a text file that
:doc:`wyrdcraeft source mark-diacritics <command_convert_mark_diacritics>` can
process. Only the last step uses ``wyrdcraeft``. Everything before it (photographing
pages, OCR, and correcting the OCR) happens outside the tool.

The worked example throughout is *Institutes of Polity* (2) in Andrew Rabin
(ed.), *Old English Legal Writings: Wulfstan*, Dumbarton Oaks Medieval Library
66 (Harvard University Press, 2020).

The workflow suits editions of Old English prose and verse such as *Beowulf*
and the works of Ælfric and Wulfstan.

Overview
--------

1. :ref:`Photograph the pages <workflow-capture>` and bundle them into a PDF.
2. :ref:`Run OCR <workflow-ocr>` with Chandra-2 in chunks of at most 10 pages.
3. :ref:`Correct the OCR by hand <workflow-correct>` against the page images.
4. :ref:`Clean up the text <workflow-cleanup>`.
5. :ref:`Run mark-diacritics <workflow-mark>` and read what it gives back.
6. :ref:`Expect to finish at translation time <workflow-limits>`.

.. _workflow-capture:

1. Capture the pages
--------------------

Photograph each page with a phone and bundle the photos into one PDF. Use a
document-scanning mode, not the plain camera. It finds the page edges,
corrects some skew and builds the PDF. You cannot set the DPI on a phone, but
aim for at least 300 dpi equivalent, which current phones can deliver.

Scanning apps
~~~~~~~~~~~~~

- **iPhone or iPad:** the built-in scanner works, so no extra app is needed.
  Open the **Files** app, tap the three-dot menu, and choose **Scan
  Documents**. Photograph each page, then tap **Save**. Files saves the scan
  as one PDF in the folder you pick. The **Notes** app has the same scanner
  (camera button, then **Scan Documents**), but users report that exporting
  several scans from Notes can produce separate PDFs, so prefer Files.
  Third-party apps such as Genius Scan and Adobe Scan also work; they add page
  reordering and cropping.
- **Android:** open the **Google Drive** app, tap the camera button at the
  bottom right, photograph a page, tap **Add** for each further page, then
  crop, name the file and save it as PDF. **Files by Google** also has a scan
  option that saves PDFs. Drive on some newer devices can capture several pages
  in one camera view; for books, scan one page at a time so each page gets
  its own flat, well-lit shot.

The app steps above come from the vendors' own help pages and have not been
tested on every device generation. Menu names change between versions.

Check the type size first
~~~~~~~~~~~~~~~~~~~~~~~~~

OCR needs enough pixels per character. A page of ordinary book type, such as
the Rabin edition, works. A page of very small, dense type, such as a page of
the Bosworth-Toller dictionary, does not. Split such pages into smaller,
higher-resolution sub-images before OCR, or the model will have too few pixels
to tell ``þ``, ``ð`` and ``æ`` apart from their neighbors.

A bad page example
******************

Below is a Bosworth-Toller dictionary page.  This is an example of a page that
does not work well with OCR: the letters are too small, the words are too close
together, and the contrast is too low; see how some of the letters are very
faint.

.. thumbnail:: ../_images/bt.png
  :title: Bosworth-Toller dictionary page
  :height: 200px

  Bosworth-Toller dictionary page.  This is an example of a page that does not work well with OCR:
  the letters are too small, the words are too close together, and the contrast is too low; see
  how some of the letters are very faint.

A good page example
*******************

Below is a page from the Rabin edition of *Old English Legal Writings: Wulfstan*.  This
is an example of a page that works well with OCR: the letters are large, the
words are spread out, and the contrast is high; see how the letters are now
clearly visible.

.. thumbnail:: ../_images/wulfstan.png
  :title: Wulfstan page
  :height: 200px

  A page from the Rabin edition of *Old English Legal Writings: Wulfstan*.  This is an example of a page that works well with OCR:
  the letters are large, the words are spread out, and the contrast is high; see how the letters are now clearly visible.

Lighting
~~~~~~~~

- Use direct sunlight or a bright desk lamp.
- Keep your body and the phone from casting shadows on the page.
- Turn the camera flash **off**.

Flattening the page
~~~~~~~~~~~~~~~~~~~

Flatten the page as far as you can without harming the book. A flat page has
less gutter shadow and less skew, and both lower OCR accuracy.

- Lay a strip of clear, flexible plastic (a gallon zip-top bag works) over the
  page, about an inch in from the spine crease, and hold the ends down.
- At the same time, lift the facing side of the book, cover included, to an
  angle that takes the strain off the spine.

Taking the picture
~~~~~~~~~~~~~~~~~~

- Hold the phone directly over the page and parallel to it, with no tilt in
  either direction.
- Fill the screen with the page.
- Review each photo. If any word or letter is obscured, distorted, too light
  or unclear, retake it. The app can correct small skew but not a badly tilted
  shot.

Repeat for every page you need.

.. _workflow-ocr:

2. Run OCR
----------

The best OCR model we've found so far for historical Old English texts is Chandra-2,
run through the Datalab Playground. The free tier processes at most 10 pages at
a time, so first split the PDF into chunks of 10 pages or fewer.

Splitting the PDF
~~~~~~~~~~~~~~~~~

How you split depends on your PDF reader. In macOS Preview, copy 10 pages,
start a new document, paste the pages in, and save it with a numeric ending
(``wulfstan-01.pdf``, ``wulfstan-02.pdf``). The numbers tell you the order in
which to give the chunks to Chandra-2. Repeat until the whole PDF is in chunks
of 10 pages or fewer.

Running each chunk
~~~~~~~~~~~~~~~~~~

First, open a text editor and create a new file. We'll call it ``wulfstan.txt``.

For each chunk, in order:

1. Open https://www.datalab.to/playground and choose **Convert to Markdown,
   HTML, JSON**.
2. Upload the chunk in the **Upload** box.
3. Choose the **Balanced** OCR mode.
4. Check the box that agrees to the Playground Terms and Privacy Policy, then
   press **Run**.
5. When the job finishes, open the **Markdown** tab in the results.
6. Click the clipboard icon and paste the result into the working text
   document, after the previous chunk.

Leave **Word Bboxes** unchecked. It keeps bold and italic text, which matters
for work where type style carries meaning. For translation work, you do not want
the ``*``/``_`` markup in the text.

Chandra-2 on the Datalab Playground leaves out running headers and page numbers,
which is very useful for translation work.  It does however keep marginal
section numbers and verse line numbers; see :ref:`workflow-cleanup`.

Chandra-2 reports a character error rate of 2.58 percent. That is good, but
for Old English it still means errors on nearly every page, and they cluster on
exactly the letters that matter most. The next step is therefore required.


.. _workflow-correct:

3. Correct the OCR by hand
--------------------------

This is a best-effort pass, not a finished edition. You will fix the rest
later, during translation (:ref:`workflow-limits`). Put the source PDF on one
half of the screen and the OCR text on the other, and compare them in
lockstep. Expect several passes. Almost none of this can be
done by search and replace, because every correction depends on context. The
only mechanical replacements are the ones listed under
:ref:`workflow-cleanup`.

Letters the OCR gets wrong
~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Correct
     - Common OCR output
   * - ``þ`` (thorn)
     - ``b`` or ``p``
   * - ``Þ`` (captial thorn)
     - ``P``
   * - ``ð`` (eth)
     - ``d`` or ``o``
   * - ``Ð`` (captial eth)
     - ``D``
   * - ``æ`` (æsc)
     - ``ae`` or ``a``
   * - ``ƿ`` (wynn)
     - ``D``, ``o``, ``O`` or similar. Modern editions print ``w``/``W``
       instead, so wynn only appears in editions that keep the manuscript
       letter.
   * - ``il`` or ``li``
     - the ``i`` is lost, or turned into ``l``, especially beside tall
       letters. These are hard to spot.

When the source carries macrons and dots, also watch for:

- ``ī`` losing its macron. The dot of the ``i`` and the macron look much alike
  to the model.
- dots over ``ċ`` and ``ġ`` being lost.
- ``ǣ`` coming out as ``ā``, ``æ`` or ``a``.

Words that run together
~~~~~~~~~~~~~~~~~~~~~~~

OCR sometimes joins adjacent words. Old English forms compounds freely, so a
joined pair is not always an error. Check each against the page image.

Rules of thumb
~~~~~~~~~~~~~~

- A bare ``pe`` is always ``þe``. There is no Old English word ``pe``.
- A bare ``be`` needs real reading. ``be`` is a genuine preposition, so you
  must understand enough of the sentence to know whether it is ``be`` or a
  damaged ``þe``.
- Vocabulary helps. If you see ``pencan``, you know there is no such word and
  it must be ``þencan``.
- A word ending in ``-ep``, ``-eb``, ``-ap`` or ``-ab`` is likely to be ``-eþ``,
  the present indicative ending of the singular or plural verb.
- A word ending in ``-ep``, ``-eb``, is likely to be ``-eþ``, the present
  indicative ending of a singular or plural verb.
- A word ending in ``-ap``, ``-ab``, is likely to be ``-aþ``, the present
  indicative ending of a singular or plural verb.

Old print abbreviations
~~~~~~~~~~~~~~~~~~~~~~~

Older editions may print characters that need replacing. See the next
section.

.. _workflow-cleanup:

4. Clean up the text
--------------------

These are the only edits that can safely be made mechanically:

.. list-table::
   :header-rows: 1
   :widths: 25 20 55

   * - Found
     - Replace with
     - Notes
   * - ``ᐧ`` (U+1427, Canadian syllabics final middle dot)
     - ``-`` or nothing
     - Older texts produce this short mark inside words, often between a prefix
       and the rest of the word (``ġe-``). Convert it to a normal hyphen or
       delete it.
   * - ``ꝥ`` (U+A765, thorn with stroke)
     - ``þæt``
     - Old shorthand for *þæt*.
   * - ``ł`` (U+0142, l with stroke)
     - ``oððe``
     - Shorthand for *oððe* ‘or’, from the Latin *vel*.
   * - ``

Then remove everything in the text that is not Old English:

- **Marginal section numbers.** Chandra-2 keeps them.
- **Verse line numbers.** Chandra-2 keeps them too.

Left in the text, these numbers become tokens in the stream that
``mark-diacritics`` reads.

.. _workflow-mark:

5. Run mark-diacritics
----------------------

.. code-block:: bash

    wyrdcraeft source mark-diacritics wulfstan.txt

This writes ``wulfstan.fixed.txt`` and the three reports. See
:doc:`command_convert_mark_diacritics` for what each one contains. Run the
command once, then read the ``.fixed`` text for anything obviously wrong, such
as:

- Latin words that picked up Old English diacritics.
- A macron or palatal dot that is clearly wrong for the context.

Fix what you find, and leave the rest for translation. The anomalies report can
help with the first check. The unknown-words and unaligned-words reports are
not part of this workflow: macronization is still a work in progress, and the
loss from unmarked words is accepted for now.

.. _workflow-limits:

6. What diacritic marking cannot do
-----------------------------------

Do not expect the result to be complete.

- **Coverage is partial.** Inflection produces millions of word forms, and the
  database does not hold them all. A form the index lacks gets no macrons.
- **Spelling alone cannot decide some words.** Many words are spelled the same
  and differ only in vowel length. The tool cannot choose between them until
  someone has worked out the meaning in context, which happens at translation
  time.
- **Palatal dots are more accurate than macrons, but not perfect.** The dots
  on ``ċ`` and ``ġ`` come from a rule-based pipeline, not from a lookup of
  known forms, so they work on words the macron index has never seen. The
  rules still miss some words. A consonant was sometimes palatalized by a
  front vowel that later sound changes removed from the word, so the
  spelling no longer shows why the consonant is palatal. Finding these
  exceptions is ongoing work. See :doc:`palatalization` for the rules, the
  overrides and the measured accuracy.
- **OCR errors you missed will reduce coverage.** The index matches whole
  words exactly, so a leftover ``be`` for ``þe``, or a leftover ``d`` for
  ``ð``, will not match. Such errors are often found only during translation,
  when a word makes no sense or is not in Bosworth-Toller. Correct them in the
  source text at that point.
