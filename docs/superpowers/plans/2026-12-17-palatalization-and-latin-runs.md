# Palatalization Rules and Latin Runs Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace `mark-diacritics`' guessed `c`/`g` palatalizers with the ADR 0029 pipeline (override, word list, compound split, rules), and leave Latin runs unmarked as ADR 0030 describes, with the dictionary database required at startup.

**Architecture:** A new `wyrdcraeft.services.palatalization` package holds the word-part splitter, the rules, the Wiktionary snapshot, the lexicon (overrides, word list, snapshot), the compound splitter and a `Palatalizer` facade. A new `wyrdcraeft.services.latin` package holds the Latin form list, the known-Old-English lookup and the run detector. `DiacriticRestorer` calls the detector per line and the palatalizer per token; the CLI checks the database and wires both in. Value types live in `wyrdcraeft.models.palatalization` and `wyrdcraeft.models.latin`.

**Tech Stack:** Python 3.11+, stdlib `lzma`, `unicodedata`, `re`; SQLAlchemy (existing) for the `forms` lookup; click; pytest.

**Spec:** `docs/adr/0029-palatalization-dots-mark-the-sound-outcome.md` and `docs/adr/0030-latin-words-are-left-unmarked.md`, plus the ruling below.

## Ruling (made while planning, confirmed by the user 2026-12-17)

ADR 0029 says a segment without macrons uses a word-list entry if every entry with that bare spelling agrees. Checking the Wright fixture showed two problems with that:

- The list holds only forms the rules get wrong, so the agreement check never sees the correct forms. `sige` (short, the word the macron index knows) matches the list's plain `sīge` and loses its dot.
- After the macron step, a word without macrons is usually a word the index *knows* to have short vowels, so matching it against long-vowel spellings is wrong.

This plan uses a different rule. A token is **settled** when the macron step found it in the index and wrote one form (not unknown, not unaligned, not an unresolved ambiguity). A segment with macrons, or of a settled token, matches exactly. Only a segment without macrons of an unsettled token uses bare matching, and then the agreement check runs over every snapshot form and override with that bare spelling. Measured on the snapshot: every form of a settled token comes out as the snapshot has it except `ċēne` and `bæċ`, which overrides change on purpose (52,958 of 52,960). Macronless copies of the snapshot forms whose spelling is unanimous come out 100% right (51,998), against 97.70% under the ADR's rule. Task 12 rewrites the ADR paragraph.

The same check found that the ADR's "every fixture word passes" claim was false. The claim holds after three changes in this plan: overrides for `æcer` and `hnecca` (Wright §310), expected `ġealga` rather than `ġealġa` (Wright's §316 class is about the initial `g`), and Wright's `bīegan` rather than the handoff's macronless `biegan`.

## Global Constraints

- The dot is U+0307 and is only ever added; source letters, case and existing marks are never changed (ADR 0015). A `c` or `g` carrying any combining mark in the source (`ċ`, `ġ`, CLASP's `ĝ`) is left as it is.
- Data models go in `wyrdcraeft.models`, business logic in `wyrdcraeft.services`, click code only in `wyrdcraeft.cli`.
- Methods and functions ≤ 60 lines. Napoleon docstrings per `AGENTS.md`; `#:` comments on class attributes, `__init__` attributes and module globals.
- `wyrdcraeft.services.palatalization` and `wyrdcraeft.services.latin` must not import `wyrdcraeft.services.markup` (markup imports them). Pass macron index keys and token spans in as arguments.
- Held-out texts and the *Institutes of Polity* are never committed, not even as excerpts in fixtures. They live in `data/sources/.exclude/` (git-ignored by `.gitignore:133`).
- Every Wiktionary-derived file starts with comment lines naming Wiktionary and kaikki.org, the extract URL, the retrieval date `2026-12-17` and `CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/`.
- Old English extract URL: `https://kaikki.org/dictionary/Old%20English/kaikki.org-dictionary-OldEnglish.jsonl`; local copy `data/sources/.exclude/wiktionary/kaikki.org-dictionary-OldEnglish-2026-12-17.jsonl`. Latin extract URL: `https://kaikki.org/dictionary/Latin/kaikki.org-dictionary-Latin.jsonl`; the 2026-12-17 build of the Latin list is at `data/sources/.exclude/wiktionary/latin_forms-2026-12-17.txt.xz`.
- Wiktextract tags dropped everywhere: `table-tags`, `inflection-template`, `class`, `romanization`.
- Reference prototypes (scratch code, not to be copied wholesale) are in `docs/superpowers/handoffs/2026-12-17-palatalization-prototype/`. `rules_v4.py` with the flags set in `compound.py` (`g_long_plain=False`, `liquid_g`, `liquid_c`, `cc_front`, `g_init_y` all true, plus its `cbf` patch) and the short-`e` wrapper in `final_numbers.py` is the rule set that scores 85.93%. `rules_v2.py` holds `letters`, `part_starts` and `gold_mask`. `final_numbers.py` holds the compound split; `hybrid.py` the settled-token matching; `latin_final.py` the Latin detector.
- Leave `doc/source/changelog.rst`, `uv.lock` and `graphify-out/` unstaged. `CONTEXT.md` and `doc/source/overview/command_convert_mark_diacritics.rst` already carry this project's uncommitted edits; commit them in Task 12.
- Run `ruff format`/`ruff check` on named files only, never a whole directory.
- Quality gate after each task: `.venv/bin/ruff format <files>`, `.venv/bin/ruff check <files>`, `.venv/bin/mypy <files>`, `make napoleon-gate`, then `graphify update .`. `make napoleon-gate` already exits 1 on master: the baseline keys are absolute paths under `/Users/cmalek/src/workspace/wyrdcraeft`, the repo's old location, so every current violation counts as new (78 violations against 81 baseline keys after the `OESyllableBreaker` removal). A task passes the gate when it adds no violation in a file it touched.

**Setup (once, before Task 1):** `uv sync --frozen --group dev` (the lock is left as it is), then confirm `.venv/bin/ruff --version` and `.venv/bin/mypy --version` work.

## File Structure

| Path | Responsibility |
|---|---|
| `wyrdcraeft/models/palatalization.py` (new) | `SpelledLetter`, `Spelling`, `RuleDecision`, `WiktionarySnapshot`, `DotCounts`, `TextAccuracy`, type aliases |
| `wyrdcraeft/models/latin.py` (new) | `TokenClass` |
| `wyrdcraeft/models/diacritics.py` | `DiacriticRestorationResult.latin_skipped` |
| `wyrdcraeft/services/palatalization/word_parts.py` (new) | `WordPartSplitter`, with its `PREFIXES` and `PREFIX_ONSETS` |
| `wyrdcraeft/services/palatalization/rules.py` (new) | `PalatalizationRules` (g rules 1–6, c rules 1–8) |
| `wyrdcraeft/services/palatalization/snapshot.py` (new) | `WiktionarySnapshotBuilder`, `WiktionarySnapshotFiles` |
| `wyrdcraeft/services/palatalization/lexicon.py` (new) | `PalatalizationLexicon` (overrides, word list, snapshot matching) |
| `wyrdcraeft/services/palatalization/compounds.py` (new) | `CompoundSplitter` |
| `wyrdcraeft/services/palatalization/word_list.py` (new) | `PalatalizationWordListGenerator` |
| `wyrdcraeft/services/palatalization/palatalizer.py` (new) | `Palatalizer` facade |
| `wyrdcraeft/services/palatalization/accuracy.py` (new) | `PalatalizationAccuracy` scorer |
| `wyrdcraeft/services/latin/forms.py` (new) | `LatinFormList`, `LatinFormListBuilder` |
| `wyrdcraeft/services/latin/known_old_english.py` (new) | `FormKeyLookup`, `FormsTableLookup`, `KnownOldEnglishForms` |
| `wyrdcraeft/services/latin/detector.py` (new) | `LatinRunDetector` |
| `wyrdcraeft/services/oe_normalize.py` (new) | `normalize_old_english`, `INTERNAL_DASH_RE`, moved from `markup` and imported back there |
| `wyrdcraeft/services/dictionary/query.py` | `require_populated_dictionary_index(..., tables=)`, `MARK_DIACRITICS_REQUIRED_TABLES` |
| `wyrdcraeft/services/markup.py` | old palatalizers removed; `DiacriticRestorer` uses `Palatalizer` and `LatinRunDetector` |
| `wyrdcraeft/cli/source.py` | database check, `--no-latin-detection`, skip count |
| `wyrdcraeft/etc/diacritic/palatalization/{wiktionary_forms.txt, wiktionary_known_words.txt, word_list.txt, overrides.txt}` (new) | data |
| `wyrdcraeft/etc/diacritic/latin/latin_forms.txt.xz` (new) | data |
| `wyrdcraeft/etc/diacritic/g/frontal.txt`, `c_palatalization_force_*.txt` | deleted |
| `scripts/diacritic/{build_palatalization_snapshot.py, build_palatalization_word_list.py, build_latin_forms.py, palatalization_accuracy.py}` (new) | thin command-line wrappers |
| `pyproject.toml`, `MANIFEST.in` | package the `.xz` file |
| `tests/test_palatalization_spelling.py`, `tests/test_palatalization_rules.py`, `tests/test_palatalization_snapshot.py`, `tests/test_palatalization_lexicon.py`, `tests/test_palatalization_word_list.py`, `tests/test_palatalizer.py`, `tests/test_palatalization_accuracy.py`, `tests/test_latin_forms.py`, `tests/test_known_old_english.py`, `tests/test_latin_detection.py` (new) | tests |
| `tests/fixtures/palatalization/wright_309_324.json`, `tests/fixtures/latin/known_form_keys.txt` (new) | owned fixtures |
| `doc/source/overview/palatalization.rst`, `doc/source/overview/palatalization_accuracy.inc` (new) | docs |

## Review Focus

1. Upper-case and mixed-case tokens (`GECYNDE`, `Cild`, `ǢGhwā`) must get dots on the right letters without changing case. Test: Task 6 `test_palatalizer_keeps_case_and_only_adds_dots`.
2. Text in decomposed (NFD) form, and source letters that already carry a mark, must come out with the source's marks intact and no doubled dot. Test: Task 6 `test_palatalizer_keeps_existing_marks_and_nfd_input`.
3. A dash-joined token (`cild—cild`, `middan-geard`) is palatalized per segment, and a skipped Latin token keeps its word number so later report rows still point at the right word. Tests: Task 6 `test_palatalizer_keeps_case_and_only_adds_dots` (dash case) and Task 10 `test_restorer_skips_latin_runs_unchanged`.
4. A database that exists but lacks the `forms` table (built without `--with-morphology`) must fail before the source is read, naming the command to run. Test: Task 10 `test_mark_diacritics_fails_when_forms_table_is_missing`.
5. Text with no sentence punctuation, or a parenthesis inside a word gap (`(iustitia)`), must still split sentences at `(` and `)`. Test: Task 9 `test_parentheses_start_a_new_sentence`.

---

### Task 1: Spelling model and word parts

**Files:**
- Create: `wyrdcraeft/models/palatalization.py`, `wyrdcraeft/services/palatalization/__init__.py`, `wyrdcraeft/services/palatalization/word_parts.py`
- Test: `tests/test_palatalization_spelling.py`

**Interfaces:**
- Consumes: nothing from earlier tasks.
- Produces:
  - `SpellingKey = tuple[tuple[str, bool], ...]` (base letter, long) and `DotPattern = tuple[bool, ...]` (one per `c`/`g`, in order).
  - `PalatalizationSource = Literal["override", "word_list", "snapshot", "compound", "rules"]`.
  - `@dataclass(frozen=True) SpelledLetter(base: str, long: bool, dotted: bool, marked: bool)`.
  - `@dataclass(frozen=True) Spelling(letters: tuple[SpelledLetter, ...])` with `Spelling.from_text(text: str) -> Spelling`, properties `key: SpellingKey`, `bare: str`, `has_macron: bool`, `cg_positions: tuple[int, ...]`, `dots: DotPattern`, and methods `render(dots: DotPattern) -> str`, `slice(start: int, stop: int | None = None) -> Spelling`.
  - `@dataclass(frozen=True) RuleDecision(position: int, dotted: bool, rule: str)`.
  - `WordPartSplitter.PREFIXES: Final[tuple[str, ...]]`, `WordPartSplitter.PREFIX_ONSETS: Final[frozenset[str]]`.
  - `WordPartSplitter.starts(spelling: Spelling) -> tuple[int, ...]` (always starts with 0) and `WordPartSplitter.is_prefix(bare: str) -> bool`.

`Spelling.from_text` lowercases, reads `ð` as `þ`, NFD-decomposes, and gives one letter per base character. A macron, acute or circumflex sets `long`; U+0307 sets `dotted`; any combining mark sets `marked`; other marks (ogonek, grave, breve) are otherwise ignored, so `ę` is `e`. `dots` returns the dotted flags at `cg_positions` with the `c` after `s`, and both letters of `cg`, set to `False` (prototype `gold_mask`). `render` writes lowercase NFC with a macron on long letters and the given dots, so `Spelling.from_text(s.render(s.dots))` round-trips `key` and `dots`.

`PREFIXES` is `("ā", "æf", "æt", "and", "be", "bī", "ed", "for", "fore", "ge", "geond", "in", "mid", "mis", "of", "ofer", "on", "or", "oþ", "sam", "tō", "þurh", "un", "under", "ūp", "ūt", "ūþ", "wan", "wiþ", "ymb")`. `PREFIX_ONSETS` is `frozenset({"bl", "br", "cl", "cn", "cr", "cw", "dr", "dw", "fl", "fr", "gl", "gn", "gr", "hl", "hn", "hr", "hw", "pl", "pr", "sc", "scr", "sl", "sm", "sn", "sp", "spr", "st", "str", "sw", "tr", "tw", "wl", "wr", "þr", "þw"})` (the old `OESyllableBreaker.LEGAL_ONSETS`, deleted 2026-12-17, plus the ten clusters the prototype added). Splitting follows ADR 0029 "Word parts" and prototype `part_starts`: longest prefix first, repeat after each split, a macronless prefix matches either length, a macroned one only a long vowel, and what follows must start with a vowel, a consonant plus a vowel, or a `PREFIX_ONSETS` cluster plus a vowel.

- [ ] **Step 1: Write the failing tests**

```python
from wyrdcraeft.models.palatalization import Spelling
from wyrdcraeft.services.palatalization.word_parts import WordPartSplitter


def test_spelling_folds_letters_and_marks():
    s = Spelling.from_text("Ðǣġ")
    assert s.key == (("þ", False), ("æ", True), ("g", False))
    assert s.bare == "þæg"
    assert s.dots == (True,)
    assert Spelling.from_text("cêne").key == Spelling.from_text("cēne").key
    assert Spelling.from_text("céne").key == Spelling.from_text("cēne").key
    assert Spelling.from_text("ęge").bare == "ege"
    assert not Spelling.from_text("sige").has_macron


def test_spelling_clears_sc_and_cg_dots():
    assert Spelling.from_text("sċip").dots == (False,)
    assert Spelling.from_text("hryċġ").dots == (False, False)


def test_spelling_marks_and_render():
    assert Spelling.from_text("ĝeard").letters[0].marked
    s = Spelling.from_text("sēcan")
    assert s.render((True,)) == "sēċan"
    again = Spelling.from_text(s.render((True,)))
    assert again.key == s.key and again.dots == (True,)


def test_word_part_starts():
    split = WordPartSplitter()
    cases = {
        "ungelīc": (0, 2, 4),
        "forebēodan": (0, 4),
        "forgiefan": (0, 3),
        "agen": (0,),
        "āgen": (0, 1),
        "ætgædere": (0, 2),
        "onstellan": (0, 2),
        "andswaru": (0, 3),
        "unwlite": (0, 2),
        "oncnāwan": (0, 2),
        "ofst": (0,),
    }
    for word, starts in cases.items():
        assert split.starts(Spelling.from_text(word)) == starts, word
    assert split.is_prefix("ge") and not split.is_prefix("middan")
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_palatalization_spelling.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'wyrdcraeft.models.palatalization'`

- [ ] **Step 3: Implement the model, the constants and `WordPartSplitter`** in the files above.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `.venv/bin/python -m pytest tests/test_palatalization_spelling.py -v`
Expected: PASS

- [ ] **Step 5: Quality gate and commit**

```bash
.venv/bin/ruff format wyrdcraeft/models/palatalization.py wyrdcraeft/services/palatalization/__init__.py wyrdcraeft/services/palatalization/word_parts.py tests/test_palatalization_spelling.py
.venv/bin/ruff check wyrdcraeft/models/palatalization.py wyrdcraeft/services/palatalization tests/test_palatalization_spelling.py
.venv/bin/mypy wyrdcraeft/models/palatalization.py wyrdcraeft/services/palatalization
make napoleon-gate; graphify update .
git add wyrdcraeft/models/palatalization.py wyrdcraeft/services/palatalization tests/test_palatalization_spelling.py
git commit -m "feat: add OE spelling model and word-part splitter for palatalization"
```

### Task 2: Palatalization rules

**Files:**
- Create: `wyrdcraeft/services/palatalization/rules.py`
- Test: `tests/test_palatalization_rules.py`

**Interfaces:**
- Consumes: `Spelling`, `RuleDecision`, `WordPartSplitter` (Task 1).
- Produces: `PalatalizationRules(splitter: WordPartSplitter | None = None)` with `decide(spelling: Spelling) -> tuple[RuleDecision, ...]` (one per `cg_positions` entry, `rule` in `"g1"`–`"g6"`, `"c1"`–`"c8"`) and `dots(spelling: Spelling) -> DotPattern`.

The rules are ADR 0029 "The g rules" and "The c rules", first match wins, with these details from the prototype that the ADR text leaves implicit:

- Vowel classes use base letters: front `e i y æ`, back `a o u`. The letter before a `c`/`g` is the one checked, so `ēa`/`ēo` count as back.
- `gg` and `cc` are one unit. For `gg` the rule sees the word with the second `g` removed; for `cc` "next letter" means the letter after the pair. Both letters get the same decision.
- g2 dots before `i`, before `e` followed by `a`/`o`, and before `y`. Before other `e`/`æ` it dots only when the part is exactly `ge` (the next part starts after it, or the word ends).
- g3 requires the letter before the `n` to be a short `e` (`long` false). c3 accepts `e` or `y` of either length.
- g4 applies when the previous letter is a consonant other than `n c g l r`, the next letter is `e`, and the letter after that exists and is a consonant.
- g5 and c7 count "after a front vowel" only when that vowel is in the same word part; "after `l`/`r` after a front vowel" needs both in the same part.
- c6 applies only to a single `c` (not `cc`).
- c7: a front vowel next gives a dot; for `cc` directly after a front vowel, any vowel next gives a dot; at the end of the word, a dot only if that vowel is long; otherwise plain.

- [ ] **Step 1: Write the failing tests**

```python
import pytest

from wyrdcraeft.models.palatalization import Spelling
from wyrdcraeft.services.palatalization.rules import PalatalizationRules

#: ADR 0029 rule examples, written as the rules must produce them.
RULE_EXAMPLES = [
    "ġiefan", "ġeard", "ġeong", "ġyldan", "ġyft", "gēs", "gǣten", "gærsum",
    "gōd", "glæd", "ġe", "strenġ", "enġel", "singan", "þing", "cyning", "cyng",
    "fēng", "mōdġeþanc", "gūþġewǣde", "dæġ", "hāliġ", "weġ", "dæġes", "stīġ",
    "stiġen", "līġes", "byrġe", "fylġe", "herġe", "dagas", "swīgian", "stīgan",
    "belgan", "mearg", "plōg", "dogga",
    "fisc", "licgan", "wicg", "ċild", "ċīese", "ċierran", "ċeaster", "ċēap",
    "beċeorfan", "cēne", "cempa", "cwic", "benċ", "benċe", "drynċ", "drincan",
    "þanc", "swincen", "hwylcne", "rīcne", "līcnes", "rīcsian", "macian",
    "lōcian", "wīciġe", "līċ", "ġelīċe", "eġeslīċan", "orsorglīċo", "rīċe",
    "sēċe", "tǣċe", "myċel", "bryċe", "wyrċe", "ċiriċe", "wiċċe", "reċċan",
    "wiċċan", "dīċ", "ǣlċ", "blæc", "mec", "sprecan", "wicu", "folc", "weorc",
]


@pytest.mark.parametrize("expected", RULE_EXAMPLES)
def test_rules_reproduce_adr_examples(expected):
    plain = Spelling.from_text(expected)
    assert plain.render(PalatalizationRules().dots(plain)) == expected


def test_rules_name_the_deciding_rule():
    rules = PalatalizationRules()
    assert [d.rule for d in rules.decide(Spelling.from_text("dagas"))] == ["g5"]
    assert [d.rule for d in rules.decide(Spelling.from_text("fisc"))] == ["c1"]
    assert [d.rule for d in rules.decide(Spelling.from_text("fēng"))] == ["g3"]
    assert [(d.position, d.dotted) for d in rules.decide(Spelling.from_text("wiccan"))] == [
        (2, True),
        (3, True),
    ]
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_palatalization_rules.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement `PalatalizationRules`** in `rules.py`, one private method per letter (`_g_rule`, `_c_rule`) returning `RuleDecision`, each ≤ 60 lines.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `.venv/bin/python -m pytest tests/test_palatalization_rules.py -v`
Expected: PASS (the snapshot score is pinned in Task 5)

- [ ] **Step 5: Quality gate and commit** (same commands as Task 1 with this task's files; message `feat: add ADR 0029 palatalization rules`).

### Task 3: Wiktionary snapshot

**Files:**
- Create: `wyrdcraeft/services/palatalization/snapshot.py`, `scripts/diacritic/build_palatalization_snapshot.py`, `wyrdcraeft/etc/diacritic/palatalization/wiktionary_forms.txt`, `wyrdcraeft/etc/diacritic/palatalization/wiktionary_known_words.txt`
- Modify: `wyrdcraeft/models/palatalization.py` (add `WiktionarySnapshot`)
- Test: `tests/test_palatalization_snapshot.py`

**Interfaces:**
- Consumes: `Spelling` (Task 1).
- Produces:
  - `@dataclass(frozen=True) WiktionarySnapshot(forms: Mapping[SpellingKey, DotPattern], known_words: frozenset[str], spellings: int, conflicting: int, retrieved: str)`.
  - `DEFAULT_PALATALIZATION_DIR: Final[Path]` = package `etc/diacritic/palatalization`.
  - `WiktionarySnapshotBuilder.build(lines: Iterable[str], *, retrieved: str) -> WiktionarySnapshot`.
  - `WiktionarySnapshotFiles(directory: Path = DEFAULT_PALATALIZATION_DIR)` with `read() -> WiktionarySnapshot` and `write(snapshot: WiktionarySnapshot) -> None`.

Building follows the prototype `snapshot.py` and `compound2.py`:

- Per JSONL entry, the kept forms are the `forms[].form` values (NFC, stripped) whose tags miss the dropped set, that are all letters (`[^\W\d_]+`) and contain one of `cgċġCGĊĠ`. The headword field `word` is not a scored form.
- An entry counts only if one of its kept forms contains `ċ` or `ġ`.
- Each kept form adds `Spelling.dots` (sc/cg cleared) under its `key`. A key with more than one pattern is dropped and counted in `conflicting`; `spellings` counts all keys.
- `known_words` holds `Spelling.bare` of every all-letter headword and form of every entry (dropped tags excluded, dotted or not).

`wiktionary_forms.txt` holds the Global Constraints header, `# Spellings: N`, `# Conflicting spellings dropped: N`, then one `render(dots)` per line, sorted. `wiktionary_known_words.txt` holds the same header and one bare spelling per line, sorted. `read()` parses lines through `Spelling.from_text`.

- [ ] **Step 1: Write the failing tests**

```python
import json

from wyrdcraeft.models.palatalization import Spelling
from wyrdcraeft.services.palatalization.snapshot import (
    WiktionarySnapshotBuilder,
    WiktionarySnapshotFiles,
)


def _line(word, *forms):
    return json.dumps(
        {"word": word, "forms": [{"form": f, "tags": t} for f, t in forms]},
        ensure_ascii=False,
    )


LINES = [
    _line("sēċan", ("sēċan", ["canonical"]), ("sēcþ", ["present"]), ("Table", ["table-tags"])),
    _line("cin", ("cin", ["canonical"])),
    _line("hring", ("hring", ["canonical"]), ("hrinġ", ["alternative"])),
    _line("sċip", ("sċip", ["canonical"]), ("ġe-", ["prefix"])),
]


def test_builder_keeps_dotted_entries_and_drops_conflicts():
    snap = WiktionarySnapshotBuilder().build(LINES, retrieved="2026-12-17")
    assert snap.forms[Spelling.from_text("sēcan").key] == (True,)
    assert snap.forms[Spelling.from_text("sēcþ").key] == (False,)
    assert snap.forms[Spelling.from_text("scip").key] == (False,)
    assert Spelling.from_text("cin").key not in snap.forms
    assert Spelling.from_text("hring").key not in snap.forms
    assert (snap.spellings, snap.conflicting) == (4, 1)
    assert {"cin", "secan", "hring", "scip"} <= snap.known_words
    assert "table" not in snap.known_words


def test_snapshot_files_round_trip(tmp_path):
    snap = WiktionarySnapshotBuilder().build(LINES, retrieved="2026-12-17")
    files = WiktionarySnapshotFiles(tmp_path)
    files.write(snap)
    assert files.read() == snap
    header = (tmp_path / "wiktionary_forms.txt").read_text(encoding="utf-8")
    assert "CC BY-SA 4.0" in header and "kaikki.org" in header and "2026-12-17" in header


def test_packaged_snapshot_counts():
    snap = WiktionarySnapshotFiles().read()
    assert (snap.spellings, snap.conflicting, len(snap.forms)) == (53399, 439, 52960)
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_palatalization_snapshot.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement the builder, the files class and the script**

`scripts/diacritic/build_palatalization_snapshot.py JSONL --retrieved YYYY-MM-DD [--output-dir DIR]` streams the file, builds, writes and prints `spellings=N conflicting=N forms=N known_words=N`.

- [ ] **Step 4: Generate the packaged snapshot**

Run: `.venv/bin/python scripts/diacritic/build_palatalization_snapshot.py data/sources/.exclude/wiktionary/kaikki.org-dictionary-OldEnglish-2026-12-17.jsonl --retrieved 2026-12-17`
Expected: `spellings=53399 conflicting=439 forms=52960`. If these differ, stop and compare against prototype `snapshot.py`; the later floors depend on them.

- [ ] **Step 5: Run the tests to verify they pass**

Run: `.venv/bin/python -m pytest tests/test_palatalization_snapshot.py -v`
Expected: PASS

- [ ] **Step 6: Quality gate and commit** (message `feat: add Wiktionary palatalization snapshot`; include both data files).

### Task 4: Lexicon and compound split

**Files:**
- Create: `wyrdcraeft/services/palatalization/lexicon.py`, `wyrdcraeft/services/palatalization/compounds.py`, `wyrdcraeft/etc/diacritic/palatalization/overrides.txt`
- Test: `tests/test_palatalization_lexicon.py`

**Interfaces:**
- Consumes: `Spelling`, `WiktionarySnapshot`, `WiktionarySnapshotFiles`, `PalatalizationRules`, `WordPartSplitter`.
- Produces:
  - `PalatalizationLexicon(snapshot: WiktionarySnapshot, word_list: Mapping[SpellingKey, DotPattern], overrides: Mapping[SpellingKey, DotPattern], index_keys: Iterable[str])`.
  - `PalatalizationLexicon.load(*, index_keys: Iterable[str], directory: Path = DEFAULT_PALATALIZATION_DIR) -> PalatalizationLexicon` (reads all four files; used from Task 5 on).
  - `PalatalizationLexicon.read_forms(path: Path) -> dict[SpellingKey, DotPattern]` (static; shared by overrides and word list; `#` starts a comment, blank lines skipped).
  - `match(spelling: Spelling, *, settled: bool) -> tuple[DotPattern, PalatalizationSource] | None`.
  - `first_element(spelling: Spelling) -> DotPattern | None` (word list, exact key).
  - `final_element(spelling: Spelling) -> DotPattern | None` (snapshot, exact key).
  - `is_known_word(bare: str) -> bool` (snapshot `known_words` plus `Spelling.from_text(k).bare` of each index key).
  - `CompoundSplitter(lexicon: PalatalizationLexicon, rules: PalatalizationRules, splitter: WordPartSplitter | None = None)` with `dots(spelling: Spelling) -> DotPattern | None`.

`match` implements the ruling above. Exact path (segment has a macron, or `settled`): override by key, then word list by key, else `None`. Bare path: collect the dot patterns of every snapshot form and override whose `bare` equals the segment's; if exactly one pattern, return it with source `"override"` when an override contributed, else `"snapshot"`; otherwise `None`.

`CompoundSplitter.dots` tries split points left to right, `k` from 2 to `len - 5`, and uses the first where all hold: the first element's `bare` is a known word; the final element's `bare` does not start with `lic` and is not `cenne` or `cende`; `lexicon.final_element(final)` is not `None`. The first element's dots are the rules' when its `bare` is a prefix, else `first_element(first)` or, failing that, the rules'. The combined pattern then has sc/cg cleared across the boundary (build the combined `Spelling` with those dots and read `.dots`).

`overrides.txt` starts:

```
# Palatalization overrides (ADR 0029). Hand-edited. Each line is a form as it
# should come out, then a comment naming the source.
gǣst  # Modern English "guest" keeps Norse hard g; Wiktionary also has ġæst
iċ  # Wiktionary's entries disagree; Wright §311
cēne  # Wright §310; Wiktionary has both cēne and ċēne
bæc  # Wright §310; Wiktionary has both bæc and bæċ
sticca  # Wright §310
æcer  # Wright §310
hnecca  # Wright §310
nicea  # Latin place name, Institutes of Polity
cicero  # Latin name, found while scoring held-out texts
gildas  # Latin name, found while scoring held-out texts
```

- [ ] **Step 1: Write the failing tests**

```python
from wyrdcraeft.models.palatalization import Spelling, WiktionarySnapshot
from wyrdcraeft.services.palatalization.compounds import CompoundSplitter
from wyrdcraeft.services.palatalization.lexicon import PalatalizationLexicon
from wyrdcraeft.services.palatalization.rules import PalatalizationRules


def _forms(*words):
    return {Spelling.from_text(w).key: Spelling.from_text(w).dots for w in words}


def _lexicon(snapshot=(), known=(), word_list=(), overrides=(), index_keys=()):
    snap = WiktionarySnapshot(
        forms=_forms(*snapshot), known_words=frozenset(known),
        spellings=len(snapshot), conflicting=0, retrieved="2026-12-17",
    )
    return PalatalizationLexicon(snap, _forms(*word_list), _forms(*overrides), index_keys)


def test_settled_segments_match_exactly():
    lex = _lexicon(snapshot=["sīge"], word_list=["sīge"])
    assert lex.match(Spelling.from_text("sige"), settled=True) is None
    assert lex.match(Spelling.from_text("sīge"), settled=True) == ((False,), "word_list")


def test_unsettled_bare_match_needs_agreement_over_snapshot_and_overrides():
    lex = _lexicon(snapshot=["ġæst", "sēċan"], overrides=["gǣst"])
    assert lex.match(Spelling.from_text("gæst"), settled=False) is None
    assert lex.match(Spelling.from_text("gǣst"), settled=False) == ((False,), "override")
    assert lex.match(Spelling.from_text("secan"), settled=False) == ((True,), "snapshot")
    assert lex.match(Spelling.from_text("gæst"), settled=True) is None


def test_compound_split_uses_snapshot_final_element():
    lex = _lexicon(snapshot=["ġeard"], known=["middan"])
    split = CompoundSplitter(lex, PalatalizationRules())
    assert split.dots(Spelling.from_text("middangeard")) == (True,)
    lex = _lexicon(snapshot=["ċeaster", "ġerēfa"], known=["hūs", "wīc", "lēod"])
    split = CompoundSplitter(lex, PalatalizationRules())
    assert split.dots(Spelling.from_text("lēodceaster")) == (True,)
    assert split.dots(Spelling.from_text("hūsceaster")) == (False,)
    assert split.dots(Spelling.from_text("wīcgerēfa")) == (False, False)


def test_compound_split_exclusions_and_first_element_sources():
    lex = _lexicon(snapshot=["licuma", "ċende"], known=["fōr", "þen"], word_list=["dæġ"])
    split = CompoundSplitter(lex, PalatalizationRules())
    assert split.dots(Spelling.from_text("fōrlicuma")) is None
    assert split.dots(Spelling.from_text("þencende")) is None


def test_packaged_compound_examples():
    from wyrdcraeft.services.palatalization.snapshot import WiktionarySnapshotFiles

    lex = PalatalizationLexicon(WiktionarySnapshotFiles().read(), {}, {}, ())
    split = CompoundSplitter(lex, PalatalizationRules())
    for expected in ["bēoċeorl", "ūhtċearu"]:
        plain = Spelling.from_text(expected)
        assert plain.render(split.dots(plain)) == expected
```

The split point `k` runs over `range(2, len(s) - 5 + 1)`, so the final element has at least 5 letters and `middan|ġeard` splits.

- [ ] **Step 2: Run the tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_palatalization_lexicon.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement `PalatalizationLexicon`, `CompoundSplitter` and `overrides.txt`.**

- [ ] **Step 4: Run the tests to verify they pass**

Run: `.venv/bin/python -m pytest tests/test_palatalization_lexicon.py -v`
Expected: PASS

- [ ] **Step 5: Quality gate and commit** (message `feat: add palatalization lexicon, overrides and compound split`).

### Task 5: Generated word list and the snapshot scoreboard

**Files:**
- Create: `wyrdcraeft/services/palatalization/word_list.py`, `scripts/diacritic/build_palatalization_word_list.py`, `wyrdcraeft/etc/diacritic/palatalization/word_list.txt`
- Test: `tests/test_palatalization_word_list.py`

**Interfaces:**
- Consumes: Tasks 1–4; `MacronApplicator.load_index(DEFAULT_MACRON_INDEX_PATH)` from `wyrdcraeft.services.markup` (scripts and tests only).
- Produces: `PalatalizationWordListGenerator(snapshot: WiktionarySnapshot, rules: PalatalizationRules, index_keys: Iterable[str])` with `generate() -> dict[SpellingKey, DotPattern]`, `score() -> tuple[float, float]` (rules alone, rules plus compound split, over all snapshot forms) and `write(entries: Mapping[SpellingKey, DotPattern], path: Path) -> None`.

`generate` runs the compound split over a lexicon built with an empty word list and no overrides, falls back to the rules, and keeps every snapshot form where the result differs from the snapshot (prototype `final_numbers.py`). `word_list.txt` gets the Global Constraints header plus `# Generated by scripts/diacritic/build_palatalization_word_list.py; do not edit.`, then sorted rendered forms.

- [ ] **Step 1: Write the failing tests**

```python
import pytest

from wyrdcraeft.services.markup import DEFAULT_MACRON_INDEX_PATH, MacronApplicator
from wyrdcraeft.services.palatalization.lexicon import PalatalizationLexicon
from wyrdcraeft.services.palatalization.rules import PalatalizationRules
from wyrdcraeft.services.palatalization.snapshot import (
    DEFAULT_PALATALIZATION_DIR,
    WiktionarySnapshotFiles,
)
from wyrdcraeft.services.palatalization.word_list import PalatalizationWordListGenerator


@pytest.fixture(scope="module")
def generator():
    index = MacronApplicator.load_index(DEFAULT_MACRON_INDEX_PATH)
    keys = list(index.unique) + list(index.ambiguous)
    return PalatalizationWordListGenerator(
        WiktionarySnapshotFiles().read(), PalatalizationRules(), keys
    )


def test_word_list_is_fresh(generator):
    packaged = PalatalizationLexicon.read_forms(DEFAULT_PALATALIZATION_DIR / "word_list.txt")
    assert generator.generate() == packaged
    assert len(packaged) == 5352


def test_snapshot_scoreboard(generator):
    rules_alone, with_compounds = generator.score()
    print(f"rules alone {rules_alone:.2%}, with compound split {with_compounds:.2%}")
    assert rules_alone >= 0.8593
    assert with_compounds >= 0.8989
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_palatalization_word_list.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement the generator and the script, then generate the list**

Run: `.venv/bin/python scripts/diacritic/build_palatalization_word_list.py`
Expected: prints `entries=5352 rules=85.93% rules+compounds=89.89%`. A different count means the rules or the split differ from the prototype; fix that, do not loosen the test.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `.venv/bin/python -m pytest tests/test_palatalization_word_list.py -v -s`
Expected: PASS, printing the two scores

- [ ] **Step 5: Quality gate and commit** (message `feat: generate the palatalization word list from the snapshot`).

### Task 6: `Palatalizer` facade replaces the old palatalizers

**Files:**
- Create: `wyrdcraeft/services/palatalization/palatalizer.py`, `tests/test_palatalizer.py`, `tests/fixtures/palatalization/wright_309_324.json`
- Modify: `wyrdcraeft/services/markup.py` (delete `DEFAULT_C_FORCE_PALATALIZE_PATH`, `DEFAULT_C_FORCE_NON_PALATALIZE_PATH`, `DEFAULT_G_FRONTAL_PATH`, `_fold`, `_load_folded_word_list`, `_graft_dots`, `GPalatalizer`, `_possible_pre_iumlaut_sources`, `CPalatalizer`; rewrite `DiacriticRestorer.__init__` and `_restore_line`)
- Delete: `wyrdcraeft/etc/diacritic/g/frontal.txt`, `wyrdcraeft/etc/diacritic/c_palatalization_force_palatalize.txt`, `wyrdcraeft/etc/diacritic/c_palatalization_force_non_palatalize.txt`
- Modify: `tests/test_markup.py` (remove the imports of the deleted names and the tests `test_g_palatalizer_*`, `test_c_palatalizer_*`, `test_palatalizers_only_add_dots_and_keep_case`, `test_load_folded_word_list_*`, the `DEFAULT_G_FRONTAL_PATH` test, `OLD_FRONTAL_G_EXCEPTIONS` and the tests using it), `doc/source/api/client.rst:46-55` (replace the two `autoclass` entries with `wyrdcraeft.services.palatalization.palatalizer.Palatalizer`)

**Interfaces:**
- Consumes: Tasks 1–5.
- Produces:
  - `Palatalizer(lexicon: PalatalizationLexicon, rules: PalatalizationRules | None = None)` with `palatalize(token: str, *, settled: bool) -> str` and `decide(segment: str, *, settled: bool) -> tuple[DotPattern, PalatalizationSource]`.
  - `DiacriticRestorer(macron_applicator: MacronApplicator | None = None, palatalizer: Palatalizer | None = None, macron_index_path: Path = DEFAULT_MACRON_INDEX_PATH)`; the default palatalizer is `Palatalizer(PalatalizationLexicon.load(index_keys=<applicator index unique + ambiguous keys>))`.

`decide` runs ADR 0029's order: `lexicon.match`, then `CompoundSplitter.dots` (source `"compound"`), then the rules. `palatalize` splits the token on `-`, `–`, `—` (keeping them), decides each segment, and appends U+0307 to the source letter cluster of every `c`/`g` that should be dotted and is not `marked`, then NFC-normalizes that cluster. Clusters are the `[^\W\d_][\u0300-\u036f]*` matches of the NFD segment, one per `Spelling` letter, so case and every other mark come from the source.

In `_restore_line`, a token is settled when `not is_unknown`, `index_form is None`, and `ambiguity is None or ambiguity.applied_form is not None`. The line `written = self.palatalizer.palatalize(macroned, settled=settled)` replaces the old two-palatalizer call.

The Wright fixture is a list of `{"section": str, "word": str, "expected": str, "source": "wiktionary" | "wright"}`, built once from `docs/superpowers/handoffs/2026-12-17-wright-wiktionary-forms.json`:

- `word` is the handoff key, except `biegan`, which becomes `bīegan`.
- `expected` is the snapshot's rendered form when the snapshot has `word`'s key and the handoff `heads` (alphabetic entries only) with `word`'s bare spelling do not carry two dot patterns; `source` is `"wiktionary"`.
- Otherwise `expected` is `word` with every `c`/`g` dotted when `section` contains `palatal` and none when it contains `guttural`, sc/cg cleared; `source` is `"wright"`. The one exception is `gealga`, whose expected form is `ġealga`.

Write that conversion as a throwaway script outside the repo (prototype `wright_check.py` has the logic) and commit only the JSON.

- [ ] **Step 1: Write the failing tests**

```python
import json
from pathlib import Path

import pytest

from wyrdcraeft.models.palatalization import Spelling
from wyrdcraeft.services.markup import DEFAULT_MACRON_INDEX_PATH, MacronApplicator
from wyrdcraeft.services.palatalization.lexicon import PalatalizationLexicon
from wyrdcraeft.services.palatalization.palatalizer import Palatalizer
from wyrdcraeft.services.palatalization.snapshot import WiktionarySnapshotFiles

FIXTURES = Path(__file__).parent / "fixtures" / "palatalization"


@pytest.fixture(scope="module")
def palatalizer():
    index = MacronApplicator.load_index(DEFAULT_MACRON_INDEX_PATH)
    lexicon = PalatalizationLexicon.load(index_keys=list(index.unique) + list(index.ambiguous))
    return Palatalizer(lexicon)


def test_palatalizer_keeps_case_and_only_adds_dots(palatalizer):
    cases = {
        "ǢGhwā": "ǢĠhwā", "GECYNDE": "ĠECYNDE", "Giefan": "Ġiefan",
        "CILD": "ĊILD", "Cild": "Ċild", "cild—cild": "ċild—ċild",
        "middan-geard": "middan-ġeard",
    }
    for source, expected in cases.items():
        assert palatalizer.palatalize(source, settled=True) == expected


def test_palatalizer_keeps_existing_marks_and_nfd_input(palatalizer):
    import unicodedata

    assert palatalizer.palatalize("ĝeard", settled=True) == "ĝeard"
    assert palatalizer.palatalize("ċyning", settled=True) == "ċyning"
    assert palatalizer.palatalize("sċip", settled=True) == "sċip"
    assert palatalizer.palatalize("ġiefan", settled=True) == "ġiefan"
    nfd = unicodedata.normalize("NFD", "sēcan")
    assert unicodedata.normalize("NFC", palatalizer.palatalize(nfd, settled=True)) == "sēċan"


def test_decide_reports_the_step_that_decided(palatalizer):
    assert palatalizer.decide("cēne", settled=True) == ((False,), "override")
    assert palatalizer.decide("sēcan", settled=True) == ((True,), "word_list")
    assert palatalizer.decide("dæg", settled=True) == ((True,), "rules")
    assert palatalizer.decide("sige", settled=True) == ((True,), "rules")
    assert palatalizer.palatalize("gæst", settled=False) == "ġæst"
    assert palatalizer.palatalize("gǣst", settled=False) == "gǣst"


def test_every_snapshot_form_comes_out_as_the_snapshot_has_it(palatalizer):
    wrong = []
    for key, dots in WiktionarySnapshotFiles().read().forms.items():
        word = Spelling.from_text("".join(a + ("\u0304" if long else "") for a, long in key))
        undotted = word.render(tuple(False for _ in dots))
        expected = word.render(dots)
        if palatalizer.palatalize(undotted, settled=True) != expected:
            wrong.append(expected)
    assert sorted(wrong) == ["bæċ", "ċēne"]


def _undotted(text):
    spelling = Spelling.from_text(text)
    return spelling.render(tuple(False for _ in spelling.cg_positions))


def test_wright_fixture_words_all_pass(palatalizer):
    rows = json.loads((FIXTURES / "wright_309_324.json").read_text(encoding="utf-8"))
    assert len(rows) == 258
    failing = []
    for row in rows:
        got = palatalizer.palatalize(_undotted(row["word"]), settled=True)
        if got != row["expected"]:
            failing.append((row["word"], row["expected"], got))
    assert failing == []
```

Add to `tests/test_markup.py`:

```python
def test_restorer_passes_settled_flag_to_palatalizer(tmp_path: Path):
    index_path = tmp_path / "index.json"
    index_path.write_text(json.dumps({"unique": {"sige": "sige"}, "ambiguous": {}}), encoding="utf-8")
    palatalizer = MagicMock()
    palatalizer.palatalize.side_effect = lambda token, *, settled: token
    restorer = DiacriticRestorer(
        macron_applicator=MacronApplicator(index_path), palatalizer=palatalizer
    )
    restorer.restore_text("sige blæh")
    calls = [(c.args[0], c.kwargs["settled"]) for c in palatalizer.palatalize.call_args_list]
    assert calls == [("sige", True), ("blæh", False)]
```

(import `MagicMock` and `json` if `tests/test_markup.py` does not already.)

- [ ] **Step 2: Run the tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_palatalizer.py tests/test_markup.py -v`
Expected: FAIL with `ModuleNotFoundError` for `palatalizer`

- [ ] **Step 3: Implement `Palatalizer`, rewire `DiacriticRestorer`, delete the old code, data files and tests, and update `client.rst`.**

- [ ] **Step 4: Run the tests to verify they pass**

Run: `.venv/bin/python -m pytest tests/test_palatalizer.py tests/test_markup.py tests/test_cli_mark_diacritics.py -v`
Expected: PASS. Then `rg -n "GPalatalizer|CPalatalizer|frontal\.txt|c_palatalization_force" wyrdcraeft tests doc/source/api` prints nothing.

- [ ] **Step 5: Quality gate and commit** (message `feat!: replace c/g palatalizers with the ADR 0029 pipeline`; `git add -A` on the deleted data files).

### Task 7: Latin form list

**Files:**
- Create: `wyrdcraeft/services/latin/__init__.py`, `wyrdcraeft/services/latin/forms.py`, `scripts/diacritic/build_latin_forms.py`, `wyrdcraeft/etc/diacritic/latin/latin_forms.txt.xz` (copy of `data/sources/.exclude/wiktionary/latin_forms-2026-12-17.txt.xz`)
- Modify: `pyproject.toml:90-93` (add `"etc/diacritic/*/*.xz"`), `MANIFEST.in:6` (add `*.xz` to the `wyrdcraeft/etc/diacritic` line)
- Test: `tests/test_latin_forms.py`

**Interfaces:**
- Produces:
  - `DEFAULT_LATIN_FORMS_PATH: Final[Path]`.
  - `LatinFormList(forms: frozenset[str])` with `LatinFormList.load(path: Path = DEFAULT_LATIN_FORMS_PATH) -> LatinFormList`, `LatinFormList.fold(token: str) -> str` (static: lowercase, strip combining marks, `j`→`i`, `v`→`u`), `LatinFormList.variants(folded: str) -> frozenset[str]` (static: itself, `ae`/`oe`→`e`, and that with `ti` before a vowel → `ci`), `contains(token: str) -> bool` (any variant of the folded token is in `forms`), `__len__`.
  - `LatinFormListBuilder.build(lines: Iterable[str]) -> frozenset[str]` (headwords and forms of each JSONL entry, dropped tags excluded, all letters, folded, plus variants) and `write(forms: frozenset[str], path: Path) -> None` (sorted, one per line, the Global Constraints header with the Latin URL, `lzma` preset 9).

The packaged file is the 2026-12-17 build, so its count is pinned; the script exists to regenerate it from a newer extract. The header lines in the `.xz` start with `#`; `load` skips them.

- [ ] **Step 1: Write the failing tests**

```python
import json

from wyrdcraeft.services.latin.forms import LatinFormList, LatinFormListBuilder


def test_fold_and_variants():
    assert LatinFormList.fold("Iūstitia") == "iustitia"
    assert LatinFormList.fold("Vivo") == "uiuo"
    assert LatinFormList.fold("Jesus") == "iesus"
    assert LatinFormList.variants("aequitas") == frozenset({"aequitas", "equitas"})
    assert "iusticia" in LatinFormList.variants("iustitia")


def test_contains_matches_medieval_spellings():
    forms = LatinFormList(frozenset({"equitas", "iudicii"}))
    assert forms.contains("Aequitas") and forms.contains("iudicii")
    assert not forms.contains("cyning")


def test_builder_folds_and_adds_variants():
    lines = [json.dumps({"word": "aequitas", "forms": [{"form": "aequitātis", "tags": ["genitive"]}, {"form": "x y", "tags": []}]})]
    built = LatinFormListBuilder().build(lines)
    assert {"aequitas", "equitas", "aequitatis", "equitatis"} <= built
    assert "x y" not in built


def test_packaged_latin_list():
    forms = LatinFormList.load()
    assert len(forms) == 1117359
    assert forms.contains("domini") and forms.contains("iudicii")
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_latin_forms.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement, copy the data file, and prepend the header** (decompress, add the `#` lines, recompress with preset 9; the form count must stay 1,117,359).

- [ ] **Step 4: Run the tests, then check packaging**

Run: `.venv/bin/python -m pytest tests/test_latin_forms.py -v` — Expected: PASS.
Run: `uv build --wheel -o /tmp/wyrd-wheel && unzip -l /tmp/wyrd-wheel/*.whl | rg "latin_forms.txt.xz|palatalization/"` — Expected: the `.xz` file and the four palatalization `.txt` files are listed.

- [ ] **Step 5: Quality gate and commit** (message `feat: package a Wiktionary Latin form list`).

### Task 8: Known Old English forms and the database requirement

**Files:**
- Create: `wyrdcraeft/services/oe_normalize.py`, `wyrdcraeft/services/latin/known_old_english.py`, `tests/test_known_old_english.py`, `tests/fixtures/latin/known_form_keys.txt`
- Modify: `wyrdcraeft/services/dictionary/query.py:70-148`, `wyrdcraeft/services/markup.py:82-111` (move out `normalize_old_english` and `INTERNAL_DASH_RE`, import them back)
- Test: `tests/dictionary/test_query_service.py` (add tests)

**Interfaces:**
- Consumes: `normalize_old_english` from the new `wyrdcraeft.services.oe_normalize` (never from `markup`), `OENormalizer.normalize_output`, `create_sqlalchemy_engine`, `Form`.
- Produces:
  - `require_populated_dictionary_index(db_path: Path, *, tables: Sequence[tuple[str, type]] = _DICTIONARY_INDEX_TABLES) -> None` (unchanged behavior by default).
  - `MARK_DIACRITICS_REQUIRED_TABLES: Final = (*_DICTIONARY_INDEX_TABLES, ("forms", Form))`.
  - `class FormKeyLookup(Protocol): def has_form_key(self, key: str) -> bool`.
  - `FormsTableLookup(db_path: Path)` with `has_form_key(key: str) -> bool` (`SELECT 1 FROM forms WHERE form_key = :key OR formi_key = :key LIMIT 1`, one connection, results cached) and `close() -> None`.
  - `KnownOldEnglishForms(index_keys: frozenset[str], forms: FormKeyLookup)` with `contains(token: str) -> bool` and static `index_key(token: str) -> str`, `form_key(token: str) -> str` (`OENormalizer.normalize_output(token.lower()).casefold()`, the key `MorphologyQueryService` uses).

`index_key` must fold a token exactly as `MacronApplicator` folds it before looking it up, so it calls `normalize_old_english`. Move `normalize_old_english` and `INTERNAL_DASH_RE` (`markup.py:82-111`) unchanged into `wyrdcraeft/services/oe_normalize.py`, and import both back into `markup` so the twenty existing `from ...markup import normalize_old_english` callers keep working.

`known_form_keys.txt` holds one key per line: the `form_key` of every token in `tests/fixtures/{beowulf,seafarer,caedmon,alfred-gregory-pastoral-care}.txt` that the macron index does not know and `FormsTableLookup` on the local database does. Generate it once with a throwaway snippet against `get_canonical_db_path()`; commit only the file.

- [ ] **Step 1: Write the failing tests**

```python
import sqlite3

from wyrdcraeft.services.latin.known_old_english import FormsTableLookup, KnownOldEnglishForms


class SetLookup:
    def __init__(self, keys):
        self.keys = set(keys)

    def has_form_key(self, key):
        return key in self.keys


def test_known_old_english_checks_index_then_forms():
    known = KnownOldEnglishForms(frozenset({"cyning"}), SetLookup({KnownOldEnglishForms.form_key("Bōca")}))
    assert known.contains("Cyning")
    assert known.contains("bōca")
    assert not known.contains("domini")


def test_forms_table_lookup_reads_both_key_columns(tmp_path):
    db = tmp_path / "w.sqlite3"
    with sqlite3.connect(db) as con:
        con.execute("CREATE TABLE forms (form_key TEXT, formi_key TEXT)")
        con.execute("INSERT INTO forms VALUES ('boca', 'bocai')")
    lookup = FormsTableLookup(db)
    try:
        assert lookup.has_form_key("boca") and lookup.has_form_key("bocai")
        assert not lookup.has_form_key("domini")
    finally:
        lookup.close()
```

In `tests/dictionary/test_query_service.py`, add `test_require_populated_index_reports_missing_forms_table`: build a database the way the existing tests there build a populated `bt_*` index, call `require_populated_dictionary_index(db, tables=MARK_DIACRITICS_REQUIRED_TABLES)`, and assert `DictionaryIndexNotPopulated` with `exc.empty_tables == ("forms",)`; and assert the default call still passes on the same database.

- [ ] **Step 2: Run the tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_known_old_english.py tests/dictionary/test_query_service.py -v`
Expected: FAIL with `ModuleNotFoundError` / `TypeError: unexpected keyword argument 'tables'`

- [ ] **Step 3: Implement, then generate `known_form_keys.txt`.**

- [ ] **Step 4: Run the tests to verify they pass**

Run: `.venv/bin/python -m pytest tests/test_known_old_english.py tests/dictionary -v`
Expected: PASS

- [ ] **Step 5: Quality gate and commit** (message `feat: look up known Old English forms for Latin detection`).

### Task 9: Latin run detector

**Files:**
- Create: `wyrdcraeft/models/latin.py`, `wyrdcraeft/services/latin/detector.py`, `tests/test_latin_detection.py`

**Interfaces:**
- Consumes: `LatinFormList` (Task 7), `KnownOldEnglishForms` (Task 8).
- Produces:
  - `TokenClass = Literal["oe_certain", "known_oe", "latin", "neutral"]`.
  - `LatinRunDetector(latin_forms: LatinFormList, known_old_english: KnownOldEnglishForms)` with `classify(token: str) -> TokenClass` and `skipped_indexes(line: str, spans: Sequence[tuple[int, int]]) -> frozenset[int]` (indexes into `spans`).

Classes and run rules are ADR 0030 "Token classes" and "Finding Latin runs", in that order: `oe_certain` (base letters include `þ ð æ ƿ`, or `ä` in the NFC token, or a `c`/`g` carrying U+0307), then one-letter tokens are `neutral`, then `known_oe`, then `latin`, else `neutral`. A new sentence starts at a token when the text between it and the previous token matches `[.;:!?]\s` or contains `(` or `)`. Rule 1 looks at the nearest non-neutral token on each side within the sentence, and only promotes a `known_oe` token that `latin_forms.contains`.

- [ ] **Step 1: Write the failing tests**

```python
import re

from wyrdcraeft.services.latin.detector import LatinRunDetector
from wyrdcraeft.services.latin.forms import LatinFormList
from wyrdcraeft.services.latin.known_old_english import KnownOldEnglishForms

TOKEN = re.compile(r"(?:[^\W\d_][\u0300-\u036f]*)+")
LATIN = {"in", "nomine", "domini", "gloria", "deo", "patri", "excelsis", "oratores",
         "fennas", "moras", "iustitia", "et", "equitas", "sermo", "lupi", "ad", "anglos"}
KNOWN_OE = {"in", "he", "to", "him", "ond", "is", "god", "wæron", "lærde", "ælce", "dæge"}


class NoForms:
    def has_form_key(self, key):
        return False


def _detector():
    known = KnownOldEnglishForms(frozenset(KNOWN_OE), NoForms())
    return LatinRunDetector(LatinFormList(frozenset(LATIN)), known)


def skipped(line):
    spans = [m.span() for m in TOKEN.finditer(line)]
    words = [line[a:b] for a, b in spans]
    return [words[i] for i in sorted(_detector().skipped_indexes(line, spans))]


def test_classify():
    d = _detector()
    assert d.classify("cwæð") == "oe_certain"
    assert d.classify("ǣr") == "oe_certain"
    assert d.classify("wäs") == "oe_certain"
    assert d.classify("ċild") == "oe_certain"
    assert d.classify("a") == "neutral"
    assert d.classify("him") == "known_oe"
    assert d.classify("domini") == "latin"
    assert d.classify("blah") == "neutral"


def test_latin_sentence_without_oe_certain_token_is_skipped_whole():
    assert skipped("In nomine domini") == ["In", "nomine", "domini"]
    assert skipped("Sermo Lupi ad Anglos") == ["Sermo", "Lupi", "ad", "Anglos"]


def test_single_latin_word_in_old_english_is_marked():
    assert skipped("Þā cwæð he oratores to him") == []


def test_neutral_and_latin_known_tokens_between_latin_join_the_run():
    assert skipped("Þæt cwæð gloria a deo patri") == ["gloria", "a", "deo", "patri"]
    assert skipped("Þæt cwæð gloria in excelsis") == ["gloria", "in", "excelsis"]


def test_known_old_english_word_that_is_not_latin_breaks_a_run():
    assert skipped("Þǣr wæron fennas ond moras") == []


def test_sentences_split_at_punctuation():
    assert skipped("Þæt is god. Gloria patri") == ["Gloria", "patri"]


def test_parentheses_start_a_new_sentence():
    assert skipped("Hē lærde(iustitia et equitas)ælce dæge") == ["iustitia", "et", "equitas"]


def test_repo_old_english_fixtures_skip_nothing():
    from pathlib import Path

    from wyrdcraeft.services.markup import DEFAULT_MACRON_INDEX_PATH, MacronApplicator

    fixtures = Path(__file__).parent / "fixtures"
    keys = set((fixtures / "latin" / "known_form_keys.txt").read_text(encoding="utf-8").split())

    class FixtureForms:
        def has_form_key(self, key):
            return key in keys

    index = MacronApplicator.load_index(DEFAULT_MACRON_INDEX_PATH)
    known = KnownOldEnglishForms(frozenset(index.unique) | frozenset(index.ambiguous), FixtureForms())
    detector = LatinRunDetector(LatinFormList.load(), known)
    for name in ["beowulf.txt", "seafarer.txt", "caedmon.txt", "alfred-gregory-pastoral-care.txt"]:
        for line in (fixtures / name).read_text(encoding="utf-8").splitlines():
            spans = [m.span() for m in TOKEN.finditer(line)]
            assert detector.skipped_indexes(line, spans) == frozenset(), (name, line)
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_latin_detection.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement `TokenClass` and `LatinRunDetector`.**

- [ ] **Step 4: Run the tests to verify they pass**

Run: `.venv/bin/python -m pytest tests/test_latin_detection.py -v`
Expected: PASS

- [ ] **Step 5: Quality gate and commit** (message `feat: detect Latin runs in Old English text`).

### Task 10: Restorer skips Latin runs; CLI requires the database

**Files:**
- Modify: `wyrdcraeft/models/diacritics.py` (`DiacriticRestorationResult.latin_skipped: int = 0`), `wyrdcraeft/services/markup.py` (`DiacriticRestorer`), `wyrdcraeft/cli/source.py:137-279`
- Test: `tests/test_markup.py`, `tests/test_cli_mark_diacritics.py`

**Interfaces:**
- Consumes: Tasks 6–9; `get_canonical_db_path`, `Settings` (as in `cli/dictionary.py:476-491`).
- Produces: `DiacriticRestorer(macron_applicator=None, palatalizer=None, latin_detector: LatinRunDetector | None = None, macron_index_path=...)`. With a detector, `_restore_line` asks it once per line for the spans of `LEXICAL_TOKEN_RE` matches; a skipped token is written unchanged, is not looked up, is not reported, still consumes its word number, and adds 1 to `latin_skipped`. With `None`, nothing is skipped.

CLI changes to `reading_mark_diacritics`:

- Add `@click.pass_context` and `--no-latin-detection` (flag, help `"Mark Latin runs as if they were Old English."`).
- Before reading the source: `db_path = get_canonical_db_path(app_data_dir=settings.app_data_dir if settings is not None else None)`, then `require_populated_dictionary_index(db_path, tables=MARK_DIACRITICS_REQUIRED_TABLES)`. On `FileNotFoundError` raise `click.ClickException(f"Dictionary database not found: {db_path}. Run `wyrdcraeft dictionary build --with-morphology`.")`; on `DictionaryIndexNotPopulated` raise `click.ClickException(f"Dictionary database {exc.db_path} is missing required tables: {', '.join(exc.empty_tables)}. Run `wyrdcraeft dictionary build --with-morphology`.")`. The check runs with and without `--no-latin-detection`.
- Build `applicator = MacronApplicator(policy=ambiguity_policy)`; unless the flag is given, `lookup = FormsTableLookup(db_path)` and `detector = LatinRunDetector(LatinFormList.load(), KnownOldEnglishForms(frozenset(applicator.index.unique) | frozenset(applicator.index.ambiguous), lookup))`; call `DiacriticRestorer(macron_applicator=applicator, latin_detector=detector)` and close the lookup in `finally`.
- Append `f", Latin skipped: {result.latin_skipped}"` to the `print_info` message.

- [ ] **Step 1: Write the failing tests**

In `tests/test_markup.py`:

```python
def test_restorer_skips_latin_runs_unchanged(tmp_path: Path):
    index_path = tmp_path / "index.json"
    index_path.write_text(json.dumps({"unique": {}, "ambiguous": {}}), encoding="utf-8")
    detector = MagicMock()
    detector.skipped_indexes.side_effect = lambda line, spans: frozenset({0, 1})
    restorer = DiacriticRestorer(
        macron_applicator=MacronApplicator(index_path), latin_detector=detector
    )
    result = restorer.restore_text("gloria deo blæh")
    assert result.marked_text.startswith("gloria deo ")
    assert result.latin_skipped == 2
    assert [(u.word, u.word_number) for u in result.unknowns] == [("blæh", 3)]
```

In `tests/test_cli_mark_diacritics.py`, add an autouse fixture that patches `wyrdcraeft.cli.source.require_populated_dictionary_index`, `LatinFormList`, `FormsTableLookup` and `LatinRunDetector` (with `LatinRunDetector.return_value.skipped_indexes.return_value = frozenset()`), so existing tests keep passing, and these tests:

```python
def test_mark_diacritics_fails_when_database_is_missing(runner, temp_dir, isolated_morphology_app_data, monkeypatch):
    import wyrdcraeft.cli.source as source_module
    from wyrdcraeft.services.dictionary.query import require_populated_dictionary_index

    monkeypatch.setattr(source_module, "require_populated_dictionary_index", require_populated_dictionary_index)
    source_file = temp_dir / "poem.txt"
    source_file.write_text("cild", encoding="utf-8")
    result = runner.invoke(cli, ["source", "mark-diacritics", str(source_file)])
    assert result.exit_code == 1
    assert "dictionary build --with-morphology" in result.output
    assert not (temp_dir / "poem.fixed.txt").exists()


def test_mark_diacritics_fails_when_forms_table_is_missing(runner, temp_dir, monkeypatch):
    import wyrdcraeft.cli.source as source_module
    from wyrdcraeft.services.dictionary.query import DictionaryIndexNotPopulated

    def missing_forms(db_path, *, tables):
        raise DictionaryIndexNotPopulated(db_path, ("forms",))

    monkeypatch.setattr(source_module, "require_populated_dictionary_index", missing_forms)
    source_file = temp_dir / "poem.txt"
    source_file.write_text("cild", encoding="utf-8")
    for extra in ([], ["--no-latin-detection"]):
        result = runner.invoke(cli, ["source", "mark-diacritics", str(source_file), *extra])
        assert result.exit_code == 1
        assert "missing required tables: forms" in result.output
        assert "dictionary build --with-morphology" in result.output


@patch("wyrdcraeft.cli.source.DiacriticRestorer")
def test_no_latin_detection_builds_no_detector(mock_restorer_cls, runner, temp_dir):
    import wyrdcraeft.cli.source as source_module

    mock_restorer_cls.return_value.restore_text.return_value = DiacriticRestorationResult(marked_text="x")
    source_file = temp_dir / "s.txt"
    source_file.write_text("x", encoding="utf-8")
    result = runner.invoke(cli, ["source", "mark-diacritics", str(source_file), "--no-latin-detection"])
    assert result.exit_code == 0, result.output
    assert mock_restorer_cls.call_args.kwargs["latin_detector"] is None
    source_module.LatinRunDetector.assert_not_called()


@patch("wyrdcraeft.cli.source.DiacriticRestorer")
def test_mark_diacritics_prints_latin_skip_count(mock_restorer_cls, runner, temp_dir, monkeypatch):
    import wyrdcraeft.cli.source as source_module

    mock_restorer_cls.return_value.restore_text.return_value = DiacriticRestorationResult(marked_text="x", latin_skipped=3)
    messages: list[str] = []
    monkeypatch.setattr(source_module, "print_info", messages.append)
    source_file = temp_dir / "s.txt"
    source_file.write_text("x", encoding="utf-8")
    result = runner.invoke(cli, ["source", "mark-diacritics", str(source_file)])
    assert result.exit_code == 0, result.output
    assert any("Latin skipped: 3" in m for m in messages)
```

`isolated_morphology_app_data` points the canonical path at an empty temporary directory, so the real check raises `FileNotFoundError`.

- [ ] **Step 2: Run the tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_markup.py tests/test_cli_mark_diacritics.py -v`
Expected: FAIL (`unexpected keyword argument 'latin_detector'`, missing CLI option)

- [ ] **Step 3: Implement the model field, the restorer change and the CLI change.**

- [ ] **Step 4: Run the tests to verify they pass, then try the real command**

Run: `.venv/bin/python -m pytest tests -q -p no:randomly -x`
Expected: PASS (whole suite)
Run: `.venv/bin/wyrdcraeft source mark-diacritics tests/fixtures/caedmon.txt /tmp/caedmon.fixed.txt`
Expected: succeeds against the local database and reports `Latin skipped: 0`.

- [ ] **Step 5: Quality gate and commit** (message `feat: skip Latin runs and require the dictionary database in mark-diacritics`).

### Task 11: Accuracy scorer and report script

**Files:**
- Create: `wyrdcraeft/services/palatalization/accuracy.py`, `scripts/diacritic/palatalization_accuracy.py`, `tests/test_palatalization_accuracy.py`
- Modify: `wyrdcraeft/models/palatalization.py` (add `DotCounts`, `TextAccuracy`), `wyrdcraeft/etc/diacritic/palatalization/overrides.txt` (Institutes readings)

**Interfaces:**
- Consumes: `Palatalizer.decide`, `PalatalizationRules.decide`, `LatinRunDetector.skipped_indexes`, `LEXICAL_TOKEN_RE`.
- Produces:
  - `@dataclass DotCounts(true_positive: int = 0, false_positive: int = 0, false_negative: int = 0)` with `precision` and `recall` properties (1.0 when the denominator is 0).
  - `@dataclass TextAccuracy(title: str, words: int, rules_correct: int, pipeline_correct: int, c: DotCounts, g: DotCounts, errors_by_source: Counter[str], errors_by_rule: Counter[str], misses: Counter[tuple[str, str, str]], latin_skipped: int)` with `rules_accuracy` and `pipeline_accuracy` properties.
  - `PalatalizationAccuracy(palatalizer: Palatalizer, rules: PalatalizationRules, latin_detector: LatinRunDetector | None = None)` with `score(text: str, *, title: str) -> TextAccuracy`.

`score` works per dash segment of each `LEXICAL_TOKEN_RE` token that the detector does not skip and that has a `c`/`g`. Gold is `Spelling.from_text(segment).dots`; the input is the segment with U+0307 removed from `c`/`g` only; the pipeline is `decide(input, settled=True)` (the editors settled vowel length); rules alone are `rules.dots`. Dot counts are per letter, kept separately for `c` and `g`. A pipeline miss adds 1 to `errors_by_source[source]`, to `errors_by_rule[rule]` for each wrong letter when the source is `"rules"`, and to `misses[(expected, got, source)]`.

The script holds the text catalog and renders RST:

| File in `--texts-dir` (default `data/sources/.exclude`) | Title | Source | Role | Normalization |
|---|---|---|---|---|
| `boetheus.txt` | Boethius on Fame | Peter S. Baker, *Old English Aerobics*, https://www.oldenglishaerobics.net/boethius.php | held out | none |
| `sermo lupi ad anglos.txt` | Sermo Lupi ad Anglos | Peter S. Baker, *Old English Aerobics*, https://www.oldenglishaerobics.net/sermo.php | held out | none |
| `beowulf.txt` | Beowulf | CLASP, University of Oxford, poem A.4.1, https://clasp.ell.ox.ac.uk/db-latest/poem/A.4.1 | held out | drop U+0302 on `g`; `ₒ`→`o`, `ₑ`→`e`, `ᵤ`→`u` |
| `The_Institutes_of_Polity_(2)-oe.txt` | Institutes of Polity | Andrew Rabin (ed.), *Old English Legal Writings: Wulfstan*, Dumbarton Oaks Medieval Library 66, 2020, pp. 60–99 | tuning | none |

All retrieved 2026-12-17. Options: `--output PATH` writes the RST fragment (a header line with the measurement date, `wyrdcraeft` version and snapshot retrieval date; a table with c/g words, rules alone, full pipeline, `c` and `g` precision and recall, Latin skipped; then errors by source and by rule per text, tuning text in its own table; then each text's source, role and normalization from the catalog above; no words or lines from the texts); `--misses N` prints each text's top N misses to stdout. It builds the detector and lookup the way the CLI does, so it needs the local database.

- [ ] **Step 1: Write the failing test**

```python
from wyrdcraeft.services.markup import DEFAULT_MACRON_INDEX_PATH, MacronApplicator
from wyrdcraeft.services.palatalization.accuracy import PalatalizationAccuracy
from wyrdcraeft.services.palatalization.lexicon import PalatalizationLexicon
from wyrdcraeft.services.palatalization.palatalizer import Palatalizer
from wyrdcraeft.services.palatalization.rules import PalatalizationRules


def test_score_counts_words_dots_and_sources():
    index = MacronApplicator.load_index(DEFAULT_MACRON_INDEX_PATH)
    lexicon = PalatalizationLexicon.load(index_keys=list(index.unique) + list(index.ambiguous))
    scorer = PalatalizationAccuracy(Palatalizer(lexicon), PalatalizationRules())
    result = scorer.score("sēċan ċēne, dæġ.", title="t")
    assert (result.words, result.pipeline_correct, result.rules_correct) == (3, 2, 1)
    assert (result.c.true_positive, result.c.false_negative, result.c.false_positive) == (1, 1, 0)
    assert result.c.recall == 0.5 and result.g.precision == 1.0
    assert result.errors_by_source == {"override": 1}
    assert result.misses == {("ċēne", "cēne", "override"): 1}
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_palatalization_accuracy.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement the models, the scorer and the script.**

- [ ] **Step 4: Run the test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_palatalization_accuracy.py -v`
Expected: PASS

- [ ] **Step 5: Add the Institutes readings to the overrides**

Run: `.venv/bin/python scripts/diacritic/palatalization_accuracy.py --misses 200 | rg -A200 "Institutes"`
For each miss whose expected form belongs to a family ADR 0029 lists (`ċyriċ-` compounds, `ætgædere`, `ǣlċere`, `eġleslīċan`, `dyrnlīċan`, `areċċan`, `woruldġestrēona`), add the expected form, lowercased, to `overrides.txt` with `# user's reading, Institutes of Polity (Rabin 2020)`. Add nothing else. Re-run `tests/test_palatalizer.py` and `tests/test_palatalization_word_list.py`; both must still pass (the snapshot test's expected mismatches stay `["bæċ", "ċēne"]`, or grow only by forms whose override the user's reading sets; list any such form in the commit message).

- [ ] **Step 6: Quality gate and commit** (message `feat: score palatalization against held-out texts`).

### Task 12: Documentation, spec updates and the one-time measurement

**Files:**
- Create: `doc/source/overview/palatalization.rst`, `doc/source/overview/palatalization_accuracy.inc` (generated)
- Modify: `doc/source/overview/command_convert_mark_diacritics.rst` (replace the "Palatalization rules" section through its "Known limitations" with a summary and a link to the new page; add "Requirements" and "Latin runs" sections; document `--no-latin-detection` and the skip count), `doc/source/index.rst` (toctree entry after `overview/wright_paradigms`; a "Wiktionary" licensing subsection), `doc/source/api/client.rst` (add `LatinRunDetector`), `THIRD_PARTY_NOTICES.md`, `doc/source/changelog.rst` (edit, leave unstaged), `docs/adr/0029-...md`, `docs/adr/0030-...md`, `CONTEXT.md`

**Interfaces:**
- Consumes: the accuracy script (Task 11).

Content the pages must carry:

- `palatalization.rst`: what a dot means and the source ranking; the order of work; word parts with the prefix and onset lists; the compound split; vowel classes; every `g` and `c` rule with its examples; the word list (snapshot, generation, counts 53,399 / 439 / 52,960 / 5,352, regeneration commands); the overrides (the file's entries with sources); matching, with the settled-token rule; `.. include:: palatalization_accuracy.inc`; a statement that Wiktionary was used on 2026-12-17 to spot-check words; the bibliography; the CC BY-SA 4.0 notice.
- Bibliography entries: Wright and Wright, *Old English Grammar*, 3rd ed., 1925, pp. 162–169; Marsden, *The Cambridge Old English Reader*, 2nd ed., 2015, pp. 405, 407; Mitchell and Robinson, *A Guide to Old English*, 8th ed., 2012, p. 16; Hasenfratz and Jambeck, *Reading Old English*, rev. ed., 2011, pp. 21–23 (the earlier draft's "i_Reading" typo is fixed); Campbell, *Old English Grammar*, 1959, pp. 173–178; Kijak, Studia Anglica Posnaniensia 57(1):315–336, 2023, doi:10.14746/stap.2022.57.13 (note that the DOI carries 2022); "Old English phonology", liquisearch, retrieved 2026-12-10; *An account of Old English palatalization based on secondary and tertiary sources* (PDF, strikingly.com), retrieved 2026-12-17; Rabin (ed.), *Old English Legal Writings: Wulfstan*, DOML 66, 2020; CLASP Beowulf, poem A.4.1; Baker, *Old English Aerobics*, Boethius and Sermo Lupi pages, each with the edition the page says it rests on (fetch both pages and copy that statement); Wiktionary via kaikki.org, retrieved 2026-12-17.
- `command_convert_mark_diacritics.rst` "Requirements": the command needs the database built with `wyrdcraeft dictionary build --with-morphology` and fails at startup otherwise; the database comes from a flawed Bosworth-Toller OCR still being cleaned up in `boslexicon` (the name ADRs 0025 and 0027 use), morphology covers only part of the lemmas, and late Old English spelling varies, so the detector never treats a missing word as Latin by itself; Latin forms come from the packaged list, never from the database, which is built for an Old English dictionary.
- ADR 0029: in "Word parts", change "`OESyllableBreaker` holds the prefixes" to "`WordPartSplitter` holds the prefixes"; in the "Fix syllabification and use syllables" option, replace the sentence about the breaker's other bugs with "`OESyllableBreaker` was unused and has been deleted."; replace the "Matching lowercases…" paragraph with the ruling's settled-token rule and its two measurements; name `wiktionary_known_words.txt` as the second snapshot file; add `æcer` and `hnecca` to the Wright §310 override bullet; restate the Wright fixture bullet with the expected-form rule from Task 6 (`gealga`, `bīegan`). ADR 0030: replace "The *Institutes of Polity* text is the test fixture for Latin detection." with "Latin detection is tested on hand-written mixed lines and on the four Old English fixtures, with the known `forms` keys of those fixtures in `tests/fixtures/latin/known_form_keys.txt`; the *Institutes of Polity* stays local."
- `CONTEXT.md`: confirm the ADR 0029 terms, "Latin run" and "settled token" (added during planning) match the shipped code.
- `THIRD_PARTY_NOTICES.md` and the `index.rst` licensing subsection: Wiktionary content via kaikki.org Wiktextract, CC BY-SA 4.0, used in the palatalization snapshot, word list and Latin form list.
- Changelog under Unreleased: Enhancements for the new palatalization pipeline and Latin runs; a breaking-change note that `mark-diacritics` now needs the database built with `--with-morphology`, and that `GPalatalizer`, `CPalatalizer` and the old list files are gone.

- [ ] **Step 1: Run the measurement once**

Run: `.venv/bin/python scripts/diacritic/palatalization_accuracy.py --output doc/source/overview/palatalization_accuracy.inc --misses 40`
Expected: a table for the three held-out texts and the tuning text, with Latin skipped 0 for Boethius and Beowulf. Do not change rules, lists or overrides after this run; if a figure looks wrong, report it instead.

- [ ] **Step 2: Write the pages and the spec updates listed above.**

- [ ] **Step 3: Build the docs**

Run: `rm -rf doc/build && make -C doc html 2>&1 | rg -i "warning|error" | rg -i "palataliz|mark_diacritics|index.rst|client.rst"`
Expected: no lines.

- [ ] **Step 4: Final checks**

Run: `.venv/bin/python -m pytest tests -q`
Expected: PASS
Run: `make napoleon-gate`; `graphify update .`
Expected: no new violations in files this plan touched.

- [ ] **Step 5: Commit**

```bash
git add doc/source/overview/palatalization.rst doc/source/overview/palatalization_accuracy.inc doc/source/overview/command_convert_mark_diacritics.rst doc/source/index.rst doc/source/api/client.rst THIRD_PARTY_NOTICES.md docs/adr/0029-palatalization-dots-mark-the-sound-outcome.md docs/adr/0030-latin-words-are-left-unmarked.md CONTEXT.md docs/superpowers/handoffs/2026-12-17-palatalization-prototype docs/superpowers/handoffs/2026-12-17-wright-wiktionary-forms.json docs/superpowers/plans/2026-12-17-palatalization-and-latin-runs.md
git commit -m "docs: document palatalization rules, Latin runs and accuracy"
```
