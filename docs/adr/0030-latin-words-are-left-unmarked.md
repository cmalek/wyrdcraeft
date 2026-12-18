---
status: proposed
---

# Latin words are left unmarked, and mark-diacritics needs the dictionary database

Some of the user's texts mix Latin into Old English. Wulfstan's *Institutes of Polity* opens "In nomine domini", quotes scripture in Latin, and lists virtues in Latin inside parentheses. `mark-diacritics` treats every word as Old English, so Latin words get palatalization dots (`iudiċii`). Macrons are rarely a problem, because few Latin words match a Bosworth-Toller key.

`mark-diacritics` now finds runs of Latin words and leaves them exactly as written: no macrons, no dots. To tell Latin from Old English it needs to know which words are Old English, and the best list of those is the dictionary database built with morphology.

## The database requirement

`mark-diacritics` needs the dictionary database built with `wyrdcraeft dictionary build --with-morphology`. At startup it fails, before reading the source, when the database file is missing or any of `bt_entries`, `bt_senses`, `bt_variants` or `forms` is empty. The message names the database path and that command. The check runs even with `--no-latin-detection`, so the command behaves the same way on every run.

The database is incomplete, and the detector is built for that:

- It was built from a flawed OCR of Bosworth-Toller that is still being cleaned up, so many lemmas are missing.
- Only some lemmas have morphology, although those give tens of millions of `forms` rows.
- Late Old English spelling varies, so many attested spellings are neither lemmas nor generated forms.

A word missing from the database is never treated as Latin for that reason alone. It must also be in the Latin form list, and it is skipped only next to other Latin words.

## Token classes

Each token falls into one class:

- Old English for certain: its letters include `þ`, `ð`, `æ` or `ƿ` (judged by base letter, so `ǣ` counts), or `ä` (an OCR spelling of `æ`), or the source already dots a `c` or `g`.
- Known Old English: found in the macron index or in `forms.form_key`, each folded the way it is keyed.
- Latin: not known Old English, and in the Latin form list.
- Neutral: anything else, and every one-letter token.

The Latin form list folds a word by lowercasing, stripping marks and reading `j` as `i` and `v` as `u`. It also holds each form with `ae` and `oe` read as `e`, and with `ti` before a vowel read as `ci`, so medieval spellings (`equitas`, `iudicii`) match.

## Finding Latin runs

A line is split into sentences at `.`, `;`, `:`, `!` or `?` followed by whitespace, and at `(` and `)`. Within each sentence:

1. A neutral token, or a known Old English token that is also in the Latin form list, becomes Latin when the nearest non-neutral tokens on both sides are Latin. A known Old English word that is not a Latin form stays Old English, even when the words on both sides are also Latin forms.
2. If the sentence has at least two Latin tokens and no token that is Old English for certain, every token in it becomes Latin.
3. A Latin token is skipped only if a neighboring token is also Latin. A single Latin word in an Old English sentence (`oratores`, `Amen`) is marked as usual.

Skipped tokens are written unchanged and are not reported as unknown words. The command prints how many tokens it skipped. `--no-latin-detection` turns detection off.

## The Latin form list

`wyrdcraeft/etc/diacritic/latin/latin_forms.txt.xz` holds the folded forms, one per line, from kaikki.org's Wiktextract extract of Wiktionary's Latin entries (headwords and inflected forms, with the same tags dropped as for the palatalization snapshot), plus the spelling variants above. It holds 1,117,359 forms in 1.7 MB. The packaged 2026-12-17 pin includes 5,465 non-letter kaikki forms (`&`, `'s`, hyphenated endings and similar) that the current builder's all-letter filter would drop. Runtime lookup of lexical tokens is unaffected. A later rebuild from the same extract would drop those entries and need a new pinned count. `mark-diacritics` reads the list into memory at startup, which takes about a second and 86 MB. A script regenerates it from a newer extract.

## Considered Options

- A `latin_forms` table in the dictionary database, queried per word. Cheaper in memory, but the database is built for an Old English dictionary, and Latin forms in it would mix concerns.
- A language detector (lingua). Its Latin scores for Old English and Latin words overlap, and it has no Old English model to compare against.
- Fuzzy matching of unknown words against the database. A looser fold only lowered Beowulf's share of unknown words from 11.2% to 9.9%.
- Skipping every word missing from the database. The database's gaps would turn into skipped Old English words.
- Marking Latin by hand in the source. Possible as a later addition, but it puts work on every text.

## Consequences

- On the Old English test fixtures (Beowulf, The Seafarer, Cædmon's Hymn and the preface to Alfred's Pastoral Care) nothing is skipped. Nothing is skipped either in the held-out texts Boethius on Fame and CLASP's Beowulf, which are read from a local directory and not committed (ADR 0029). On the *Institutes of Polity* all 128 skipped tokens are Latin, and in *Sermo Lupi ad Anglos* the 21 skipped tokens are its Latin title.
- The Latin words left unskipped are single words inside Old English sentences, mostly names. The palatalization rules of ADR 0029 would dot `Nicea`, `Cicero` and `Gildas`, so those are palatalization overrides.
- Startup takes about a second longer and holds 86 MB more.
- A fresh install cannot run `mark-diacritics` until the dictionary database is built with morphology. The `mark-diacritics` page, the palatalization page and the changelog say so.
- Wiktionary's text is licensed CC BY-SA 4.0. The Latin list and the documentation name Wiktionary and kaikki.org as the source and give the license.
- Latin detection is tested on hand-written mixed lines and on the four Old English fixtures, with the known `forms` keys of those fixtures in `tests/fixtures/latin/known_form_keys.txt`; the *Institutes of Polity* stays local.
- `CONTEXT.md` defines Latin run.
