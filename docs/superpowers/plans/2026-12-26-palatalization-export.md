# Palatalization Export Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add `wyrdcraeft palatalization export`, which writes the answer key for the TypeScript port from the production palatalizer, Latin detector and scorer.

**Architecture:** Production services are built in one `PalatalizationServices` class used by both the accuracy script and the exporter. A thin `PalatalizationExporter` facade runs preflight, input sets, golden records, data bundles, local output and a leak check, writing into staging directories that are renamed into place only when everything passes.

**Tech Stack:** Python 3.13 stdlib (`gzip`, `lzma`, `json`, `hashlib`, `sqlite3`, `subprocess`), Click, existing wyrdcraeft services. No new dependencies.

**Spec:** `~/src/personal/wyrdcraeft-js/docs/export-contract.md` (the requirement, read-only) and `docs/adr/0031-palatalization-export-is-the-production-answer-key.md` (decisions and readings). Read both before any task.

## Global Constraints

- Never modify anything under `~/src/personal/wyrdcraeft-js`. Never push.
- The contract's schema is fixed (schema version 1). If something cannot be met, stop and tell the maintainer.
- The exporter never re-implements palatalizer, lexicon, detector or scorer logic.
- JSON: `json.dumps(record, ensure_ascii=False, separators=(",", ":"))`, fields in the contract's order, one record per line, each ending `\n`, UTF-8, no BOM. This applies to JSONL, `manifest.json` and `report.*.json`.
- Gzip: `gzip.GzipFile(filename="", mode="wb", fileobj=..., mtime=0, compresslevel=9)`.
- Every set is emitted in Python `str` sort order.
- Data models (`@dataclass`) live in `wyrdcraeft/models/`; logic in service classes; `click` only in `wyrdcraeft/cli/`.
- Functions and methods are 60 lines or fewer. Class and function docstrings follow `AGENTS.md`; attributes and module globals get `#:` comments.
- Error messages never quote text from the four accuracy texts.
- Work on branch `feature/palatalization-export`. Commit messages use `DEV:`, `DATA:` or `DOCS:`.
- After each task: `.venv/bin/ruff check <touched>`, `.venv/bin/ruff format <touched>`, `.venv/bin/mypy <touched>`, all clean. Tests run with `.venv/bin/pytest`.

## Review Focus

1. A run is interrupted or a step raises halfway (Task 7, Task 11): neither `--out` nor `--local-out` appears, and no staging directory is left.
2. The tree is dirty from tool churn (Task 10): the command names the first few dirty paths so the maintainer knows what to commit.
3. `--local-out` is relative, a symlink into `--out`, or an unignored folder in a git checkout (Task 10): refused before anything is written.
4. `--out` is an existing file, or its parent does not exist (Task 10): a clear error for the file; missing parents are created only after preflight passes.
5. A catalog text is missing or not valid UTF-8 (Task 10): a clear error naming the file, nothing written, no traceback.

---

## File Structure

| File | Responsibility |
| --- | --- |
| `wyrdcraeft/services/palatalization/tokens.py` (new) | `LEXICAL_TOKEN_RE`, `split_segments` |
| `wyrdcraeft/services/palatalization/wiring.py` (new) | Build the production services once |
| `wyrdcraeft/services/palatalization/catalog.py` (new) | Accuracy text catalog and preparation |
| `wyrdcraeft/services/palatalization/accuracy.py` | Per-line iterators behind `score()` |
| `wyrdcraeft/models/palatalization.py` | `CatalogText`, `LineSkips`, `ScoredSegment`, `ScoredLine` |
| `wyrdcraeft/models/palatalization_export.py` (new) | `ExportSources`, `ExportRequest`, `GitState`, `FileEntry`, `ExportResult` |
| `wyrdcraeft/services/palatalization/export/` (new) | `errors.py`, `inputs.py`, `records.py`, `writer.py`, `staging.py`, `bundles.py`, `local.py`, `leaks.py`, `preflight.py`, `exporter.py` |
| `wyrdcraeft/cli/palatalization.py` (new) | `palatalization export` command |
| `tests/palatalization_export/` (new) | `__init__.py`, `sources.py` (tiny sources) and one test file per unit |
| `tests/fixtures/palatalization/export/` (new) | `edge_tokens.txt`, `latin_mixed_lines.txt` |

---

### Task 1: Branch, baseline and a tree that can stay clean

**Files:**
- Modify: `.gitignore`, `CONTEXT.md`
- Commit: `docs/adr/0031-*.md`, this plan

**Interfaces:**
- Produces: `$SCRATCH/baseline.rst` and `$SCRATCH/baseline-misses.txt`, the accuracy script's output before any code change. `$SCRATCH` is the session scratchpad directory. The misses file holds words from the texts: keep it in `$SCRATCH`, never print or commit it.

- [ ] **Step 1: Create the branch**

Run: `git switch -c feature/palatalization-export`

- [ ] **Step 2: Capture the baseline**

```bash
.venv/bin/python scripts/diacritic/palatalization_accuracy.py --output "$SCRATCH/baseline.rst" --misses 100000 > "$SCRATCH/baseline-misses.txt"
```

Expected: exit 0, both files non-empty.

- [ ] **Step 3: Stop tracking the graph cache**

Append `graphify-out/cache/` to `.gitignore`, then run `git rm -r -q --cached graphify-out/cache`.

- [ ] **Step 4: Add the glossary term**

In `CONTEXT.md`, following its existing entry format, add **Answer key**: the files the export writes, whose every value is what production code returns, and against which the TypeScript port is tested.

- [ ] **Step 5: Verify and commit**

Run: `git status --porcelain graphify-out/cache` → only staged deletions.

```bash
git add .gitignore CONTEXT.md docs/adr/0031-palatalization-export-is-the-production-answer-key.md docs/superpowers/plans/2026-12-26-palatalization-export.md
git commit -m 'DOCS: ADR 0031 and plan for the palatalization export; untrack graph cache'
```

---

### Task 2: Public readers and one token module

**Files:**
- Create: `wyrdcraeft/services/palatalization/tokens.py`
- Modify: `wyrdcraeft/services/palatalization/accuracy.py`, `wyrdcraeft/services/markup.py:45-50`, `wyrdcraeft/services/palatalization/lexicon.py` (`read_forms`), `wyrdcraeft/services/palatalization/snapshot.py` (`_read_lines`, `_data_lines`), `wyrdcraeft/services/latin/forms.py` (`load`), `wyrdcraeft/services/latin/known_old_english.py`
- Test: `tests/test_palatalization_tokens.py`

**Interfaces:**
- Produces:
  - `tokens.LEXICAL_TOKEN_RE: Final[re.Pattern[str]]` (the current pattern, moved unchanged; `markup.LEXICAL_TOKEN_RE` stays importable as this same object)
  - `tokens.split_segments(token: str) -> list[str]`: non-empty pieces split on `-`, U+2013, U+2014
  - `PalatalizationLexicon.read_data_lines(path: Path) -> list[str]` (staticmethod; `#` comment removed, stripped, empty dropped; `read_forms` uses it)
  - `snapshot.read_lines(path: Path) -> list[str]`, `snapshot.data_lines(lines: list[str]) -> list[str]` (the private functions, renamed)
  - `LatinFormList.iter_lines(path: Path = DEFAULT_LATIN_FORMS_PATH) -> Iterator[str]` (classmethod or staticmethod; file order; `load` uses it)
  - `FormsTableLookup.all_keys() -> frozenset[str]`: every non-empty `form_key` and `formi_key`

- [ ] **Step 1: Write the failing tests**

```python
def test_split_segments_drops_dashes_and_empties():
    assert split_segments("ge-cēas–þæt—") == ["ge", "cēas", "þæt"]

def test_markup_and_accuracy_share_one_token_regex():
    assert markup.LEXICAL_TOKEN_RE is tokens.LEXICAL_TOKEN_RE is accuracy.LEXICAL_TOKEN_RE

def test_lexicon_data_lines_strip_comments(tmp_path):
    path = tmp_path / "o.txt"
    path.write_text("# head\niċ  # why\n\n", encoding="utf-8")
    assert PalatalizationLexicon.read_data_lines(path) == ["iċ"]

def test_latin_iter_lines_keeps_file_order(tmp_path):
    path = tmp_path / "f.xz"
    path.write_bytes(lzma.compress("# h\nzeta\n\nalpha\n".encode()))
    assert list(LatinFormList.iter_lines(path)) == ["zeta", "alpha"]

def test_all_keys_merges_both_columns_without_blanks(tmp_path):
    db = tmp_path / "f.sqlite3"
    with sqlite3.connect(db) as con:
        con.execute("create table forms (form_key text, formi_key text)")
        con.executemany("insert into forms values (?, ?)", [("a", "b"), ("b", ""), ("c", "a")])
    lookup = FormsTableLookup(db)
    assert lookup.all_keys() == frozenset({"a", "b", "c"})
    lookup.close()
```

- [ ] **Step 2: Run, expect failure**

Run: `.venv/bin/pytest tests/test_palatalization_tokens.py -v` → FAIL, `ModuleNotFoundError: ... tokens`.

- [ ] **Step 3: Implement the interfaces above**

`palatalizer.py` keeps its own capturing split, which needs the separators.

- [ ] **Step 4: Run the palatalization, Latin and markup tests**

Run: `.venv/bin/pytest tests/test_palatalization_tokens.py tests/test_palatalization_lexicon.py tests/test_palatalization_snapshot.py tests/test_latin_forms.py tests/test_known_old_english.py tests/test_markup.py tests/test_palatalizer.py -q` → PASS.

- [ ] **Step 5: Commit** — `DEV: public palatalization readers and one lexical-token module`

---

### Task 3: Per-line iterators behind the scorer

**Files:**
- Modify: `wyrdcraeft/models/palatalization.py`, `wyrdcraeft/services/palatalization/accuracy.py`
- Test: `tests/test_palatalization_accuracy.py`

**Interfaces:**
- Consumes: `tokens.LEXICAL_TOKEN_RE`, `tokens.split_segments`
- Produces, frozen dataclasses:
  - `LineSkips(line_no: int, line: str, spans: tuple[tuple[int, int], ...], skipped: frozenset[int])`
  - `ScoredSegment(token_index: int, segment: str, gold: DotPattern, pipeline: DotPattern, source: PalatalizationSource, rules: DotPattern)`
  - `ScoredLine(skips: LineSkips, segments: tuple[ScoredSegment, ...])`
  - `PalatalizationAccuracy.skips(text: str) -> Iterator[LineSkips]`: every line of `text.splitlines()`, `line_no` from 1; `skipped` is empty when the detector is `None`
  - `PalatalizationAccuracy.lines(text: str) -> Iterator[ScoredLine]`: built on `skips`; segments are the dash segments with `c`/`g` of tokens not skipped

- [ ] **Step 1: Write the failing test**

```python
def test_lines_report_every_scored_segment(scorer):
    first, second = scorer.lines("sēċan ċēne, dæġ.\nand")
    assert (first.skips.line_no, second.skips.line_no) == (1, 2)
    assert [(s.token_index, s.segment) for s in first.segments] == [(0, "sēċan"), (1, "ċēne"), (2, "dæġ")]
    assert first.segments[1].source == "override"
    assert first.segments[1].gold == (True,)
    assert first.segments[1].pipeline == (False,)
    assert second.segments == ()
```

```python
def test_skipped_tokens_keep_their_index_and_hyphens_split(skipping_scorer):
    (line,) = skipping_scorer.lines("dæġ ge-ċēne")
    assert line.skips.skipped == frozenset({0})
    assert [(s.token_index, s.segment) for s in line.segments] == [(1, "ge"), (1, "ċēne")]
    assert line.segments[1].rules == PalatalizationRules().dots(Spelling.from_text("cēne"))
    assert skipping_scorer.score("dæġ ge-ċēne", title="t").latin_skipped == 1
```

Move the lexicon setup of the existing test into a `scorer` fixture; keep the existing test's assertions unchanged. `skipping_scorer` is the same scorer with a stub detector whose `skipped_indexes` returns `frozenset({0})`.

- [ ] **Step 2: Run, expect failure** — `AttributeError: ... 'lines'`

- [ ] **Step 3: Implement**

`score()` sets `words`, correct counts, dot counts and misses from `lines()`, and `latin_skipped` from `len(line.skips.skipped)`. `_record_miss` rebuilds the undotted `Spelling` from `segment.segment` with `_without_cg_dots`, as today. Keep iteration order, so `misses` ties print as before.

- [ ] **Step 4: Run** — `.venv/bin/pytest tests/test_palatalization_accuracy.py -v` → PASS.

- [ ] **Step 5: Commit** — `DEV: scorer exposes per-line results`

---

### Task 4: Shared wiring and catalog; the script uses both

**Files:**
- Create: `wyrdcraeft/services/palatalization/wiring.py`, `wyrdcraeft/services/palatalization/catalog.py`
- Modify: `wyrdcraeft/models/palatalization.py` (`CatalogText`), `scripts/diacritic/palatalization_accuracy.py`
- Test: `tests/test_palatalization_catalog.py`

**Interfaces:**
- Consumes: `PalatalizationAccuracy.skips`
- Produces:
  - `PalatalizationServices.load(db_path: Path, *, palatalization_dir: Path = DEFAULT_PALATALIZATION_DIR, macron_index: Path = DEFAULT_MACRON_INDEX_PATH, latin_forms: Path = DEFAULT_LATIN_FORMS_PATH) -> PalatalizationServices`, a context manager that closes the forms lookup. Attributes: `index`, `lexicon`, `rules`, `splitter` (`WordPartSplitter()`), `compounds` (`CompoundSplitter(lexicon, rules)`), `palatalizer` (`Palatalizer(lexicon)`), `lookup`, `latin_forms`, `known`, `detector`, `scorer` (with detector), `scorer_without_detector`
  - `CatalogText(slug, filename, title, source, role, normalization)`; slugs `boethius`, `sermo-lupi`, `beowulf`, `institutes`, in script order
  - `AccuracyCatalog.entries: tuple[CatalogText, ...]`
  - `AccuracyCatalog.prepare(entry: CatalogText, raw: str) -> str`
  - `AccuracyCatalog.score(entry: CatalogText, raw: str, scorer: PalatalizationAccuracy) -> TextAccuracy`: prepare, score, and for `tuning` replace `latin_skipped` with the count over `scorer.skips(raw)`

- [ ] **Step 1: Write the failing tests**

```python
def test_catalog_order_and_slugs():
    assert [e.slug for e in AccuracyCatalog().entries] == ["boethius", "sermo-lupi", "beowulf", "institutes"]

def test_institutes_is_cut_at_line_84():
    entry = AccuracyCatalog().entries[3]
    raw = "\n".join(str(n) for n in range(100))
    assert AccuracyCatalog().prepare(entry, raw).splitlines()[-1] == "83"

def test_beowulf_folds_subscripts_and_g_circumflex():
    entry = AccuracyCatalog().entries[2]
    assert AccuracyCatalog().prepare(entry, "ĝₒd ĉ") == "god ĉ"
```

- [ ] **Step 2: Run, expect failure**

- [ ] **Step 3: Move the code**

Move `_CatalogText`, `_CATALOG`, `_prepare_text`, `_normalize_beowulf`, `_latin_skipped` and `_INSTITUTES_GOLD_LINES` out of the script. The script keeps argument parsing, the database check, miss printing and RST rendering, and builds everything through `PalatalizationServices.load(db_path)`.

- [ ] **Step 4: Prove the script's output did not change**

Run the Task 1 Step 2 command again into `$SCRATCH/after.rst` and `$SCRATCH/after-misses.txt`, preferably on the same day as the baseline. The RST carries the run date: if the day changed, `diff` the RST files and confirm the date lines are the only difference; the misses files must still be identical.
`cmp "$SCRATCH/baseline.rst" "$SCRATCH/after.rst" && cmp "$SCRATCH/baseline-misses.txt" "$SCRATCH/after-misses.txt"` → exit 0.

- [ ] **Step 5: Run tests, commit** — `DEV: share palatalization wiring and accuracy catalog with the script`

---

### Task 5: Fixtures and input sets

**Files:**
- Create: `tests/fixtures/palatalization/export/edge_tokens.txt`, `tests/fixtures/palatalization/export/latin_mixed_lines.txt`, `wyrdcraeft/models/palatalization_export.py`, `wyrdcraeft/services/palatalization/export/__init__.py`, `.../export/inputs.py`, `tests/palatalization_export/__init__.py`, `tests/palatalization_export/sources.py`, `tests/palatalization_export/test_inputs.py`

**Interfaces:**
- Consumes: the Task 2 readers, `tokens`, `PalatalizationServices`
- Produces:
  - `ExportSources(repo_root, db_path, palatalization_dir, macron_index, latin_forms, wright_fixture, fixtures_dir)` (all `Path`), with `ExportSources.default(repo_root: Path, db_path: Path) -> ExportSources`
  - `InputSets(sources: ExportSources, index: MacronIndex)` with `edge_tokens() -> list[str]`, `raw_strings() -> list[str]`, `spellings() -> list[str]`, `palatalizer_inputs() -> list[str]`, `latin_tokens() -> list[str]`; all but the first two return sorted, deduplicated lists
  - `sources.build(tmp_path: Path) -> ExportSources`: tiny sources for every later test

- [ ] **Step 1: Write the two fixtures**

Both are composed; no line is quoted. Generate `edge_tokens.txt` with a one-off script in `$SCRATCH` so the NFD and U+034F code points are exact. Format: `token  # reason`, a `#` header line first. Tokens (Python literals):

| Reason | Tokens |
| --- | --- |
| NFD spelling | `"se\u0304c\u0307an"`, `"c\u0307ild"`, `"dæg\u0307"`, `"cyric\u0307e\u0304"` |
| Capitalized | `"Cild"`, `"GODES"`, `"Sēċan"` |
| `ð` | `"cweðan"`, `"Ðing"` |
| `ä` | `"däg"`, `"cräft"` |
| `ȳ`, `īe` | `"cȳþan"`, `"scȳne"`, `"cīese"`, `"gīet"` |
| Latin `ae`/`oe` | `"caelum"`, `"poena"`, `"saeculum"`, `"coepit"` |
| Latin `ti` + vowel | `"gratia"`, `"etiam"`, `"oratio"` |
| `j`, `v` | `"jejunium"`, `"evangelium"`, `"judex"` |
| Uppercase dotted | `"Ċeaster"`, `"Ġeorn"`, `"C\u0307irice"` |
| Acute length | `"gód"`, `"cýðan"` |
| Circumflex length | `"gôd"`, `"cîld"` |
| `sc` | `"scip"`, `"fisc"` |
| `cg` | `"ecg"`, `"secgan"` |
| `gg` | `"frogga"`, `"docga"` |
| `cc` | `"wicca"`, `"reccan"` |
| U+034F | `"c\u034fild"` |
| Single letter | `"c"`, `"g"`, `"a"`, `"þ"` |
| Hyphenated | `"ge-cēas"`, `"cyric-ġeard"` |

`latin_mixed_lines.txt`: a `#` header saying the lines are composed for this test, then these lines (no blank lines):

```text
# sentence breaks
Se cyning cwæð. Et ait rex ad eos. Hi ne gehyrdon.
Men þa leofostan, audite verba domini; gehyrað godes word.
Wa þam cynge! Vae vobis scribae et pharisaei. Swa hit awriten is.
Hwæt secge we? Quid dicemus ergo? We secgað soð.
Ic wat: scio quia verum est; ne tweoge ic.
# parentheses
Seo forme miht is wisdom (prima virtus est sapientia) and seo oðer is rihtwisnes.
Ða þry hadas (pater et filius et spiritus sanctus) syndon an god.
(Gloria tibi domine) cwædon þa munecas.
Se sealmsceop sang (beatus vir qui timet) on þære bec.
He nolde (noluit autem) þæt beon.
# Latin runs interrupted by an Old English word
Dominus dixit and discipulis suis.
Benedictus qui venit on nomine domini.
Misericordia domini plena est eorðe omnis terra.
Ora pro nobis nu sancta virgo.
Credo in unum swa deum patrem.
# single Latin words inside Old English
Se abbod sang þa completorium mid his broðrum.
Þæt godspel hatte evangelium on Leden.
He wæs gehalgod to diacon and syððan to presbiter.
On þam dæge we singað alleluia.
Seo cwen hæfde ane regol þe hatte benedictus.
# all Latin
In principio creavit deus caelum et terram.
Terra autem erat inanis et vacua.
Dixitque deus fiat lux et facta est lux.
Gratia vobis et pax a deo patre nostro.
Iustitia et iudicium praeparatio sedis eius.
Qui habet aures audiendi audiat.
Oremus fratres carissimi pro salute animarum.
Amen dico vobis quia unus vestrum me traditurus est.
# all Old English
On anginne gesceop god heofonan and eorðan.
Seo eorðe soðlice wæs idel and æmtig.
Men ða leofostan, us is mycel þearf þæt we god lufian.
Se godcunda wisdom is eallra gesceafta ordfruma.
Ælc man sceal his cild læran rihtne geleafan.
Þa cwom se biscop to þære cyricean.
Ne sceal nan cristen man wiccecræft began.
We sculon fæstan and ælmessan syllan.
Cyninge gebyreð þæt he sy cristenum folce to frofre.
Se secg eode ofer brycge to þam scipe.
```

If the Task 9 leak check ever matches one of these lines, rewrite that line; never weaken the check.

- [ ] **Step 2: Write `sources.build` and the failing tests**

Tiny sources: `wiktionary_forms.txt` (headers `# Retrieved: 2026-12-17`, `# Spellings: 2`, `# Conflicting spellings dropped: 0`; data `ċild`, `sēċan`), `wiktionary_known_words.txt` (`cild`, `dæg`), `word_list.txt` (`dæġ`), `overrides.txt` (`iċ  # test`), macron index `{"meta": {}, "unique": {"godes": "gōdes"}, "ambiguous": {"ac": ["āc", "ac"]}}`, an `.xz` Latin list of one `#` line then 45 data lines `aqua`, `lux`, … with line 20 `vigesimus` and line 40 `quadragesimus`, a Wright fixture `[{"word": "cyning", "expected": "cyning"}]`, `edge_tokens.txt` with `"Se\u0304c\u0307an-gear  # nfd"`, `latin_mixed_lines.txt` with `# c`, `Dominus dixit and discipulis suis.`, and a SQLite `forms(form_key text, formi_key text)` holding `("cyning", "cyning")`.

```python
def test_spellings_emit_three_variants(inputs):
    s = inputs.spellings()
    assert {"ċild", "cild"} <= set(s)
    assert {"sēċan", "sēcan", "secan"} <= set(s)
    assert s == sorted(set(s))

def test_every_input_source_contributes(inputs):
    s = set(inputs.spellings())
    assert {"godes", "gōdes", "ac", "āc", "cyning", "dæg", "dæġ", "iċ", "sēċan"} <= s
    assert s <= set(inputs.latin_tokens())

def test_edge_piece_stays_unnormalized_and_variants_are_nfc(inputs):
    s = set(inputs.spellings())
    assert "Se\u0304c\u0307an" in s          # as written
    assert "S\u0113can" in s and "Secan" in s  # stripped, NFC
    assert "gear" in s and "Se\u0304c\u0307an-gear" not in s

def test_dashed_wholes_go_to_palatalizer_inputs(inputs):
    assert "Se\u0304c\u0307an-gear" in inputs.palatalizer_inputs()

def test_latin_tokens_take_every_20th_data_line(inputs):
    t = set(inputs.latin_tokens())
    assert {"vigesimus", "quadragesimus", "Dominus", "Se\u0304c\u0307an-gear"} <= t
    assert "aqua" not in t
```

- [ ] **Step 3: Run, expect failure**

- [ ] **Step 4: Implement `InputSets`**

Raw strings, in this order: `snapshot.data_lines` of the two Wiktionary files, `read_data_lines` of word list and overrides, keys and values (lists flattened) of `index.unique` and `index.ambiguous`, Wright `word` and `expected`, edge tokens. Variants per `split_segments` piece: `s`; NFC of NFD `s` without U+0307; NFC of NFD `s` without U+0307/0304/0301/0302. No edge special case is needed: the first variant is never normalized.

`palatalizer_inputs` is `spellings()` plus every raw string containing a dash. `latin_tokens` is `spellings()`, lines 20, 40, 60, … of `LatinFormList.iter_lines` (counted from 1), every `LEXICAL_TOKEN_RE` match in the data lines of `latin_mixed_lines.txt` (not blank, not starting `#`), and every edge token whole.

- [ ] **Step 5: Run tests** → PASS. Also assert in a test that the real `edge_tokens.txt` yields 45 to 60 tokens and the real `latin_mixed_lines.txt` 35 to 45 data lines.

- [ ] **Step 6: Commit** — `DATA: export fixtures and input sets`

---

### Task 6: Golden records

**Files:**
- Create: `wyrdcraeft/services/palatalization/export/records.py`, `tests/palatalization_export/test_records.py`

**Interfaces:**
- Consumes: `PalatalizationServices`
- Produces `GoldenRecords(services)`, each method taking a sorted input list and returning `Iterator[dict[str, object]]`: `spelling`, `word_parts`, `rules`, `lexicon` (two per input, `settled` False then True), `compounds`, `palatalizer` (two per input), `latin_classify`; plus `latin_skips(text: str) -> Iterator[dict[str, object]]`. Dict key order is the contract's.

- [ ] **Step 1: Write the failing tests**

One parametrized test pins the key order of all eight record types:

```python
KEYS = {
    "spelling": ["input", "letters", "bare", "has_macron", "cg_positions", "dots", "rendered"],
    "word_parts": ["input", "starts", "is_prefix"],
    "rules": ["input", "decisions", "dots"],
    "lexicon": ["input", "settled", "match", "first_element", "final_element", "is_known_word"],
    "compounds": ["input", "dots"],
    "palatalizer": ["input", "settled", "output", "segments"],
    "latin_classify": ["input", "latin_fold", "latin_variants", "index_key", "form_key", "in_latin_forms", "in_known_old_english", "class"],
    "latin_skip": ["line_no", "line", "tokens", "spans", "classes", "skipped"],
}
```

Plus behavior tests on the tiny sources:

```python
def test_nested_shapes_and_nulls(records):
    letters = next(iter(records.spelling(["cild"])))["letters"]
    assert list(letters[0]) == ["base", "long", "dotted", "marked"]
    assert list(next(iter(records.rules(["cild"])))["decisions"][0]) == ["position", "dotted", "rule"]
    assert list(next(iter(records.palatalizer(["cild"])))["segments"][0]) == ["segment", "dots", "source"]
    hit = next(iter(records.lexicon(["iċ"])))
    assert list(hit["match"]) == ["dots", "source"]
    miss = next(iter(records.lexicon(["zzz"])))
    assert (miss["match"], miss["first_element"], miss["final_element"]) == (None, None, None)
    assert next(iter(records.compounds(["zzz"])))["dots"] is None

def test_skipped_is_sorted(records):
    (row,) = records.latin_skips("Dominus dixit and discipulis suis.\n")
    assert row["skipped"] == sorted(row["skipped"])

def test_values_come_from_production(records, services):
    row = next(iter(records.palatalizer(["ge-ċild"])))
    assert row["settled"] is False
    assert row["output"] == services.palatalizer.palatalize("ge-ċild", settled=False)
    assert [s["segment"] for s in row["segments"]] == ["ge", "ċild"]

def test_lexicon_emits_false_then_true(records):
    assert [r["settled"] for r in records.lexicon(["cild"])] == [False, True]

def test_latin_skip_numbers_physical_lines(records):
    rows = list(records.latin_skips("# c\nDominus dixit and discipulis.\n"))
    assert [r["line_no"] for r in rows] == [2]
    assert rows[0]["tokens"] == ["Dominus", "dixit", "and", "discipulis"]
```

- [ ] **Step 2: Run, expect failure**
- [ ] **Step 3: Implement.** Letters and decisions are `dataclasses.asdict`. The lexicon's `match` tuple becomes `{"dots": ..., "source": ...}` or `None`. `latin_variants` is `sorted(LatinFormList.variants(LatinFormList.fold(t)))`. `latin_skips` skips lines that are blank or start with `#`.
- [ ] **Step 4: Run tests** → PASS
- [ ] **Step 5: Commit** — `DEV: golden records from production services`

---

### Task 7: Deterministic writer, manifest and staging

**Files:**
- Create: `.../export/errors.py`, `.../export/writer.py`, `.../export/staging.py`, `tests/palatalization_export/test_writer.py`
- Modify: `wyrdcraeft/models/palatalization_export.py`

**Interfaces:**
- Produces:
  - `ExportError(RuntimeError)`
  - `GitState(commit: str, committed_at: str)`, `FileEntry(sha256: str, bytes: int, records: int | None)`
  - `encode_record(record: Mapping[str, object]) -> str` (ends `\n`)
  - `TreeWriter(root: Path)` with `entries: dict[str, FileEntry]` and `write_bytes(rel: str, data: bytes, *, counted: bool = True)`, `write_lines(rel, lines: Iterable[str])`, `write_gzip(rel, data: bytes)`, `write_jsonl_gz(rel, records: Iterable[Mapping[str, object]])`, `write_json(rel, record)` (`records` null), `write_manifest(rel: str, state: GitState)`
  - `StagedTrees(destinations: Sequence[Path])`, context manager: `.roots: list[Path]` are staging siblings named `.<name>.wyrdcraeft-export-*`; `.publish()` renames all into place; exit always removes unpublished staging

`records` counts the decompressed data split on `b"\n"`, last empty piece dropped, pieces starting `b"#"` excluded. Manifest fields: `schema_version` 1, `wyrdcraeft {commit, committed_at}`, `python` = `platform.python_version()`, `unicodedata_version`, `files` sorted by path, the manifest itself excluded.

- [ ] **Step 1: Write the failing tests**

```python
def test_gzip_is_reproducible_and_nameless(tmp_path):
    a, b = TreeWriter(tmp_path / "a"), TreeWriter(tmp_path / "b")
    for w in (a, b):
        w.write_jsonl_gz("x/y.jsonl.gz", [{"input": "ċ"}])
    data = (tmp_path / "a/x/y.jsonl.gz").read_bytes()
    assert data == (tmp_path / "b/x/y.jsonl.gz").read_bytes()
    assert data[3] == 0 and data[4:8] == b"\x00\x00\x00\x00"   # no FNAME flag, mtime 0
    assert data[8] == 2                                            # level 9
    assert gzip.decompress(data) == '{"input":"ċ"}\n'.encode()
    assert a.entries["x/y.jsonl.gz"].records == 1

def test_records_skip_headers_and_count_an_unterminated_line(tmp_path):
    w = TreeWriter(tmp_path)
    w.write_bytes("t.txt", b"# h\none\ntwo")
    w.write_bytes("A.md", b"# t\n", counted=False)
    assert (w.entries["t.txt"].records, w.entries["A.md"].records) == (2, None)

def test_manifest_shape(tmp_path):
    w = TreeWriter(tmp_path)
    w.write_lines("b.txt", ["x"])
    w.write_lines("a.txt", ["y"])
    w.write_manifest("manifest.json", GitState("f" * 40, "2026-01-01T00:00:00+00:00"))
    text = (tmp_path / "manifest.json").read_text(encoding="utf-8")
    body = json.loads(text)
    assert list(body) == ["schema_version", "wyrdcraeft", "python", "unicodedata_version", "files"]
    assert list(body["files"]) == ["a.txt", "b.txt"] and text.count("\n") == 1

@pytest.mark.parametrize("error", [ValueError, KeyboardInterrupt])
def test_failure_leaves_nothing(tmp_path, error):
    with pytest.raises(error), StagedTrees([tmp_path / "out", tmp_path / "local"]) as staged:
        (staged.roots[0] / "f").write_text("x")
        raise error
    assert list(tmp_path.iterdir()) == []

def test_second_rename_failure_undoes_the_first(tmp_path, monkeypatch):
    (tmp_path / "out").mkdir()
    real, calls = os.rename, []
    def fail_second(src, dst):
        calls.append(dst)
        if len(calls) == 2:
            raise OSError("boom")
        real(src, dst)
    monkeypatch.setattr(os, "rename", fail_second)
    with pytest.raises(OSError), StagedTrees([tmp_path / "out", tmp_path / "local"]) as staged:
        (staged.roots[0] / "f").write_text("x")
        staged.publish()
    assert [p.name for p in tmp_path.iterdir()] == ["out"]
    assert list((tmp_path / "out").iterdir()) == []
```

- [ ] **Step 2: Run, expect failure**
- [ ] **Step 3: Implement.** `write_jsonl_gz` streams through `GzipFile` and counts as it goes; nothing holds a whole record file in memory. `StagedTrees` resolves each destination first (so a symlink to an empty directory works), creates missing parents, uses `tempfile.mkdtemp(dir=destination.parent)`, sets mode `0o755`, removes an empty existing destination just before renaming and recreates it on undo.
- [ ] **Step 4: Run tests** → PASS
- [ ] **Step 5: Commit** — `DEV: deterministic export writer and staging`

---

### Task 8: Data bundles and attribution

**Files:**
- Create: `.../export/bundles.py`, `tests/palatalization_export/test_bundles.py`

**Interfaces:**
- Consumes: `ExportSources`, `PalatalizationServices` (`index`, `lookup.all_keys()`), `TreeWriter`
- Produces: `DataBundles(sources, services).write(writer: TreeWriter) -> None`, writing the two `packages/*/data/` directories exactly as the contract lists them

`macron_index_keys.txt` = sorted union of `index.unique` and `index.ambiguous` keys after these header lines:

```text
# Keys of the Bosworth-Toller macron index (oe_bt_macron_index.json)
# Source: Germanic Lexicon Project Bosworth-Toller text (public domain)
# https://www.germanic-lexicon-project.org/
```

`form_keys.txt.gz` = gzip of these header lines then `sorted(lookup.all_keys())`:

```text
# Distinct form_key and formi_key values of the wyrdcraeft forms table
# Derived from Ondřej Tichý's Old English morphology generator data
# https://github.com/madeleineth/tichy_oe_generator
# CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
```

`latin_forms.txt.gz` = `writer.write_gzip(..., lzma.decompress(source))`.

Each `ATTRIBUTION.md` is a `# Attribution` heading and one `## <file>` section per file with the five bullets `Source`, `URL`, `Retrieved`, `License`, `Changes`, written with `counted=False`:

| File | Source | URL | Retrieved | License | Changes |
| --- | --- | --- | --- | --- | --- |
| `wiktionary_forms.txt`, `wiktionary_known_words.txt` | Wiktionary Old English via kaikki.org Wiktextract | `https://kaikki.org/dictionary/Old%20English/kaikki.org-dictionary-OldEnglish.jsonl` | 2026-12-17 | CC BY-SA 4.0 `https://creativecommons.org/licenses/by-sa/4.0/` | Derived by wyrdcraeft (spellings extracted); copied here byte for byte |
| `word_list.txt` | same | same | 2026-12-17 | same | Generated by wyrdcraeft from the extract, using Bosworth-Toller index keys; copied byte for byte |
| `overrides.txt` | wyrdcraeft, hand-edited | `https://github.com/cmalek/wyrdcraeft` | in wyrdcraeft since 2026-12-17 | CC BY-SA 4.0 `https://creativecommons.org/licenses/by-sa/4.0/` (ships with the Wiktionary files) | Copied byte for byte |
| `macron_index_keys.txt` | Germanic Lexicon Project Bosworth-Toller text | `https://www.germanic-lexicon-project.org/` | in wyrdcraeft since 2026-02-28 | Public domain `https://creativecommons.org/publicdomain/mark/1.0/` | Derived: index keys, deduplicated and sorted |
| `latin_forms.txt.gz` | Wiktionary Latin via kaikki.org Wiktextract | `https://kaikki.org/dictionary/Latin/kaikki.org-dictionary-Latin.jsonl` | 2026-12-17 | CC BY-SA 4.0 (URL as above) | Recompressed from xz to gzip; decompressed bytes identical |
| `form_keys.txt.gz` | Ondřej Tichý's morphology generator data | `https://github.com/madeleineth/tichy_oe_generator` | in wyrdcraeft since 2026-03-01 | CC BY 4.0 `https://creativecommons.org/licenses/by/4.0/` | Derived: distinct `form_key` and `formi_key` values, sorted |

For rows marked "in wyrdcraeft since", the bullet label is `In wyrdcraeft since`, not `Retrieved`. Confirm the repository URL with `git remote get-url origin` and use that value.

- [ ] **Step 1: Write the failing tests**

```python
def test_copies_are_byte_identical_and_latin_bytes_survive(bundle_dir, sources):
    data = bundle_dir / "packages/prica-data/data"
    for name in ["wiktionary_forms.txt", "wiktionary_known_words.txt", "word_list.txt", "overrides.txt"]:
        assert (data / name).read_bytes() == (sources.palatalization_dir / name).read_bytes()
    latin = bundle_dir / "packages/latin-detector-data/data"
    assert gzip.decompress((latin / "latin_forms.txt.gz").read_bytes()) == lzma.decompress(sources.latin_forms.read_bytes())
    assert (latin / "macron_index_keys.txt").read_bytes() == (data / "macron_index_keys.txt").read_bytes()

def test_key_files_have_headers_then_sorted_distinct_keys(bundle_dir):
    macron = (bundle_dir / "packages/prica-data/data/macron_index_keys.txt").read_text(encoding="utf-8").splitlines()
    forms = gzip.decompress((bundle_dir / "packages/latin-detector-data/data/form_keys.txt.gz").read_bytes()).decode().splitlines()
    for lines, keys in ((macron, ["ac", "godes"]), (forms, ["cyning"])):
        assert lines[0].startswith("# ")
        assert [x for x in lines if not x.startswith("#")] == keys

def test_every_data_file_is_attributed(bundle_dir):
    for data in bundle_dir.glob("packages/*/data"):
        text = (data / "ATTRIBUTION.md").read_text(encoding="utf-8")
        for path in data.iterdir():
            if path.name != "ATTRIBUTION.md":
                section = text.split(f"## {path.name}\n", 1)[1].split("\n## ")[0]
                for label in ("Source:", "URL:", "License:", "Changes:"):
                    assert label in section
                assert "Retrieved:" in section or "In wyrdcraeft since:" in section
                assert section.count("https://") >= 2
    assert "Retrieved: 2026-02-28" not in "".join(p.read_text(encoding="utf-8") for p in bundle_dir.rglob("ATTRIBUTION.md"))
```

- [ ] **Step 2: Run, expect failure**
- [ ] **Step 3: Implement**
- [ ] **Step 4: Run tests** → PASS
- [ ] **Step 5: Commit** — `DEV: export data bundles with attribution`

---

### Task 9: Local-only output and leak check

**Files:**
- Create: `.../export/local.py`, `.../export/leaks.py`, `tests/palatalization_export/test_local.py`, `tests/palatalization_export/test_leaks.py`

**Interfaces:**
- Consumes: `AccuracyCatalog`, `PalatalizationServices.scorer`, `.scorer_without_detector`, `TreeWriter`
- Produces:
  - `LocalOutput(services, catalog: AccuracyCatalog).write(writer: TreeWriter, texts: Mapping[str, str]) -> None` (`texts` maps slug to raw file content)
  - `LeakCheck(texts: Iterable[str], *, size: int = 5).scan(root: Path) -> list[str]`: relative paths of files sharing any `size` consecutive words with a text

Local records, keys in order:
- `segments.{on,off}.jsonl`: `line_no, token_index, segment, gold, pipeline, source, rules`
- `skips.jsonl`: `line_no, spans, skipped`; all of `scorer.skips(scored)`, then for `institutes` all of `scorer.skips(raw)`
- `report.{on,off}.json`: `title, words, rules_correct, pipeline_correct, c, g, errors_by_source, errors_by_rule, misses, latin_skipped`; `c`/`g` are `true_positive, false_positive, false_negative`; counters have sorted keys; `misses` rows `[expected, got, source, count]` sorted by `(-count, expected, got, source)`

`report.on` is `catalog.score(entry, raw, services.scorer)`. `report.off` is `services.scorer_without_detector.score(scored, title=entry.title)` with no replacement. `scored.txt` is `catalog.prepare(entry, raw)` encoded as UTF-8, nothing added. `skipscan.txt` (institutes only) is `raw`.

Leak-check words: `LEXICAL_TOKEN_RE` matches over the NFD text, lowercased, combining marks removed. For each file under `root` (decompressed if `.gz`) the words are streamed line by line with a window carried across lines. Run the check against both `raw` and the prepared text of every catalog entry.

- [ ] **Step 1: Write the failing tests**

```python
def test_local_tree_layout(local_dir):
    assert {p.name for p in (local_dir / "institutes").iterdir()} == {
        "scored.txt", "skipscan.txt", "report.on.json", "report.off.json",
        "segments.on.jsonl", "segments.off.jsonl", "skips.jsonl"}
    assert not (local_dir / "boethius" / "skipscan.txt").exists()

def test_institutes_skips_list_scored_then_full(local_dir):
    nos = [json.loads(x)["line_no"] for x in (local_dir / "institutes/skips.jsonl").read_text().splitlines()]
    assert nos == list(range(1, 85)) + list(range(1, 91))   # fixture text has 90 lines

def test_record_shapes(local_dir):
    seg = json.loads((local_dir / "boethius/segments.on.jsonl").read_text().splitlines()[0])
    assert list(seg) == ["line_no", "token_index", "segment", "gold", "pipeline", "source", "rules"]
    skip = json.loads((local_dir / "boethius/skips.jsonl").read_text().splitlines()[0])
    assert list(skip) == ["line_no", "spans", "skipped"]
    report = json.loads((local_dir / "boethius/report.on.json").read_text())
    assert list(report) == ["title", "words", "rules_correct", "pipeline_correct", "c", "g", "errors_by_source", "errors_by_rule", "misses", "latin_skipped"]
    assert list(report["c"]) == ["true_positive", "false_positive", "false_negative"]
    for name in ("errors_by_source", "errors_by_rule"):
        assert list(report[name]) == sorted(report[name])
    assert report["misses"] == sorted(report["misses"], key=lambda m: (-m[3], m[0], m[1], m[2]))
    assert report["misses"] and len(report["misses"][0]) == 4

def test_report_off_is_the_plain_score(local_dir, services, texts):
    report = json.loads((local_dir / "institutes/report.off.json").read_text())
    scored = (local_dir / "institutes/scored.txt").read_text(encoding="utf-8")
    assert report["latin_skipped"] == services.scorer_without_detector.score(scored, title="x").latin_skipped == 0

def test_report_matches_catalog_score(local_dir, services, texts):
    report = json.loads((local_dir / "beowulf/report.on.json").read_text())
    result = AccuracyCatalog().score(AccuracyCatalog().entries[2], texts["beowulf"], services.scorer)
    assert (report["words"], report["pipeline_correct"], report["latin_skipped"]) == (result.words, result.pipeline_correct, result.latin_skipped)

def test_leak_found_across_lines_and_marks(tmp_path):
    (tmp_path / "a.gz").write_bytes(gzip.compress("x Se cýning cwæð\nto his mannum y".encode()))
    (tmp_path / "b.txt").write_text("se cyning cwæð to\n", encoding="utf-8")
    hits = LeakCheck(["se cyning cwæð to his"]).scan(tmp_path)
    assert hits == ["a.gz"]
```

`texts` is four invented strings; the Institutes one has 90 lines. The Boethius one contains `ċēne`, which the tiny lexicon gets wrong, so `misses` is not empty.

- [ ] **Step 2: Run, expect failure**
- [ ] **Step 3: Implement**
- [ ] **Step 4: Run tests** → PASS
- [ ] **Step 5: Commit** — `DEV: local accuracy output and leak check`

---

### Task 10: Preflight

**Files:**
- Create: `.../export/preflight.py`, `tests/palatalization_export/test_preflight.py`
- Modify: `wyrdcraeft/models/palatalization_export.py`

**Interfaces:**
- Consumes: `ExportSources`, `AccuracyCatalog`, `GitState`, `ExportError`, `require_populated_dictionary_index`, `MARK_DIACRITICS_REQUIRED_TABLES`
- Produces:
  - `ExportRequest(out: Path, texts_dir: Path | None, local_out: Path | None)`
  - `ExportPreflight(sources, *, package_dir: Path, catalog: AccuracyCatalog).check(request) -> tuple[GitState, dict[str, str]]` (git state, and raw texts by slug, empty without `--texts-dir`); raises `ExportError`

Checks, in this order:
1. `texts_dir` and `local_out` are both given or both absent.
2. Each destination is absent or an empty directory. With `Path.resolve()`, `local_out` and `out` are not equal and neither contains the other.
3. `local_out`, if inside a git work tree (ask git from its nearest existing parent), passes `git check-ignore -q "<local_out>/"`, and so does a sample staging sibling, `"<parent>/.<name>.wyrdcraeft-export-x/"`: a killed run must not leave committable text.
4. Git: `rev-parse --show-toplevel` from `package_dir`; `ls-files --error-unmatch <package_dir>/__init__.py`; `status --porcelain --untracked-files=all` is empty (the error lists the first 10 paths); `log -1 --format=%H%x00%cI`.
5. Every catalog file exists under `texts_dir` and decodes as UTF-8.
6. `require_populated_dictionary_index(db_path, tables=MARK_DIACRITICS_REQUIRED_TABLES)`.
7. In the `forms` table's `CREATE TABLE` SQL (read through `sqlite3` with `mode=ro`), neither the `form_key` nor the `formi_key` column declares a `COLLATE` other than `BINARY`.

- [ ] **Step 1: Write the failing tests**

Fixture `repo`: `git init` in `tmp_path/repo` with `pkg/__init__.py` committed. Each test below expects `ExportError` with the named words in the message and asserts that no destination was created.

| Test | Setup | Message contains |
| --- | --- | --- |
| `test_texts_without_local_out` | only `texts_dir` | `--local-out` |
| `test_non_empty_out` | `out/f` exists | `not empty` |
| `test_out_is_a_file` | `out` is a file | `not a directory` |
| `test_local_inside_out_via_symlink` | `local_out` under a symlink to `out` | `inside` |
| `test_local_in_unignored_checkout` | relative `local_out` inside `repo`, cwd `repo` | `git` |
| `test_staging_sibling_not_ignored` | `.gitignore` holds only `local-out/`; `local_out` is `repo/local-out` | `ignore` |
| `test_empty_forms_table` | database check raises `DictionaryIndexNotPopulated(db, ("forms",))` | `forms` |
| `test_dirty_tree_lists_paths` | untracked `repo/new.txt`, `status.showUntrackedFiles=no` | `new.txt` |
| `test_package_not_tracked` | `package_dir` an ignored folder in `repo` | `checkout` |
| `test_missing_text` | `texts_dir` lacks `beowulf.txt` | `beowulf.txt` |
| `test_non_utf8_text` | `boetheus.txt` holds `b"\xff"` | `boetheus.txt` |
| `test_missing_database_stays_missing` | `db_path` absent | `dictionary build`, and `not db_path.exists()` |
| `test_nocase_collation` | `forms(form_key text collate nocase, …)`; database check stubbed | `collat` |

Plus `test_ignored_local_out_is_allowed` (`.gitignore` holds `ignored/`; `local_out` is `repo/ignored/local`) and `test_clean_state`, which commits with `GIT_AUTHOR_DATE=2020-01-01T00:00:00+00:00` and `GIT_COMMITTER_DATE=2021-02-03T04:05:06+00:00` and asserts `committed_at` is the second; both stub `require_populated_dictionary_index` with `monkeypatch`. The `repo` fixture sets `user.name` and `user.email` and runs git with `GIT_CONFIG_GLOBAL=/dev/null`.

- [ ] **Step 2: Run, expect failure**
- [ ] **Step 3: Implement.** `subprocess.run(["git", "-C", str(path), ...], check=False, capture_output=True, text=True)`, never `shell=True`. The database message repeats the script's advice: run `wyrdcraeft dictionary build --with-morphology`.
- [ ] **Step 4: Run tests** → PASS
- [ ] **Step 5: Commit** — `DEV: export preflight`

---

### Task 11: Facade, CLI and documentation

**Files:**
- Create: `.../export/exporter.py`, `wyrdcraeft/cli/palatalization.py`, `tests/palatalization_export/test_exporter.py`, `tests/palatalization_export/test_cli.py`, `doc/source/overview/command_palatalization_export.rst`
- Modify: `wyrdcraeft/cli/cli.py:19` and `:224-236`, `wyrdcraeft/models/palatalization_export.py`, `doc/source/index.rst`, `doc/source/changelog.rst`

**Interfaces:**
- Consumes: everything above
- Produces:
  - `ExportResult(golden: dict[str, FileEntry], local: dict[str, FileEntry])`
  - `PalatalizationExporter(sources, preflight: ExportPreflight, *, max_golden_bytes: int = 50_000_000, progress: Callable[[str], None] | None = None).run(request: ExportRequest) -> ExportResult`

Run order: preflight; open `StagedTrees` and `PalatalizationServices.load(sources.db_path, ...)`; golden inputs (`spellings.txt`, `latin_tokens.txt`, byte copies of the two fixtures), then the eight `.jsonl.gz` files; data bundles; size check; leak check and local output when texts are given; the two manifests (`fixtures/golden/manifest.json` and `LOCAL/manifest.json`); `publish()`. `progress` is told each file name.

The size check sums `bytes` of entries under `fixtures/golden/`; over the limit it raises `ExportError` listing every golden file and its size. `GoldenRecords` and `DataBundles` receive no `texts` argument.

CLI:

```python
@click.group("palatalization")
def palatalization_group() -> None: ...

@palatalization_group.command("export")
@click.option("--out", type=click.Path(path_type=Path), required=True)
@click.option("--texts-dir", type=click.Path(path_type=Path))
@click.option("--local-out", type=click.Path(path_type=Path))
def export_command(out: Path, texts_dir: Path | None, local_out: Path | None) -> None: ...
```

It builds `ExportSources.default(repo_root=Path(wyrdcraeft.__file__).parent.parent, db_path=get_canonical_db_path())` with no `app_data_dir`, prints progress with `click.echo(..., err=True)`, and turns `ExportError` into `click.echo(f"Error: {exc}", err=True)` plus exit status 1. It does not use `print_error`: that console binds `sys.stderr` at import, so tests cannot capture it, and its panel wraps long paths.

- [ ] **Step 1: Write the failing tests**

Exporter tests use `sources.build` and a stub preflight returning a fixed `GitState`.

```python
def test_two_runs_are_identical_and_complete(source_dir, tmp_path):
    for name, seed in (("a", "1"), ("b", "2")):   # separate processes expose set-order leaks
        subprocess.run([sys.executable, "-m", "tests.palatalization_export.sources", str(source_dir), str(tmp_path / name)],
                       check=True, env={**os.environ, "PYTHONHASHSEED": seed})
    files = sorted(p.relative_to(tmp_path / "a").as_posix() for p in (tmp_path / "a").rglob("*") if p.is_file())
    assert all((tmp_path / "a" / f).read_bytes() == (tmp_path / "b" / f).read_bytes() for f in files)
    manifest = json.loads((tmp_path / "a/fixtures/golden/manifest.json").read_text())
    assert set(manifest["files"]) == set(files) - {"fixtures/golden/manifest.json"}
    assert files == EXPECTED_FILES   # the 23 paths of the contract's tree, listed literally

def test_run_with_texts_publishes_both_trees(exporter_with_texts, tmp_path):
    result = exporter_with_texts.run(ExportRequest(tmp_path / "out", tmp_path / "texts", tmp_path / "local"))
    manifest = json.loads((tmp_path / "local/manifest.json").read_text())
    assert set(manifest["files"]) == set(result.local)
    assert manifest["files"]["beowulf/report.on.json"]["records"] is None
    assert not list((tmp_path / "out").rglob("scored.txt"))

def test_over_limit_leaves_nothing(sources, stub_preflight, tmp_path):
    exporter = PalatalizationExporter(sources, stub_preflight, max_golden_bytes=10)
    with pytest.raises(ExportError, match="rules.jsonl.gz"):
        exporter.run(ExportRequest(tmp_path / "out", None, None))
    assert not (tmp_path / "out").exists() and not list(tmp_path.glob(".*wyrdcraeft-export*"))

def test_leaked_text_fails_both_trees(exporter_with_leaky_texts, tmp_path): ...
    # one text contains "Dominus dixit and discipulis suis", the tiny fixture line:
    # ExportError, neither destination exists, message holds no word of the text

def test_palatalization_skips_the_database_gate():
    assert not should_run_database_readiness_gate("palatalization")

def test_cli_reports_export_error(runner, monkeypatch, tmp_path):
    (tmp_path / "out").mkdir(); (tmp_path / "out/f").write_text("x")
    result = runner.invoke(cli, ["palatalization", "export", "--out", str(tmp_path / "out")])
    assert result.exit_code == 1 and "not empty" in result.output
```

`sources.py` gains `if __name__ == "__main__":` taking a built source directory and an output directory, and running the exporter with the stub preflight. `exporter_with_texts` uses a stub preflight that returns the four invented texts of Task 9.

- [ ] **Step 2: Run, expect failure**
- [ ] **Step 3: Implement the facade and CLI.** Add `"palatalization"` to `DATABASE_GATE_SKIP_COMMANDS` and register the group.
- [ ] **Step 4: Write the docs page** (command, options, what is written where, the clean-tree and database requirements; follow `command_dictionary_lookup.rst`), add it to the toctree in `doc/source/index.rst` and an Enhancements line in the changelog.
- [ ] **Step 5: Run** `.venv/bin/pytest tests -q` → no new failures.
- [ ] **Step 6: Commit** — `DEV: wyrdcraeft palatalization export`

---

### Task 12: Quality gate, real runs and report

**Files:** none new, except fixes.

- [ ] **Step 1: Full gate**

```bash
.venv/bin/ruff check wyrdcraeft tests scripts
.venv/bin/mypy wyrdcraeft scripts/diacritic/palatalization_accuracy.py
make napoleon-gate
.venv/bin/pytest -q
```

Run `make` with the venv on `PATH`. Report pre-existing failures separately. Then run the `gauntlet` skill (Tier 3: data-handling and public format): changed-code coverage if available, manual mutants of the preflight checks, the variant rule, the leak window and the `records` count, each killed by a test.

- [ ] **Step 2: Refresh the graph and commit**

`graphify update .`, then commit so `git status --porcelain --untracked-files=all` is empty.

- [ ] **Step 3: Run the export twice**

```bash
wyrdcraeft palatalization export --out /tmp/wyrdcraeft-export --texts-dir data/sources/.exclude --local-out /tmp/wyrdcraeft-export-local
wyrdcraeft palatalization export --out /tmp/wyrdcraeft-export-2 --texts-dir data/sources/.exclude --local-out /tmp/wyrdcraeft-export-local-2
```

Each destination must be empty or absent; if one is not, ask before removing it.

- [ ] **Step 4: Check acceptance**

1. `diff -r /tmp/wyrdcraeft-export /tmp/wyrdcraeft-export-2` → no output.
2. A `$SCRATCH` script reads both manifests of run 1 and checks every file's `sha256`, `bytes` and `records` against the decompressed data.
3. A `$SCRATCH` script compares each `report.on.json` with a fresh run of `palatalization_accuracy.py --output … --misses 100000` It compares words and Latin skipped directly; the script prints percentages, so derive rules and pipeline accuracy and per-letter precision and recall from the JSON counts with the RST's own formatting; and compare errors by source, errors by rule and the misses. It prints only pass/fail and counts, never words.
4. The Step 1 gate.
5. The exporter's leak check passed; also confirm no path under `--out` contains a catalog file name.

- [ ] **Step 5: Report**

Commit SHA; per-file sizes and record counts from both manifests (golden and local); each acceptance result; the ADR's table of readings; anything not verified.
