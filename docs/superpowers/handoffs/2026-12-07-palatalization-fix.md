# Handoff: plan the g/c palatalization fix for mark-diacritics

You are picking up a planning session from another agent. The user moved to
Claude Code because they need to type diacritics. Your job: finish the
design interview, then write a superpowers implementation plan. Do not
implement anything yet.

## What to produce

1. Continue grilling the user on the open decisions below, one question at a
   time, each with your recommendation. Use the grilling and domain-modeling
   skills; keep the `CONTEXT.md` glossary current as terms settle.
2. Then write the plan with the superpowers writing-plans skill to
   `docs/superpowers/plans/2026-12-07-<name>.md`: header, Global Constraints,
   Review Focus, TDD tasks, self-review, then ask the user to pick an
   execution method (subagent-driven or native).
3. Prose style: humanizer rules (no em dashes, no decorative bold, plain
   statements).

## Repo rules you must follow

Read `Agents.md` first. In short: use `graphify query` before reading or
grepping code, make at least one `code-index` call, and use context7 or
package-registry-mcp only if an outside library matters. Business logic
lives in `wyrdcraeft.services`, models in `wyrdcraeft.models`, CLI in
`wyrdcraeft.cli`. Methods stay at or under 60 lines. Docstrings follow the
Napoleon contract in `Agents.md`. Every plan task that touches Python must
end with `ruff`, `.venv/bin/mypy`, and `make napoleon-gate` on the touched
files, and the plan ends with `graphify update .`.

## The goal

The user wants the palatalization limitations of `wyrdcraeft mark-diacritics`
fixed in code, with rules based on the linguistics wiki, not on guesses.
Correct outputs the user named: `ċiriċ` (both c dotted), `eormliċ` (final c
dotted), `heahcyning` (c plain).

## Where things are

Code, all in `wyrdcraeft/services/markup.py`:

- `GPalatalizer` (about lines 1050–1170), `_possible_pre_iumlaut_sources`
  (about 1172), `CPalatalizer` (about 1201–1420).
- Helpers `_fold`, `_load_folded_word_list`, `_graft_dots` (about 179–250);
  constants `DEFAULT_G_FRONTAL_PATH`, `DASH_CHARS`, `DASH_SPLIT_RE`,
  `CLUSTER_RE`, `DOT_ABOVE` (about 41–70).
- `DiacriticRestorer._restore_line` (about 1488–1535) runs
  `self.c_palatalizer.palatalize(self.g_palatalizer.palatalize(macroned))`
  on every token after the macron step.
- `OESyllableBreaker` in `wyrdcraeft/services/syllable.py` is unused and
  has known bugs; its model is `Syllable` in `wyrdcraeft/models/syllable.py`;
  current behavior is pinned in `tests/test_syllable.py`.

Data, under `wyrdcraeft/etc/diacritic/`:

- `c_palatalization_force_palatalize.txt`: hwelc, hwilc, swelc, swilc,
  swylc, ǣlc, þylc (dots only a final c, not after s).
- `c_palatalization_force_non_palatalize.txt`: cyning, cemban, cynn, cyme,
  cyll, cyst, cynd (suppresses every c in the segment).
- `g/frontal.txt`: about 66 words whose initial g stays plain; macrons count
  when matching. Includes gēar, gēara, gēong, gēongra, gēard, gēat, gylden,
  gylt, gyrdan, gēs, gigant, Gildas, genesis.
- `ENDING_G_EXCEPTIONS = ["plǣg", "sweg", "tǣghrēg"]` is in code.

Tests: `tests/test_markup.py` (palatalizer tests around lines 69–143,
341–370, 546–595).

Docs: `doc/source/overview/command_convert_mark_diacritics.rst` has a
"Palatalization rules" section with "The g rules", "The c rules", and
"Known limitations". `CONTEXT.md` has glossary entries for sc exception,
frontal g exception, ending g exception, forced-velar c word, forced-palatal
c word. ADR `docs/adr/0015-mark-diacritics-is-additive-transfer.md` says
marking only adds marks; keep that.

## Current rules (what the code does today)

All dots are U+0307 added with `_graft_dots`; case is kept; each
dash-separated segment is handled on its own; g runs before c.

g:

- A segment-initial g before a front vowel gets a dot unless the segment is
  in `g/frontal.txt`.
- A non-initial g gets a dot when the letter before it is a front vowel and
  the letter after it is not a back vowel. A final g in
  `ENDING_G_EXCEPTIONS` stays plain.

c, in order: sc exception; c before i or ī anywhere; segment-initial c
before a front vowel unless the next letter is y, ȳ, æ, or ǣ; c after i, ī,
in, or īn unless a back vowel follows; forced-velar words suppress every c;
forced-palatal words dot a final c not after s.

Front vowels: i ī e ē æ ǣ y ȳ. Back vowels: a ā o ō u ū.

## What the wiki says

The vault is `~/src/personal/cmalek-linguistics` (the llmwiki MCP server may
be down; read files directly). Read:

- `concepts/old-english-c-palatalization.md`
- `concepts/old-english-g-palatalization.md`
- `synthesis/Research: Old English C-Palatalization.md` (lines 160–164 hold
  a transcription of Wright §§310–311; the user will give you a corrected
  version, see below)
- `synthesis/Research: Old English G-Palatalization.md`
- `references/hogg-1992-palatalization.md`,
  `sources/wright-1914-c-palatalization.md`

Summary of the rules:

- c: an initial c before an inherited front vowel is palatal; a vowel that
  became front later through i-mutation does not count (`cynn`, `cēpan`).
  Medially the trigger is an earlier i or j, often since lost (`sēċan`,
  `þeċċan`, `þenċan`); e or æ alone does not trigger (`æcer`, `sprecan`).
  Final c after i or ī is palatal (`iċ`, `dīċ`, `līċ`, `piċ`); `bæc` and
  `blæc` are velar. Weak class II `-ian` verbs are velar (`macian`,
  `lōcian`, `prician`, `liccian`, `þancian`). Forms in one paradigm differ
  (`dīċ`/`dicas`, `sēċan`/`sēcþ`), so records must be per form. Look at each
  c on its own (`cyċene`, `cryċċ`). y is not uniform (`ċȳse` and `ċyriċe`
  palatal; `cynn` and `cyssan` velar).
- g (Hogg §§7.15–17): a fricative g palatalizes before any front vowel; a
  stop g (after n, or doubled), except at the start of a word, only before
  i or j. Velar before a back vowel (`dagas`, `wegas`, `dagung`). Velar next
  to a consonant except from -gj- (`senġan`, `menġan`, `lenġ`). `ġeong`,
  `ġeoc`, `ġeard`, `ġēar`, and the ġe- prefix are palatal. Velar list:
  `gēs`, `gylden`, `gyldan`, `gyrdan`, `gyrdel`, `gylt`, `galan`, `frogga`,
  `fealgian`, `swīgian`, `singan`, `sangere`. Words with unstressed e such
  as `āgen` and `folgere` are uncertain.

## How the current code scores against the wiki lists

c: 70 of 106 correct. Failures:

- Palatal forms left plain: bēċ, lǣċe, smiēċ, benċ, birċe, tæċe, myċel,
  sēċan, tǣċan, þenċan, drenċan, þynċan, stenċ, ċȳse, bryċe.
- Doubled cc wrong: weċċan, cryċċ, streċċan, styċċe, þeċċan, feċċan get no
  dots; fliċċe and wiċċe get only the first c.
- ċyriċe misses its initial dot; cyċene misses its medial dot.
- Wrongly dotted: cēlan, cēne, cennan, cēpan, cempa, sticca, and the `-ian`
  verbs macian, liccian, lōcian, prician, þancian.

g: 30 of 39 correct by the wiki's spellings. Failures: gēar left plain
(protected by `g/frontal.txt`); byrġ, senġan, menġan, lenġ missed; gyldan,
gyrdel, swīgian wrongly dotted. bryċġ also counted as a failure, but the
user's cg decision below makes plain `brycg` correct.

The docs page is wrong in one place: it lists `engel` as a limitation. By
Hogg's rule the g after n is a stop and the e is from i-mutation, so plain
`engel` is correct. Remove it. The page also does not mention the `-ian`
bug; that goes away with the fix.

## Decisions already made

1. Approach: fix the rules where the wiki gives a spelling cue, and cover
   the rest with a word list. The Wright §§310–311 inventories plus the
   wiki tables become a regression test that pins the scoreboard.
2. Wright source: the user will supply corrected Wright §310 and §311 text.
   Ask for it when you reach the fixture task; do not copy the vault's OCR
   transcription. The fixture file must record its source (Wright and
   Wright, Old English Grammar, 2nd ed., 1914, §§310–311, pp. 152–155,
   corrected by the user).
3. One dotted-form word list replaces all four current lists (the two c
   lists, `g/frontal.txt`, `ENDING_G_EXCEPTIONS`). Each entry is a form
   written exactly as it should come out: `sēċan`, `ċyriċe` with dots;
   `cyning`, `gēs`, `macian` without. A matching token takes its c and g
   dots from the entry, and the rules do not run on it. Entries are single
   forms, not lemmas: `sēċan` does not cover `sēcþ`. The glossary entries
   for frontal g exception, ending g exception, forced-velar c word, and
   forced-palatal c word should be replaced by one term for this list.
4. Matching a token to an entry: lowercase, read ð as þ, ignore c/g dots,
   one dash-separated segment at a time. Try with macrons first; if nothing
   matches, try without macrons, and use that match only if every entry
   with that bare spelling has the same c/g dots.
5. cg is a digraph for one always-palatal sound (the user writes it ǰ). It
   is never dotted, like sc. Add a cg exception beside the sc exception so
   neither letter of cg gets a dot (today `licgan` would come out
   `liċgan`; test that). Add "cg exception" to `CONTEXT.md`. The wiki's
   `bryċġ` spelling is the wiki's choice; do not edit the vault unless the
   user asks.

## Open decisions, in the order to ask them

1. Weak class II verbs. Proposed rule: a non-initial c or g followed by i
   plus another vowel takes no dot from that i. This covers -ian, -ie,
   -iaþ, -iende, and leaves initial `ċierran`, `ċīese`, `ċiōsan` alone.
   Alternatives: only a c or g directly before final -ian; or no rule, list
   every verb form. The user had not answered when the session moved.
2. Initial c before a plain e or ē. In West Saxon the palatal cases turned
   into ċie- and ċea- by palatal diphthongization, so a surviving ce- or cē-
   is usually from i-mutation and velar (`cēne`, `cēpan`, `cennan`,
   `cempa`, `cemban`, `cēlan`). Making that the default fixes six failures
   without word-list entries, but it is a West Saxon assumption; ask about
   the dialect of the user's texts.
3. Doubled cc as one unit (both letters dotted or neither, decided by the
   surrounding letters). Ask whether the user writes ċċ.
4. Vowel classes by base letter, so acute, circumflex, or other accented
   vowels are recognized (macron-only today).
5. Word-part boundaries. The user earlier chose "fix OESyllableBreaker and
   use it anyway", because Bosworth-Toller hyphens are inconsistent. The
   wiki shows the g criterion is the start of a word part (the ġe- prefix
   in `unġelīc`, the second element in `middanġeard`), not syllables.
   Settle what the syllable breaker contributes (perhaps only its forced
   prefix and suffix boundaries), which prefixes count, and whether the
   breaker fix is in scope. Show the user concrete examples; they asked for
   examples when terms like "element start" came up.
6. Seeding the word list: which entries come from the current four lists,
   which come from the wiki tables and Wright, and resolving conflicts
   (`g/frontal.txt` keeps gēar, gēong, gēard plain; the wiki says ġēar,
   ġeong, ġeard). Words with no surface cue (the medial c list above, ċȳse,
   ċyriċe, senġan, menġan, lenġ, byrġ) need entries.
7. Whether to report uncertain tokens (the wiki suggests a third
   "unresolved" state). Probably out of scope; ask.
8. Whether this needs a new ADR (rules plus a dotted-form list replacing
   the four lists is a real design change), and the doc and `CONTEXT.md`
   updates: rewrite "The g rules", "The c rules", and "Known limitations"
   to match the new code, and remove `engel`.

## Notes on the user

They know Old English well and will correct you. When unsure about a
linguistic rule, check the wiki and cite it. One question per turn, with a
recommendation.
