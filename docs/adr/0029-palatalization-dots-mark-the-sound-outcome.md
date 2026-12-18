---
status: proposed
---

# Palatalization dots mark the sound outcome

`mark-diacritics` adds a dot to `c` and `g` (`ċ`, `ġ`) after the macron step. The rules it used were guesses: they dotted `cēne`, `cempa`, `macian`, `stiċca` and `liċgan`, missed `sēċan`, `benċ`, `forġiefan` and `unġelīc`, and kept four exception lists that disagreed with each other and with the grammars (`g/frontal.txt` kept `gēar`, `ġeong` and `ġeard` plain). This ADR replaces the rules and the lists. ADR 0015 still holds: the palatalizers only add a dot, never remove one, and keep the source's case and letters.

## What a dot means

A dot marks the sound the letter ended up with in Old English as the grammars describe it, not where a given edition puts dots. Sources disagree about many words, so they are ranked:

1. Wiktionary's Old English forms (headwords, inflected forms and alternative spellings), taken only from entries that dot at least one letter, apart from their dots on `sċ` and `ċġ`.
2. Wright and Wright, *Old English Grammar*, §§309–324.
3. The other grammars (Marsden, Mitchell and Robinson, Hasenfratz and Jambeck, Campbell).
4. A Modern English descendant (`bæc` gives "back"), except where Norse influence restored a hard sound (`ġæst` gives "guest").

Wiktionary comes first because it is the only source large enough to check the rules against. Where it has a word both ways, Wright decides through an override: Wiktionary has both `cēne` and `ċēne`, and both `bæc` and `bæċ`, and Wright §310 puts both words, and `sticca`, among the hard `c` words.

An entry with no dots anywhere makes no claim: its plain letters may only mean nobody dotted the page (Wiktionary has plain `ċēapum`, `piċ` and `ċin` on such pages). The rules decide those words.

The rules assume West Saxon, the dialect of most of the user's texts. In West Saxon a front vowel after a palatal `g` or `c` became a diphthong (`ġiefan`, `ġeat`, `ċeaster`), so a stressed `ge`, `gæ`, `ce` or `cæ` that is still written that way usually comes from i-mutation and is hard (`gēs`, `gǣten`, `cēne`).

Two spellings are never dotted, as a writing convention rather than a claim about sound: `sc` (the sc exception) and `cg` (the cg exception). Readers already take `cg` as the "dge" of "edge", and dotted `cg` does not appear in the editions the user reads.

## Order of work

For each dash-separated segment of a token:

1. If the segment matches a palatalization override, its `c` and `g` dots come from the override.
2. Otherwise, if it matches a palatalization word list entry, its dots come from the entry.
3. Otherwise, if it splits into compound elements, the first element's dots come from the word list or the rules and the final element's from the Wiktionary snapshot.
4. Otherwise the segment is split into word parts and the rules run on each part.

Every step only adds dots. A `c` or `g` that already carries a mark in the source is left as it is: a `ċ` or `ġ` stays, and so does an edition's own mark such as CLASP's `ĝ` for the back fricative. No entry or override contains `sċ` or `ċġ`, and the sc and cg exceptions apply across a compound boundary too.

Matching lowercases, reads `ð` as `þ` and `ę` as `e`, ignores `c` and `g` dots, and treats an acute or circumflex as a macron. A token is settled when the macron step found it in the index and wrote one form: not unknown, not unaligned, and not an unresolved ambiguity (`not is_unknown`, `index_form is None`, and `ambiguity is None` or `ambiguity.applied_form is not None`). A segment with macrons, or of a settled token, matches an override and then the word list exactly. Only a segment without macrons of an unsettled token uses bare matching, and then the agreement check runs over every snapshot form and override with that bare spelling, so unsettled `gæst` (both `gǣst` and `ġæst` are listed) falls to the rules. Measured on the snapshot: every form of a settled token comes out as the snapshot has it except `ċēne` and `bæċ`, which overrides change on purpose (52,958 of 52,960). Macronless copies of the snapshot forms whose spelling is unanimous come out 100% right (51,998), against 97.70% under the earlier rule that checked agreement only among word-list entries.

## Word parts

A word part is a known prefix or the rest of the word after its prefixes. `WordPartSplitter` holds the prefixes: `ā`, `æf`, `æt`, `and`, `be`, `bī`, `ed`, `for`, `fore`, `ġe`, `ġeond`, `in`, `mid`, `mis`, `of`, `ofer`, `on`, `or`, `oþ`, `sam`, `tō`, `þurh`, `un`, `under`, `ūp`, `ūt`, `ūþ`, `wan`, `wiþ`, `ymb`.

- Prefixes stack (`un|ġe|līc`), and the longest prefix that fits is tried first (`fore` before `for`).
- A prefix written without a macron matches with or without one; a prefix written with a macron (`ā`, `bī`, `tō`, `ūp`, `ūt`, `ūþ`) matches only a macron, so unmarked `a` and `to` are never split off.
- A prefix is split off only if what follows starts with a vowel, a single consonant and a vowel, or a legal onset and a vowel. The legal onsets are `WordPartSplitter.PREFIX_ONSETS`: `bl`, `br`, `cl`, `cn`, `cr`, `cw`, `dr`, `dw`, `fl`, `fr`, `gl`, `gn`, `gr`, `hl`, `hn`, `hr`, `hw`, `pl`, `pr`, `sc`, `scr`, `sl`, `sm`, `sn`, `sp`, `spr`, `st`, `str`, `sw`, `tr`, `tw`, `wl`, `wr`, `þr` and `þw`.
- Wrong prefix splits (`āġen` read as `ā|ġen`, `ætgædere` as `æt|ġædere`, `ġeġnum` as `ġe|gnum`) are left to the word list.

## Compound elements

A compound split is tried only when no override or word list entry matches the segment. Split points are tried from the left, and the first that fits is used:

- The first element has at least 2 letters, and its bare spelling is a known word: a key in the macron index or any Wiktionary Old English form.
- The final element has at least 5 letters and matches a snapshot form by exact key: the same letters and vowel lengths. A macronless final element therefore matches only a macronless snapshot spelling, and does not take snapshot dots through the bare matching an unsettled word-list lookup would use. It may not start with `lic` or `līc` (the `-līċ` suffix is the rules' job) and may not be `cenne` or `cende`, which would split `þenċende` and `sēċende` wrongly.
- The first element takes its dots from the word list or, failing that, from the rules. The final element takes the snapshot form's dots.

Examples: `middan|ġeard`, `bēo|ċeorl`, `ūht|ċearu`, `siġe|hrēþiġum`. A segment never splits against itself, so a snapshot form is not measured against its own entry.

## Vowel classes

Vowels are classified by base letter: an acute, circumflex, grave or macron is ignored, and `ę` counts as `e`. Length matters only where a rule says so.

- Front: `e`, `i`, `y`, `æ`.
- Back: `a`, `o`, `u`.

A diphthong is judged by the letter on the side being checked: `ea`, `eo`, `ie`, `io` after a `c` or `g` start with a front letter, and `ēa`, `ēo` before a `c` or `g` end with a back letter, so `ēage` and `bēag` stay plain.

## The g rules

A doubled `gg` is one unit: both letters get a dot or neither does, decided by the letters around the pair. The first rule that applies decides.

1. A `g` after `c` stays plain (cg exception).
2. A `g` at the start of a word part gets a dot before `i` (including `ie`, `io`), before `ea` or `eo`, and before `y`: `ġiefan`, `ġeard`, `ġeong`, `ġyldan`, `ġyft`. Before `e`, `ē`, `æ` or `ǣ` otherwise it gets a dot only when the word part is the prefix `ġe` or the whole word is `ġe` or `ġē`; `gēs`, `gǣten`, `gærsum` stay plain. Before back vowels and consonants it stays plain: `gōd`, `glæd`.
3. A `g` after `n` gets a dot when the letter before the `n` is a short `e` and a front vowel follows or the word ends, unless `i` plus another vowel follows: `strenġ`, `enġel`. Otherwise it stays plain: `singan`, `þing`, `cyning`, `cyng`, and the past tense `fēng`.
4. A `g` that follows a consonant other than `n`, `c`, `g`, `l` or `r`, and is followed by `e` and then a consonant, gets a dot. This is the `ġe` inside a compound: `mōdġeþanc`, `gūþġewǣde`.
5. A `g` after a front vowel in the same word part, or after `l` or `r` that follows a front vowel in the same word part, gets a dot unless a back vowel follows or `i` plus another vowel follows: `dæġ`, `hāliġ`, `weġ`, `dæġes`, `stīġ`, `stiġen`, `līġes`, `byrġe`, `fylġe`, `herġe`; but `dagas`, `swīgian`, `stīgan`, `belgan`. `byrġan` and `fylġan`, where the `g` comes from `gj`, are in the word list.
6. Any other `g` stays plain: `mearg`, `plōg`, `dogga`.

## The c rules

A doubled `cc` is one unit, as for `gg`. The first rule that applies decides.

1. A `c` after `s` (sc exception) or before `g` (cg exception) stays plain: `fisc`, `licgan`, `wicg`.
2. A `c` at the start of a word part gets a dot before `i` (including `ie`, `io`) and before `ea` or `eo`: `ċild`, `ċīese`, `ċierran`, `ċeaster`, `ċēap`, `be|ċeorfan`. It stays plain before any other `e` or `ē`, before `y`, `æ`, back vowels and consonants: `cēne`, `cempa`, `cyning`, `cwic`.
3. A `c` after `n` gets a dot when the letter before the `n` is `e` or `y` and a front vowel follows or the word ends, unless `i` plus another vowel follows: `benċ`, `benċe`, `drynċ`. Otherwise it stays plain: `drincan`, `þanc`, `swincen`. `þenċan` is in the word list.
4. A `c` before a consonant stays plain: `hwylcne`, `rīcne`, `līcnes`, `rīcsian`.
5. A `c` before `i` plus another vowel, or before `i`, `g` and a vowel, stays plain: `macian`, `lōcian`, `wīciġe`.
6. A single `c` after `li` or `lī` gets a dot: `līċ`, `ġelīċe`, `eġeslīċan`, `orsorglīċo`.
7. A `c` after a front vowel in the same word part, or after `l` or `r` that follows a front vowel in the same word part:
   - gets a dot when a front vowel follows: `rīċe`, `sēċe`, `tǣċe`, `myċel`, `bryċe`, `wyrċe`, `ċiriċe`;
   - as a doubled `cc` after a front vowel, gets a dot before any vowel: `wiċċe`, `reċċan`, `wiċċan`;
   - at the end of a word, gets a dot only after a long vowel: `dīċ`, `ǣlċ`; after a short one it stays plain: `blæc`, `mec`, `cwic`;
   - before a back vowel, stays plain: `sprecan`, `wicu`.

   `sēċan` and `swelċ` are in the word list, `sprecen` and `ġebrecen` are in it as plain forms, and `iċ`, `bæc` and `sticca` are overrides.
8. Any other `c` stays plain: `folc`, `weorc`.

## The palatalization word list

`wyrdcraeft/etc/diacritic/palatalization/word_list.txt` replaces `g/frontal.txt`, `GPalatalizer.ENDING_G_EXCEPTIONS` and the two `c` lists. A script generates it; nobody edits it by hand.

- The input is a snapshot of Wiktionary's Old English forms that contain `c` or `g`, taken from kaikki.org's Wiktextract extract. Forms tagged as table headers, templates, classes or romanizations are dropped. Only entries that dot at least one letter are used. A spelling whose entries disagree on dots is dropped. Dots on `sċ` and `ċġ` are removed.
- The snapshot is kept in the repository (`palatalization/wiktionary_forms.txt` and `palatalization/wiktionary_known_words.txt`) with its download date, so the list can be rebuilt offline. The second file carries the bare spellings of every Wiktionary Old English form, which the compound split uses as known words.
- The list holds every snapshot form that the compound split and the rules together get wrong, written exactly as it should come out. Entries are single forms, not lemmas: `sēċan` does not cover `sēcþ`.
- A test rebuilds the list from the snapshot and the current rules and fails if it differs from the file, so a rule change always comes with a regenerated list.

The snapshot has 53,399 spellings with `c` or `g`; 439 whose entries disagree are dropped (`iċ`, `hring`, `þing` and `sige` among them), leaving 52,960 forms. With these rules the list has 5,352 entries.

## The palatalization overrides

`wyrdcraeft/etc/diacritic/palatalization/overrides.txt` is hand-edited. Each entry is a form written as it should come out, with a comment naming its source. Overrides win over both the word list and the rules. The first entries are:

- `gǣst`, against `ġæst`.
- `iċ`, whose Wiktionary entries disagree.
- `cēne` and `bæc`, which Wiktionary has both ways, and `sticca`, `æcer` and `hnecca`, which the rules get wrong; Wright §310 classes all five as hard.
- The names `Nicea`, `Cicero` and `Gildas`, which the rules would dot.
- Readings the user settled while correcting the *Institutes of Polity* (`ċyriċ-` compounds, `ætgædere`, `ǣlċere`, `eġleslīċan`, `dyrnlīċan`, `areċċan`, `woruldġestrēona`).

`Cicero` and `Gildas` were found while scoring the held-out texts, so the held-out figures below were measured without them.

## Considered Options

- Follow editorial dotting. The paper *An account of Old English palatalization based on secondary and tertiary sources* compiles dotted forms from editions and glossaries. Its lists dot `cyninġ`, `þinġ`, `fealġian`, `bysġian` and `onbæċ`, and contradict its own opening section. It is used as a source of candidate words only.
- Dot Campbell's first stage. Campbell separates palatalization from later assibilation, so some editions dot words whose sound never became soft (`reċed` as [kʲ]). Rejected with editorial dotting.
- Anglian default for `ce-`. The user's texts are mostly West Saxon. Dotting a word-initial `c` before `e` would gain 52 snapshot forms, but the grammars agree `cēne` and `cempa` are hard. Anglian and loan spellings that Wiktionary dots (`ċerran`, `ċēse`, `ċester`) reach the word list instead.
- A hand-edited word list of rule mistakes. The earlier draft of this ADR. It could only hold the cases someone happened to find, while Wiktionary already dots tens of thousands of forms.
- Every Wiktionary form in the list, right or wrong by the rules. Simpler and never stale, but the list would stop meaning "words the rules get wrong", and its size would no longer show how good the rules are.
- Entries with no dots anywhere as a source. A sample of the 954 forms where the rules disagree with such pages split about evenly between missing dots (`ċēapum`, `piċ`, Wulfrīċ) and real hard words (`tiger`, `tigele`, `tōbræc`).
- Ignore Wiktionary's inflection-table dots before a back vowel. Wiktionary's tables keep a stem's dot before `a`, `o` or `u` (`maniġum`, `frēolīċu`), and the held-out editors write many of those plain. Dropping such table forms made all three held-out texts slightly worse (Boethius 93.3% to 92.9%, Sermo Lupi 94.0% to 93.3%, Beowulf 93.6% to 93.3%), because the same tables also carry correct dots before back vowels (`sēċan`, `reċċan`, `denġan`).
- Leave compounds to the word list. The earlier draft. The compound split raises the snapshot score from 85.93% to 89.89% and shrinks the list from 7,462 to 5,352 entries. A 4-letter minimum for the final element scores about the same (89.96%) but makes 1,388 more splits, each a chance of a wrong split on words outside the snapshot; a 6-letter minimum drops to 88.99%.
- Keep long vowels from dotting a `g` (`stīgen`). Wiktionary dots `stiġen` and `līġes`; dropping the exception gains 906 snapshot forms.
- Let a long `ē` before `n` dot a `g`. It dots the past tenses `fēng`, `onfēng` and `hēng`, which are hard; requiring a short `e` gains a little on the snapshot (85.91% to 85.93%) and loses nothing.
- Dot a `c` at the end of a word after a short front vowel. Wiktionary leaves it plain in nearly every case (`æc`, `blæc`, `mec`, `cwic`); the variant gains only 6 forms.
- A strict prefix length, where an unmarked `a` or `to` never matches a long prefix and a short prefix needs an exact match. It loses 48 snapshot forms.
- Leave `c` before a back vowel plain after `li`. Both held-out sources write it plain (`-lican` in Boethius, `-licu` and `-licost` in Beowulf), but Wiktionary dots it, and the variant loses 1,461 snapshot forms.
- Fix syllabification and use syllables. Syllables cannot tell a word-part start from a medial position (`hā-li-ġe` and `fu-ge-las` split alike). Only the prefix boundaries are used. `OESyllableBreaker` was unused and has been deleted.
- Lemma entries with generated paradigms. Would cover `sēcþ` from `sēċan`, but needs a morphology step the palatalizers do not have. The snapshot already holds Wiktionary's inflected forms.
- Report unresolved tokens. The macron step's ambiguity report already lists most of them.
- Dot `cg`. Wiktionary does; the user has not seen it in editions.

## Consequences

- The rules alone get 85.93% of the snapshot forms right, and 89.89% with the compound split, against 79.98% for the earlier draft's rules.
- Three texts with editors' dots were held out of the tuning and scored once on 2026-12-17, with an earlier 7,462-entry word list built against the rules alone, and before the short-`e` change and the name overrides:

  | Text | Source | c/g words | Rules alone | Full pipeline |
  |---|---|---|---|---|
  | Boethius on Fame | Peter S. Baker, *Old English Aerobics* | 520 | 85.2% | 93.3% |
  | Sermo Lupi ad Anglos | Peter S. Baker, *Old English Aerobics* | 519 | 89.2% | 94.0% |
  | Beowulf | CLASP, University of Oxford, poem A.4.1 | 5,352 | 87.5% | 93.6% |

  Most remaining differences are editor conventions or disputed words rather than rule errors: the editors' plain `c` and `g` before back-vowel endings where Wiktionary dots the stem, CLASP's dotted `-ng` after `i` and CLASP's dotted `c` after `n`, and CLASP's dotted initial `g` before a long `o` or before `o` plus a nasal. The final figures, with dot precision and recall for `c` and `g` and the error categories, are in the documentation's accuracy report.
- None of these texts is committed, because no license allows it. The accuracy script reads them from a local directory, by default `data/sources/.exclude`, which git ignores, and the documentation cites each source with its retrieval date. The same goes for the user's corrected *Institutes of Polity* passage (from Andrew Rabin's edition, Dumbarton Oaks Medieval Library 66, 2020), which is listed apart as a tuning text: 92.4% with the rules alone and 92.7% through the earlier word list.
- CLASP's Beowulf needs normalizing before scoring: `ĝ` and subscript vowels become plain letters. `sċ` and `ċġ` count as plain in every text.
- Tests report the rules' own score on the snapshot separately from the score with the compound split, since the word list hides both.
- A test fixture holds the 258 words Wright classifies in §§309–324. The expected form is the snapshot's rendered form when the snapshot has the word's key and the Wiktionary heads with that bare spelling do not carry two dot patterns; otherwise it is Wright's class, with every `c`/`g` dotted when the section is palatal and none when it is guttural, and with sc/cg cleared. `gealga` is expected as `ġealga`, and the fixture word is Wright's `bīegan` (the handoff key was macronless `biegan`). Every fixture word passes, through the rules, the compound split, the word list or an override.
- Words outside Wiktionary that the rules get wrong need an override. Unsettled macronless `gæst` disagrees across `gǣst` and `ġæst`, so it falls to the rules and stays `gæst`.
- Regenerating the snapshot from a newer Wiktionary extract changes the list; the diff shows exactly which words moved.
- Wiktionary's text is licensed CC BY-SA 4.0. The snapshot, the word list and the documentation name Wiktionary and kaikki.org as the source and give the license.
- A documentation page lists every rule, describes how the word list and the compound split work, lists the overrides, reports accuracy on the held-out texts, and gives the bibliography. It records that Wiktionary was used on 2026-12-17 to spot-check words.
- `CONTEXT.md` defines palatalization dot, word part, compound split, cg exception, palatalization word list and palatalization override, and drops the four old list terms.
