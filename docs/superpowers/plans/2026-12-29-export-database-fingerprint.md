# Export Database Fingerprint Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Both export manifests record the database keys the export read, and `wyrdcraeft palatalization fingerprint` prints the same block.

**Architecture:** One new module, `export/database.py`, owns everything the export asks of the database: the checks moved out of preflight, the sorted key bytes, and their fingerprint. `DataBundles.write` returns the fingerprint of the exact bytes it wrote to `form_keys.txt.gz`; the command builds the same object from the database.

**Tech Stack:** Python stdlib (`hashlib`, `sqlite3`), SQLAlchemy, Click, pytest.

**Spec:** `docs/adr/0032-palatalization-export-records-its-database.md` and wyrdcraeft-js `docs/export-contract.md` (schema version 2).

## Global Constraints

- `schema_version` is `2`; `database` sits between `unicodedata_version` and `files`.
- Block fields in order: `forms_keys_sha256` (lowercase hex), `forms_keys` (int).
- Hashed bytes: distinct non-empty `form_key` and `formi_key`, sorted by `str` order, UTF-8, each followed by `\n`.
- Nothing else in the contract changes. Nothing outside this repository changes. Never push.
- `AGENTS.md`: models in `wyrdcraeft.models`, logic in services, CLI only options/messages/exit status, method bodies of 60 lines at most, Napoleon docstrings and `#:` comments.

## Review Focus

- A file that is not SQLite at the database path: an `Error:` line and status 1, no traceback (Task 1).
- A database without the populated tables: the export's message, no migration or creation by the root gate (Task 2).
- A missing database: status 1, and no database file appears (Task 2).
- Running the command: the database bytes are unchanged and nothing new appears beside it (Task 2).
- Non-ASCII keys: order is by code point, not locale (Task 1).

---

### Task 1: Fingerprint, shared key bytes and schema version 2

**Files:**
- Modify: `wyrdcraeft/models/palatalization_export.py`
- Create: `wyrdcraeft/services/palatalization/export/database.py`
- Modify: `export/{preflight,bundles,writer,exporter}.py`
- Test: `tests/palatalization_export/test_database.py` (new); `test_writer.py`, `test_preflight.py` (adjust)

**Interfaces (produced):**
- `@dataclass(frozen=True) DatabaseFingerprint(forms_keys_sha256: str, forms_keys: int)` in models.
- `FormKeyList(keys: frozenset[str])` with attributes `lines: bytes` and `fingerprint: DatabaseFingerprint`.
- `ExportDatabase(db_path: Path)` with `check() -> None` and `fingerprint() -> DatabaseFingerprint`, both raising `ExportError`.
- `DataBundles.write(writer) -> DatabaseFingerprint`.
- `TreeWriter.write_manifest(rel: str, state: GitState, database: DatabaseFingerprint) -> None`.

- [ ] **Step 1: Failing tests.** `test_database.py`, on a `forms` table with rows `('ċild','cild')`, `('cild','')`, `('þæt',NULL)`, with `database.require_populated_dictionary_index` stubbed:

```python
expected = "cild\nþæt\nċild\n".encode()
assert ExportDatabase(path).fingerprint() == DatabaseFingerprint(
    hashlib.sha256(expected).hexdigest(), 3)
```

Also: a path holding `b"not a database" * 100`, unstubbed, raises `ExportError` naming the path. And an export of the tiny sources with `StubPreflight(tiny.TEXTS)` and a local tree: both manifests carry `database` as the fourth of the keys after `wyrdcraeft`, `python`, before `files`, `schema_version == 2`, and `sha256`/`records` agree with the decompressed non-`#` lines of `form_keys.txt.gz`.
In `test_writer.py::test_manifest_shape` pass `DatabaseFingerprint("0" * 64, 0)` and add `"database"` to the expected key list.

- [ ] **Step 2:** `.venv/bin/pytest tests/palatalization_export -q` — expected: the new tests fail on the missing module.
- [ ] **Step 3:** Implement. Move `_check_database`, `_check_collation`, `_KEY_COLUMNS` and `_BUILD_ADVICE` from `preflight.py` into `ExportDatabase` with messages unchanged; `ExportPreflight.check` calls `ExportDatabase(self._sources.db_path).check()`. Point `test_preflight.py`'s `stub_database` at the new module. `fingerprint()` runs `check()`, reads `FormsTableLookup.all_keys()`, closes the lookup, and turns `SQLAlchemyError` into `ExportError`. `bundles.py` writes header bytes plus `FormKeyList.lines`. The exporter hands the returned fingerprint to both `write_manifest` calls. `_SCHEMA_VERSION = 2`.
- [ ] **Step 4:** Same pytest command — expected: all pass.
- [ ] **Step 5:** Commit `DEV: export manifests record the database keys (schema 2)`.

### Task 2: `palatalization fingerprint` command and docs

**Files:**
- Modify: `wyrdcraeft/cli/palatalization.py`
- Modify: `doc/source/overview/command_palatalization_export.rst`, `doc/source/changelog.rst`
- Test: `tests/palatalization_export/test_cli.py`

**Interfaces (consumed):** `ExportDatabase.fingerprint`, `writer.encode_record`, `DatabaseFingerprint`.

- [ ] **Step 1: Failing tests** in `test_cli.py`:
  - `--json` on a populated fixture database prints exactly `'{"forms_keys_sha256":"<hex of b"cyning\n">","forms_keys":1}\n'`; the database bytes and the directory listing are unchanged; `ensure_database_ready` patched to raise is never called.
  - Without `--json`: `"forms_keys: 1\nforms_keys_sha256: <hex>\n"`.
  - Missing database: exit 1, stderr `Error: Dictionary database not found: <path>. Run `wyrdcraeft dictionary build --with-morphology`.`, path still absent.
  - Database with only an empty set of required tables (unstubbed): exit 1, stderr contains `missing required tables`.
- [ ] **Step 2:** `.venv/bin/pytest tests/palatalization_export/test_cli.py -q` — expected: fail with "No such command".
- [ ] **Step 3:** Add `fingerprint_command(as_json: bool)`: `ExportDatabase(get_canonical_db_path()).fingerprint()`, errors echoed as `Error: …` with exit 1.
- [ ] **Step 4:** Document the command, the `database` block and schema 2 in the rst and the changelog.
- [ ] **Step 5:** pytest passes; commit `DEV: wyrdcraeft palatalization fingerprint`.

### Task 3: Verify, accept, refresh the graph

- [ ] Full `pytest`, `ruff check`, `ruff format --check`, `mypy`, `make napoleon-gate`.
- [ ] Set ADR 0032 to `accepted`; commit `DOCS: accept ADR 0032`.
- [ ] `graphify update .`; commit `DATA: refresh the graph for the database fingerprint`.
- [ ] On the real database: `fingerprint --json`; two exports (with texts, if present), `diff -r` of `--out`; compare both manifests' blocks with the command and with `form_keys.txt.gz`.
- [ ] Fast-forward `master` to the branch; `git status` clean.

## Review against ADR 0032

| ADR / spec item | Task |
| --- | --- |
| Block in both manifests, position, schema 2 | 1 |
| Hash rule, same bytes as `form_keys.txt.gz` | 1 |
| Same function for export and command | 1 (`FormKeyList`) |
| Reused checks and messages | 1 (`ExportDatabase.check`) |
| Command, `--json`, plain output, gate skip, writes nothing | 2 |
| Acceptance 1 (determinism), 3 (command equals manifests), 4 (count and hash), 6, 7 | 3 |
| Building commit not recorded | no task, by decision |
