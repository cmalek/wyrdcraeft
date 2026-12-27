---
status: accepted
---

# The palatalization export is an answer key produced by production code

`wyrdcraeft-js` is porting the palatalizer and the Latin-run detector to TypeScript. It tests the port against files that `wyrdcraeft palatalization export` writes. The requirement is that repository's `docs/export-contract.md`, schema version 1. This ADR records how wyrdcraeft meets it. It does not restate the file formats.

An answer key is only useful if every value in it is what production code returns. A copy of any logic inside the exporter would drift, and the port would then be tested against the copy.

## Decision

### The exporter calls production services through one shared wiring

The lexicon, palatalizer, rules, compound splitter, word-part splitter, known-word lookup, Latin form list, Latin detector and scorer are built in one place. Both the exporter and `scripts/diacritic/palatalization_accuracy.py` use it. The database path is resolved as the script resolves it, with `get_canonical_db_path()` and no argument, so a custom `app_data_dir` cannot point the two at different databases.

### Production code grows public seams; its behavior does not change

- `PalatalizationAccuracy` gets a public per-line iterator: line number, lexical matches, skipped indexes and one result per scored segment (token index, segment, gold, pipeline, source, rules). `score()`, the full-file Latin count and both local skip files consume it.
- The text catalog, `_prepare_text`, the Beowulf normalization and the full-file Latin count move from the script into a service. The script imports them.
- The palatalization file readers, the Latin form list's ordered data lines and the dash splitter become public, so the exporter does not copy them.
- The two identical `LEXICAL_TOKEN_RE` definitions become one.

The script's printed misses and RST output must be byte-identical before and after, comparing two runs made on the same day (the RST carries the date).

### Shape

- `wyrdcraeft/cli/palatalization.py` holds the `palatalization` group and the `export` command: options, messages and exit status only.
- `palatalization` joins `DATABASE_GATE_SKIP_COMMANDS`. The root gate would otherwise create or migrate a database before the exporter's own checks run.
- Records live in `wyrdcraeft.models`.
- Under `wyrdcraeft/services/palatalization/`, a thin exporter facade runs separate collaborators: preflight, input sets, record files, data bundles, local-only output, leak check, and deterministic writing with the manifest.
- Source paths, the database path and the git state are inputs, so tests run on a small fixture and a small `forms` table.

### All or nothing

Preflight fails before anything is written when:

- `git status --porcelain --untracked-files=all` is not empty;
- the package's own `__init__.py` is not tracked by the repository that git finds (an installed copy inside another repository);
- the database is missing or a required table is empty;
- `forms.form_key` or `forms.formi_key` declares a collation other than `BINARY`;
- `--out` or `--local-out` exists and is not empty, or, with symlinks resolved, either is the other or inside it;
- `--local-out` is inside a git work tree and either it or its temporary staging sibling is not ignored by it;
- only one of `--texts-dir` and `--local-out` is given, or a catalog text is missing.

Each tree is built in a recognizably named temporary sibling directory, removed on any failure or interrupt. Both are renamed into place only when complete and every check has passed. If the second rename fails, the first is undone. A process killed outright between or before the renames is not covered.

Before the rename, the committed golden files (`fixtures/golden/`, not the data bundles) must total 50 MB or less. Over the limit, the command reports the size of each file and leaves nothing behind. A throwaway estimate on 2026-12-26 put them near 21 MB.

Tracked files under `graphify-out/cache/` change in every agent session, so the tree is rarely clean. That directory will be removed from git and ignored. The rest of `graphify-out/` stays tracked, and a graph refresh must be committed before an export.

### Nothing from the accuracy texts reaches `--out`

The code that writes `--out` never receives `--texts-dir`. In addition, whenever texts are given, the command fails before renaming if any five consecutive words of a text appear in any decompressed `--out` file. Words come from the production tokenizer, lowercased, marks stripped, matched across line breaks. A run without the texts has nothing to compare and skips this check.

## Readings of the contract

| Point | Reading |
| --- | --- |
| Institutes `skips.jsonl` covers two files but records name no file | All `scored.txt` records, then all `skipscan.txt` records; `line_no` restarts at 1. (Maintainer's choice.) |
| Retrieval dates for Bosworth-Toller and Tichý are not recorded | Written as "in wyrdcraeft since" 2026-02-28 and 2026-03-01, never as "retrieved". (Maintainer's choice.) |
| `segment` in a segment record | The dash segment as it appears in `scored.txt`, gold dots included. The pipeline saw it with `c`/`g` dots removed and NFC applied. |
| `token_index` | Counts every lexical match on the line from 0, skipped ones included. |
| `line_no` | From 1 everywhere. In `latin_skip.jsonl.gz` it is the line number in `latin_mixed_lines.txt`, comment lines counted. |
| Data line, palatalization files | What the production reader for that file yields. |
| Data line, Latin form list | What `LatinFormList.load` keeps: stripped, not blank, not starting `#`. |
| Data line, `edge_tokens.txt` | Text before `#`, stripped; empty results dropped. |
| Data line, `latin_mixed_lines.txt` | A line that is not blank and does not start with `#`, otherwise unchanged. |
| "Every key and value" in the macron index | The keys and values of `unique` and `ambiguous` only, not `meta` or the completion records. |
| Acceptance 2, "line count" | The count of data lines as the manifest defines it (`#` headers not counted). A line ends at `\n` only. |
| `records` for `report.*.json` in the local manifest | `null`: each is one object, not a list of records. |
| `form_keys.txt.gz` license | `THIRD_PARTY_NOTICES.md` gives the Tichý data as CC BY 4.0, as the contract expected. |
| Fixture lines | Both fixtures are composed, not quoted, so no citation can be wrong. |
| Edge-token exception to NFC | The unchanged variant stays exactly as written; the two mark-stripped variants are NFC as for any other piece. (Maintainer's choice.) |

`overrides.txt` is copied unchanged, although eight entries are single words noted while scoring the accuracy texts. "Nothing derived from those texts" means text from the editions, not the maintainer's own readings of single words. (Maintainer's choice.)

## Considered and rejected

- **Recompute segment values in the exporter.** Leaves the scorer untouched, but the answer key would come from a copy of its logic.
- **Wrap the palatalizer to record calls.** Captures dots and source, but not line, token or gold, which would still have to be rebuilt.
- **Import the script by path from the package.** Avoids moving code, at the price of runtime loading from a directory that is not part of the package.
- **Write the exporter as another script.** The contract names a `wyrdcraeft` command, and `AGENTS.md` puts logic in services.

## Consequences

- The export needs a source checkout: it reads test fixtures, git state and repository data files. It is a maintainer command, not a feature for installed users.
- Byte-identical output holds for the same commit, database, Python and zlib builds, and catalog texts. The manifest records the commit, Python and Unicode versions, but not the database, which is built locally and is not in git.
- A change to the scorer, lexicon, rules or detector changes the answer key. The port picks it up at the next export.
