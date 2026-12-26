# Graph Report - wyrdcraeft  (2026-12-18)

## Corpus Check
- 458 files · ~5,627,380 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 30 file(s) not represented in the graph (top: .gz 10, (none) 6, .tcss 2)

## Summary
- 7245 nodes · 17915 edges · 328 communities (230 shown, 98 thin omitted)
- Extraction: 84% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 2762 edges (avg confidence: 0.92)
- Token cost: 0 input · 812,551 output

## Graph Freshness
- Built from commit: `c6ccf753`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- MorphologyGenerationFacade
- ensure_parts_of_speech
- Word
- BTVariantImporter
- test_generation_branches.py
- test_build_pipeline.py
- diacritic.py
- Spelling
- MorphologyCatalogLoader
- noun.py
- test_browse_tui.py
- snapshot_io.py
- sys
- palatalization_accuracy.py
- GenerationRunState
- GeneratorSession
- BTLineParser
- _open_entry
- VerbFormGenerator
- cli/dictionary.py
- 20260706_01_parts_of_speech_and_dictionary_pos.py
- DictionaryCorpusSampler
- etymology_display.py
- line_parser.py
- BTSqliteSink
- DiacriticTransfer
- test_latin_detection.py
- cli
- FormsTableLookup
- test_markup.py
- check_napoleon_gate.py
- adj_forms.py
- PHONOLOGY
- BTEditorialMerger
- test_definition_line_cache.py
- .normalize
- Settings
- DatabaseStartupRuntime
- Handoff: plan the g/c palatalization fix for mark-diacritics
- BTSenseSegmenter
- browse_tui.py
- browse_tui.py
- ParadigmClassMapper
- 2026-07-03-lexicon-slice1-session-state.md
- Orchestration Guide
- SpellingKey
- DictionaryBrowseQueryService
- `GPalatalizer` Reads `g/frontal.txt` Implementation Plan
- StrongVerbGenerator
- test_dictionary_cleanup.py
- CONTEXT.md
- test_schema.py
- Morphology Generation Class Refactor Implementation Plan
- Lexicon Architecture Docs Design
- test_cli_dictionary.py
- cli.py
- TEIExporter
- models/dictionary.py
- _WeakPainsg1DerivationContext
- SenseMetadataClassifier
- EntryColumn
- _WeakPrincipalPartContext
- DictionaryBrowseApp
- _WeakInfDerivationContext
- PalatalizationRules
- definition_line.py
- TEISourceLoader
- pytest
- Lesson 0006: BT Entry Structuring From Witnesses
- forms.py
- diacritics.py
- File map
- requirements.txt
- wyrdcraeft
- .same_marks
- BTAttestationStripper
- Palatalizer
- dictionary.md
- LemmaMorphClassAssigner
- BT V2 Parser And Schema Migration
- sqlite3
- DictionaryBuildPipeline
- unicodedata
- Orchestration Guide
- unicodedata
- Word
- rules_v2.py
- BTQueryService
- test_form_fk_resolver.py
- build_paradigm_sidebar
- test_cli_diacritic.py
- morphology.md
- create_engine
- Orchestration Guide
- WiktionarySnapshotFiles
- RawBlock
- palatalization/snapshot.py
- 0002-canonical-morphology-db-uses-startup-alembic-migrations.md
- BTEditorialMerger
- Lesson 0001: Sound Change and Reconstruction
- format_wright_audit_text
- WrightAuditService
- Reference: Sound Terms for Historical Linguistics
- BT Dictionary Parser Rebuild Implementation Plan
- StandardElements
- test_build_runner_paths.py
- Morph Class Browse And Audit Design
- Task 9: Delete the wrapper chain (`verb_engine.py`, `generate_vbforms()`), clean up thin wrappers, wire the facade
- .from_text
- BTSourceHeadwordCleaner
- default_bt_abbreviations_path
- test_palatalizer.py
- MorphologyGenerateProgressCoordinator
- Lexicon Browser BT V2 Adaptation Skeleton
- ._run_migration_attempt
- Phase A — Unified Dictionary Build
- test_paths.py
- _seed_catalog_assignment
- wyrdcraeft dictionary build
- tests/conftest.py
- Wyrdcraeft Canonical DB Migration Implementation Plan
- Orchestration: Wyrdcraeft Canonical DB Migration
- TEISourceLoader
- Installation
- 0007-ocr-pipeline-moves-to-bochord.md
- split_prose_and_verse_runs
- Lesson 0002: Recognizing Old English Dialects in Writing
- Diacritic Marking
- test_variant_importer.py
- WrightSectionTextScreen
- test_db_backup.py
- sound_dispatch_flow.py
- EntryDetails
- Reference: Reconstruction Glossary
- Paradigm dispatch tables
- Standard JSON Representation for Old English Texts
- run_dictionary_browse
- Historical Linguistics for Old English Study Resources
- test_forms_entry_relinker.py
- Execution order
- test_normalized_title_join.py
- .classify
- TestCLIGlobalOptions
- test_cli_commands.py
- ._collect_patterns
- Morphology Wright catalog — Phase 1 session (2026-07-04)
- Phase B — Forms Foreign Keys (Legacy Strings Remain)
- Review Focus
- Documentation Index
- paradigm_sidebar.py
- Dictionary browse shows an entry as one sectioned column
- marked_by_label
- Contributor Covenant 3.0
- Wright nouns morphology fixture
- Phase 4 — Legacy Wright audit command
- test_editorial_op_modules.py
- test_create_app_closes_service_when_unready
- Path
- Canonical wyrdcraeft.sqlite3
- seeded_lexicon_db
- AGENTS.md
- Mission: Machine Assistance For Old English Work
- Dictionary Context
- Phase D — Drop Legacy Form String Columns
- Phase 1 — Reference Catalog Tables
- Phase 3 — Browse Wright § text pane
- Global Constraints
- Slice 2: Normalized Title Join Index ⏳ NEXT
- Old English grammar course notes
- Session: Morphology Wright Catalog — Phase 2 complete
- format_sense_display_label
- DictionaryBuildStage
- SenseTreeNormalizer
- wyrdcraeft
- Variant Import Dry Run
- models/dictionary.py
- Morphology generation flow (concept)
- Phase 2 — Wright § Text Ingest Report
- test_db_legacy_reset.py
- Diacritic Context
- typing
- WordPartSplitter
- _normalize_query
- Slice 1: Lexicon Rebuild → SQLAlchemy Core ✅
- The Old English corpus is a canonical Obsidian vault
- Definition lines join senses with semicolons
- README
- Lexicon Build Monitor Implementation Plan
- sys
- Phase 2 — Wright § text ingest
- ConfigurationError
- test_wright_section_text.py
- test_cli_convert.py
- Morph Class Browse Surfacing + Wright Audit — Implementation Plan
- _format_row_prefix
- Machine Assistance For Old English Work Resources
- Mark Ambiguous Entry Completed
- Capability Map
- _display_legacy_wright
- sqlite3
- Dictionary browse copies with `c` and previews the definition line
- Review Focus
- settings.md
- Lesson 0003: Pronouncing Old English Letters
- generation/query.py
- test_variant_filter.py
- .infer_missing_pos
- source_db.py
- normalized_title + lexicon browse — checkpoint 2026-07-03T12:15
- TestConsoleQuietMode
- Bosworth-Toller Anglo-Saxon Dictionary
- .apply
- 11. Phase briefs
- extract_ambiguity_labels.py
- Phase 3 — Forms Link, Query, and Lexicon Surfacing
- Orchestrator Checkpoint
- Morphology Generation Correctness
- ._aggregate_confidence
- Quickstart guide
- LLM and unstructured leave source convert Plan
- `diacritic` write commands warn on forms that do not match their key
- NormalizedTitleJoinIndex
- Latin words are left unmarked, and mark-diacritics needs the dictionary database
- .entries
- .build_index_from_bt
- lexicon_source_db
- Reference 0005: OCR Structuring Checklist
- Task 1: Define Build Event Models
- _static_text
- BT Dictionary Structuring Workflow runbook
- Phase 2 — Lemma Morph Class Assignment
- test_cli_diacritic_import_variants.py
- FormsSection
- ._handle_pending_backup
- create_stderr_console
- Morphology Dictionary: Adjectives, Verbs, Participles, Numerals, Adverbs, Nouns
- 0002-normalized-canonical-schema.md
- 0003-bt-entry-identity-follows-source-blocks.md
- ADR 0011 Verb Generators Leave common.py
- _load_folded_word_list
- Python coding standards
- Make Compile Requirements Refresh
- NOTES.md
- teaching/README.md
- graphify-out Knowledge Graph
- release.sh
- OESyllableBreaker
- Alembic head 20260707_01 (normalized-schema Phases A-D)
- alembic
- test_definition_line.py
- 0001-starting-point.md
- ipa-play.js
- ._load_assignments
- Two-gate subagent workflow: Gate A spec review, Gate B code review
- isolated_morphology_app_data pytest fixture (no writes to real app-data DB)
- Napoleon documentation quality gate
- refactor_baseline.json Perl-parity guardrail for morphology generation
- SqliteIndexSink
- WrightSectionTextIngester
- MorphologyQueryService
- wyrdcraeft diacritic delete
- Update Requirements Workflow
- MIT License
- wyrdcraeft
- fixture_prose.txt (Mark gospel OE prose fixture)
- test_dict.txt (BT morphology dictionary test fixture)
- wyrdcraeft.models.morphology
- `diacritic` CLI imports BT variants as their own index entries
- normalized_title — checkpoint 2026-07-03T12:10
- test_child_help_skips_database_gate
- ADR 0009
- .__init__
- 20260707_02_bt_senses_entry_order_index.py
- TestConsole
- Standard JSON Representation for Old English Texts (schema spec)
- _format_entry_text
- Settings Context
- _collect_widget_ids
- models/__init__.py
- env.py
- FormKeyLookup
- Standard Elements, Ambiguity Policy and Acceptance Fixture Implementation Plan
- TestPrintInfo
- _extract_gender_person_number
- _t
- 20260630_01_initial_canonical_schema.py
- 20260703_01_add_normalized_title_columns.py
- 20260704_01_morph_catalog_tables.py
- 20260704_02_lemma_morph_classes.py
- 20260706_02_forms_foreign_keys.py
- 20260706_03_lexicon_shrink_search_keys.py
- 20260706_04_drop_forms_legacy_strings.py
- 20260707_01_drop_search_keys.py
- 20260707_03_bt_source_blocks_and_rich_senses.py
- 0024-the-old-english-corpus-belongs-to-another-project.md
- 7. Context compaction
- 8. Model selection
- DictionaryBuildReport
- _catalog_pos_from_word
- _parse_encoded_wright_sections

## God Nodes (most connected - your core abstractions)
1. `Word` - 157 edges
2. `GeneratorSession` - 143 edges
3. `cli()` - 142 edges
4. `create_dictionary_browse_app()` - 96 edges
5. `WeakVerbGenerator` - 92 edges
6. `BTSenseSegmenter` - 84 edges
7. `OENormalizer` - 79 edges
8. `BTLineParser` - 77 edges
9. `DictionaryBrowseApp` - 74 edges
10. `WordPool` - 70 edges

## Surprising Connections (you probably didn't know these)
- `Legacy Wright Audit (report-only v1)` --references--> `WrightAuditService`  [INFERRED]
  docs/context/morphology.md → wyrdcraeft/services/morphology/catalog/wright_audit.py
- `Not this decision` --references--> `RawBlock`  [INFERRED]
  docs/adr/0010-llm-and-unstructured-leave-source-convert.md → wyrdcraeft/models/parsing.py
- `Invariants And Sharp Edges` --references--> `FormsEntryRelinker`  [INFERRED]
  docs/context/dictionary.md → wyrdcraeft/services/dictionary/forms_entry_relinker.py
- `Consequences` --references--> `VerbFormGenerator`  [INFERRED]
  docs/adr/0009-morphology-generation-class-refactor.md → wyrdcraeft/services/morphology/generation/verb_forms.py
- `Phase 1: Persistence Skeleton and Canonical Path` --references--> `Base`  [INFERRED]
  docs/superpowers/plans/2026-06-30-wyrdcraeft-canonical-db-migration.md → wyrdcraeft/db/base.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Conflicting documented Python version ranges** — readme_python_311_313, doc_source_index_python_310_313, github_workflows_update_requirements_python_312, readthedocs_sphinx_build [AMBIGUOUS 0.30]
- **Entry block, lossless fragments, and schema** — entry_block, lossless_raw_entry, dictionary_entry_schema [EXTRACTED 1.00]
- **Canonical SQLAlchemy persistence slices** — sqlalchemy_vertical_slices, lexicon_core_rebuild, canonical_sqlite [EXTRACTED 1.00]
- **Diacritic mark comparison stack** — mark_pattern, same_marks, mark_relation [EXTRACTED 1.00]
- **Grimm before Verner before fixed Germanic stress** — grimms_law, verners_law, germanic_fixed_initial_stress [EXTRACTED 1.00]
- **Witness, overlay, and structured record stay linked** — raw_ocr_witness, correction_overlay, structured_record [EXTRACTED 1.00]
- **Additive mark transfer, curated macron index, and diphthong-unit alignment** — docs_adr_0015_mark_diacritics_is_additive_transfer, docs_adr_0016_macron_index_variants_are_own_entries_and_index_is_repaired_not_regenerated, docs_adr_0020_diacritic_transfer_treats_a_diphthong_as_one_unit [EXTRACTED 1.00]
- **Dictionary build parse, segment, merge, sink, and relink** — doc_source_architecture_dictionary_bt_line_parser, doc_source_architecture_dictionary_bt_sense_segmenter, doc_source_architecture_dictionary_bt_editorial_merger, doc_source_architecture_dictionary_bt_sqlite_sink, doc_source_architecture_dictionary_forms_entry_relinker [EXTRACTED 1.00]
- **Schema readiness, query population, and browse readiness are separate checks** — alembic_startup_readiness, index_population_gate, browse_readiness_gate [EXTRACTED 1.00]
- **Morphology build stage-ordering (catalog seed, class assign, form emission)** — doc_source_architecture_morphology_generatorsession, doc_source_architecture_morphology_morphologycatalogloader, doc_source_architecture_morphology_lemmamorphclassassigner, doc_source_architecture_morphology_sqliteindexsink [EXTRACTED 1.00]
- **OCR evidence layers that must stay separate** — raw_ocr_witness, ocr_overlay, normalized_export [EXTRACTED 1.00]
- **Lexicon build from sqlite3 and TEMP staging toward Alembic-owned SQLAlchemy Core** — docs_superpowers_lexicon_orchestrator_checkpoint, docs_superpowers_lexicon_build_monitor_orchestrator_checkpoint, docs_superpowers_handoffs_2026_07_03_lexicon_slice1_session_state [INFERRED 0.75]
- **Bosworth-Toller dictionary processing pipeline (source, runbooks, fixture)** — doc_source_runbook_bt_dictionary_structuring_workflow_bt_structuring_workflow, doc_source_runbook_macron_list_generation_macron_list_generation, tests_fixtures_dictionary_corpus_sample_bt_corpus_sample_fixture [INFERRED 0.75]
- **wyrdcraeft CLI configuration documentation cluster** — doc_source_overview_configuration_cli_configuration_guide, doc_source_overview_using_cli_cli_usage_guide, doc_source_overview_command_settings_settings_command [INFERRED 0.75]
- **Morphological Paradigm Generation Data Set** — wyrdcraeft_etc_morphology_dict_adj_vb_part_num_adv_noun, wyrdcraeft_etc_morphology_manual_forms, wyrdcraeft_etc_morphology_para_vb [INFERRED 0.75]
- **Macron index mark, curate, and variant-import family** — doc_source_overview_command_convert_mark_diacritics_additive_marking, doc_source_overview_command_diacritic_add_unique_entry, doc_source_overview_command_diacritic_disambiguate_curation, doc_source_overview_command_diacritic_import_variants_dry_run, context_macron_index [INFERRED 0.85]
- **Subagent task reports implementing Wright catalog browse/ingest/audit phases** — doc_sessions_task_phase1_morph_class_browse_report, doc_sessions_task_phase2_wright_text_ingest_report, doc_sessions_task_phase3_wright_text_pane_report, doc_sessions_task_phase4_wright_audit_report [INFERRED 0.85]

## Communities (328 total, 98 thin omitted)

### Community 0 - "MorphologyGenerationFacade"
Cohesion: 0.05
Nodes (38): common.py and verb_engine.py cycle, Decision, File Structure, Global Constraints, Morphology Generation Package Import-Cycle Fix Implementation Plan, Task 1: Remove the dead facade re-export from `generation/__init__.py`, File Structure, File Structure (+30 more)

### Community 1 - "ensure_parts_of_speech"
Cohesion: 0.05
Nodes (41): Phase A — Commit, Phase A — Gate A: Spec review checklist, Phase A — Gate B: Code review checklist, Phase A — Reference Tables and Dictionary POS FKs, Phase A validation, Task 4: POS resolver helpers, Task 5: Dictionary write path, Task 7: Morphology build hook — ensure reference seed (+33 more)

### Community 2 - "Word"
Cohesion: 0.02
Nodes (44): Task 6: Migrate `generation/noun_forms.py`, Task 11: Build paradigm-dispatch tables for `NounFormGenerator` and `AdjectiveFormGenerator`, Task 4: `NounFormGenerator`, test_bt_spelling_normalizer_matches_oe_normalizer(), test_canonicalize_inflection_code_reference(), test_eth2thorn_reference(), test_iumlaut_reference(), test_move_accents_reference() (+36 more)

### Community 3 - "BTVariantImporter"
Cohesion: 0.07
Nodes (15): Invariants And Sharp Edges, BT Variant Importer Implementation Plan, Global Constraints, Review Focus, Rulings to confirm (made while planning), Scope: what this plan does not do, Task 2: `BTVariantFilter` and the stoplist (ADR 0017 decision 4), Task 3: `BTVariantImporter` and the report models (decisions 1, 2, 3, 6) (+7 more)

### Community 4 - "test_generation_branches.py"
Cohesion: 0.07
Nodes (37): _base_formhash(), _make_word(), _RecordingSink, _strong_generator(), _strong_inf_context(), _strong_principal_context(), test_add_participle_to_adjectives_helper_appends_past_participle(), test_add_participle_to_adjectives_helper_appends_present_participle() (+29 more)

### Community 5 - "test_build_pipeline.py"
Cohesion: 0.17
Nodes (18): build_pipeline_db(), _fetch_entry_id(), _fetch_entry_pos(), _fetch_form_entry_id(), _insert_form(), _pos_id(), test_dictionary_build_finish_event_uses_stage_total(), test_dictionary_build_pipeline_ensures_schema_and_rebuilds_dictionary_on_empty_db() (+10 more)

### Community 6 - "diacritic.py"
Cohesion: 0.13
Nodes (11): Task 4: The `diacritic import-variants` command, docs, and a dry run on the real source (decisions 1 and 3), Task 1: `_confirm_form_matches_key` and `diacritic add`, _confirm_form_matches_key(), diacritic_add(), diacritic_delete(), diacritic_import_variants(), diacritic_disambiguate(), _load_macron_index_payload() (+3 more)

### Community 8 - "MorphologyCatalogLoader"
Cohesion: 0.05
Nodes (27): Loader behavior, catalog_db(), test_catalog_loader_ensure_seeded_refresh(), test_catalog_loader_ensure_seeded_skips_when_populated(), test_catalog_loader_is_idempotent(), test_catalog_loader_populates_recognition_hints_json(), test_catalog_loader_refresh_replaces_stale_rows(), test_catalog_loader_rejects_missing_morph_class_fields() (+19 more)

### Community 9 - "noun.py"
Cohesion: 0.06
Nodes (20): _append_short_syllable_front_vowel_heuristic(), _append_suffix_heuristics(), _append_terminal_a_heuristic(), _append_terminal_e_heuristic(), _apply_noun_heuristics(), _assign_by_wright(), _assign_from_advanced_stem(), _assign_from_simple_stem() (+12 more)

### Community 10 - "test_browse_tui.py"
Cohesion: 0.09
Nodes (63): Task 5a: Theme, pane borders and results rows, Task 7: Copy key, focus model and results preview, _entry_message_text(), _focused_id(), _footer_items(), _insert_copyme(), _insert_entry(), _insert_twins() (+55 more)

### Community 11 - "snapshot_io.py"
Cohesion: 0.06
Nodes (28): main(), _mypy_baseline(), _runtime_baseline_ms(), _sha256_rows(), _build_output_sink(), main(), _parse_args(), _run_prerequisite_stages() (+20 more)

### Community 12 - "sys"
Cohesion: 0.09
Nodes (20): after_front(), c_rule(), g_rule(), gold_mask(), letters(), load_forms(), ng_rule(), onset_ok() (+12 more)

### Community 13 - "palatalization_accuracy.py"
Cohesion: 0.06
Nodes (19): _accuracy_table(), _CatalogText, _counter_text(), _error_sections(), _latin_skipped(), main(), _normalize_beowulf(), _prepare_text() (+11 more)

### Community 14 - "GenerationRunState"
Cohesion: 0.04
Nodes (32): Context, Task 3: Migrate the shared sink + row-emission leaf layer onto `GenerationRunState`/`WordPool`, Task 4: Migrate `generation/adv_forms.py` (smallest generator — proves the pattern end to end), Task 5: Migrate `generation/num_forms.py`, Task 7: Migrate `generation/adj_forms.py` (largest, most delicate — 2 scalar writes), Task 8: Migrate the verb path (`common.py`'s `VerbFormGenerator`, `verb_engine.py`, `participles.py`), FormEmitter, FormWriter (+24 more)

### Community 15 - "GeneratorSession"
Cohesion: 0.04
Nodes (42): Architecture review — 2026-08-01, Decision, Status, GeneratorSession → WordPool + GenerationRunState Split Implementation Plan, Global Constraints, Task 2: Migrate the assigners (`noun.py`, `verb.py`, `adj.py`) onto `WordPool`, build_session(), _command_invokes_perl() (+34 more)

### Community 16 - "BTLineParser"
Cohesion: 0.06
Nodes (21): _entry_to_dict(), main(), _parse_and_segment(), Dictionary Page Design, _entry_to_comparable(), _load_golden(), merger(), _parse_lines() (+13 more)

### Community 17 - "_open_entry"
Cohesion: 0.10
Nodes (32): Consequences, Considered Options, Dictionary browse forms wrap and are never truncated, Rendering, Switching, Upstream gap, not fixed here, Task 6: Wrapping forms and switching, _active_tabs() (+24 more)

### Community 18 - "VerbFormGenerator"
Cohesion: 0.07
Nodes (20): Consequences, Considered options, Engines, not OE conjugation classes, Verb generators leave `common.py`, Task 6: Migrate `paradigm_flow.py`'s traversal logic into `VerbFormGenerator`, _make_part(), _make_variant(), _make_verb_paradigm() (+12 more)

### Community 19 - "cli/dictionary.py"
Cohesion: 0.13
Nodes (12): Task 3: Dictionary CLI integration, audit_wright(), browse(), build(), clean_headwords(), _default_morphology_data_dir(), _default_source_path(), ingest_wright_text() (+4 more)

### Community 20 - "20260706_01_parts_of_speech_and_dictionary_pos.py"
Cohesion: 0.16
Nodes (11): _assert_no_null_pos_ids(), _assert_no_null_text_pos(), downgrade(), _downgrade_bt_entries(), _downgrade_lemma_morph_classes(), _downgrade_morph_classes(), _require_sqlite_connection(), upgrade() (+3 more)

### Community 21 - "DictionaryCorpusSampler"
Cohesion: 0.17
Nodes (3): CorpusSampleResult, DictionaryCorpusSampler, main()

### Community 22 - "etymology_display.py"
Cohesion: 0.06
Nodes (34): Task 1: Etymology source labels go in the Lang column, test_for_entry_puts_source_labels_in_lang_column(), test_format_etymology_display_renders_table_headers(), test_misplaced_attestation_is_flagged(), test_mixed_attestation_and_cognates_split(), test_parse_cognate_chain_with_citation(), test_parse_colon_separated_lang_chain(), test_parse_multiple_german_cognates() (+26 more)

### Community 23 - "line_parser.py"
Cohesion: 0.06
Nodes (16): Facts the implementation must respect, _sample_lines(), test_extracts_dele_references_until_stop_markers(), test_extracts_substitute_editorial_target(), test_extracts_trailing_etymology_blocks(), test_extracts_variants_and_pos_gender_from_headword_prefix(), test_headword_macronized_corrects_bt_second_vowel_long_mark(), test_line_kind_classification() (+8 more)

### Community 24 - "BTSqliteSink"
Cohesion: 0.09
Nodes (8): Task 7: Update sink and query layers for rich senses and duplicate homographs, lexicon_source_db(), lexicon_source_db(), lexicon_source_db(), test_index_pipeline_preserves_existing_forms_in_canonical_db(), _index_dictionary(), BTIndexPipeline, BTSqliteSink

### Community 25 - "DiacriticTransfer"
Cohesion: 0.09
Nodes (32): Standard Elements and Ambiguity Policy Plan, Consequences, Considered options, Context, Decisions, `DiacriticTransfer` treats a diphthong as one unit; `BTSpellingNormalizer` is not used, Risk to design around, Ambiguity Collapses on Marks Implementation Plan (+24 more)

### Community 26 - "test_latin_detection.py"
Cohesion: 0.11
Nodes (13): _detector(), NoForms, skipped(), test_classify(), test_known_old_english_word_that_is_not_latin_breaks_a_run(), test_latin_sentence_without_oe_certain_token_is_skipped_whole(), test_neutral_and_latin_known_tokens_between_latin_join_the_run(), test_parentheses_start_a_new_sentence() (+5 more)

### Community 27 - "cli"
Cohesion: 0.07
Nodes (54): Task 2: `disambiguate` "replace unique" and "add attested form", _ac_index(), _blac_index(), _collapsing_index(), _disambiguate(), _disambiguate_blac(), _minimal_index_payload(), _mock_bt_lookup() (+46 more)

### Community 28 - "FormsTableLookup"
Cohesion: 0.11
Nodes (6): SetLookup, test_forms_table_lookup_reads_both_key_columns(), test_known_old_english_checks_index_then_forms(), test_packaged_latin_list(), _latin_run_detector(), FormsTableLookup

### Community 29 - "test_markup.py"
Cohesion: 0.13
Nodes (41): _policy_index(), test_apply_collapse_does_not_double_mark_a_diphthong(), test_apply_collapse_keeps_decomposed_source_letters(), test_apply_collapses_options_that_agree_on_marks(), test_apply_collapses_options_that_differ_only_in_a_standard_element(), test_apply_guess_that_cannot_be_aligned_is_also_reported_as_unaligned(), test_apply_keeps_ambiguity_when_key_is_in_unique_and_ambiguous(), test_apply_keeps_ambiguity_when_options_differ_in_marks() (+33 more)

### Community 30 - "check_napoleon_gate.py"
Cohesion: 0.07
Nodes (20): cyclomatic(), report(), _check_file(), _check_function_doc(), _constructor_has_args(), _first_doc_line(), _function_has_args(), _function_has_keyword_args() (+12 more)

### Community 31 - "adj_forms.py"
Cohesion: 0.10
Nodes (5): Task 5: `AdjectiveFormGenerator`, _adj_print(), AdjectiveFormGenerator, _build_adjective_formhash(), _form_from_parts()

### Community 32 - "PHONOLOGY"
Cohesion: 0.04
Nodes (47): The Seafarer (Old English poem, test fixture), Old English Bosworth-Toller Dictionary Text, 1. UMLAUT, 2. Breaking, 3. Influence of Nasals, 4. Influence of Initial Palatal Consonants, 5. Influence of w, a (+39 more)

### Community 33 - "BTEditorialMerger"
Cohesion: 0.05
Nodes (28): Consequences, Considered options, Decision, Editorial merger stays a facade; edit records live with dictionary models, Editorial merger ops and edit record Implementation Plan, File map, Global Constraints, Review Focus (+20 more)

### Community 34 - "test_definition_line_cache.py"
Cohesion: 0.12
Nodes (27): Cached definition line, Task 2: Cached definition line, connection(), _entries_with_senses(), _entry_with_senses(), _execute(), _expected_line(), _insert_sense() (+19 more)

### Community 36 - "Settings"
Cohesion: 0.06
Nodes (4): Invariants And Sharp Edges, test_settings_has_no_llm_fields(), TestConfiguration, Settings

### Community 37 - "DatabaseStartupRuntime"
Cohesion: 0.16
Nodes (16): _create_pre_alembic_forms_db(), _make_settings(), test_fresh_bootstrap_failure_raises_typed_error_and_cleans_partial_db(), test_fresh_missing_db_bootstraps_with_alembic_path(), test_interactive_blank_prompt_keeps_backup_without_retry(), test_interactive_prompt_matches_locked_wording_and_deletes_backup(), test_legacy_morphology_db_creates_fresh_canonical_db_with_real_migration(), test_migration_failure_restores_backup_and_surfaces_traceback() (+8 more)

### Community 38 - "Handoff: plan the g/c palatalization fix for mark-diacritics"
Cohesion: 0.17
Nodes (11): Current rules (what the code does today), Decisions already made, Handoff: plan the g/c palatalization fix for mark-diacritics, How the current code scores against the wiki lists, Notes on the user, Open decisions, in the order to ask them, Repo rules you must follow, The goal (+3 more)

### Community 39 - "BTSenseSegmenter"
Cohesion: 0.06
Nodes (13): BT Usage-vs-Sense Cleanup Handoff, Current understanding, Key files, Proposed implementation, Suggested review artifact shape, Suggested skills, Useful corpus findings already gathered, Validation required after edits (+5 more)

### Community 40 - "browse_tui.py"
Cohesion: 0.04
Nodes (28): focus_action_allowed(), ResultsList, DictionaryBrowseStartupStage, run_browse_startup_progress(), _best_hit(), _browse_hit_sort_key(), BrowseSearchHit, _dominant_paradigm() (+20 more)

### Community 41 - "browse_tui.py"
Cohesion: 0.05
Nodes (20): _adjective(), test_fitted_table_never_exceeds_the_pane(), test_merge_keeps_tables_with_one_feature_column(), test_narrow_form_column_leaves_its_room_to_the_wide_one(), test_narrow_pane_merges_label_and_person(), test_secondary_axis_keeps_degree_order_when_strong_lacks_comparative(), test_selection_stops_at_the_ends_and_reports_missing_combination(), test_wide_pane_keeps_every_column_at_natural_width() (+12 more)

### Community 42 - "ParadigmClassMapper"
Cohesion: 0.08
Nodes (13): mapper(), test_adj_paradigm_blind_maps_to_strong_a_o_stem(), test_noun_paradigm_guma_maps_to_weak_n_stem(), test_noun_paradigm_stan_maps_to_masculine_a_stem(), test_past_participle_title_maps_to_past_participle_class(), test_present_participle_title_maps_to_present_participle_class(), test_unknown_paradigm_returns_none(), test_verb_exemplar_helpan_maps_to_liquid_cluster() (+5 more)

### Community 43 - "2026-07-03-lexicon-slice1-session-state.md"
Cohesion: 0.11
Nodes (17): Alembic initial canonical schema 20260630_01, Morph Class Browse Surfacing and Wright Audit Plan, Code review notes (Slice 1, not blocking commit), Files changed in Slice 1 commit, References, Session State: Lexicon SQLAlchemy Slice 1 Complete, Slice 1 deliverables (shipped), Verification checklist (+9 more)

### Community 44 - "Orchestration Guide"
Cohesion: 0.07
Nodes (26): 10. Failure handling, 11. Phase briefs, 12. Definition of done, 1. Architecture, 2. Locked decisions, 3. Files, 4. Phase order, 5. Orchestrator workflow (+18 more)

### Community 45 - "SpellingKey"
Cohesion: 0.12
Nodes (6): test_word_list_is_fresh(), _bare_of_key(), _index_by_bare(), _key_has_macron(), _header_lines(), _spelling_from_key()

### Community 46 - "DictionaryBrowseQueryService"
Cohesion: 0.10
Nodes (30): Browse ranking helpers, Dictionary browse TUI must not touch SQLAlchemy, Dictionary browse TUI must not touch SQLAlchemy Implementation Plan, File map, Global Constraints, Spec coverage (self-review), _bt_entry_id(), _insert_bt_sense() (+22 more)

### Community 47 - "`GPalatalizer` Reads `g/frontal.txt` Implementation Plan"
Cohesion: 0.25
Nodes (7): Global Constraints, `GPalatalizer` Reads `g/frontal.txt` Implementation Plan, Review Focus, Self-Review, Task 1: The folded word-list loader, Task 2: Migrate the Python-only exceptions into `frontal.txt`, Task 3: `GPalatalizer` reads the file; remove the hardcoded list

### Community 48 - "StrongVerbGenerator"
Cohesion: 0.06
Nodes (10): Task 7: Migrate strong verb generation into `StrongVerbGenerator`, Task 9: Delete the wrapper chain (`verb_engine.py`, `generate_vbforms()`), clean up thin wrappers, wire the facade, File map, Task 1: Import-location contract tests, Task 2: Split modules, retarget callers, delete `common.py`, Task 3: Quality gate and graph refresh, test_add_participle_to_adjectives_respects_prefix_numeric_match(), _StrongInfDerivationContext (+2 more)

### Community 49 - "test_dictionary_cleanup.py"
Cohesion: 0.08
Nodes (8): test_clean_dictionary_fixes_bt_diphthongs_in_col2(), test_clean_dictionary_lowercases_col2_dedupes_and_backups(), test_clean_dictionary_raises_when_source_missing(), test_should_lowercase_col2_only_all_upper_letters(), TestMain, main(), MorphologyDictionaryCleaner, MorphologyDictionaryCleanupResult

### Community 50 - "CONTEXT.md"
Cohesion: 0.14
Nodes (22): Additive diacritic transfer, Ambiguity decision acceptance fixture, mark-diacritics ambiguity policy, ambiguous_completed, auto-policy precision on labeled ambiguity decisions, BT variant import pipeline, diacritic import-variants, DiacriticTransfer (+14 more)

### Community 51 - "test_schema.py"
Cohesion: 0.22
Nodes (13): _forms_column_names(), _fresh_canonical_db(), _index_names(), _table_names(), test_alembic_upgrade_drops_legacy_search_tables(), test_alembic_upgrade_is_idempotent(), test_bt_entries_round_trip(), test_each_search_table_is_absent_after_alembic_upgrade() (+5 more)

### Community 52 - "Morphology Generation Class Refactor Implementation Plan"
Cohesion: 0.50
Nodes (4): GeneratorSession WordPool and GenerationRunState Split Plan, Global Constraints, Morphology Generation Class Refactor Implementation Plan, Morphology golden-path parity gate

### Community 53 - "Lexicon Architecture Docs Design"
Cohesion: 0.08
Nodes (23): 1. As built in `wyrdcraeft`, 1. Orient the reader, 2. Show shared system flow, 2. Upstream provenance, 3. Optional or non-critical behavior, 3. Show provenance matrix, 4. Show sink matrix, Acceptance Criteria (+15 more)

### Community 54 - "test_cli_dictionary.py"
Cohesion: 0.09
Nodes (37): _build_unified_source_db(), _fetch_entry_id(), _fetch_form_entry_id(), _insert_form(), _morphology_data_dir(), _pos_id(), _subset_dictionary(), test_dictionary_audit_wright_help() (+29 more)

### Community 55 - "cli.py"
Cohesion: 0.07
Nodes (12): test_should_run_database_readiness_gate(), _configure_logging(), _prompt_backup_cleanup(), _RootCLIGroup, _run_database_readiness_gate(), should_run_database_readiness_gate(), diacritic_group(), dictionary_group() (+4 more)

### Community 56 - "TEIExporter"
Cohesion: 0.17
Nodes (5): test_tei_export_attributes(), test_tei_export_basic(), test_tei_export_structure(), test_tei_exporter_interface(), TEIExporter

### Community 57 - "models/dictionary.py"
Cohesion: 0.04
Nodes (21): fake_run(), _load_manifest(), test_corpus_sample_lines_parse_without_raising(), test_corpus_sample_manifest_and_line_count_bounds(), TestBTTargetResolver, extractor(), test_extract_pos_gender(), test_multi_gender_abbad_line() (+13 more)

### Community 58 - "_WeakPainsg1DerivationContext"
Cohesion: 0.05
Nodes (16): Addendum: Tasks 11-14 (added after final whole-branch review), Task 12: Collapse `StrongVerbGenerator`'s callback threading into direct method calls, Task 13: Collapse `WeakVerbGenerator`'s callback threading into direct method calls, Task 14: Final cleanup — dead `_*Context` dataclasses, `tests/morphology/test_generation_branches.py` update, ADR verification, Task 8: Migrate weak verb generation into `WeakVerbGenerator`, Out of scope, Verb generators leave `common.py` Implementation Plan, test_is_weak_item_shape_window_bounds() (+8 more)

### Community 59 - "SenseMetadataClassifier"
Cohesion: 0.07
Nodes (8): TestSenseMetadataClassifier, _has_substantive_gloss(), _looks_like_gloss_start(), _normalize_case(), _normalize_gender(), _normalize_modifier(), SenseMetadata, SenseMetadataClassifier

### Community 60 - "EntryColumn"
Cohesion: 0.08
Nodes (3): EntryColumn, Resized, Switch

### Community 61 - "_WeakPrincipalPartContext"
Cohesion: 0.11
Nodes (12): _record_weak_branches(), test_dispatch_weak_derived_forms_selects_inf_branch(), test_dispatch_weak_derived_forms_selects_painsg1_branch(), test_dispatch_weak_derived_forms_selects_psinsg2_branch(), test_dispatch_weak_derived_forms_skips_item_shape_mode(), test_dispatch_weak_derived_forms_unknown_para_id(), test_dispatch_weak_principal_part_derivations_emits_papt_only(), _on_papt() (+4 more)

### Community 62 - "DictionaryBrowseApp"
Cohesion: 0.04
Nodes (7): Task 2: Pinned Copy control, _entry_column_text(), _row_preview(), test_build_then_browse_integration_smoke(), DictionaryBrowseApp, _MainResultItem, _WrightSectionItem

### Community 63 - "_WeakInfDerivationContext"
Cohesion: 0.07
Nodes (8): test_emit_weak_derived_from_inf_by_class2_general_branch(), test_emit_weak_derived_from_inf_by_class2_two_uses_general_path(), test_emit_weak_derived_from_inf_sequence_normalizes_none_probability(), test_emit_weak_derived_from_painsg1_sequence_uses_preterite_order(), _on_participle(), test_emit_weak_derived_from_painsg1_variant_sequence(), _emit_row(), _WeakInfDerivationContext

### Community 64 - "PalatalizationRules"
Cohesion: 0.08
Nodes (15): test_rules_name_the_deciding_rule(), test_rules_reproduce_adr_examples(), _apply_mark(), _clears_dot(), RuleDecision, SpelledLetter, _after_front_or_liquid(), _base_at() (+7 more)

### Community 65 - "definition_line.py"
Cohesion: 0.20
Nodes (5): _dedupe_casefold(), _format_gloss(), _is_or_boundary(), _strip_leading_to(), _word_key()

### Community 66 - "TEISourceLoader"
Cohesion: 0.16
Nodes (10): Task 1: Local `.txt` loader returns `RawBlock`s, source_loader(), test_load_from_file_rejects_pdf(), test_load_from_file_text(), test_load_from_file_unsupported(), test_source_loader_load_file(), test_source_loader_rejects_http_url(), BaseSourceLoader (+2 more)

### Community 67 - "pytest"
Cohesion: 0.18
Nodes (16): Considered Options, Global Constraints, Task 2: CLI query uses the gate, corpus_index_db(), _index_fixture(), sample_index_db(), test_require_populated_dictionary_index_accepts_indexed_fixture(), test_require_populated_dictionary_index_does_not_create_missing_file() (+8 more)

### Community 68 - "Lesson 0006: BT Entry Structuring From Witnesses"
Cohesion: 0.24
Nodes (12): abbad worked entry, BT gold annotation layers, anglosaxondictio00bosw-0030.png, anglosaxondictio00bosw-0030.md OCR witness, Deterministic-first, AI-second parsing, Pydantic DictionaryEntry schema, Entry block, Lesson 0005: Input Quality and Page Preparation (+4 more)

### Community 69 - "forms.py"
Cohesion: 0.11
Nodes (7): main(), _parse_args(), test_builder_folds_and_adds_variants(), _entry_spellings(), _header_lines(), _keep_spelling(), LatinFormListBuilder

### Community 70 - "diacritics.py"
Cohesion: 0.07
Nodes (26): Consequences, Considered options, Follow-up (implemented): `GPalatalizer` reads `g/frontal.txt`, Not changed / known gaps, Refined by, Related changes made in the same work, `source mark-diacritics` is additive transfer, not replacement, Task 10: Restorer skips Latin runs; CLI requires the database (+18 more)

### Community 71 - "File map"
Cohesion: 0.10
Nodes (12): File map, Task 2: Strip LLM from convert CLI and `DocumentIngestor`, Task 3: Delete LLM ingest types, extractors, prompts, Task 6: Pytest marker, live-LLM fixtures, package deps, Task 7: Napoleon baseline + leftover references, Task 8: Accept ADR 0010 and full verification, test_document_ingestor_dispatch(), BaseDocumentIngestor (+4 more)

### Community 72 - "requirements.txt"
Cohesion: 0.08
Nodes (27): anglosaxondictio00bosw.pdf, acdh-tei-pyutils 1.6, any-llm-sdk 1.8.6, beautifulsoup4 4.14.3, click 8.3.1, delb 0.6, httpx 0.28.1, langextract 1.1.1 (+19 more)

### Community 73 - "wyrdcraeft"
Cohesion: 0.12
Nodes (10): ExtractionOrchestrator, regis_inspector Package Layout, ADR 0007 OCR Pipeline Moves Out, ADR 0010 LLM Leaves Source Convert, wyrdcraeft, OCR Pipeline Moved to bochord, Documentation Core Features, ADR 0010 Accepted (+2 more)

### Community 74 - ".same_marks"
Cohesion: 0.15
Nodes (13): Ambiguity is judged on marks, and ambiguous tokens are resolved by a policy, Consequences, Considered options, Decisions, Facts (measured on the packaged index and its git history), Implementation notes, Resolved questions, Review Focus (+5 more)

### Community 75 - "BTAttestationStripper"
Cohesion: 0.04
Nodes (11): stripper(), TestBTAttestationStripperUnit, TestHelpers, BTAttestationStripper, _contains_oe_chars(), _is_citation_span(), _is_editorial_marker(), _is_grammatical_abbrev() (+3 more)

### Community 76 - "Palatalizer"
Cohesion: 0.09
Nodes (6): test_score_counts_words_dots_and_sources(), DotCounts, _count_letters(), PalatalizationAccuracy, _ScoreAccum, _without_cg_dots()

### Community 77 - "dictionary.md"
Cohesion: 0.08
Nodes (27): ADR 0011, Alembic startup schema readiness (ADR 0002), Browse readiness (bt_entries only), BTEditRecord, BTEditorialMerger, BTQueryService, Bundled Bosworth-Toller source oe_bt.txt, Canonical triage roles (+19 more)

### Community 78 - "LemmaMorphClassAssigner"
Cohesion: 0.04
Nodes (31): Morphology generation, Task 4: Assignment engine, Task 6: Catalog assignment write path, What I implemented, Wright Morph Catalog (Phase 1–2), Subagent task breakdown, Task 1.1 — Extend catalog read DTO, Task 1.2 — Browse-time join in `LexiconQueryService` (+23 more)

### Community 79 - "BT V2 Parser And Schema Migration"
Cohesion: 0.05
Nodes (38): 1. Parsing and segmentation, 2. Attestation stripping, 3. Editorial merge, 4. Lowercased display spellings, Acceptance Criteria, BT V2 Parser And Schema Migration, CLI Output Contract, Context (+30 more)

### Community 80 - "sqlite3"
Cohesion: 0.20
Nodes (19): _fetch_entry(), _index_fixture(), _load_warnings(), _run_index_with_warnings(), _seed_forms_table(), test_abbad_noun_merged_without_separate_add_rows(), test_full_oe_bt_index_completes(), test_index_pipeline_corpus_sample() (+11 more)

### Community 81 - "DictionaryBuildPipeline"
Cohesion: 0.10
Nodes (4): DictionaryBuildCounters, DictionaryBuildFinished, DictionaryBuildPipeline, action()

### Community 82 - "unicodedata"
Cohesion: 0.12
Nodes (17): test_fetch_bt_search_entries_uses_search_endpoint(), test_filter_bt_entries_by_normalized_form_empty_list_returns_empty(), test_filter_bt_entries_by_normalized_form_keeps_matching_drops_others(), test_filter_bt_entries_by_normalized_form_no_matches_returns_empty(), test_filter_bt_entries_by_normalized_form_preserves_order(), test_merge_bt_entries_deduplicates_and_reindexes(), test_normalize_bt_spelling_converts_acute_to_macron(), test_parse_bt_search_entries_extracts_fields() (+9 more)

### Community 83 - "Orchestration Guide"
Cohesion: 0.18
Nodes (10): 10. Failure handling, 12. Definition of done, 1. Architecture, 3. Files, 4. Phase order, 5. Orchestrator workflow, 6. Subagent workflow, 9. Log protocol (+2 more)

### Community 84 - "unicodedata"
Cohesion: 0.21
Nodes (10): base(), classify(), form_key(), index_key(), known_oe(), latin_keys(), line_skips(), sentence_marks() (+2 more)

### Community 85 - "Word"
Cohesion: 0.04
Nodes (32): Module map, Task 1: Introduce `WordPool` + `GenerationRunState`, compose `GeneratorSession` from them, Task 9: Final orchestration cleanup — `progress.py`, `build_runner.py`, remaining tests, Global Constraints, _make_word(), test_session_composes_word_pool_and_run_state(), test_word_pool_append_participle(), test_word_pool_categorize_matches_load_all_categorization() (+24 more)

### Community 86 - "rules_v2.py"
Cohesion: 0.10
Nodes (17): cbf(), compound_mask(), rules_mask(), word_of(), bad_b(), compound(), bad_b(), compound() (+9 more)

### Community 87 - "BTQueryService"
Cohesion: 0.16
Nodes (16): _seed_forms_table(), test_bt_query_service_constructs_on_empty_migrated_db(), test_bt_senses_round_trip_rich_fields(), test_entry_to_dict_is_json_serializable(), test_lookup_a_pos_filter_returns_distinct_homographs(), test_lookup_abbod_variant_returns_abbad_noun(), test_lookup_by_norm_key_reconstructs_senses_and_variants(), test_lookup_by_norm_key_uses_normalize_old_english() (+8 more)

### Community 88 - "test_form_fk_resolver.py"
Cohesion: 0.18
Nodes (16): _insert_bt_entry(), _insert_bt_variant(), _insert_lemma_assignment(), resolver_db(), test_catalog_loader_assignment_visible_via_sqlalchemy(), test_preloaded_maps_without_connection(), test_resolve_entry_id_returns_known_lemma(), test_resolve_entry_id_returns_none_for_ambiguous_homograph() (+8 more)

### Community 89 - "build_paradigm_sidebar"
Cohesion: 0.06
Nodes (53): Task 4: Paradigm sections for the new switches, _featured_pronoun_rows(), _row(), test_adjective_sections_carry_both_axes(), test_adverb_without_degree_falls_back_to_forms(), test_blank_pronoun_surface_keeps_flat_pronoun_table(), test_build_adjective_sidebar_uses_payload_inflection(), test_build_adverb_sidebar_decodes_superlative_su_code() (+45 more)

### Community 90 - "test_cli_diacritic.py"
Cohesion: 0.16
Nodes (23): index_path(), _read(), _run(), test_add_force_overwrites_existing_key(), test_add_form_that_normalizes_to_its_key_does_not_prompt(), test_add_mismatch_notice_survives_rich_markup_in_the_form(), test_add_mismatch_prompt_shows_the_form_literally(), test_add_mismatching_form_is_stored_when_confirmed() (+15 more)

### Community 91 - "morphology.md"
Cohesion: 0.08
Nodes (23): ADR 0009 Decision 7: Perl as golden oracle, create_dict31.pl, create_dict31.pl (legacy Perl morphology generator), Morphology Perl Compatibility Quirks Ledger, Wright's paradigms (Old English Grammar, 1908) doc, ADR 0009: Collapse morphology generation callback-soup into PoS generator classes, Alternatives Considered, Consequences (+15 more)

### Community 92 - "create_engine"
Cohesion: 0.08
Nodes (27): Task 3: Alembic migration `20260706_01`, Deliverables, Index population gate is a query-module check, not startup runtime, Task 1: Index population gate, _bt_entry_id(), _insert_bt_entry(), _seed_catalog_assignment(), test_get_details_includes_catalog_morph_class_and_unclassified() (+19 more)

### Community 93 - "Orchestration Guide"
Cohesion: 0.08
Nodes (25): 10. Failure handling, 11. Subagent dispatch prompt, 12. Definition of done, 13. New session kickoff, 1. Architecture, 2. Files, 3. Phase order, 4. Orchestrator workflow (+17 more)

### Community 94 - "WiktionarySnapshotFiles"
Cohesion: 0.10
Nodes (12): main(), _line(), test_builder_keeps_dotted_entries_and_drops_conflicts(), test_packaged_snapshot_counts(), test_snapshot_files_round_trip(), _data_lines(), _header_lines(), _parse_forms_header() (+4 more)

### Community 96 - "RawBlock"
Cohesion: 0.08
Nodes (21): `.txt` load (not a heuristic rewrite), Global Constraints, LLM and unstructured leave `source convert` Implementation Plan, test_canonical_converter_prose(), test_canonical_converter_verse(), test_canonical_converter_verse_number_fallback(), test_oe_filter(), test_structure_parser_prose() (+13 more)

### Community 97 - "palatalization/snapshot.py"
Cohesion: 0.13
Nodes (7): main(), generator(), test_snapshot_scoreboard(), WiktionarySnapshot, PalatalizationLexicon, PalatalizationRules, PalatalizationWordListGenerator

### Community 99 - "BTEditorialMerger"
Cohesion: 0.12
Nodes (18): ADR 0021 Edit Records With Dictionary Models, BTIndexPipeline, DictionaryBuildPipeline, Dictionary Source Block, Edit Record, Editorial Operation, Sense Path, BTEditorialMerger (+10 more)

### Community 100 - "Lesson 0001: Sound Change and Reconstruction"
Cohesion: 0.16
Nodes (21): Germanic fixed initial stress, Grimm's Law, IE Lexicon entry: draw / tug, IE Lexicon entry: father, Lehmann, Proto-Indo-European Phonology, PIE phonemics, Lenition, Lesson 0001: Sound Change and Reconstruction, OE fæder walk-back (+13 more)

### Community 101 - "format_wright_audit_text"
Cohesion: 0.24
Nodes (3): _append_sample_block(), format_wright_audit_text(), WrightAuditResult

### Community 103 - "Reference: Sound Terms for Historical Linguistics"
Cohesion: 0.19
Nodes (14): Ablaut, Apocope, Aspirated, Dissimilation, Fortition, Fricative, Glide, i-mutation (i-umlaut) (+6 more)

### Community 104 - "BT Dictionary Parser Rebuild Implementation Plan"
Cohesion: 0.10
Nodes (20): forms.entry_id stays NULL when ambiguous, BT dictionary index phase chain, BT source-block entry identity, Bosworth-Toller Dictionary Index Orchestration Guide, BT Dictionary Parser Rebuild Implementation Plan, Commit strategy, Domain/runtime models, Execution handoff (+12 more)

### Community 105 - "StandardElements"
Cohesion: 0.10
Nodes (12): Task 1: Building blocks: `BTLineParser.raw_variants` and `DiacriticTransfer.mark_relation`, Task 5: Fixes for deferred review minors 1 to 5, test_mark_relation_standardizes_elements_first(), test_conflicting_duplicate_entries_log_a_warning(), test_identical_duplicate_entries_do_not_warn(), test_load_accepts_inline_comments(), test_load_ignores_comments_blanks_bom_and_duplicates(), test_missing_file_logs_a_warning_and_standardizes_nothing() (+4 more)

### Community 106 - "test_build_runner_paths.py"
Cohesion: 0.14
Nodes (15): Dictionary CLI index gate and morph paths Implementation Plan, File map, Self-review, Spec coverage, Task 3: Export morph path policy from the generation runner, test_packaged_default_morphology_data_dir_exists(), test_resolve_morphology_input_paths_keeps_overrides(), test_resolve_morphology_input_paths_uses_data_dir_defaults() (+7 more)

### Community 107 - "Morph Class Browse And Audit Design"
Cohesion: 0.14
Nodes (12): Acceptance Criteria, Audit Command, Browse V1, Canonical Model, Current Facts, Locked Decisions, Morph Class Browse And Audit Design, Non-Goals (+4 more)

### Community 108 - "Task 9: Delete the wrapper chain (`verb_engine.py`, `generate_vbforms()`), clean up thin wrappers, wire the facade"
Cohesion: 0.24
Nodes (4): _SoundChangeDispatchContext, emit_manual_sound_changed_context(), emit_source_form_with_sound_context(), generate_and_print_form_with_sound_changes()

### Community 109 - ".from_text"
Cohesion: 0.21
Nodes (11): _forms(), _lexicon(), test_compound_split_exclusions_and_first_element_sources(), test_compound_split_uses_snapshot_final_element(), test_packaged_compound_examples(), test_settled_segments_match_exactly(), test_unsettled_bare_match_needs_agreement_over_snapshot_and_overrides(), test_spelling_clears_sc_and_cg_dots() (+3 more)

### Community 110 - "BTSourceHeadwordCleaner"
Cohesion: 0.12
Nodes (6): test_clean_headwords_leaves_later_bold_tags_unchanged(), test_clean_headwords_lowercases_first_bold_and_backups(), test_clean_headwords_raises_when_source_missing(), test_should_lowercase_headword_only_all_upper_letters(), BTSourceHeadwordCleaner, BTSourceHeadwordCleanupResult

### Community 111 - "default_bt_abbreviations_path"
Cohesion: 0.40
Nodes (3): test_dictionary_build_default_source_is_cwd_independent(), default_bt_abbreviations_path(), _packaged_dictionary_path()

### Community 112 - "test_palatalizer.py"
Cohesion: 0.16
Nodes (9): palatalizer(), test_decide_reports_the_step_that_decided(), test_every_snapshot_form_comes_out_as_the_snapshot_has_it(), test_palatal_ce_cy_variant_overrides(), test_palatalizer_keeps_case_and_only_adds_dots(), test_palatalizer_keeps_existing_marks_and_nfd_input(), test_wright_fixture_words_all_pass(), _undotted() (+1 more)

### Community 113 - "MorphologyGenerateProgressCoordinator"
Cohesion: 0.05
Nodes (14): Build integration, test_build_profiler_disabled_emits_nothing(), test_build_profiler_emits_stage_and_sqlite_sections(), test_progress_coordinator_omits_empty_wright_and_throttles_lemma(), test_progress_coordinator_stage_totals(), MorphologyBuildProfiler, _rows_per_second(), _StageTiming (+6 more)

### Community 114 - "Lexicon Browser BT V2 Adaptation Skeleton"
Cohesion: 0.17
Nodes (11): Acceptance Criteria, Browse Changes This Plan Owns, Dependencies, Details-Pane Outcome, Expected BT V2 Inputs, Lexicon Browser BT V2 Adaptation Skeleton, Likely Data-Contract Changes, Locked Decisions (+3 more)

### Community 115 - "._run_migration_attempt"
Cohesion: 0.12
Nodes (3): build_alembic_config(), create_session_factory(), _remove_file_if_present()

### Community 116 - "Phase A — Unified Dictionary Build"
Cohesion: 0.12
Nodes (11): Acceptance criteria (phase), Phase A commit message, Phase A — Gate A checklist, Phase A — Unified Dictionary Build, Phase A validation, Task 1: `FormsEntryRelinker` service, Task 2: `DictionaryBuildPipeline` orchestrator, Task 4: Remove `morphology build` and `lexicon build` (+3 more)

### Community 117 - "test_paths.py"
Cohesion: 0.16
Nodes (12): test_get_app_data_path_platform_defaults(), test_get_app_data_path_settings_override(), test_get_app_data_path_unsupported_platform(), test_get_canonical_db_path_creates_parent(), test_isolated_morphology_index_db_uses_canonical_filename(), test_resolve_db_path_explicit_dir_mkdirs_target(), test_resolve_db_path_explicit_file_mkdirs_parent(), test_resolve_db_path_rejects_both_explicit_overrides() (+4 more)

### Community 118 - "_seed_catalog_assignment"
Cohesion: 0.13
Nodes (10): _bt_entry_id(), _insert_inflection_code(), _pos_id(), _seed_abbad_morphology_forms(), _seed_catalog_assignment(), _select_abbad_hit(), test_browse_hides_wright_section_list_by_default(), test_browse_morphology_sidebar_groups_by_wordclass_and_function() (+2 more)

### Community 119 - "wyrdcraeft dictionary build"
Cohesion: 0.10
Nodes (24): DictionaryBrowseQueryService.ensure_ready, bt_edit_log, bt_* dictionary tables, wyrdcraeft.sqlite3, command_morphology_generate, dictionary build --with-morphology, Dictionary CLI index gate and morph paths Plan, Lexicon architecture (superseded, search_keys removed) (+16 more)

### Community 120 - "tests/conftest.py"
Cohesion: 0.11
Nodes (12): Task 5: Strip Settings LLM fields and tests, Diacritic Write Commands Warn on Mismatched Forms Implementation Plan, Global Constraints, Review Focus, Rulings to confirm (made while planning), cli_context(), isolated_morphology_index_db(), lexicon_source_db() (+4 more)

### Community 121 - "Wyrdcraeft Canonical DB Migration Implementation Plan"
Cohesion: 0.10
Nodes (17): Lexicon SQLAlchemy Rebuild and Normalized Title Join Index Plan, Completion Checklist, File Map, Locked Decisions, Native Codex Execution Notes, Orchestrator Strategy, Phase 1: Persistence Skeleton and Canonical Path, Phase 2: Alembic Scaffold, Startup Runtime, Backup Sidecar (+9 more)

### Community 122 - "Orchestration: Wyrdcraeft Canonical DB Migration"
Cohesion: 0.17
Nodes (11): Completion checklist, Locked decisions (do not re-litigate), Model tiers, Operating modes (mandatory for every subagent), Orchestration: Wyrdcraeft Canonical DB Migration, Per-phase workflow (mandatory), Phase 8 verification commands, Phase order (1 → 8) (+3 more)

### Community 123 - "TEISourceLoader"
Cohesion: 0.12
Nodes (3): test_tei_source_loader_load_tei(), test_tei_import_beowulf(), TEISourceLoader

### Community 124 - "Installation"
Cohesion: 0.14
Nodes (16): acdh-tei-pyutils, Configuration file format ambiguity, CLI configuration precedence, default_output_format, directory-api-client template residue, Configuration: Command Line Tool, Frequently Asked Questions, Installation (+8 more)

### Community 125 - "0007-ocr-pipeline-moves-to-bochord.md"
Cohesion: 0.18
Nodes (7): BT OCR parsing starts with lossless source-grounded AST, BT source acquisition uses a multi-witness download set, BT JP2 witness preparation is library-first, Consequence, Not removed, OCR pipeline moves to bochord, Removed from wyrdcraeft

### Community 126 - "split_prose_and_verse_runs"
Cohesion: 0.08
Nodes (15): LLM and unstructured leave `source convert`, Not this decision, Removed, Sibling name, Self-review (spec coverage), SDD Progress — ADR 0021 editorial merger ops and edit record, Self-review (spec coverage), Task 8 Report (+7 more)

### Community 127 - "Lesson 0002: Recognizing Old English Dialects in Writing"
Cohesion: 0.31
Nodes (13): ADR 0017, Anglian, Bosworth-Toller Anglo-Saxon Dictionary, Non-sigla tokens on the BT stoplist, bt_variant_stoplist.txt, Kentish, Lesson 0002: Recognizing Old English Dialects in Writing, Mercian (+5 more)

### Community 128 - "Diacritic Marking"
Cohesion: 0.14
Nodes (12): ADR 0015 Additive Diacritic Transfer, ADR 0020 Diphthong As One Unit, DiacriticRestorer, Macron Index, Mark Pattern, Standard Element, CPalatalizer, MacronApplicator (+4 more)

### Community 129 - "test_variant_importer.py"
Cohesion: 0.32
Nodes (18): _importer(), _line(), _report(), test_adds_spelling_variants_of_the_headword(), test_apply_adds_only_new_keys_and_is_idempotent(), test_apply_never_replaces_a_key_that_now_exists(), test_below_gate_skips_keys_already_in_the_index(), test_blank_unparseable_crlf_and_nfd_lines_do_not_crash() (+10 more)

### Community 130 - "WrightSectionTextScreen"
Cohesion: 0.08
Nodes (12): Inputs And Outputs, Invariants And Sharp Edges, Key Files, Legacy Wright Audit (report-only v1), Lexicon Browse Integration, Main CLI Entrypoints, Morphology Context, Primary Python Entrypoints (+4 more)

### Community 131 - "test_db_backup.py"
Cohesion: 0.10
Nodes (11): test_backup_state_round_trip_uses_sidecar_beside_canonical_db(), test_create_backup_copies_database_and_keeps_latest_by_default(), test_restore_backup_overwrites_database_contents(), create_backup(), list_backups(), _prune_old_backups(), restore_backup(), clear_backup_state() (+3 more)

### Community 132 - "sound_dispatch_flow.py"
Cohesion: 0.09
Nodes (14): test_derive_sound_changed_forms_psinsg2_gst_chain(), test_derive_sound_changed_forms_psinsg2_ngst_chain(), test_derive_sound_changed_forms_psinsg3_td_th_chain(), test_emit_sound_changed_forms_psinsg2_probability_delta(), _emit_manual(), test_emit_sound_changed_forms_psinsg3_zero_delta(), test_emit_sound_changed_from_source_keeps_source_ordering(), test_generate_weak_derived_from_painsg1_routes_manuals_and_participles() (+6 more)

### Community 133 - "EntryDetails"
Cohesion: 0.06
Nodes (34): Task 3: Entry presentation rules, _details(), _summary(), test_class_row_other_pos_none(), test_class_row_unclassified(), test_class_row_verb_strips_prefix(), test_drop_empty_columns(), test_key_value_rows() (+26 more)

### Community 134 - "Reference: Reconstruction Glossary"
Cohesion: 0.24
Nodes (10): Cognate, Comparative method, Primitive Germanic *fōtiz, Internal reconstruction, Lehmann, Proto-Indo-European Phonology, development, Reconstructed form, Reference: Reconstruction Glossary, Reflex (+2 more)

### Community 136 - "Standard JSON Representation for Old English Texts"
Cohesion: 0.12
Nodes (21): Aelfric's Lives of Saints, Anglo-Saxon Chronicle, api_models schema models, Beowulf (Wyatt 1894), HeuristicDocumentIngestor, TEI, wyrdcraeft.models.parsing, wyrdcraeft.models.source_text (+13 more)

### Community 137 - "run_dictionary_browse"
Cohesion: 0.20
Nodes (4): test_shell_run_entrypoint_uses_textual_app(), _format_browse_connect_message(), run_dictionary_browse(), _startup()

### Community 138 - "Historical Linguistics for Old English Study Resources"
Cohesion: 0.16
Nodes (16): Campbell, Historical Linguistics, Indo-European Lexicon, IE Lexicon entry: foot, Indo-European Lexicon User Guide, Lehmann, A Grammar of Proto-Germanic, Lehmann, Proto-Germanic introduction, Lehmann, Proto-Germanic phonology, Linguist List (+8 more)

### Community 139 - "test_forms_entry_relinker.py"
Cohesion: 0.33
Nodes (11): _fetch_form_entry_id(), _insert_bt_entry(), _insert_bt_variant(), _insert_form(), _pos_id(), relinker_db(), test_relink_all_leaves_entry_id_null_for_ambiguous_join(), test_relink_all_noops_for_empty_forms() (+3 more)

### Community 140 - "Execution order"
Cohesion: 0.20
Nodes (10): Execution order, Task 10: Full validation and handoff, Task 1: Move dictionary assets into packaged resources, Task 2: Add schema support for source-block entry identity and rich senses, Task 3: Build deterministic sense-tree normalization, Task 4: Add sense prefix classifier for modifiers, grammatical context, and usage notes, Task 5: Refactor editorial merge around source blocks and canonical sense paths, Task 6: Expand warning and audit plumbing (+2 more)

### Community 141 - "test_normalized_title_join.py"
Cohesion: 0.28
Nodes (11): _index(), test_resolve_all_exactly_one_title_across_pos(), test_resolve_all_no_match(), test_resolve_all_pos_direct_multiple_matches(), test_resolve_all_pos_direct_single_match(), test_resolve_all_variant_with_pos_filter(), test_resolve_all_variant_without_pos_filter(), test_resolve_normalizes_title_input() (+3 more)

### Community 142 - ".classify"
Cohesion: 0.15
Nodes (4): _base_letters(), _has_dotted_cg(), _is_oe_certain(), _nearest_non_neutral()

### Community 144 - "test_cli_commands.py"
Cohesion: 0.05
Nodes (8): test_dictionary_build_has_no_llm_flags(), test_global_config_path_has_no_template_residue(), test_ocr_command_group_removed(), test_settings_has_no_ocr_fields(), TestCLIErrorHandling, TestCLISettings, TestCLISettingsCreate, TestCLIVersion

### Community 145 - "._collect_patterns"
Cohesion: 0.13
Nodes (5): _add_known_word(), _consensus(), _has_palatal_dot(), _kept_forms(), _render_form()

### Community 146 - "Morphology Wright catalog — Phase 1 session (2026-07-04)"
Cohesion: 0.14
Nodes (14): 1. Circular import on full morphology test collection, 2. Untracked plan directory, 3. Package data, Branch and commits, Commits this session (Phase 1 Tasks 1–4), Goal (locked design), Key files, Known issues / blockers (+6 more)

### Community 147 - "Phase B — Forms Foreign Keys (Legacy Strings Remain)"
Cohesion: 0.14
Nodes (10): Wright catalog plan README, Phase B — Commit, Phase B — Forms Foreign Keys (Legacy Strings Remain), Phase B — Gate A: Spec review checklist, Phase B — Gate B: Code review checklist, Phase B validation, Task 1: Alembic migration `20260706_02`, Task 4: Morphology query — optional FK exposure (+2 more)

### Community 148 - "Review Focus"
Cohesion: 0.12
Nodes (14): File Structure, Palatalization Rules and Latin Runs Implementation Plan, Review Focus, Ruling (made while planning, confirmed by the user 2026-12-17), Task 11: Accuracy scorer and report script, Task 12: Documentation, spec updates and the one-time measurement, Task 1: Spelling model and word parts, Task 2: Palatalization rules (+6 more)

### Community 149 - "Documentation Index"
Cohesion: 0.20
Nodes (14): Chris Malek, Client API, API Models, Changelog, Documentation Index, Docs Python 3.10-3.13, MIT License Terms, CC BY 4.0 (+6 more)

### Community 150 - "paradigm_sidebar.py"
Cohesion: 0.06
Nodes (32): Task 5: POS inference via Core update, Task 2: Ranking helpers stay on browse_query, test_build_morphology_table_fills_inflection_from_morph_class_label(), test_build_morphology_table_includes_surface_form_column(), test_build_morphology_table_sorts_adjectives_by_degree_inflection_and_case(), test_decode_noun_plural_neuter_accusative(), test_decode_verb_imperative_plural(), test_decode_verb_inflected_infinitive() (+24 more)

### Community 151 - "Dictionary browse shows an entry as one sectioned column"
Cohesion: 0.25
Nodes (7): Consequences, Considered Options, Dictionary browse shows an entry as one sectioned column, Key/value block, Layout, Results rows, Senses and etymology

### Community 153 - "Contributor Covenant 3.0"
Cohesion: 0.15
Nodes (12): Code of Conduct, Addressing and Repairing Harm, Attribution, CC BY-SA 4.0, Contributor Covenant 3.0, Encouraged Behaviors, Organization for Ethical Source, Other Restrictions (+4 more)

### Community 154 - "Wright nouns morphology fixture"
Cohesion: 0.36
Nodes (8): dæg a-stem paradigm, Wright nouns morphology fixture, a-declension, Minor declensions, Old English noun cases and genders, Vocalic or strong declension, Weak n-stem declension, stān a-stem paradigm

### Community 155 - "Phase 4 — Legacy Wright audit command"
Cohesion: 0.15
Nodes (13): Acceptance criteria, Exact files likely touched, Gate A — Spec review checklist, Gate B — Code review checklist, Objective, Phase 4 — Legacy Wright audit command, Subagent dispatch packet — Phase 4, Subagent task breakdown (+5 more)

### Community 156 - "test_editorial_op_modules.py"
Cohesion: 0.26
Nodes (8): Task 1: Import-home contract tests, _body_line_count(), _local_functions(), test_bt_edit_record_exported_from_wyrdcraeft_models(), test_bt_edit_record_imports_from_models_dictionary(), test_editorial_op_method_bodies_within_line_budget(), test_merger_constructor_only_resolver_and_block_builder(), test_services_dictionary_does_not_export_bt_edit_record()

### Community 157 - "test_create_app_closes_service_when_unready"
Cohesion: 0.67
Nodes (3): Review Focus, Task 1: Browse readiness on the query service, test_create_app_closes_service_when_unready()

### Community 158 - "Path"
Cohesion: 0.11
Nodes (10): _canonical_mark_diacritics_db_path(), _mark_diacritics_derived_path(), _read_mark_diacritics_source(), reading_convert(), reading_group(), reading_mark_diacritics(), _require_mark_diacritics_database(), _resolve_mark_diacritics_paths() (+2 more)

### Community 159 - "Canonical wyrdcraeft.sqlite3"
Cohesion: 0.08
Nodes (24): BTSpellingNormalizer, Canonical wyrdcraeft.sqlite3, ADR 0013 Index Population Gate, ADR 0014 Browse TUI Is a Shell, Dictionary Browse Search, Startup Database Readiness, Wright Morph Catalog, normalize_old_english (+16 more)

### Community 160 - "seeded_lexicon_db"
Cohesion: 0.21
Nodes (5): _inflection_code_id(), lexicon_db_connection(), lexicon_db_path(), _noun_pos_id(), seeded_lexicon_db()

### Community 161 - "AGENTS.md"
Cohesion: 0.18
Nodes (9): AGENTS.md, Architecture (Required), AWS Interaction, Documentation Contract (Required), graphify, Implementation Priority (Required), Post-Implementation Quality Gate (Required), Project Structure (Mandatory) (+1 more)

### Community 162 - "Mission: Machine Assistance For Old English Work"
Cohesion: 0.25
Nodes (6): New applied learning goal: difficult Old English OCR to structured data, Constraints, Mission: Machine Assistance For Old English Work, Out of scope, Success looks like, Why

### Community 163 - "Dictionary Context"
Cohesion: 0.25
Nodes (8): Dictionary Context, Inputs And Outputs, Invariants And Sharp Edges, Key Files, Main CLI Entrypoints, Primary Python Entrypoints, Related Docs, What This Capability Does

### Community 164 - "Phase D — Drop Legacy Form String Columns"
Cohesion: 0.13
Nodes (13): Phase D — Commit, Phase D — Drop Legacy Form String Columns, Phase D — Gate A: Spec review checklist, Phase D — Gate B: Code review checklist, Phase D validation, Post-phase checklist (coordinator), Task 1: Alembic migration `20260706_04`, Task 2: Sink + query path cleanup (+5 more)

### Community 165 - "Phase 1 — Reference Catalog Tables"
Cohesion: 0.15
Nodes (13): Phase 1 completion checklist, Phase 1 — Gate A: Spec review, Phase 1 — Gate B: Code review, Phase 1 — Reference Catalog Tables, Task 1: Alembic migration, Task 2: SQLAlchemy models, Task 3: Fixture loader, Task 4: Build integration (+5 more)

### Community 166 - "Phase 3 — Browse Wright § text pane"
Cohesion: 0.17
Nodes (12): Acceptance criteria, Exact files likely touched, Gate A — Spec review checklist, Gate B — Code review checklist, Objective, Phase 3 — Browse Wright § text pane, Subagent dispatch packet — Phase 3, Subagent task breakdown (+4 more)

### Community 167 - "Global Constraints"
Cohesion: 0.17
Nodes (11): Global Constraints, Remove OCR Pipeline (ADR 0007) Implementation Plan, Task 1: Sever CLI registration of the OCR command group, Task 2: Delete the OCR CLI module and its dedicated tests, Task 3: Delete the OCR proxy service and its tests, Task 4: Delete the OCR pipeline service and its tests, Task 5: Delete `scripts/ocr/` and its `pyproject.toml` entry point, Task 6: Drop OCR-only dependencies and the `ocr_integration` pytest marker (+3 more)

### Community 169 - "Slice 2: Normalized Title Join Index ⏳ NEXT"
Cohesion: 0.17
Nodes (7): Considered Options, Slice 2: Normalized Title Join Index ⏳ NEXT, Task 12: BTQueryService preload + resolve_all, Task 13: Lexicon form stream uses resolve_one, Task 14: Morphology dictionary join regression, Task 15: CONTEXT glossary update, Task 16: Slice 2 quality gate

### Community 170 - "Old English grammar course notes"
Cohesion: 0.26
Nodes (11): a-mutation, Analogy, Assimilation, Breaking, Gemination, o-mutation, Learning record 0001: starting point, Historical linguistics for Old English study (+3 more)

### Community 171 - "Session: Morphology Wright Catalog — Phase 2 complete"
Cohesion: 0.12
Nodes (10): Architecture, Known limitations (deferred), Next, Session: Morphology Wright Catalog — Phase 2 complete, Summary, Validation, Files changed, Phase 1 Morph-Class Browse Report (+2 more)

### Community 172 - "format_sense_display_label"
Cohesion: 0.22
Nodes (3): Task 1: POS + inflection seed fixtures, TestSenseDisplayLabels, format_sense_display_label()

### Community 174 - "SenseTreeNormalizer"
Cohesion: 0.14
Nodes (14): ADR 0007 OCR pipeline moves to bochord, Unicode-aware BT display lowercasing, BT entry lead_gloss, BTParseWarning, BT sense node kinds, BT v2 hard cutover, BT V2 Parser And Schema Migration Spec, LLM and unstructured leave source convert Plan (+6 more)

### Community 175 - "wyrdcraeft"
Cohesion: 0.18
Nodes (11): All other code, Bosworth-Toller Old English Dictionary, Canonical database, Contributing, Contributing, Licensing and Provenance, Documentation, Features, Installation (+3 more)

### Community 176 - "Variant Import Dry Run"
Cohesion: 0.17
Nodes (10): ADR 0016 Macron Index Variants Are Own Entries, ADR 0017 Import BT Variants, ADR 0018 Warn On Non-Normalizing Forms, Variant Import, diacritic import-variants Release Note, source mark-diacritics, diacritic add, diacritic disambiguate (+2 more)

### Community 177 - "models/dictionary.py"
Cohesion: 0.05
Nodes (16): _golden_sense_matches(), _load_golden(), segmenter(), sense_tree_normalizer(), TestEntryGenderPromotion, TestSenseTreeNormalizer, BTSense, promote_entry_gender_from_senses() (+8 more)

### Community 178 - "Morphology generation flow (concept)"
Cohesion: 0.20
Nodes (10): GeneratorSession, LemmaMorphClassAssigner, MorphologyCatalogLoader, Morphology generation flow (concept), GeneratorSession.load_all(), LemmaMorphClassAssigner.assign_all(), MorphologyCatalogLoader.ensure_seeded(), ParadigmClassMapper (+2 more)

### Community 179 - "Phase 2 — Wright § Text Ingest Report"
Cohesion: 0.15
Nodes (11): Files changed, Implementation notes, Manual spot-check, Phase 2 — Wright § Text Ingest Report, Summary, Task 2.1 — Markdown § parser, Task 2.2 — WrightSectionTextIngester, Task 2.3 — CLI subcommand (+3 more)

### Community 180 - "test_db_legacy_reset.py"
Cohesion: 0.19
Nodes (4): test_legacy_bootstrap_failure_restores_cleanly_and_raises_typed_error(), test_legacy_morphology_db_is_backed_up_then_requires_rebuild(), DatabaseMigrationError, LegacyDatabaseResetRequired

### Community 181 - "Diacritic Context"
Cohesion: 0.29
Nodes (7): Diacritic Context, Inputs And Outputs, Key Files, Main CLI Entrypoints, Primary Python Entrypoints, Related Docs, What This Capability Does

### Community 183 - "typing"
Cohesion: 0.03
Nodes (34): Task 2: SQLAlchemy reference models, Task 4: Delete dictionary LLM repair, test_parse_warning_jsonl_round_trip(), test_build_index_from_bt_extracts_and_dedupes(), Base, _empty_prompt(), _noop_echo(), BackupStateStore (+26 more)

### Community 184 - "WordPartSplitter"
Cohesion: 0.07
Nodes (16): Compound elements, Consequences, Considered Options, Order of work, Palatalization dots mark the sound outcome, The c rules, The g rules, The palatalization overrides (+8 more)

### Community 185 - "_normalize_query"
Cohesion: 0.25
Nodes (4): _normalize_query(), _normalized_affix_match(), _QueryKeys, _rank_candidate()

### Community 186 - "Slice 1: Lexicon Rebuild → SQLAlchemy Core ✅"
Cohesion: 0.20
Nodes (10): Slice 1: Lexicon Rebuild → SQLAlchemy Core ✅, Task 10: Slice 1 quality gate, Task 1: Inventory sqlite3 call sites in lexicon build, Task 2: Replace rebuild entry transaction, Task 3: Clear lexicon tables via Core delete, Task 4: Source verification and counts via Core select, Task 6: Entry load + insert via Core, Task 7: Form stream without TEMP table (+2 more)

### Community 187 - "The Old English corpus is a canonical Obsidian vault"
Cohesion: 0.33
Nodes (5): Consequences, Considered options, Context, Decision, The Old English corpus is a canonical Obsidian vault

### Community 188 - "Definition lines join senses with semicolons"
Cohesion: 0.17
Nodes (10): Consequences, Considered Options, Copying, Definition lines join senses with semicolons, Reading, Definition Line Implementation Plan, File map, Global Constraints (+2 more)

### Community 189 - "README"
Cohesion: 0.40
Nodes (5): README, README Canonical SQLite, README Python 3.11-3.13, Wright and Wright Old English Grammar 1908, Read the Docs Configuration

### Community 190 - "Lexicon Build Monitor Implementation Plan"
Cohesion: 0.33
Nodes (6): Execution Handoff, File Map, Lexicon Build Monitor Implementation Plan, Notes for Implementer, LexiconBuildController, LexiconBuildMonitorApp

### Community 191 - "sys"
Cohesion: 0.06
Nodes (12): TestCreateProgress, TestPrintError, TestPrintSuccess, _normalize_option_key_sequences(), _prompt_attested_form(), _prompt_modern_meaning(), _prompt_pos_code(), _prompt_text_input() (+4 more)

### Community 192 - "Phase 2 — Wright § text ingest"
Cohesion: 0.15
Nodes (13): Acceptance criteria, Exact files likely touched, Gate A — Spec review checklist, Gate B — Code review checklist, Objective, Phase 2 — Wright § text ingest, Subagent dispatch packet — Phase 2, Subagent task breakdown (+5 more)

### Community 193 - "ConfigurationError"
Cohesion: 0.32
Nodes (3): ConfigurationError, FileError, OejsonextractorError

### Community 194 - "test_wright_section_text.py"
Cohesion: 0.05
Nodes (21): Self-review, Locked constraints (do not re-litigate), test_from_db_path_uses_isolated_database(), catalog_db(), test_ingest_result_counts_and_warnings(), test_ingester_force_overwrites_existing_text(), test_ingester_is_idempotent_without_force(), test_ingester_updates_null_sections() (+13 more)

### Community 195 - "test_cli_convert.py"
Cohesion: 0.29
Nodes (4): test_convert_command_missing_source(), test_convert_command_no_llm(), test_convert_rejects_http_source(), test_convert_rejects_use_llm_flag()

### Community 196 - "Morph Class Browse Surfacing + Wright Audit — Implementation Plan"
Cohesion: 0.12
Nodes (16): Acceptance criteria, Coordinator quick reference — phase order summary, Exact files likely touched, Explicitly deferred (not in this plan), Final whole-branch review, Gate A — Spec review checklist, Gate B — Code review checklist, Global risks (+8 more)

### Community 197 - "_format_row_prefix"
Cohesion: 0.20
Nodes (5): BlankLegacyButClassifiedIssue, _format_blank_but_classified_issue(), _format_row_prefix(), _format_unclassified_issue(), UnclassifiedIssue

### Community 198 - "Machine Assistance For Old English Work Resources"
Cohesion: 0.40
Nodes (4): Gaps, Knowledge, Machine Assistance For Old English Work Resources, Wisdom (Communities)

### Community 200 - "Capability Map"
Cohesion: 0.10
Nodes (12): ADRs, Boundary, Canonical Terms, Capability Map, Context Docs, Dictionary browse, Dictionary indexing, Key Flows (+4 more)

### Community 201 - "_display_legacy_wright"
Cohesion: 0.20
Nodes (5): ContradictionIssue, _display_legacy_wright(), _format_contradiction_issue(), _format_malformed_issue(), MalformedLegacyWrightIssue

### Community 202 - "sqlite3"
Cohesion: 0.27
Nodes (10): _index_with_attach(), _seed_forms_table(), test_attach_missing_db_fails_for_canonical_only_mode(), test_attach_preserves_forms_and_writes_bt_entries(), test_attach_rerun_is_idempotent_and_preserves_forms(), _run_index(), _seed_forms_table(), test_bt_entries_allow_duplicate_norm_key_pos() (+2 more)

### Community 203 - "Dictionary browse copies with `c` and previews the definition line"
Cohesion: 0.29
Nodes (6): Consequences, Considered Options, Copy, Dictionary browse copies with `c` and previews the definition line, Focus, Results preview

### Community 204 - "Review Focus"
Cohesion: 0.33
Nodes (5): Dictionary Browse UI Redesign Implementation Plan, Global Constraints, Review Focus, Task 0: Baseline, Task 8: Verification

### Community 205 - "settings.md"
Cohesion: 0.11
Nodes (17): ADR 0007, ADR 0010, CONTEXT.md glossary, Before exploring, read these, Domain Docs, File structure, Flag ADR conflicts, Use the glossary's vocabulary (+9 more)

### Community 206 - "Lesson 0003: Pronouncing Old English Letters"
Cohesion: 0.28
Nodes (9): Dotted ċ and ġ, Lesson 0003: Pronouncing Old English Letters, Mitchell and Robinson, A Guide to Old English, Hard-PDF OCR failure modes, Old English c pronunciation, Old English sc and cg, Old English vowel length from macrons, Palatal (+1 more)

### Community 207 - "generation/query.py"
Cohesion: 0.03
Nodes (48): Current Migration Progress, Task 3: Sink propagation, _form_row(), _insert_bt_entry(), _insert_bt_variant(), _seed_abbod_noun_form(), _seed_abbod_noun_form_with_catalog(), _seed_catalog_morph_class_assignment() (+40 more)

### Community 208 - "test_variant_filter.py"
Cohesion: 0.25
Nodes (5): test_load_ignores_comments_blanks_and_bom(), test_missing_stoplist_logs_a_warning(), test_packaged_stoplist_has_the_sigla_and_numerals(), test_reject_reason(), test_within_gate()

### Community 210 - "source_db.py"
Cohesion: 0.33
Nodes (3): make_lexicon_source_db(), seed_bt_tables(), seed_forms()

### Community 211 - "normalized_title + lexicon browse — checkpoint 2026-07-03T12:15"
Cohesion: 0.33
Nodes (5): Done this session, Gates, normalized_title + lexicon browse — checkpoint 2026-07-03T12:15, Ready to commit, User requirement (confirmed)

### Community 213 - "Bosworth-Toller Anglo-Saxon Dictionary"
Cohesion: 0.33
Nodes (6): wyrdcraeft.models.bosworth_toller, Dictionary Architecture, Bosworth-Toller Assist Pane, Macron Index Disambiguation Session, Bosworth-Toller Anglo-Saxon Dictionary, Germanic Lexicon Project

### Community 215 - "11. Phase briefs"
Cohesion: 0.25
Nodes (8): 11. Phase briefs, Phase 01: Event models and runtime skeleton, Phase 02: Builder event/cancel contract, Phase 03: Stream forms, Phase 04: Stream search keys, Phase 05: Build monitor TUI, Phase 06: CLI and plain renderer, Phase 07: Docs and verification

### Community 216 - "extract_ambiguity_labels.py"
Cohesion: 0.39
Nodes (4): git(), load(), main(), test_dictionary_query_prints_migration_complete_before_click_error()

### Community 217 - "Phase 3 — Forms Link, Query, and Lexicon Surfacing"
Cohesion: 0.22
Nodes (9): Future (post Phase 3), Phase 3 — Forms Link, Query, and Lexicon Surfacing, Phase 3 — Gate A: Spec review, Phase 3 — Gate B: Code review, Phase 3 validation, Task 1: Schema migration, Task 2: Sink propagation, Task 4: Lexicon read model (optional in same phase) (+1 more)

### Community 218 - "Orchestrator Checkpoint"
Cohesion: 0.15
Nodes (13): Alembic startup readiness gate, Lexicon build-monitor orchestrator checkpoint, Active blockers, Last 3 log events, Locked decisions, Orchestrator Checkpoint, Phase status, Resume here (+5 more)

### Community 219 - "Morphology Generation Correctness"
Cohesion: 0.50
Nodes (3): ADR 0012 Not Perl-Parity-Bound, Wright 1925 Old English Grammar, Changelog ADR 0012

### Community 221 - "Quickstart guide"
Cohesion: 0.17
Nodes (17): wyrdcraeft diacritic, wyrdcraeft dictionary, wyrdcraeft morphology, wyrdcraeft settings, wyrdcraeft source, wyrdcraeft settings CLI command doc, wyrdcraeft source convert CLI command doc, Configuration: Command Line Tool guide (+9 more)

### Community 222 - "LLM and unstructured leave source convert Plan"
Cohesion: 0.20
Nodes (11): ADR 0019, BTLineParser.raw_variants, BT variant junk filter and similarity gate, BTVariantImporter, _confirm_form_matches_key, Diacritic Write Commands Warn on Mismatched Forms Plan, _Letter parse model, DiacriticTransfer.mark_pattern (+3 more)

### Community 223 - "`diacritic` write commands warn on forms that do not match their key"
Cohesion: 0.40
Nodes (5): Consequences, Considered options, Decisions, `diacritic` write commands warn on forms that do not match their key, Implementation notes

### Community 224 - "NormalizedTitleJoinIndex"
Cohesion: 0.05
Nodes (26): Task 2: Form FK resolver service, Alembic owns lexicon DDL, Locked decisions (human, this session), Rebuild semantics, Slice 2 (unchanged from plan), When `lexicon build` is still required, Background, Explicit non-goals (+18 more)

### Community 225 - "Latin words are left unmarked, and mark-diacritics needs the dictionary database"
Cohesion: 0.25
Nodes (7): Consequences, Considered Options, Finding Latin runs, Latin words are left unmarked, and mark-diacritics needs the dictionary database, The database requirement, The Latin form list, Token classes

### Community 227 - ".build_index_from_bt"
Cohesion: 0.17
Nodes (5): main(), Consequences, Considered options, Decisions, Macron index: variants are their own entries; the packaged index is repaired, not regenerated

### Community 229 - "Reference 0005: OCR Structuring Checklist"
Cohesion: 0.17
Nodes (19): ALTO, Character Error Rate (CER), Correction overlay, hOCR, Lesson 0004: Lossless OCR Pipeline for Difficult PDFs, Normalized OCR text, OCR-D Workflow Guide, OCR layout evidence (+11 more)

### Community 230 - "Task 1: Define Build Event Models"
Cohesion: 0.22
Nodes (9): Task 1: Define Build Event Models, Task 2: Build Shared Runtime Controller, Task 3: Expand `rebuild_lexicon(...)` Contract for Events and Cancel, Task 4: Stream `forms` Into TEMP Staging With Live Heartbeats, Task 5: Build Search Keys From Inserted Tables and Let SQLite Dedupe, Task 6: Build the Textual Monitor App, Task 7: Wire Plain Renderer and CLI Entry Point, Task 8: Clean Up Legacy Progress Wiring and Update Docs (+1 more)

### Community 231 - "_static_text"
Cohesion: 0.11
Nodes (24): Task 5b: Sectioned entry column, _column_section_ids(), _etymology_grid(), _insert_rich_entry(), _key_value_rows(), _open_entry(), _patch_details(), _section_label_texts() (+16 more)

### Community 232 - "BT Dictionary Structuring Workflow runbook"
Cohesion: 0.83
Nodes (4): data/oe_bt.txt Bosworth-Toller OCR source file, BT Dictionary Structuring Workflow runbook, Generating the canonical macron list runbook, Bosworth-Toller dictionary corpus sample test fixture

### Community 233 - "Phase 2 — Lemma Morph Class Assignment"
Cohesion: 0.22
Nodes (9): Cleanup (optional same PR or follow-up), Phase 2 — Gate A: Spec review, Phase 2 — Gate B: Code review, Phase 2 — Lemma Morph Class Assignment, Phase 2 validation, Task 1: Schema + migration, Task 2: POS normalization helper, Task 3: Paradigm exemplar registry (+1 more)

### Community 234 - "test_cli_diacritic_import_variants.py"
Cohesion: 0.52
Nodes (6): _run(), test_apply_adds_new_keys_and_keeps_everything_else(), test_apply_twice_adds_nothing_the_second_time(), test_dry_run_writes_the_report_but_not_the_index(), test_missing_index_is_a_clean_error(), test_missing_source_is_a_clean_error()

### Community 238 - "Morphology Dictionary: Adjectives, Verbs, Participles, Numerals, Adverbs, Nouns"
Cohesion: 0.50
Nodes (4): Morphology Dictionary: Adjectives, Verbs, Participles, Numerals, Adverbs, Nouns, Manual Strong-Verb Inflected Forms Table, Adverb Comparison Paradigm Table, Old English Prefix/Preposition Word List

### Community 242 - "_load_folded_word_list"
Cohesion: 0.67
Nodes (3): GPalatalizer Reads g/frontal.txt Plan, FRONTAL_G_EXCEPTIONS union into frontal.txt, _load_folded_word_list

### Community 243 - "Python coding standards"
Cohesion: 0.67
Nodes (3): Python coding standards, Contributing guide, Napoleon docstring quality gate (make napoleon-gate)

### Community 290 - "`diacritic` CLI imports BT variants as their own index entries"
Cohesion: 0.33
Nodes (6): Consequences, Considered options, Decisions, `diacritic` CLI imports BT variants as their own index entries, Implementation notes, Open questions

### Community 292 - "normalized_title — checkpoint 2026-07-03T12:10"
Cohesion: 0.40
Nodes (4): Done, Gates (2026-07-03 follow-up), normalized_title — checkpoint 2026-07-03T12:10, Remain

### Community 299 - "Standard JSON Representation for Old English Texts (schema spec)"
Cohesion: 0.29
Nodes (7): Standard JSON Representation for Old English Texts (schema spec), Alfred's preface to Gregory's Pastoral Care (test fixture, prose+verse), Beowulf (Wyatt edition) test fixture text, Cædmon's Hymn narrative (Bede) test fixture, Solomon and Saturn dialogue sample lines test fixture, Solomon and Saturn dialogue test fixture, Beowulf opening lines test fixture (poetry)

### Community 301 - "Settings Context"
Cohesion: 0.29
Nodes (7): Inputs And Outputs, Key Files, Main CLI Entrypoints, Primary Python Entrypoints, Related Docs, Settings Context, What This Capability Does

### Community 303 - "models/__init__.py"
Cohesion: 0.15
Nodes (12): sample_doc(), test_expected_json_is_schema_valid(), test_tei_roundtrip_minimal_prose(), test_tei_roundtrip_minimal_verse_dialogue(), Line, OldEnglishText, walk(), walk() (+4 more)

### Community 307 - "Standard Elements, Ambiguity Policy and Acceptance Fixture Implementation Plan"
Cohesion: 0.16
Nodes (8): Addendum: Task 5, Global Constraints, Rulings to confirm (made while planning), Scope: what this plan does not do, Standard Elements, Ambiguity Policy and Acceptance Fixture Implementation Plan, Task 3: Ambiguity policy and visible guesses (ADR 0019 decisions 4, 5, 6), Task 4: Acceptance fixture and ADR notes (ADR 0019 decision 8), test_auto_policy_rarely_marks_a_homograph()

### Community 310 - "_extract_gender_person_number"
Cohesion: 0.40
Nodes (3): _append_unique(), _extract_gender_person_number(), _ordered_distinct()

### Community 311 - "_t"
Cohesion: 0.60
Nodes (4): dialogue_text(), prose_text(), _t(), verse_text()

### Community 322 - "7. Context compaction"
Cohesion: 0.67
Nodes (3): 7. Context compaction, Checkpoint template, Compact protocol

### Community 323 - "8. Model selection"
Cohesion: 0.67
Nodes (3): 8. Model selection, Default first-dispatch model, Retry policy

## Ambiguous Edges - Review These
- `Configuration file format ambiguity` → `Configuration: Command Line Tool`  [AMBIGUOUS]
  doc/source/overview/configuration_cli.rst · relation: defines
- `Configuration file format ambiguity` → `Quickstart guide`  [AMBIGUOUS]
  doc/source/overview/quickstart.rst · relation: references
- `directory-api-client template residue` → `Configuration: Command Line Tool`  [AMBIGUOUS]
  doc/source/overview/configuration_cli.rst · relation: references
- `directory-api-client template residue` → `Installation`  [AMBIGUOUS]
  doc/source/overview/installation.rst · relation: references
- `Output format default ambiguity` → `Configuration: Command Line Tool`  [AMBIGUOUS]
  doc/source/overview/configuration_cli.rst · relation: defines
- `PVS6 device configuration residue` → `Installation`  [AMBIGUOUS]
  doc/source/overview/installation.rst · relation: references
- `tfmate name residue` → `Frequently Asked Questions`  [AMBIGUOUS]
  doc/source/overview/faq.rst · relation: references
- `Non-sigla tokens on the BT stoplist` → `ADR 0017`  [AMBIGUOUS]
  wyrdcraeft/etc/diacritic/bt_variant_stoplist.txt · relation: part_of
- `2026-07-03-lexicon-slice1-session-state.md` → `morphology.sqlite3 as lexicon database`  [AMBIGUOUS]
  docs/superpowers/handoffs/2026-07-03-lexicon-slice1-session-state.md · relation: supersedes
- `task-phase1-morph-class-browse-report.md` → `task-phase2-wright-text-ingest-report.md`  [AMBIGUOUS]
  doc/sessions/task-phase2-wright-text-ingest-report.md · relation: references
- `0019-ambiguity-is-judged-on-marks-and-resolved-by-policy.md` → `auto-policy precision on labeled ambiguity decisions`  [AMBIGUOUS]
  docs/adr/0019-ambiguity-is-judged-on-marks-and-resolved-by-policy.md · relation: measures
- `0019-ambiguity-is-judged-on-marks-and-resolved-by-policy.md` → `mark-diacritics order of operations`  [AMBIGUOUS]
  docs/adr/0019-ambiguity-is-judged-on-marks-and-resolved-by-policy.md · relation: defines
- `ADR 0020 Diphthong As One Unit` → `Diphthong As One Unit`  [AMBIGUOUS]
  CONTEXT.md · relation: related_to
- `CPalatalizer` → `sc Palatal Exception`  [AMBIGUOUS]
  doc/source/api/client.rst · relation: related_to
- `Madeleine Thompson` → `Thompson Changes Public Domain`  [AMBIGUOUS]
  THIRD_PARTY_NOTICES.md · relation: related_to
- `ADR 0017 Import BT Variants` → `Variant Import Dry Run`  [AMBIGUOUS]
  CONTEXT.md · relation: related_to
- `ADR 0018 Warn On Non-Normalizing Forms` → `Non-Normalizing Form Warning`  [AMBIGUOUS]
  CONTEXT.md · relation: related_to
- `Wright and Wright Old English Grammar 1908` → `Wright 1925 Old English Grammar`  [AMBIGUOUS]
  CONTEXT.md · relation: related_to
- `ADR 0019 Ambiguity Policy` → `mark-diacritics Ambiguity Policy`  [AMBIGUOUS]
  CONTEXT.md · relation: related_to
- `Completed Ambiguous Key` → `Macron-Index Curation`  [AMBIGUOUS]
  CONTEXT.md · relation: related_to
- `Macron-Index Curation` → `Mark Ambiguous Entry Completed`  [AMBIGUOUS]
  doc/source/overview/command_diacritic_disambiguate.rst · relation: related_to
- `The Seafarer (Old English poem, test fixture)` → `Old English Bosworth-Toller Dictionary Text`  [AMBIGUOUS]
  tests/fixtures/seafarer.txt · relation: conceptually_related_to
- `Packaged macron index oe_bt_macron_index.json` → `Differently cleaned macron-index source checkout`  [AMBIGUOUS]
  docs/adr/0016-macron-index-variants-are-own-entries-and-index-is-repaired-not-regenerated.md · relation: derived_from
- `ExtractionOrchestrator` → `wyrdcraeft`  [AMBIGUOUS]
  AGENTS.md · relation: related_to
- `regis_inspector Package Layout` → `wyrdcraeft`  [AMBIGUOUS]
  AGENTS.md · relation: related_to
- `wyrdcraeft` → `botocraft Before boto3`  [AMBIGUOUS]
  AGENTS.md · relation: related_to

## Knowledge Gaps
- **194 isolated node(s):** `Beowulf (Wyatt 1894)`, `West-Saxon Gospel of Mark`, `bt_edit_log`, `wyrdcraeft diacritic`, `wyrdcraeft morphology` (+189 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 3121 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **98 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Word` connect `Word` to `MorphologyGenerationFacade`, `Word`, `test_generation_branches.py`, `sound_dispatch_flow.py`, `noun.py`, `GenerationRunState`, `GeneratorSession`, `VerbFormGenerator`, `Phase 4 — Legacy Wright audit command`, `adj_forms.py`, `models/__init__.py`, `StrongVerbGenerator`, `typing`, `_WeakPainsg1DerivationContext`, `_WeakPrincipalPartContext`, `_WeakInfDerivationContext`, `_catalog_pos_from_word`, `LemmaMorphClassAssigner`, `create_engine`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Are the 60 inferred relationships involving `Word` (e.g. with `Decision` and `Decision`) actually correct?**
  _`Word` has 60 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Beowulf (Wyatt 1894)`, `West-Saxon Gospel of Mark`, `bt_edit_log` to the rest of the system?**
  _194 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `MorphologyGenerationFacade` be split into smaller, more focused modules?**
  _Cohesion score 0.047497446373850866 - nodes in this community are weakly interconnected._
- **Why does `cli()` connect `test_cli_dictionary.py` to `MorphologyCatalogLoader`, `sys`, `GeneratorSession`, `test_cli_commands.py`, `TestCLIGlobalOptions`, `cli`, `AGENTS.md`, `Settings`, `DatabaseStartupRuntime`, `Handoff: plan the g/c palatalization fix for mark-diacritics`, `Global Constraints`, `test_child_help_skips_database_gate`, `Settings Context`, `cli.py`, `The Old English corpus is a canonical Obsidian vault`, `sys`, `pytest`, `test_cli_convert.py`, `diacritics.py`, `Word`, `test_cli_diacritic.py`, `RawBlock`, `test_cli_diacritic_import_variants.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Configuration file format ambiguity` and `Configuration: Command Line Tool`?**
  _Edge tagged AMBIGUOUS (relation: defines) - confidence is low._
- **What is the exact relationship between `Configuration file format ambiguity` and `Quickstart guide`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._