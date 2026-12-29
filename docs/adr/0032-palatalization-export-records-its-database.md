---
status: proposed
---

# The palatalization export records the database it read

[ADR 0031](0031-palatalization-export-is-the-production-answer-key.md) ends with a known gap: the export is byte-identical for the same commit *and database*, but the manifest names only the commit. The dictionary database is built locally and is not in git. A rebuilt database can change the answer key with no commit at all, and an old database can sit behind a new commit. Either way, the manifest's commit no longer says what produced the answer key.

`wyrdcraeft-js` now treats wyrdcraeft as upstream and is automating its sync (its ADRs 0004 and 0005). Its staleness check needs to know, without running a full export, whether the database still matches the one recorded in the committed manifest. Its requirement is `docs/export-contract.md` in that repository, schema version 2.

## What the export reads from the database

Only one thing: whether a key is present in `forms.form_key` or `forms.formi_key` (`KnownOldEnglishForms`). The export already writes every distinct non-empty key to `form_keys.txt.gz`. So the keys are the database's entire contribution to the answer key, and fingerprinting them fingerprints everything the export depends on. Nothing else in the database, such as definitions or entry links, needs to be covered.

One edge is outside the fingerprint. An empty key is not a key here, as in `form_keys.txt.gz`, yet the lookup would match a token that folds to nothing against an empty value. The database built on 2026-12-29 holds no empty key.

## Decision

### The manifest gains a `database` block; schema version 2

Both manifests, `--out` and `--local-out`, gain one field between `unicodedata_version` and `files`:

```json
"database": {
  "forms_keys_sha256": "<hex>",
  "forms_keys": 0
}
```

- `forms_keys` is the number of distinct non-empty values of `form_key` and `formi_key` together.
- `forms_keys_sha256` is the SHA-256 of those values sorted in code-point order, each encoded as UTF-8 and followed by `\n`. That is exactly the data lines of `form_keys.txt.gz`, without its `#` header lines and without gzip, so the value does not depend on the zlib build.

`schema_version` becomes 2. Nothing else in the contract changes.

### A read-only command prints the same block

```
wyrdcraeft palatalization fingerprint [--json]
```

- It prints the `database` block the export would write, computed by the same function, so the two cannot disagree.
- It reads only the database: it does not need a clean tree, the accuracy texts or a destination.
- It runs the export's database checks (present, populated, `BINARY` collation) and fails with the same messages.
- `palatalization` is already in `DATABASE_GATE_SKIP_COMMANDS`, so the root gate does not create or migrate a database first.
- Without `--json` it prints the two values for a person to read.

### The building commit is not recorded, for now

The dictionary build reports `built_at` and forgets it. It does not store the commit it was built from. Recording that would mean a build-metadata table and a migration. The content fingerprint already answers the question downstream needs ("is this the same database?"), so the building commit is left for a later decision.

## Considered and rejected

- **Hash the SQLite file.** Changes with page layout, `VACUUM` and unrelated tables even when the keys are identical.
- **Use the `form_keys.txt.gz` hash already in the manifest.** It already covers the keys, but it depends on the zlib build, and checking it means running the export or reimplementing its gzip output.
- **Hash the whole `forms` table.** Covers columns the export never reads, so it would report "stale" after changes that cannot affect the answer key.
- **Refuse a database not built from HEAD.** Needs the building commit, which the build does not record (see above).

## Consequences

- The manifest says what produced the answer key: the commit, Python, Unicode, and the database's keys.
- `wyrdcraeft-js` can detect a rebuilt database in seconds, without exporting.
- Schema version 2 is a contract change: `wyrdcraeft-js` changes its readers first, then syncs.
- The keys are read once, near the end of an export. A dictionary build running at the same time could change them after the golden records were computed; neither the export nor the fingerprint guards against that.
- A change to the morphology generator still reaches the answer key only after `wyrdcraeft dictionary build --with-morphology`. The fingerprint shows the change once the database is rebuilt, not before.
