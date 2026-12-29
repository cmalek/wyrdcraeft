``wyrdcraeft palatalization export``
====================================

This command writes the answer key that the TypeScript port of the
palatalizer and the Latin-run detector is tested against. Every value in it
comes from the production services. It is a maintainer command: it needs a
source checkout, because it reads test fixtures, repository data files and
git state.

Command usage
-------------

.. code-block:: bash

    wyrdcraeft palatalization export --out DIR [--texts-dir PATH --local-out PATH]

Options
-------

- ``--out DIR``: receives the committed tree. ``DIR`` must be empty or absent.
- ``--texts-dir PATH``: directory that holds the four accuracy texts.
- ``--local-out PATH``: receives the local-only tree. ``PATH`` must be empty
  or absent, and neither it nor ``--out`` may be inside the other.

``--texts-dir`` and ``--local-out`` go together.

Database fingerprint
--------------------

.. code-block:: bash

    wyrdcraeft palatalization fingerprint [--json]

Both manifests (schema version 2) hold a ``database`` block that fingerprints
the only thing the export reads from the dictionary database, its form keys:

- ``forms_keys_sha256``: the SHA-256 of the distinct non-empty ``form_key`` and
  ``formi_key`` values in code point order, each followed by a newline. These
  are the data lines of ``form_keys.txt.gz``.
- ``forms_keys``: the number of those values.

``wyrdcraeft palatalization fingerprint`` prints the block an export would
record for the current database, so you can tell whether an existing export is
stale without running one. ``--json`` prints it as one JSON object; without it
the two values are printed for a person to read. The command needs only the
database: no clean work tree, texts or destination. It changes no data, and
fails with the export's messages when the database is missing, lacks a
populated table or has non-``BINARY`` key columns.

Requirements
------------

The command writes nothing unless all of these hold:

- The work tree is clean, untracked files included
  (``git status --porcelain --untracked-files=all`` prints nothing).
- The running ``wyrdcraeft`` package is tracked by that checkout.
- The canonical dictionary database exists with a populated ``forms`` table,
  whose ``form_key`` and ``formi_key`` columns use ``BINARY`` collation. Build
  it with ``wyrdcraeft dictionary build --with-morphology``.
- A ``--local-out`` inside a git work tree is ignored by it, as is its
  temporary sibling ``.NAME.wyrdcraeft-export-*``.

What is written
---------------

``--out`` mirrors the TypeScript repository, so it can be copied into its root
after review:

- ``fixtures/golden/``: the input sets under ``inputs/``, eight
  ``.jsonl.gz`` record files and ``manifest.json``, which covers every other
  file of the tree. These golden files may total at most 50 MB.
- ``packages/prica-data/data/``: the palatalization data files, the macron
  index keys and ``ATTRIBUTION.md``.
- ``packages/latin-detector-data/data/``: the Latin form list, the form keys,
  the macron index keys and ``ATTRIBUTION.md``.

``--local-out`` receives ``manifest.json`` and one directory per accuracy text
with the scored text, reports, scored segments and Latin skips, with and
without Latin detection. These files hold copyrighted text: keep them out of
any repository. When texts are given, the command also fails if five
consecutive words of one appear anywhere under ``--out``.

Both trees are built beside their destinations and renamed into place only
when every check has passed. Two runs on the same commit, database, Python,
zlib and texts produce identical bytes.

The name of each file is printed to standard error as it is written. On a
failed check the command prints ``Error:`` and the reason, and exits with
status 1.

Example
-------

.. code-block:: bash

    wyrdcraeft palatalization export --out /tmp/palatalization-export
