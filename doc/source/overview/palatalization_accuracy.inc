Measured on 2026-12-17 with wyrdcraeft 1.3.0. Wiktionary snapshot retrieved 2026-12-17.

Held-out texts
==============

.. list-table::
   :header-rows: 1

   * - Text
     - c/g words
     - Rules alone
     - Full pipeline
     - c precision
     - c recall
     - g precision
     - g recall
     - Latin skipped
   * - Boethius on Fame
     - 520
     - 85.2%
     - 93.8%
     - 87.4%
     - 91.7%
     - 99.1%
     - 98.2%
     - 0
   * - Sermo Lupi ad Anglos
     - 519
     - 89.2%
     - 94.4%
     - 93.2%
     - 77.3%
     - 97.7%
     - 99.5%
     - 21
   * - Beowulf
     - 5352
     - 87.8%
     - 94.2%
     - 91.5%
     - 91.8%
     - 96.1%
     - 95.3%
     - 0

Tuning text
===========

.. list-table::
   :header-rows: 1

   * - Text
     - c/g words
     - Rules alone
     - Full pipeline
     - c precision
     - c recall
     - g precision
     - g recall
     - Latin skipped
   * - Institutes of Polity
     - 1057
     - 92.4%
     - 93.2%
     - 79.4%
     - 84.8%
     - 95.3%
     - 99.1%
     - 128

Errors by source and by rule
============================

Boethius on Fame
----------------

By source: rules 28, word_list 4

By rule: c2 1, c3 1, c4 7, c6 13, c7 3, g5 1, g6 2

Sermo Lupi ad Anglos
--------------------

By source: compound 1, rules 24, word_list 4

By rule: c2 1, c4 12, c6 1, c7 7, c8 1, g2 3, g6 1

Beowulf
-------

By source: compound 41, rules 220, word_list 52

By rule: c2 11, c3 32, c4 2, c6 16, c7 36, g2 67, g3 28, g5 18, g6 11


Tuning-text errors
==================

Institutes of Polity
--------------------

By source: compound 24, rules 38, word_list 10

By rule: c3 3, c4 9, c5 4, c6 5, c7 6, c8 2, g2 4, g5 5, g6 1


Sources
=======

Boethius on Fame
----------------

Source: Peter S. Baker, *Old English Aerobics*, https://www.oldenglishaerobics.net/boethius.php

Role: held out

Normalization: none

Retrieved: 2026-12-17

Sermo Lupi ad Anglos
--------------------

Source: Peter S. Baker, *Old English Aerobics*, https://www.oldenglishaerobics.net/sermo.php

Role: held out

Normalization: none

Retrieved: 2026-12-17

Beowulf
-------

Source: CLASP, University of Oxford, poem A.4.1, https://clasp.ell.ox.ac.uk/db-latest/poem/A.4.1

Role: held out

Normalization: drop U+0302 on `g`; `ₒ`→`o`, `ₑ`→`e`, `ᵤ`→`u`

Retrieved: 2026-12-17

Institutes of Polity
--------------------

Source: Andrew Rabin (ed.), *Old English Legal Writings: Wulfstan*, Dumbarton Oaks Medieval Library 66, 2020, pp. 60–99

Role: tuning

Normalization: palatalization gold: lines 1-84; Latin skipped: full file

Palatalization is scored on lines 1-84. Latin skipped is counted on the full file.

Retrieved: 2026-12-17

