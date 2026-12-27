# Graph Report - wyrdcraeft  (2026-12-27)

## Corpus Check
- 489 files · ~5,635,113 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 29 file(s) not represented in the graph (top: .gz 10, (none) 6, .tcss 2)

## Summary
- 7802 nodes · 19453 edges · 307 communities (222 shown, 85 thin omitted)
- Extraction: 85% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 2977 edges (avg confidence: 0.92)
- Token cost: 0 input · 812,551 output

## Graph Freshness
- Built from commit: `c756f5a3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- adj_forms.py
- ensure_parts_of_speech
- Word
- BTVariantImporter
- WeakVerbGenerator
- test_build_pipeline.py
- StrongVerbGenerator
- PalatalizationLexicon
- MorphologyCatalogLoader
- noun.py
- test_browse_tui.py
- snapshot_io.py
- VerbFormGenerator
- palatalization_accuracy.py
- WordPool
- GeneratorSession
- BTLineParser
- _open_entry
- test_generation_branches.py
- pytest
- sqlalchemy.py
- ParadigmTableSection
- etymology_display.py
- PalatalizationAccuracy
- models/dictionary.py
- DiacriticTransfer
- ExportError
- cli
- Spelling
- test_markup.py
- check_napoleon_gate.py
- BTTargetResolver
- PHONOLOGY
- BTEditorialMerger
- test_definition_line_cache.py
- test_assigner_branches.py
- Settings
- runtime.py
- Handoff: plan the g/c palatalization fix for mark-diacritics
- BTSenseSegmenter
- browse_results.py
- browse_tui.py
- ParadigmClassMapper
- Orchestrator Checkpoint
- Orchestration Guide
- typing
- DictionaryBrowseQueryService
- `GPalatalizer` Reads `g/frontal.txt` Implementation Plan
- browse_entry.py
- test_dictionary_cleanup.py
- CONTEXT.md
- test_schema.py
- diacritic_disambiguate.py
- Lexicon Architecture Docs Design
- test_cli_dictionary.py
- cli.py
- TEIExporter
- models/__init__.py
- TreeWriter
- SenseMetadataClassifier
- .from_text
- test_preflight.py
- DictionaryBrowseApp
- GoldenRecords
- PalatalizationRules
- SqliteIndexSink
- TEISourceLoader
- upgrade_canonical_db
- LeakCheck
- wiring.py
- diacritics.py
- File map
- requirements.txt
- wyrdcraeft
- MacronIndex
- BTAttestationStripper
- profile_adj_stage.py
- dictionary.md
- LemmaMorphClassAssigner
- BT V2 Parser And Schema Migration
- sqlite3
- DictionaryBuildPipeline
- test_palatalization_word_list.py
- Orchestration Guide
- WordPartSplitter
- OENormalizer
- rules_v2.py
- BTQueryService
- test_form_fk_resolver.py
- paradigm_sidebar.py
- test_cli_diacritic.py
- morphology.md
- create_engine
- Orchestration Guide
- test_inputs.py
- RawBlock
- test_local.py
- 0002-canonical-morphology-db-uses-startup-alembic-migrations.md
- BTEditorialMerger
- Lesson 0001: Sound Change and Reconstruction
- File Structure
- test_wright_audit.py
- Reference: Sound Terms for Historical Linguistics
- BT Dictionary Parser Rebuild Implementation Plan
- StandardElements
- test_build_runner_paths.py
- Morph Class Browse And Audit Design
- Task 9: Delete the wrapper chain (`verb_engine.py`, `generate_vbforms()`), clean up thin wrappers, wire the facade
- MorphologyGenerateProgressCoordinator
- BTSourceHeadwordCleaner
- dictionary.md
- test_palatalizer.py
- MorphologyStage
- Lexicon Browser BT V2 Adaptation Skeleton
- DefinitionLineCache
- Phase A — Unified Dictionary Build
- test_cli_morphology.py
- test_browse_prep_entry_has_no_forms_table
- wyrdcraeft dictionary build
- diacritic.py
- Wyrdcraeft Canonical DB Migration Implementation Plan
- Orchestration: Wyrdcraeft Canonical DB Migration
- isolated_morphology_app_data
- test_lemma_morph_assignment.py
- 0007-ocr-pipeline-moves-to-bochord.md
- File map
- Lesson 0002: Recognizing Old English Dialects in Writing
- Diacritic Marking
- test_variant_importer.py
- WrightSectionTextScreen
- test_db_backup.py
- _MainResultItem
- browse_entry.py
- Reference: Reconstruction Glossary
- Paradigm dispatch tables
- Standard JSON Representation for Old English Texts
- run_dictionary_browse
- Historical Linguistics for Old English Study Resources
- generation/query.py
- Execution order
- DictionaryBuildStage
- EntryColumn
- TestCLIGlobalOptions
- TestCLISettings
- _run_build_stages
- Morphology Wright catalog — Phase 1 session (2026-07-04)
- cli/morphology.py
- BTSpellingNormalizer
- Documentation Index
- paradigm_sidebar.py
- Dictionary browse shows an entry as one sectioned column
- test_ambiguity_policy_acceptance.py
- Contributor Covenant 3.0
- Wright nouns morphology fixture
- Phase 4 — Legacy Wright audit command
- test_editorial_op_modules.py
- requirements.txt
- Path
- Canonical wyrdcraeft.sqlite3
- DictionaryCorpusSampler
- AGENTS.md
- Mission: Machine Assistance For Old English Work
- seeded_lexicon_db
- Phase D — Drop Legacy Form String Columns
- Session: Morphology Wright Catalog — Phase 2 complete
- Phase 3 — Browse Wright § text pane
- Global Constraints
- Definition lines join senses with semicolons
- definition_line
- Old English grammar course notes
- Session: Morphology Wright Catalog — Phase 2 complete
- Phase A — Reference Tables and Dictionary POS FKs
- Configuration: Command Line Tool
- SenseTreeNormalizer
- wyrdcraeft
- Variant Import Dry Run
- models/dictionary.py
- Morphology generation flow (concept)
- task-phase2-wright-text-ingest-report.md
- .__init__
- Diacritic Context
- ._record_miss
- sqlalchemy.py
- Palatalization dots mark the sound outcome
- Session: Morphology Wright Catalog — Phase 2 complete
- Slice 1: Lexicon Rebuild → SQLAlchemy Core ✅
- The Old English corpus is a canonical Obsidian vault
- Dictionary browse copies with `c` and previews the definition line
- README
- env.py
- sys
- .get_details
- Decision
- test_cli_convert.py
- _row_to_morphology
- _ac_index
- .__init__
- Machine Assistance For Old English Work Resources
- Mark Ambiguous Entry Completed
- Phase B — Forms Foreign Keys (Legacy Strings Remain)
- definition_cache.py
- test_attach_morphology_db.py
- WrightAuditResult
- Review Focus
- settings.md
- TestCLIErrorHandling
- morphology/test_query_service.py
- wyrdcraeft Context
- .infer_missing_pos
- source_db.py
- normalized_title + lexicon browse — checkpoint 2026-07-03T12:15
- FormWriter
- Bosworth-Toller Anglo-Saxon Dictionary
- .apply
- BT Usage-vs-Sense Cleanup Handoff
- extract_ambiguity_labels.py
- Phase 3 — Forms Link, Query, and Lexicon Surfacing
- test_cli.py
- Morphology Generation Correctness
- ._aggregate_confidence
- Quickstart guide
- MorphologySetupStep
- `diacritic` write commands warn on forms that do not match their key
- normalize_morphology_title
- Latin words are left unmarked, and mark-diacritics needs the dictionary database
- TestCLIVersion
- Macron index: variants are their own entries; the packaged index is repaired, not regenerated
- upgrade_canonical_db
- Reference 0005: OCR Structuring Checklist
- Task 1: Define Build Event Models
- _open_entry
- BT Dictionary Structuring Workflow runbook
- Phase 2 — Lemma Morph Class Assignment
- test_create_app_closes_service_when_unready
- Section
- entry_to_dict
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
- browse_theme.py
- definition_line.py
- 0001-starting-point.md
- ipa-play.js
- _collect_widget_ids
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
- require_populated_dictionary_index
- TestCLISettingsCreate
- normalized_title — checkpoint 2026-07-03T12:10
- test_child_help_skips_database_gate
- ADR 0009
- Orchestrator Checkpoint
- .all_lines
- .all_sentences
- Standard JSON Representation for Old English Texts (schema spec)
- 0024-the-old-english-corpus-belongs-to-another-project.md
- test_ocr_command_group_removed
- models/__init__.py
- _mock_bt_lookup
- _sense_from_row
- forms.py

## God Nodes (most connected - your core abstractions)
1. `Word` - 157 edges
2. `cli()` - 146 edges
3. `GeneratorSession` - 143 edges
4. `create_dictionary_browse_app()` - 96 edges
5. `WeakVerbGenerator` - 92 edges
6. `BTSenseSegmenter` - 84 edges
7. `OENormalizer` - 79 edges
8. `BTLineParser` - 77 edges
9. `DictionaryBrowseApp` - 74 edges
10. `WordPool` - 70 edges

## Surprising Connections (you probably didn't know these)
- `Invariants And Sharp Edges` --references--> `FormsEntryRelinker`  [INFERRED]
  docs/context/dictionary.md → wyrdcraeft/services/dictionary/forms_entry_relinker.py
- `Production code grows public seams; its behavior does not change` --references--> `PalatalizationAccuracy`  [INFERRED]
  docs/adr/0031-palatalization-export-is-the-production-answer-key.md → wyrdcraeft/services/palatalization/accuracy.py
- `Consequences` --references--> `VerbFormGenerator`  [INFERRED]
  docs/adr/0009-morphology-generation-class-refactor.md → wyrdcraeft/services/morphology/generation/verb_forms.py
- `Phase 1: Persistence Skeleton and Canonical Path` --references--> `Base`  [INFERRED]
  docs/superpowers/plans/2026-06-30-wyrdcraeft-canonical-db-migration.md → wyrdcraeft/db/base.py
- `Task 1: Schema migration` --references--> `Form`  [INFERRED]
  doc/plans/morphology-wright-catalog/phase-3-forms-link-and-query.md → wyrdcraeft/models/sqlalchemy.py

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

## Communities (307 total, 85 thin omitted)

### Community 0 - "adj_forms.py"
Cohesion: 0.05
Nodes (22): Task 7: Migrate `generation/adj_forms.py` (largest, most delicate — 2 scalar writes), Task 11: Build paradigm-dispatch tables for `NounFormGenerator` and `AdjectiveFormGenerator`, Task 5: `AdjectiveFormGenerator`, _adj_print(), AdjectiveFormGenerator, _build_adjective_formhash(), _build_comparative_title_array(), _build_superlative_title_array() (+14 more)

### Community 1 - "ensure_parts_of_speech"
Cohesion: 0.06
Nodes (33): Task 4: POS resolver helpers, test_catalog_pos_from_bt_pos_cli_aliases(), test_catalog_pos_from_bt_pos_join_values(), test_catalog_pos_from_bt_pos_raises_for_unmapped(), test_catalog_pos_from_wordclass(), test_catalog_pos_from_wordclass_unknown_returns_none(), test_pos_id_from_bt_pos(), test_pos_id_from_bt_pos_raises_for_unknown_value() (+25 more)

### Community 2 - "Word"
Cohesion: 0.05
Nodes (7): Task 6: Migrate `generation/noun_forms.py`, Task 4: `NounFormGenerator`, Word, _build_stem_daeg_pl(), _is_ge_collective(), _noun_print(), NounFormGenerator

### Community 3 - "BTVariantImporter"
Cohesion: 0.05
Nodes (21): Implementation notes, Invariants And Sharp Edges, BT Variant Importer Implementation Plan, Global Constraints, Review Focus, Rulings to confirm (made while planning), Scope: what this plan does not do, Task 2: `BTVariantFilter` and the stoplist (ADR 0017 decision 4) (+13 more)

### Community 4 - "WeakVerbGenerator"
Cohesion: 0.02
Nodes (58): common.py and verb_engine.py cycle, GeneratorSession WordPool and GenerationRunState Split Plan, ADR 0009: Collapse morphology generation callback-soup into PoS generator classes, Alternatives Considered, Consequences, Decision, Status, File Structure (+50 more)

### Community 5 - "test_build_pipeline.py"
Cohesion: 0.19
Nodes (17): build_pipeline_db(), _fetch_entry_id(), _fetch_entry_pos(), _fetch_form_entry_id(), _insert_form(), _pos_id(), test_dictionary_build_finish_event_uses_stage_total(), test_dictionary_build_pipeline_ensures_schema_and_rebuilds_dictionary_on_empty_db() (+9 more)

### Community 6 - "StrongVerbGenerator"
Cohesion: 0.06
Nodes (6): Task 7: Migrate strong verb generation into `StrongVerbGenerator`, Task 2: Split modules, retarget callers, delete `common.py`, test_add_participle_to_adjectives_respects_prefix_numeric_match(), _StrongInfDerivationContext, _StrongPrincipalPartContext, StrongVerbGenerator

### Community 7 - "PalatalizationLexicon"
Cohesion: 0.08
Nodes (7): test_committed_fixtures_keep_their_code_points(), test_lexicon_data_lines_strip_comments(), palatalizer(), _bare_of_key(), _index_by_bare(), _key_has_macron(), PalatalizationLexicon

### Community 8 - "MorphologyCatalogLoader"
Cohesion: 0.07
Nodes (15): Loader behavior, catalog_db(), test_catalog_loader_ensure_seeded_refresh(), test_catalog_loader_ensure_seeded_skips_when_populated(), test_catalog_loader_is_idempotent(), test_catalog_loader_populates_recognition_hints_json(), test_catalog_loader_refresh_replaces_stale_rows(), test_catalog_loader_rejects_missing_morph_class_fields() (+7 more)

### Community 9 - "noun.py"
Cohesion: 0.06
Nodes (20): _append_short_syllable_front_vowel_heuristic(), _append_suffix_heuristics(), _append_terminal_a_heuristic(), _append_terminal_e_heuristic(), _apply_noun_heuristics(), _assign_by_wright(), _assign_from_advanced_stem(), _assign_from_simple_stem() (+12 more)

### Community 10 - "test_browse_tui.py"
Cohesion: 0.10
Nodes (64): Task 5a: Theme, pane borders and results rows, Task 7: Copy key, focus model and results preview, _focused_id(), _insert_copyme(), _insert_entry(), _insert_twins(), _insert_two_senses_out_of_path_order(), _result_rows() (+56 more)

### Community 11 - "snapshot_io.py"
Cohesion: 0.09
Nodes (23): Global Constraints, main(), _mypy_baseline(), _runtime_baseline_ms(), _sha256_rows(), assert_snapshot_parity(), full_flow_rows(), canonical_sort_rows() (+15 more)

### Community 12 - "VerbFormGenerator"
Cohesion: 0.07
Nodes (22): Consequences, Considered options, Engines, not OE conjugation classes, Module map, Verb generators leave `common.py`, Task 6: Migrate `paradigm_flow.py`'s traversal logic into `VerbFormGenerator`, Task 8: Migrate weak verb generation into `WeakVerbGenerator`, _make_part() (+14 more)

### Community 13 - "palatalization_accuracy.py"
Cohesion: 0.05
Nodes (19): _accuracy_table(), _counter_text(), _error_sections(), main(), _parse_args(), _print_misses(), _render_rst(), _require_database() (+11 more)

### Community 14 - "WordPool"
Cohesion: 0.03
Nodes (48): Context, Task 3: Migrate the shared sink + row-emission leaf layer onto `GenerationRunState`/`WordPool`, Task 4: Migrate `generation/adv_forms.py` (smallest generator — proves the pattern end to end), Task 5: Migrate `generation/num_forms.py`, Task 8: Migrate the verb path (`common.py`'s `VerbFormGenerator`, `verb_engine.py`, `participles.py`), _make_word(), test_session_composes_word_pool_and_run_state(), test_word_pool_append_participle() (+40 more)

### Community 15 - "GeneratorSession"
Cohesion: 0.04
Nodes (31): Architecture review — 2026-08-01, Decision, Status, File Structure, GeneratorSession → WordPool + GenerationRunState Split Implementation Plan, Global Constraints, Task 1: Introduce `WordPool` + `GenerationRunState`, compose `GeneratorSession` from them, Task 9: Final orchestration cleanup — `progress.py`, `build_runner.py`, remaining tests (+23 more)

### Community 16 - "BTLineParser"
Cohesion: 0.03
Nodes (39): _entry_to_dict(), main(), _parse_and_segment(), _load_manifest(), test_corpus_sample_lines_parse_without_raising(), test_corpus_sample_manifest_and_line_count_bounds(), _entry_to_comparable(), _load_golden() (+31 more)

### Community 17 - "_open_entry"
Cohesion: 0.09
Nodes (33): Consequences, Considered Options, Dictionary browse forms wrap and are never truncated, Rendering, Switching, Upstream gap, not fixed here, Task 6: Wrapping forms and switching, _active_tabs() (+25 more)

### Community 18 - "test_generation_branches.py"
Cohesion: 0.04
Nodes (55): parse_form_output(), _base_formhash(), _make_word(), _RecordingSink, _strong_generator(), _strong_inf_context(), _strong_principal_context(), test_build_participle_adjective_sanitizes_fields() (+47 more)

### Community 19 - "pytest"
Cohesion: 0.06
Nodes (32): test_generation_common_module_is_removed(), test_strong_verb_generator_imports_from_strong_verb_forms(), test_verb_form_generator_imports_from_verb_forms(), test_weak_verb_generator_imports_from_weak_verb_forms(), test_get_app_data_path_platform_defaults(), test_get_app_data_path_settings_override(), test_get_app_data_path_unsupported_platform(), test_get_canonical_db_path_creates_parent() (+24 more)

### Community 20 - "sqlalchemy.py"
Cohesion: 0.03
Nodes (31): downgrade(), upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), downgrade(), upgrade() (+23 more)

### Community 21 - "ParadigmTableSection"
Cohesion: 0.08
Nodes (16): _adjective(), test_fitted_table_never_exceeds_the_pane(), test_merge_keeps_tables_with_one_feature_column(), test_narrow_form_column_leaves_its_room_to_the_wide_one(), test_narrow_pane_merges_label_and_person(), test_secondary_axis_keeps_degree_order_when_strong_lacks_comparative(), test_selection_stops_at_the_ends_and_reports_missing_combination(), test_wide_pane_keeps_every_column_at_natural_width() (+8 more)

### Community 22 - "etymology_display.py"
Cohesion: 0.06
Nodes (34): Task 1: Etymology source labels go in the Lang column, test_for_entry_puts_source_labels_in_lang_column(), test_format_etymology_display_renders_table_headers(), test_misplaced_attestation_is_flagged(), test_mixed_attestation_and_cognates_split(), test_parse_cognate_chain_with_citation(), test_parse_colon_separated_lang_chain(), test_parse_multiple_german_cognates() (+26 more)

### Community 23 - "PalatalizationAccuracy"
Cohesion: 0.09
Nodes (13): lexicon(), scorer(), _SkipFirstToken, skipping_scorer(), test_lines_report_every_scored_segment(), test_score_counts_words_dots_and_sources(), test_skipped_tokens_keep_their_index_and_hyphens_split(), test_skips_report_every_line_without_a_detector() (+5 more)

### Community 24 - "models/dictionary.py"
Cohesion: 0.04
Nodes (23): Locked Decisions, Task 4: Delete dictionary LLM repair, 2. Locked decisions, test_relocate_moves_attestation_tail_to_last_sense(), test_parse_warning_jsonl_round_trip(), extractor(), test_extract_pos_gender(), test_multi_gender_abbad_line() (+15 more)

### Community 25 - "DiacriticTransfer"
Cohesion: 0.06
Nodes (40): Standard Elements and Ambiguity Policy Plan, Consequences, Ambiguity Collapses on Marks Implementation Plan, Global Constraints, Review Focus, Rulings to confirm (made while planning), Scope: what this plan does not do, Task 1: `same_marks`, `ambiguous_completed` on `MacronIndex`, and the collapse in `apply` (+32 more)

### Community 26 - "ExportError"
Cohesion: 0.04
Nodes (21): test_cli_reports_what_cleanup_left_behind(), run(), test_over_limit_leaves_nothing(), _fail_first_rmtree(), test_cleanup_failure_keeps_the_original_error(), test_cleanup_failure_surfaces_without_another_error(), test_failed_undo_still_restores_the_other_trees(), test_failure_leaves_nothing() (+13 more)

### Community 27 - "cli"
Cohesion: 0.09
Nodes (50): Task 2: `disambiguate` "replace unique" and "add attested form", test_cli_reports_export_error(), test_dictionary_build_has_no_llm_flags(), _blac_index(), _collapsing_index(), _disambiguate_blac(), _minimal_index_payload(), _run_queue() (+42 more)

### Community 28 - "Spelling"
Cohesion: 0.08
Nodes (11): _line(), test_builder_keeps_dotted_entries_and_drops_conflicts(), test_packaged_snapshot_counts(), test_snapshot_files_round_trip(), Spelling, _add_known_word(), _consensus(), _has_palatal_dot() (+3 more)

### Community 29 - "test_markup.py"
Cohesion: 0.10
Nodes (44): File Structure, Palatalization Rules and Latin Runs Implementation Plan, Ruling (made while planning, confirmed by the user 2026-12-17), Task 6: `Palatalizer` facade replaces the old palatalizers, _policy_index(), test_apply_collapse_does_not_double_mark_a_diphthong(), test_apply_collapse_keeps_decomposed_source_letters(), test_apply_collapses_options_that_agree_on_marks() (+36 more)

### Community 30 - "check_napoleon_gate.py"
Cohesion: 0.07
Nodes (20): cyclomatic(), report(), _check_file(), _check_function_doc(), _constructor_has_args(), _first_doc_line(), _function_has_args(), _function_has_keyword_args() (+12 more)

### Community 31 - "BTTargetResolver"
Cohesion: 0.09
Nodes (4): fake_run(), TestBTTargetResolver, legacy_bt_sense(), BTTargetResolver

### Community 32 - "PHONOLOGY"
Cohesion: 0.04
Nodes (47): The Seafarer (Old English poem, test fixture), Old English Bosworth-Toller Dictionary Text, 1. UMLAUT, 2. Breaking, 3. Influence of Nasals, 4. Influence of Initial Palatal Consonants, 5. Influence of w, a (+39 more)

### Community 33 - "BTEditorialMerger"
Cohesion: 0.05
Nodes (28): Consequences, Considered options, Decision, Editorial merger stays a facade; edit records live with dictionary models, Editorial merger ops and edit record Implementation Plan, File map, Global Constraints, Review Focus (+20 more)

### Community 34 - "test_definition_line_cache.py"
Cohesion: 0.20
Nodes (15): connection(), _entries_with_senses(), _entry_with_senses(), _execute(), _insert_sense(), _new_entry_without_senses(), _prime(), _raw_cache() (+7 more)

### Community 35 - "test_assigner_branches.py"
Cohesion: 0.08
Nodes (33): Task 2: Migrate the assigners (`noun.py`, `verb.py`, `adj.py`) onto `WordPool`, _heuristic_ids(), _make_verb_paradigm(), _make_word(), test_assign_verb_heuristics_arms(), test_assign_verb_heuristics_skips_missing_or_existing_paradigm(), test_set_adj_paradigm_stem_propagation(), test_set_adj_paradigm_wright_rule_425() (+25 more)

### Community 36 - "Settings"
Cohesion: 0.05
Nodes (7): Invariants And Sharp Edges, test_settings_has_no_llm_fields(), TestConfiguration, ConfigurationError, FileError, OejsonextractorError, Settings

### Community 37 - "runtime.py"
Cohesion: 0.04
Nodes (28): test_legacy_bootstrap_failure_restores_cleanly_and_raises_typed_error(), test_legacy_morphology_db_is_backed_up_then_requires_rebuild(), _create_pre_alembic_forms_db(), _make_settings(), test_fresh_bootstrap_failure_raises_typed_error_and_cleans_partial_db(), test_fresh_missing_db_bootstraps_with_alembic_path(), test_interactive_blank_prompt_keeps_backup_without_retry(), test_interactive_prompt_matches_locked_wording_and_deletes_backup() (+20 more)

### Community 38 - "Handoff: plan the g/c palatalization fix for mark-diacritics"
Cohesion: 0.17
Nodes (11): Current rules (what the code does today), Decisions already made, Handoff: plan the g/c palatalization fix for mark-diacritics, How the current code scores against the wiki lists, Notes on the user, Open decisions, in the order to ask them, Repo rules you must follow, The goal (+3 more)

### Community 39 - "BTSenseSegmenter"
Cohesion: 0.05
Nodes (8): TestBTSenseSegmenterUnit, TestCorpusWeirdSenses, TestGoldenSenses, TestSenseDisplayLabels, TestSensePrefixSegmentation, format_sense_display_label(), BTSegmentResult, BTSenseSegmenter

### Community 40 - "browse_results.py"
Cohesion: 0.09
Nodes (11): _best_hit(), _browse_hit_sort_key(), BrowseSearchHit, _hit_lexical_distance(), definition_text(), HasPos, headword_content(), _headword_parts() (+3 more)

### Community 41 - "browse_tui.py"
Cohesion: 0.04
Nodes (20): _feature_width(), forms_cell(), FormsSection, _share_room(), tab_strip(), focus_action_allowed(), ResultsList, DictionaryBrowseStartupStage (+12 more)

### Community 42 - "ParadigmClassMapper"
Cohesion: 0.08
Nodes (14): mapper(), test_adj_paradigm_blind_maps_to_strong_a_o_stem(), test_noun_paradigm_guma_maps_to_weak_n_stem(), test_noun_paradigm_stan_maps_to_masculine_a_stem(), test_past_participle_title_maps_to_past_participle_class(), test_present_participle_title_maps_to_present_participle_class(), test_unknown_paradigm_returns_none(), test_verb_exemplar_helpan_maps_to_liquid_cluster() (+6 more)

### Community 43 - "Orchestrator Checkpoint"
Cohesion: 0.09
Nodes (23): Alembic initial canonical schema 20260630_01, Alembic startup readiness gate, forms.entry_id stays NULL when ambiguous, Morph Class Browse Surfacing and Wright Audit Plan, Lexicon build-monitor orchestrator checkpoint, Active blockers, Last 3 log events, Locked decisions (+15 more)

### Community 44 - "Orchestration Guide"
Cohesion: 0.07
Nodes (26): 10. Failure handling, 11. Phase briefs, 12. Definition of done, 1. Architecture, 2. Locked decisions, 3. Files, 4. Phase order, 5. Orchestrator workflow (+18 more)

### Community 45 - "typing"
Cohesion: 0.04
Nodes (34): build(), _latin_lines(), layout(), StubPreflight, _write(), _write_database(), bundle_dir(), sources() (+26 more)

### Community 46 - "DictionaryBrowseQueryService"
Cohesion: 0.12
Nodes (30): Browse ranking helpers, Considered Options, Dictionary browse TUI must not touch SQLAlchemy, Dictionary browse TUI must not touch SQLAlchemy Implementation Plan, File map, Global Constraints, Spec coverage (self-review), _bt_entry_id() (+22 more)

### Community 47 - "`GPalatalizer` Reads `g/frontal.txt` Implementation Plan"
Cohesion: 0.25
Nodes (7): Global Constraints, `GPalatalizer` Reads `g/frontal.txt` Implementation Plan, Review Focus, Self-Review, Task 1: The folded word-list loader, Task 2: Migrate the Python-only exceptions into `frontal.txt`, Task 3: `GPalatalizer` reads the file; remove the hardcoded list

### Community 48 - "browse_entry.py"
Cohesion: 0.10
Nodes (11): build_etymology(), build_key_values(), build_senses(), build_text_sections(), _etymology_grid(), _etymology_lines(), etymology_table(), is_sub_sense() (+3 more)

### Community 49 - "test_dictionary_cleanup.py"
Cohesion: 0.08
Nodes (8): test_clean_dictionary_fixes_bt_diphthongs_in_col2(), test_clean_dictionary_lowercases_col2_dedupes_and_backups(), test_clean_dictionary_raises_when_source_missing(), test_should_lowercase_col2_only_all_upper_letters(), TestMain, main(), MorphologyDictionaryCleaner, MorphologyDictionaryCleanupResult

### Community 50 - "CONTEXT.md"
Cohesion: 0.14
Nodes (22): Additive diacritic transfer, Ambiguity decision acceptance fixture, mark-diacritics ambiguity policy, ambiguous_completed, auto-policy precision on labeled ambiguity decisions, BT variant import pipeline, diacritic import-variants, DiacriticTransfer (+14 more)

### Community 51 - "test_schema.py"
Cohesion: 0.24
Nodes (13): _forms_column_names(), _fresh_canonical_db(), _index_names(), _table_names(), test_alembic_upgrade_drops_legacy_search_tables(), test_alembic_upgrade_is_idempotent(), test_bt_entries_round_trip(), test_each_search_table_is_absent_after_alembic_upgrade() (+5 more)

### Community 52 - "diacritic_disambiguate.py"
Cohesion: 0.04
Nodes (35): acdh-tei-pyutils, directory-api-client template residue, Installation, github.com/cmalek/wyrdcraeft, PVS6 device configuration residue, pydantic-settings, Python 3.9-3.13, rich (+27 more)

### Community 53 - "Lexicon Architecture Docs Design"
Cohesion: 0.08
Nodes (24): 1. As built in `wyrdcraeft`, 1. Orient the reader, 2. Show shared system flow, 2. Upstream provenance, 3. Optional or non-critical behavior, 3. Show provenance matrix, 4. Show sink matrix, Acceptance Criteria (+16 more)

### Community 54 - "test_cli_dictionary.py"
Cohesion: 0.12
Nodes (28): _build_unified_source_db(), _fetch_entry_id(), _fetch_form_entry_id(), _insert_form(), _morphology_data_dir(), _pos_id(), _subset_dictionary(), test_dictionary_audit_wright_help() (+20 more)

### Community 55 - "cli.py"
Cohesion: 0.05
Nodes (20): test_palatalization_skips_the_database_gate(), test_global_config_path_has_no_template_residue(), test_settings_has_no_ocr_fields(), _run(), test_apply_adds_new_keys_and_keeps_everything_else(), test_apply_twice_adds_nothing_the_second_time(), test_dry_run_writes_the_report_but_not_the_index(), test_missing_index_is_a_clean_error() (+12 more)

### Community 56 - "TEIExporter"
Cohesion: 0.18
Nodes (6): test_tei_export_attributes(), test_tei_export_basic(), test_tei_export_structure(), test_tei_exporter_interface(), OldEnglishText, TEIExporter

### Community 57 - "models/__init__.py"
Cohesion: 0.15
Nodes (7): DictionaryBuildEvent, DictionaryBuildFinished, DictionaryBuildLog, DictionaryBuildSnapshot, DictionaryBuildStageProgress, DictionaryBuildStageStarted, DictionaryBuildReport

### Community 58 - "TreeWriter"
Cohesion: 0.06
Nodes (12): local_dir(), test_manifest_counts_lines_but_not_reports(), test_gzip_is_reproducible_and_nameless(), test_manifest_shape(), test_records_skip_headers_and_count_an_unterminated_line(), LocalOutput, _skips(), _write_jsonl() (+4 more)

### Community 59 - "SenseMetadataClassifier"
Cohesion: 0.07
Nodes (8): TestSenseMetadataClassifier, _has_substantive_gloss(), _looks_like_gloss_start(), _normalize_case(), _normalize_gender(), _normalize_modifier(), SenseMetadata, SenseMetadataClassifier

### Community 60 - ".from_text"
Cohesion: 0.13
Nodes (10): _forms(), _lexicon(), test_compound_split_exclusions_and_first_element_sources(), test_compound_split_uses_snapshot_final_element(), test_packaged_compound_examples(), test_settled_segments_match_exactly(), test_unsettled_bare_match_needs_agreement_over_snapshot_and_overrides(), WiktionarySnapshot (+2 more)

### Community 61 - "test_preflight.py"
Cohesion: 0.09
Nodes (31): check(), commit(), data(), git(), ignore(), refused(), repo(), stub_database() (+23 more)

### Community 62 - "DictionaryBrowseApp"
Cohesion: 0.04
Nodes (5): Task 2: Pinned Copy control, _entry_message_text(), _footer_items(), test_browse_shows_connect_message_before_search(), DictionaryBrowseApp

### Community 63 - "GoldenRecords"
Cohesion: 0.07
Nodes (18): test_tiny_sources_load_the_services(), _first(), records(), services(), test_key_order(), test_latin_classify_keeps_index_and_form_keys_apart(), test_latin_classify_membership(), test_latin_skip_drops_blank_and_whitespace_lines() (+10 more)

### Community 64 - "PalatalizationRules"
Cohesion: 0.09
Nodes (16): test_rules_name_the_deciding_rule(), test_rules_reproduce_adr_examples(), _apply_mark(), _clears_dot(), RuleDecision, SpelledLetter, _after_front_or_liquid(), _base_at() (+8 more)

### Community 65 - "SqliteIndexSink"
Cohesion: 0.07
Nodes (6): Task 3: Sink propagation, FormRow, _build_form_rows_from_form_data(), FormSink, _row_from_form_data(), SqliteIndexSink

### Community 66 - "TEISourceLoader"
Cohesion: 0.09
Nodes (13): Task 1: Local `.txt` loader returns `RawBlock`s, source_loader(), test_load_from_file_rejects_pdf(), test_load_from_file_text(), test_load_from_file_unsupported(), test_source_loader_load_file(), test_source_loader_rejects_http_url(), test_tei_source_loader_load_tei() (+5 more)

### Community 67 - "upgrade_canonical_db"
Cohesion: 0.16
Nodes (11): _dictionary_line(), _make_audit_source_dir(), _manual_form_line(), _para_vb_line(), _seed_assignment(), _seed_catalog_db(), test_morphology_audit_wright_cli_json_does_not_rewrite_source_files(), test_wright_audit_json_payload_schema_smoke() (+3 more)

### Community 68 - "LeakCheck"
Cohesion: 0.11
Nodes (13): test_a_corrupt_gzip_file_fails(), test_a_file_that_cannot_be_read_as_text_fails(), test_every_text_is_checked(), test_hits_are_sorted_relative_paths_from_the_whole_tree(), test_json_escapes_do_not_hide_a_run(), test_leak_found_across_lines_and_marks(), test_size_sets_the_run_length(), test_text_is_normalized_like_the_files() (+5 more)

### Community 69 - "wiring.py"
Cohesion: 0.04
Nodes (27): SetLookup, test_forms_table_lookup_reads_both_key_columns(), test_known_old_english_checks_index_then_forms(), _detector(), NoForms, skipped(), test_classify(), test_known_old_english_word_that_is_not_latin_breaks_a_run() (+19 more)

### Community 70 - "diacritics.py"
Cohesion: 0.08
Nodes (22): Consequences, Considered options, Follow-up (implemented): `GPalatalizer` reads `g/frontal.txt`, Not changed / known gaps, Refined by, Related changes made in the same work, `source mark-diacritics` is additive transfer, not replacement, test_mark_diacritics_fails_when_database_is_missing() (+14 more)

### Community 71 - "File map"
Cohesion: 0.15
Nodes (5): Source conversion, BaseDocumentIngestor, HeuristicDocumentIngestor, ingest_from_tei(), TEIDocumentIngestor

### Community 72 - "requirements.txt"
Cohesion: 0.16
Nodes (15): anglosaxondictio00bosw.pdf, pdfminer-six 20260107, unstructured 0.21.5, Lesson 0004 lossless OCR pipeline, Lesson 0005 input quality and page preparation, Micro-gold calibration, OCR overlay, Packaged Bosworth-Toller source oe_bt.txt (+7 more)

### Community 73 - "wyrdcraeft"
Cohesion: 0.12
Nodes (10): ExtractionOrchestrator, regis_inspector Package Layout, ADR 0007 OCR Pipeline Moves Out, ADR 0010 LLM Leaves Source Convert, wyrdcraeft, OCR Pipeline Moved to bochord, Documentation Core Features, ADR 0010 Accepted (+2 more)

### Community 74 - "MacronIndex"
Cohesion: 0.28
Nodes (8): Ambiguity is judged on marks, and ambiguous tokens are resolved by a policy, Consequences, Considered options, Decisions, Facts (measured on the packaged index and its git history), Implementation notes, Resolved questions, MacronIndex

### Community 75 - "BTAttestationStripper"
Cohesion: 0.05
Nodes (10): stripper(), TestBTAttestationStripperUnit, TestHelpers, BTAttestationStripper, _contains_oe_chars(), _is_citation_span(), _is_editorial_marker(), _is_grammatical_abbrev() (+2 more)

### Community 76 - "profile_adj_stage.py"
Cohesion: 0.10
Nodes (10): _build_output_sink(), main(), _parse_args(), build_session(), _command_invokes_perl(), fail_if_perl_subprocess_invoked(), _wrap(), _wrapped() (+2 more)

### Community 77 - "dictionary.md"
Cohesion: 0.11
Nodes (17): ADR 0011, BTEditRecord, BTEditorialMerger, Canonical triage roles, Editorial merger ops and edit record Plan, Conventions, Issue tracker: Trello, When a skill says "fetch the relevant ticket" (+9 more)

### Community 78 - "LemmaMorphClassAssigner"
Cohesion: 0.05
Nodes (33): Files changed, Implementation notes, Manual spot-check, Phase 2 — Wright § Text Ingest Report, Self-review, Summary, Task 2.1 — Markdown § parser, Task 2.2 — WrightSectionTextIngester (+25 more)

### Community 79 - "BT V2 Parser And Schema Migration"
Cohesion: 0.05
Nodes (39): 1. Parsing and segmentation, 2. Attestation stripping, 3. Editorial merge, 4. Lowercased display spellings, Acceptance Criteria, BT V2 Parser And Schema Migration, CLI Output Contract, Context (+31 more)

### Community 80 - "sqlite3"
Cohesion: 0.19
Nodes (20): _fetch_entry(), _index_fixture(), _load_warnings(), _run_index_with_warnings(), _seed_forms_table(), test_abbad_noun_merged_without_separate_add_rows(), test_full_oe_bt_index_completes(), test_index_pipeline_corpus_sample() (+12 more)

### Community 81 - "DictionaryBuildPipeline"
Cohesion: 0.09
Nodes (4): DictionaryBuildCounters, DictionaryBuildPipeline, action(), run_morphology_generation()

### Community 82 - "test_palatalization_word_list.py"
Cohesion: 0.08
Nodes (11): main(), main(), generator(), test_snapshot_scoreboard(), test_word_list_is_fresh(), _header_lines(), WiktionarySnapshotFiles, _write_lines() (+3 more)

### Community 83 - "Orchestration Guide"
Cohesion: 0.08
Nodes (24): 10. Failure handling, 11. Phase briefs, 12. Definition of done, 1. Architecture, 3. Files, 4. Phase order, 5. Orchestrator workflow, 6. Subagent workflow (+16 more)

### Community 84 - "WordPartSplitter"
Cohesion: 0.10
Nodes (7): test_spelling_clears_sc_and_cg_dots(), test_spelling_folds_letters_and_marks(), test_spelling_marks_and_render(), test_word_part_starts(), _onset_ok(), _prefix_matches(), WordPartSplitter

### Community 85 - "OENormalizer"
Cohesion: 0.07
Nodes (21): Task 1: Alembic migration `20260706_04`, test_bt_spelling_normalizer_matches_oe_normalizer(), test_canonicalize_inflection_code_reference(), test_eth2thorn_reference(), test_iumlaut_reference(), test_move_accents_reference(), test_normalize_bt_display_spelling_is_idempotent(), test_normalize_bt_display_spelling_reference() (+13 more)

### Community 86 - "rules_v2.py"
Cohesion: 0.04
Nodes (57): cbf(), compound_mask(), rules_mask(), word_of(), bad_b(), compound(), bad_b(), compound() (+49 more)

### Community 87 - "BTQueryService"
Cohesion: 0.09
Nodes (39): Task 12: BTQueryService preload + resolve_all, Dictionary CLI index gate and morph paths Implementation Plan, File map, Global Constraints, Self-review, Spec coverage, Task 1: Index population gate, Task 2: CLI query uses the gate (+31 more)

### Community 88 - "test_form_fk_resolver.py"
Cohesion: 0.19
Nodes (16): _insert_bt_entry(), _insert_bt_variant(), _insert_lemma_assignment(), resolver_db(), test_catalog_loader_assignment_visible_via_sqlalchemy(), test_preloaded_maps_without_connection(), test_resolve_entry_id_returns_known_lemma(), test_resolve_entry_id_returns_none_for_ambiguous_homograph() (+8 more)

### Community 89 - "paradigm_sidebar.py"
Cohesion: 0.06
Nodes (50): Task 4: Paradigm sections for the new switches, _featured_pronoun_rows(), _row(), test_adjective_sections_carry_both_axes(), test_adverb_without_degree_falls_back_to_forms(), test_blank_pronoun_surface_keeps_flat_pronoun_table(), test_build_adjective_sidebar_uses_payload_inflection(), test_build_adverb_sidebar_decodes_superlative_su_code() (+42 more)

### Community 90 - "test_cli_diacritic.py"
Cohesion: 0.16
Nodes (23): index_path(), _read(), _run(), test_add_force_overwrites_existing_key(), test_add_form_that_normalizes_to_its_key_does_not_prompt(), test_add_mismatch_notice_survives_rich_markup_in_the_form(), test_add_mismatch_prompt_shows_the_form_literally(), test_add_mismatching_form_is_stored_when_confirmed() (+15 more)

### Community 91 - "morphology.md"
Cohesion: 0.12
Nodes (19): ADR 0009 Decision 7: Perl as golden oracle, create_dict31.pl, create_dict31.pl (legacy Perl morphology generator), Morphology Perl Compatibility Quirks Ledger, Wright's paradigms (Old English Grammar, 1908) doc, Consequences, Considered options, Morphology generation is not Perl-parity-bound (+11 more)

### Community 92 - "create_engine"
Cohesion: 0.22
Nodes (12): _fetch_form_entry_id(), _insert_bt_entry(), _insert_bt_variant(), _insert_form(), _pos_id(), relinker_db(), test_relink_all_leaves_entry_id_null_for_ambiguous_join(), test_relink_all_noops_for_empty_forms() (+4 more)

### Community 93 - "Orchestration Guide"
Cohesion: 0.08
Nodes (25): 10. Failure handling, 11. Subagent dispatch prompt, 12. Definition of done, 13. New session kickoff, 1. Architecture, 2. Files, 3. Phase order, 4. Orchestrator workflow (+17 more)

### Community 94 - "test_inputs.py"
Cohesion: 0.08
Nodes (12): inputs(), test_acute_and_circumflex_go_only_with_the_length_marks(), test_committed_fixtures_have_the_expected_size(), test_dashed_wholes_go_to_palatalizer_inputs(), test_default_sources_are_the_production_files(), test_edge_piece_stays_unnormalized_and_variants_are_nfc(), test_every_input_source_contributes(), test_latin_tokens_take_every_20th_data_line() (+4 more)

### Community 96 - "RawBlock"
Cohesion: 0.08
Nodes (23): `.txt` load (not a heuristic rewrite), Global Constraints, dialogue_text(), prose_text(), _t(), test_canonical_converter_prose(), test_canonical_converter_verse(), test_canonical_converter_verse_number_fallback() (+15 more)

### Community 97 - "test_local.py"
Cohesion: 0.20
Nodes (13): _records(), _report(), services(), test_institutes_skips_list_scored_then_full(), test_local_tree_layout(), test_report_off_scores_latin_and_skips_nothing(), test_report_on(), test_scored_is_prepared_and_skipscan_is_raw() (+5 more)

### Community 99 - "BTEditorialMerger"
Cohesion: 0.12
Nodes (18): ADR 0021 Edit Records With Dictionary Models, BTIndexPipeline, DictionaryBuildPipeline, Dictionary Source Block, Edit Record, Editorial Operation, Sense Path, BTEditorialMerger (+10 more)

### Community 100 - "Lesson 0001: Sound Change and Reconstruction"
Cohesion: 0.15
Nodes (25): Germanic fixed initial stress, Grimm's Law, i-mutation (i-umlaut), Indo-European Lexicon, IE Lexicon entry: draw / tug, IE Lexicon entry: father, IE Lexicon entry: foot, Indo-European Lexicon User Guide (+17 more)

### Community 101 - "File Structure"
Cohesion: 0.11
Nodes (16): File Structure, Global Constraints, Palatalization Export Implementation Plan, Review Focus, Task 10: Preflight, Task 11: Facade, CLI and documentation, Task 12: Quality gate, real runs and report, Task 1: Branch, baseline and a tree that can stay clean (+8 more)

### Community 102 - "test_wright_audit.py"
Cohesion: 0.04
Nodes (26): Inputs And Outputs, Invariants And Sharp Edges, Key Files, Legacy Wright Audit (report-only v1), Main CLI Entrypoints, Morphology Context, Primary Python Entrypoints, Related Docs (+18 more)

### Community 103 - "Reference: Sound Terms for Historical Linguistics"
Cohesion: 0.13
Nodes (20): Apocope, Aspirated, Dissimilation, Dotted ċ and ġ, Fortition, Fricative, Glide, Lesson 0003: Pronouncing Old English Letters (+12 more)

### Community 104 - "BT Dictionary Parser Rebuild Implementation Plan"
Cohesion: 0.11
Nodes (19): BT dictionary index phase chain, BT source-block entry identity, Bosworth-Toller Dictionary Index Orchestration Guide, BT Dictionary Parser Rebuild Implementation Plan, Commit strategy, Domain/runtime models, Execution handoff, File map (+11 more)

### Community 105 - "StandardElements"
Cohesion: 0.11
Nodes (10): Task 5: Fixes for deferred review minors 1 to 5, test_mark_relation_standardizes_elements_first(), test_conflicting_duplicate_entries_log_a_warning(), test_identical_duplicate_entries_do_not_warn(), test_load_accepts_inline_comments(), test_load_ignores_comments_blanks_bom_and_duplicates(), test_missing_file_logs_a_warning_and_standardizes_nothing(), test_packaged_file_lists_the_adr_elements() (+2 more)

### Community 106 - "test_build_runner_paths.py"
Cohesion: 0.15
Nodes (12): Task 3: Export morph path policy from the generation runner, test_packaged_default_morphology_data_dir_exists(), test_resolve_morphology_input_paths_keeps_overrides(), test_resolve_morphology_input_paths_uses_data_dir_defaults(), test_validate_morphology_input_paths_raises_for_missing_file(), default_morphology_data_dir(), MorphologyBuildRunnerError, resolve_morphology_input_paths() (+4 more)

### Community 107 - "Morph Class Browse And Audit Design"
Cohesion: 0.14
Nodes (12): Acceptance Criteria, Audit Command, Browse V1, Canonical Model, Current Facts, Locked Decisions, Morph Class Browse And Audit Design, Non-Goals (+4 more)

### Community 108 - "Task 9: Delete the wrapper chain (`verb_engine.py`, `generate_vbforms()`), clean up thin wrappers, wire the facade"
Cohesion: 0.18
Nodes (5): _SoundChangeDispatchContext, emit_manual_sound_changed_context(), emit_sound_changed_form_for_context(), emit_source_form_with_sound_context(), generate_and_print_form_with_sound_changes()

### Community 109 - "MorphologyGenerateProgressCoordinator"
Cohesion: 0.16
Nodes (4): test_progress_coordinator_omits_empty_wright_and_throttles_lemma(), test_progress_coordinator_setup_descriptions(), MorphologyGenerateProgressCoordinator, MorphologyStageSnapshot

### Community 110 - "BTSourceHeadwordCleaner"
Cohesion: 0.12
Nodes (6): test_clean_headwords_leaves_later_bold_tags_unchanged(), test_clean_headwords_lowercases_first_bold_and_backups(), test_clean_headwords_raises_when_source_missing(), test_should_lowercase_headword_only_all_upper_letters(), BTSourceHeadwordCleaner, BTSourceHeadwordCleanupResult

### Community 111 - "dictionary.md"
Cohesion: 0.11
Nodes (18): Alembic startup schema readiness (ADR 0002), Browse readiness (bt_entries only), BTQueryService, Bundled Bosworth-Toller source oe_bt.txt, DictionaryBrowseQueryService, Dictionary browse Textual app, Dictionary Context, Inputs And Outputs (+10 more)

### Community 112 - "test_palatalizer.py"
Cohesion: 0.16
Nodes (8): test_decide_reports_the_step_that_decided(), test_every_snapshot_form_comes_out_as_the_snapshot_has_it(), test_palatal_ce_cy_variant_overrides(), test_palatalizer_keeps_case_and_only_adds_dots(), test_palatalizer_keeps_existing_marks_and_nfd_input(), test_wright_fixture_words_all_pass(), _undotted(), _graft_dots()

### Community 113 - "MorphologyStage"
Cohesion: 0.11
Nodes (7): test_build_profiler_disabled_emits_nothing(), test_build_profiler_emits_stage_and_sqlite_sections(), MorphologyBuildProfiler, _rows_per_second(), _StageTiming, _run_generation_stage(), MorphologyStage

### Community 114 - "Lexicon Browser BT V2 Adaptation Skeleton"
Cohesion: 0.17
Nodes (11): Acceptance Criteria, Browse Changes This Plan Owns, Dependencies, Details-Pane Outcome, Expected BT V2 Inputs, Lexicon Browser BT V2 Adaptation Skeleton, Likely Data-Contract Changes, Locked Decisions (+3 more)

### Community 115 - "DefinitionLineCache"
Cohesion: 0.21
Nodes (7): Cached definition line, Task 2: Cached definition line, _expected_line(), test_failed_cache_write_returns_computed_line(), test_failed_write_is_not_retried_while_locked(), test_first_get_computes_and_stores(), DefinitionLineCache

### Community 116 - "Phase A — Unified Dictionary Build"
Cohesion: 0.12
Nodes (11): Acceptance criteria (phase), Phase A commit message, Phase A — Gate A checklist, Phase A — Unified Dictionary Build, Phase A validation, Task 1: `FormsEntryRelinker` service, Task 2: `DictionaryBuildPipeline` orchestrator, Task 4: Remove `morphology build` and `lexicon build` (+3 more)

### Community 117 - "test_cli_morphology.py"
Cohesion: 0.13
Nodes (10): test_morphology_build_command_moved_to_dictionary(), test_morphology_clean_dictionary_help(), test_morphology_generate_command_is_gone(), test_morphology_group_help(), test_morphology_query_help(), test_morphology_query_requires_exactly_one_lookup_mode(), test_morphology_wright_commands_moved_to_dictionary(), test_progress_coordinator_stage_totals() (+2 more)

### Community 118 - "test_browse_prep_entry_has_no_forms_table"
Cohesion: 0.20
Nodes (6): _bt_entry_id(), _entry_column_text(), _insert_inflection_code(), _pos_id(), _seed_abbad_morphology_forms(), test_browse_prep_entry_has_no_forms_table()

### Community 119 - "wyrdcraeft dictionary build"
Cohesion: 0.10
Nodes (24): bt_edit_log, bt_* dictionary tables, wyrdcraeft.sqlite3, wyrdcraeft diacritic, wyrdcraeft dictionary, wyrdcraeft morphology, wyrdcraeft settings, wyrdcraeft source (+16 more)

### Community 120 - "diacritic.py"
Cohesion: 0.05
Nodes (26): main(), Task 5: Strip Settings LLM fields and tests, Task 4: The `diacritic import-variants` command, docs, and a dry run on the real source (decisions 1 and 3), Diacritic Write Commands Warn on Mismatched Forms Implementation Plan, Global Constraints, Review Focus, Rulings to confirm (made while planning), Task 1: `_confirm_form_matches_key` and `diacritic add` (+18 more)

### Community 121 - "Wyrdcraeft Canonical DB Migration Implementation Plan"
Cohesion: 0.10
Nodes (17): Lexicon SQLAlchemy Rebuild and Normalized Title Join Index Plan, Completion Checklist, File Map, Locked Decisions, Native Codex Execution Notes, Orchestrator Strategy, Phase 1: Persistence Skeleton and Canonical Path, Phase 2: Alembic Scaffold, Startup Runtime, Backup Sidecar (+9 more)

### Community 122 - "Orchestration: Wyrdcraeft Canonical DB Migration"
Cohesion: 0.17
Nodes (11): Completion checklist, Locked decisions (do not re-litigate), Model tiers, Operating modes (mandatory for every subagent), Orchestration: Wyrdcraeft Canonical DB Migration, Per-phase workflow (mandatory), Phase 8 verification commands, Phase order (1 → 8) (+3 more)

### Community 123 - "isolated_morphology_app_data"
Cohesion: 0.12
Nodes (16): Dictionary browse, Dictionary indexing, Key Flows, Phase 1 completion checklist, Phase 1 — Gate A: Spec review, Phase 1 — Gate B: Code review, Phase 1 — Reference Catalog Tables, Task 1: Alembic migration (+8 more)

### Community 124 - "test_lemma_morph_assignment.py"
Cohesion: 0.24
Nodes (12): assigner(), _assignment(), catalog_db(), _class_key(), _make_verb_paradigm(), _make_word(), test_non_inflectable_pos_is_ignored(), test_noun_stan_assigns_masculine_a_stem() (+4 more)

### Community 125 - "0007-ocr-pipeline-moves-to-bochord.md"
Cohesion: 0.18
Nodes (7): BT OCR parsing starts with lossless source-grounded AST, BT source acquisition uses a multi-witness download set, BT JP2 witness preparation is library-first, Consequence, Not removed, OCR pipeline moves to bochord, Removed from wyrdcraeft

### Community 126 - "File map"
Cohesion: 0.07
Nodes (21): LLM and unstructured leave `source convert`, Not this decision, Removed, Sibling name, File map, LLM and unstructured leave `source convert` Implementation Plan, Self-review (spec coverage), Task 3: Delete LLM ingest types, extractors, prompts (+13 more)

### Community 127 - "Lesson 0002: Recognizing Old English Dialects in Writing"
Cohesion: 0.40
Nodes (11): Anglian, Bosworth-Toller Anglo-Saxon Dictionary, Kentish, Lesson 0002: Recognizing Old English Dialects in Writing, Mercian, Mixed dialect spellings in copies, Northumbrian, Old English dialects as a late layer (+3 more)

### Community 128 - "Diacritic Marking"
Cohesion: 0.14
Nodes (12): ADR 0015 Additive Diacritic Transfer, ADR 0020 Diphthong As One Unit, DiacriticRestorer, Macron Index, Mark Pattern, Standard Element, CPalatalizer, MacronApplicator (+4 more)

### Community 129 - "test_variant_importer.py"
Cohesion: 0.32
Nodes (18): _importer(), _line(), _report(), test_adds_spelling_variants_of_the_headword(), test_apply_adds_only_new_keys_and_is_idempotent(), test_apply_never_replaces_a_key_that_now_exists(), test_below_gate_skips_keys_already_in_the_index(), test_blank_unparseable_crlf_and_nfd_lines_do_not_crash() (+10 more)

### Community 131 - "test_db_backup.py"
Cohesion: 0.10
Nodes (11): test_backup_state_round_trip_uses_sidecar_beside_canonical_db(), test_create_backup_copies_database_and_keeps_latest_by_default(), test_restore_backup_overwrites_database_contents(), test_expected_json_is_schema_valid(), create_backup(), list_backups(), _prune_old_backups(), restore_backup() (+3 more)

### Community 132 - "_MainResultItem"
Cohesion: 0.13
Nodes (4): _result_row_text(), _row_preview(), _MainResultItem, _WrightSectionItem

### Community 133 - "browse_entry.py"
Cohesion: 0.07
Nodes (33): Task 1.2 — Browse-time join in `LexiconQueryService`, Task 3: Entry presentation rules, _details(), _summary(), test_class_row_other_pos_none(), test_class_row_unclassified(), test_class_row_verb_strips_prefix(), test_drop_empty_columns() (+25 more)

### Community 134 - "Reference: Reconstruction Glossary"
Cohesion: 0.21
Nodes (12): Ablaut, Cognate, Comparative method, Primitive Germanic *fōtiz, Internal reconstruction, Lehmann, Proto-Indo-European Phonology, development, Reconstructed form, Reference: Reconstruction Glossary (+4 more)

### Community 136 - "Standard JSON Representation for Old English Texts"
Cohesion: 0.15
Nodes (17): Aelfric's Lives of Saints, Anglo-Saxon Chronicle, api_models schema models, Beowulf (Wyatt 1894), HeuristicDocumentIngestor, TEI, wyrdcraeft.models.parsing, wyrdcraeft.models.source_text (+9 more)

### Community 137 - "run_dictionary_browse"
Cohesion: 0.20
Nodes (4): test_shell_run_entrypoint_uses_textual_app(), _format_browse_connect_message(), run_dictionary_browse(), _startup()

### Community 138 - "Historical Linguistics for Old English Study Resources"
Cohesion: 0.19
Nodes (13): Campbell, Historical Linguistics, Lehmann, A Grammar of Proto-Germanic, Lehmann, Proto-Germanic introduction, Lehmann, Proto-Germanic phonology, Linguist List, LSA review of Campbell's Historical Linguistics, Old English Online, r/linguistics (+5 more)

### Community 139 - "generation/query.py"
Cohesion: 0.03
Nodes (36): Current Migration Progress, Morphology generation, What I implemented, Acceptance criteria, Exact files likely touched, Gate A — Spec review checklist, Gate B — Code review checklist, Objective (+28 more)

### Community 140 - "Execution order"
Cohesion: 0.20
Nodes (10): Execution order, Task 10: Full validation and handoff, Task 1: Move dictionary assets into packaged resources, Task 2: Add schema support for source-block entry identity and rich senses, Task 3: Build deterministic sense-tree normalization, Task 4: Add sense prefix classifier for modifiers, grammatical context, and usage notes, Task 5: Refactor editorial merge around source blocks and canonical sense paths, Task 6: Expand warning and audit plumbing (+2 more)

### Community 142 - "EntryColumn"
Cohesion: 0.06
Nodes (4): EntryColumn, Resized, Switch, OldEnglishSearchInput

### Community 145 - "_run_build_stages"
Cohesion: 0.13
Nodes (3): _run_build_stages(), FormEmitter, ParityFormOutput

### Community 146 - "Morphology Wright catalog — Phase 1 session (2026-07-04)"
Cohesion: 0.13
Nodes (15): 1. Circular import on full morphology test collection, 2. Untracked plan directory, 3. Package data, Branch and commits, Build integration, Commits this session (Phase 1 Tasks 1–4), Goal (locked design), Key files (+7 more)

### Community 147 - "cli/morphology.py"
Cohesion: 0.19
Nodes (5): clean_dictionary(), _default_morphology_data_dir(), _format_dictionary_join_text(), morphology_group(), query()

### Community 148 - "BTSpellingNormalizer"
Cohesion: 0.07
Nodes (18): Consequences, Considered options, Decisions, `diacritic` CLI imports BT variants as their own index entries, Facts the implementation must respect, Open questions, Considered options, Context (+10 more)

### Community 149 - "Documentation Index"
Cohesion: 0.20
Nodes (14): Chris Malek, Client API, API Models, Changelog, Documentation Index, Docs Python 3.10-3.13, MIT License Terms, CC BY 4.0 (+6 more)

### Community 150 - "paradigm_sidebar.py"
Cohesion: 0.05
Nodes (35): Task 5: POS inference via Core update, Task 2: Ranking helpers stay on browse_query, test_build_morphology_table_fills_inflection_from_morph_class_label(), test_build_morphology_table_includes_surface_form_column(), test_build_morphology_table_sorts_adjectives_by_degree_inflection_and_case(), test_decode_noun_plural_neuter_accusative(), test_decode_verb_imperative_plural(), test_decode_verb_inflected_infinitive() (+27 more)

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
Cohesion: 0.31
Nodes (6): _body_line_count(), _local_functions(), test_bt_edit_record_exported_from_wyrdcraeft_models(), test_editorial_op_method_bodies_within_line_budget(), test_merger_constructor_only_resolver_and_block_builder(), test_services_dictionary_does_not_export_bt_edit_record()

### Community 157 - "requirements.txt"
Cohesion: 0.15
Nodes (12): acdh-tei-pyutils 1.6, any-llm-sdk 1.8.6, beautifulsoup4 4.14.3, click 8.3.1, delb 0.6, httpx 0.28.1, langextract 1.1.1, pydantic 2.12.5 (+4 more)

### Community 158 - "Path"
Cohesion: 0.09
Nodes (14): Capability Map, Task 2: Strip LLM from convert CLI and `DocumentIngestor`, _RootCLIGroup, _canonical_mark_diacritics_db_path(), _mark_diacritics_derived_path(), _read_mark_diacritics_source(), reading_convert(), reading_group() (+6 more)

### Community 159 - "Canonical wyrdcraeft.sqlite3"
Cohesion: 0.14
Nodes (14): Canonical wyrdcraeft.sqlite3, ADR 0013 Index Population Gate, ADR 0014 Browse TUI Is a Shell, Dictionary Browse Search, Startup Database Readiness, Wright Morph Catalog, normalize_old_english, DictionaryBrowseQueryService (+6 more)

### Community 160 - "DictionaryCorpusSampler"
Cohesion: 0.13
Nodes (3): CorpusSampleResult, DictionaryCorpusSampler, main()

### Community 161 - "AGENTS.md"
Cohesion: 0.18
Nodes (9): AGENTS.md, Architecture (Required), AWS Interaction, Documentation Contract (Required), graphify, Implementation Priority (Required), Post-Implementation Quality Gate (Required), Project Structure (Mandatory) (+1 more)

### Community 162 - "Mission: Machine Assistance For Old English Work"
Cohesion: 0.25
Nodes (6): New applied learning goal: difficult Old English OCR to structured data, Constraints, Mission: Machine Assistance For Old English Work, Out of scope, Success looks like, Why

### Community 163 - "seeded_lexicon_db"
Cohesion: 0.21
Nodes (5): _inflection_code_id(), lexicon_db_connection(), lexicon_db_path(), _noun_pos_id(), seeded_lexicon_db()

### Community 164 - "Phase D — Drop Legacy Form String Columns"
Cohesion: 0.17
Nodes (11): Phase D — Commit, Phase D — Drop Legacy Form String Columns, Phase D — Gate A: Spec review checklist, Phase D — Gate B: Code review checklist, Phase D validation, Post-phase checklist (coordinator), Task 2: Sink + query path cleanup, Task 3: Lexicon form display (+3 more)

### Community 166 - "Phase 3 — Browse Wright § text pane"
Cohesion: 0.17
Nodes (12): Acceptance criteria, Exact files likely touched, Gate A — Spec review checklist, Gate B — Code review checklist, Objective, Phase 3 — Browse Wright § text pane, Subagent dispatch packet — Phase 3, Subagent task breakdown (+4 more)

### Community 167 - "Global Constraints"
Cohesion: 0.17
Nodes (11): Global Constraints, Remove OCR Pipeline (ADR 0007) Implementation Plan, Task 1: Sever CLI registration of the OCR command group, Task 2: Delete the OCR CLI module and its dedicated tests, Task 3: Delete the OCR proxy service and its tests, Task 4: Delete the OCR pipeline service and its tests, Task 5: Delete `scripts/ocr/` and its `pyproject.toml` entry point, Task 6: Drop OCR-only dependencies and the `ocr_integration` pytest marker (+3 more)

### Community 168 - "Definition lines join senses with semicolons"
Cohesion: 0.17
Nodes (10): Consequences, Considered Options, Copying, Definition lines join senses with semicolons, Reading, Definition Line Implementation Plan, File map, Global Constraints (+2 more)

### Community 169 - "definition_line"
Cohesion: 0.27
Nodes (6): test_entry_without_senses_caches_empty_string_once(), counting_line(), test_second_get_does_not_recompute(), counting_line(), test_definition_line(), definition_line()

### Community 170 - "Old English grammar course notes"
Cohesion: 0.29
Nodes (10): a-mutation, Analogy, Assimilation, Breaking, Gemination, o-mutation, Historical linguistics for Old English study, Reference: Germanic Sound-Change Map (+2 more)

### Community 171 - "Session: Morphology Wright Catalog — Phase 2 complete"
Cohesion: 0.20
Nodes (4): Files changed, Phase 1 Morph-Class Browse Report, Self-review findings, Test commands and output summary

### Community 172 - "Phase A — Reference Tables and Dictionary POS FKs"
Cohesion: 0.17
Nodes (10): Phase A — Commit, Phase A — Gate A: Spec review checklist, Phase A — Gate B: Code review checklist, Phase A — Reference Tables and Dictionary POS FKs, Phase A validation, Task 1: POS + inflection seed fixtures, Task 5: Dictionary write path, Task 6: Catalog assignment write path (+2 more)

### Community 173 - "Configuration: Command Line Tool"
Cohesion: 0.25
Nodes (8): Configuration file format ambiguity, CLI configuration precedence, default_output_format, Configuration: Command Line Tool, Frequently Asked Questions, log_level, Output format default ambiguity, tfmate name residue

### Community 174 - "SenseTreeNormalizer"
Cohesion: 0.08
Nodes (25): ADR 0007 OCR pipeline moves to bochord, ADR 0019, Unicode-aware BT display lowercasing, BT entry lead_gloss, BTLineParser.raw_variants, BTParseWarning, BT sense node kinds, BT v2 hard cutover (+17 more)

### Community 175 - "wyrdcraeft"
Cohesion: 0.18
Nodes (11): All other code, Bosworth-Toller Old English Dictionary, Canonical database, Contributing, Contributing, Licensing and Provenance, Documentation, Features, Installation (+3 more)

### Community 176 - "Variant Import Dry Run"
Cohesion: 0.17
Nodes (10): ADR 0016 Macron Index Variants Are Own Entries, ADR 0017 Import BT Variants, ADR 0018 Warn On Non-Normalizing Forms, Variant Import, diacritic import-variants Release Note, source mark-diacritics, diacritic add, diacritic disambiguate (+2 more)

### Community 177 - "models/dictionary.py"
Cohesion: 0.07
Nodes (14): _load_golden(), segmenter(), sense_tree_normalizer(), TestEntryGenderPromotion, TestSenseTreeNormalizer, BTSense, promote_entry_gender_from_senses(), _normalise_label() (+6 more)

### Community 178 - "Morphology generation flow (concept)"
Cohesion: 0.20
Nodes (10): GeneratorSession, LemmaMorphClassAssigner, MorphologyCatalogLoader, Morphology generation flow (concept), GeneratorSession.load_all(), LemmaMorphClassAssigner.assign_all(), MorphologyCatalogLoader.ensure_seeded(), ParadigmClassMapper (+2 more)

### Community 181 - "Diacritic Context"
Cohesion: 0.29
Nodes (7): Diacritic Context, Inputs And Outputs, Key Files, Main CLI Entrypoints, Primary Python Entrypoints, Related Docs, What This Capability Does

### Community 182 - "._record_miss"
Cohesion: 0.09
Nodes (4): DotCounts, ScoredSegment, _count_letters(), _ScoreAccum

### Community 183 - "sqlalchemy.py"
Cohesion: 0.08
Nodes (19): Task 2: SQLAlchemy reference models, Task 3: Alembic migration `20260706_01`, Index population gate is a query-module check, not startup runtime, downgrade(), upgrade(), Base, LemmaMorphClass, MorphClass (+11 more)

### Community 184 - "Palatalization dots mark the sound outcome"
Cohesion: 0.15
Nodes (12): Compound elements, Consequences, Considered Options, Order of work, Palatalization dots mark the sound outcome, The c rules, The g rules, The palatalization overrides (+4 more)

### Community 185 - "Session: Morphology Wright Catalog — Phase 2 complete"
Cohesion: 0.29
Nodes (7): Architecture, Deliverables, Known limitations (deferred), Next, Session: Morphology Wright Catalog — Phase 2 complete, Summary, Validation

### Community 186 - "Slice 1: Lexicon Rebuild → SQLAlchemy Core ✅"
Cohesion: 0.20
Nodes (10): Slice 1: Lexicon Rebuild → SQLAlchemy Core ✅, Task 10: Slice 1 quality gate, Task 1: Inventory sqlite3 call sites in lexicon build, Task 2: Replace rebuild entry transaction, Task 3: Clear lexicon tables via Core delete, Task 4: Source verification and counts via Core select, Task 6: Entry load + insert via Core, Task 7: Form stream without TEMP table (+2 more)

### Community 187 - "The Old English corpus is a canonical Obsidian vault"
Cohesion: 0.33
Nodes (5): Consequences, Considered options, Context, Decision, The Old English corpus is a canonical Obsidian vault

### Community 188 - "Dictionary browse copies with `c` and previews the definition line"
Cohesion: 0.29
Nodes (6): Consequences, Considered Options, Copy, Dictionary browse copies with `c` and previews the definition line, Focus, Results preview

### Community 189 - "README"
Cohesion: 0.40
Nodes (5): README, README Canonical SQLite, README Python 3.11-3.13, Wright and Wright Old English Grammar 1908, Read the Docs Configuration

### Community 191 - "sys"
Cohesion: 0.04
Nodes (10): TestConsole, TestConsoleQuietMode, TestCreateProgress, TestPrintError, TestPrintInfo, TestPrintSuccess, create_progress(), print_error() (+2 more)

### Community 192 - ".get_details"
Cohesion: 0.08
Nodes (23): Acceptance criteria, Coordinator quick reference — phase order summary, Exact files likely touched, Explicitly deferred (not in this plan), Final whole-branch review, Gate A — Spec review checklist, Gate B — Code review checklist, Global risks (+15 more)

### Community 193 - "Decision"
Cohesion: 0.18
Nodes (10): All or nothing, Consequences, Considered and rejected, Decision, Nothing from the accuracy texts reaches `--out`, Production code grows public seams; its behavior does not change, Readings of the contract, Shape (+2 more)

### Community 194 - "test_cli_convert.py"
Cohesion: 0.29
Nodes (4): test_convert_command_missing_source(), test_convert_command_no_llm(), test_convert_rejects_http_source(), test_convert_rejects_use_llm_flag()

### Community 196 - "_ac_index"
Cohesion: 0.53
Nodes (6): _ac_index(), _disambiguate(), test_diacritic_disambiguate_add_matching_form_does_not_warn(), test_diacritic_disambiguate_add_mismatch_declined_starts_no_annotation(), test_diacritic_disambiguate_replace_mismatch_confirmed_commits(), test_diacritic_disambiguate_replace_mismatch_declined_keeps_state()

### Community 198 - "Machine Assistance For Old English Work Resources"
Cohesion: 0.40
Nodes (4): Gaps, Knowledge, Machine Assistance For Old English Work Resources, Wisdom (Communities)

### Community 200 - "Phase B — Forms Foreign Keys (Legacy Strings Remain)"
Cohesion: 0.11
Nodes (17): Phase B — Commit, Phase B — Forms Foreign Keys (Legacy Strings Remain), Phase B — Gate A: Spec review checklist, Phase B — Gate B: Code review checklist, Phase B validation, Task 1: Alembic migration `20260706_02`, Task 4: Morphology query — optional FK exposure, Task 5: Verification helper (optional but recommended) (+9 more)

### Community 202 - "test_attach_morphology_db.py"
Cohesion: 0.47
Nodes (5): _index_with_attach(), _seed_forms_table(), test_attach_missing_db_fails_for_canonical_only_mode(), test_attach_preserves_forms_and_writes_bt_entries(), test_attach_rerun_is_idempotent_and_preserves_forms()

### Community 204 - "Review Focus"
Cohesion: 0.33
Nodes (5): Dictionary Browse UI Redesign Implementation Plan, Global Constraints, Review Focus, Task 0: Baseline, Task 8: Verification

### Community 205 - "settings.md"
Cohesion: 0.08
Nodes (24): ADR 0007, ADR 0010, CONTEXT.md glossary, Before exploring, read these, Domain Docs, File structure, Flag ADR conflicts, Use the glossary's vocabulary (+16 more)

### Community 207 - "morphology/test_query_service.py"
Cohesion: 0.07
Nodes (37): _form_row(), _index_dictionary(), _insert_bt_entry(), _insert_bt_variant(), _seed_abbod_noun_form(), _seed_abbod_noun_form_with_catalog(), _seed_catalog_morph_class_assignment(), test_dictionary_join_attach_mode_single_db() (+29 more)

### Community 208 - "wyrdcraeft Context"
Cohesion: 0.40
Nodes (5): ADRs, Boundary, Context Docs, Mission, wyrdcraeft Context

### Community 210 - "source_db.py"
Cohesion: 0.33
Nodes (3): make_lexicon_source_db(), seed_bt_tables(), seed_forms()

### Community 211 - "normalized_title + lexicon browse — checkpoint 2026-07-03T12:15"
Cohesion: 0.33
Nodes (5): Done this session, Gates, normalized_title + lexicon browse — checkpoint 2026-07-03T12:15, Ready to commit, User requirement (confirmed)

### Community 213 - "Bosworth-Toller Anglo-Saxon Dictionary"
Cohesion: 0.33
Nodes (6): wyrdcraeft.models.bosworth_toller, Dictionary Architecture, Bosworth-Toller Assist Pane, Macron Index Disambiguation Session, Bosworth-Toller Anglo-Saxon Dictionary, Germanic Lexicon Project

### Community 215 - "BT Usage-vs-Sense Cleanup Handoff"
Cohesion: 0.22
Nodes (8): BT Usage-vs-Sense Cleanup Handoff, Current understanding, Key files, Proposed implementation, Suggested review artifact shape, Suggested skills, Useful corpus findings already gathered, Validation required after edits

### Community 216 - "extract_ambiguity_labels.py"
Cohesion: 0.39
Nodes (4): git(), load(), main(), test_dictionary_query_prints_migration_complete_before_click_error()

### Community 217 - "Phase 3 — Forms Link, Query, and Lexicon Surfacing"
Cohesion: 0.20
Nodes (10): Future (post Phase 3), Phase 3 — Forms Link, Query, and Lexicon Surfacing, Phase 3 — Gate A: Spec review, Phase 3 — Gate B: Code review, Phase 3 validation, Task 1: Schema migration, Task 2: Sink propagation, Task 3: Query service (+2 more)

### Community 218 - "test_cli.py"
Cohesion: 0.20
Nodes (4): database(), test_cli_exports_the_running_checkout(), run(), ExportResult

### Community 219 - "Morphology Generation Correctness"
Cohesion: 0.50
Nodes (3): ADR 0012 Not Perl-Parity-Bound, Wright 1925 Old English Grammar, Changelog ADR 0012

### Community 221 - "Quickstart guide"
Cohesion: 0.29
Nodes (11): wyrdcraeft settings CLI command doc, wyrdcraeft source convert CLI command doc, Configuration: Command Line Tool guide, wyrdcraeft FAQ, Installation guide, Quickstart guide, Using the Command Line Interface guide, Configuration: Python Client guide (+3 more)

### Community 223 - "`diacritic` write commands warn on forms that do not match their key"
Cohesion: 0.40
Nodes (5): Consequences, Considered options, Decisions, `diacritic` write commands warn on forms that do not match their key, Implementation notes

### Community 224 - "normalize_morphology_title"
Cohesion: 0.04
Nodes (44): Canonical Terms, Task 2: Form FK resolver service, Alembic owns lexicon DDL, Locked decisions (human, this session), Rebuild semantics, Slice 2 (unchanged from plan), When `lexicon build` is still required, Background (+36 more)

### Community 225 - "Latin words are left unmarked, and mark-diacritics needs the dictionary database"
Cohesion: 0.25
Nodes (7): Consequences, Considered Options, Finding Latin runs, Latin words are left unmarked, and mark-diacritics needs the dictionary database, The database requirement, The Latin form list, Token classes

### Community 227 - "Macron index: variants are their own entries; the packaged index is repaired, not regenerated"
Cohesion: 0.50
Nodes (4): Consequences, Considered options, Decisions, Macron index: variants are their own entries; the packaged index is repaired, not regenerated

### Community 228 - "upgrade_canonical_db"
Cohesion: 0.08
Nodes (12): Task 7: Update sink and query layers for rich senses and duplicate homographs, lexicon_source_db(), empty_browse_db(), lexicon_source_db(), lexicon_source_db(), _run_index(), _seed_forms_table(), test_bt_entries_allow_duplicate_norm_key_pos() (+4 more)

### Community 229 - "Reference 0005: OCR Structuring Checklist"
Cohesion: 0.10
Nodes (34): abbad worked entry, ADR 0017, ALTO, BT gold annotation layers, anglosaxondictio00bosw-0030.png, anglosaxondictio00bosw-0030.md OCR witness, Non-sigla tokens on the BT stoplist, bt_variant_stoplist.txt (+26 more)

### Community 230 - "Task 1: Define Build Event Models"
Cohesion: 0.13
Nodes (15): Execution Handoff, File Map, Lexicon Build Monitor Implementation Plan, Notes for Implementer, Task 1: Define Build Event Models, Task 2: Build Shared Runtime Controller, Task 3: Expand `rebuild_lexicon(...)` Contract for Events and Cancel, Task 4: Stream `forms` Into TEMP Staging With Live Heartbeats (+7 more)

### Community 231 - "_open_entry"
Cohesion: 0.11
Nodes (24): Task 5b: Sectioned entry column, _column_section_ids(), _etymology_grid(), _insert_rich_entry(), _key_value_rows(), _open_entry(), _patch_details(), _section_label_texts() (+16 more)

### Community 232 - "BT Dictionary Structuring Workflow runbook"
Cohesion: 0.83
Nodes (4): data/oe_bt.txt Bosworth-Toller OCR source file, BT Dictionary Structuring Workflow runbook, Generating the canonical macron list runbook, Bosworth-Toller dictionary corpus sample test fixture

### Community 233 - "Phase 2 — Lemma Morph Class Assignment"
Cohesion: 0.20
Nodes (10): Cleanup (optional same PR or follow-up), Phase 2 — Gate A: Spec review, Phase 2 — Gate B: Code review, Phase 2 — Lemma Morph Class Assignment, Phase 2 validation, Task 1: Schema + migration, Task 2: POS normalization helper, Task 3: Paradigm exemplar registry (+2 more)

### Community 234 - "test_create_app_closes_service_when_unready"
Cohesion: 0.67
Nodes (3): Review Focus, Task 1: Browse readiness on the query service, test_create_app_closes_service_when_unready()

### Community 235 - "Section"
Cohesion: 0.50
Nodes (4): Line, Paragraph, Section, Sentence

### Community 238 - "Morphology Dictionary: Adjectives, Verbs, Participles, Numerals, Adverbs, Nouns"
Cohesion: 0.50
Nodes (4): Morphology Dictionary: Adjectives, Verbs, Participles, Numerals, Adverbs, Nouns, Manual Strong-Verb Inflected Forms Table, Adverb Comparison Paradigm Table, Old English Prefix/Preposition Word List

### Community 242 - "_load_folded_word_list"
Cohesion: 0.67
Nodes (3): GPalatalizer Reads g/frontal.txt Plan, FRONTAL_G_EXCEPTIONS union into frontal.txt, _load_folded_word_list

### Community 243 - "Python coding standards"
Cohesion: 0.67
Nodes (3): Python coding standards, Contributing guide, Napoleon docstring quality gate (make napoleon-gate)

### Community 255 - "definition_line.py"
Cohesion: 0.23
Nodes (5): _dedupe_casefold(), _format_gloss(), _is_or_boundary(), _strip_leading_to(), _word_key()

### Community 290 - "require_populated_dictionary_index"
Cohesion: 0.50
Nodes (4): DictionaryBrowseQueryService.ensure_ready, Dictionary CLI index gate and morph paths Plan, Morphology input path policy, require_populated_dictionary_index

### Community 292 - "normalized_title — checkpoint 2026-07-03T12:10"
Cohesion: 0.40
Nodes (4): Done, Gates (2026-07-03 follow-up), normalized_title — checkpoint 2026-07-03T12:10, Remain

### Community 296 - "Orchestrator Checkpoint"
Cohesion: 0.18
Nodes (10): BTSpellingNormalizer, Active blockers, Last 3 log events, Locked decisions, Orchestrator Checkpoint, Phase 08 no-op rationale, Phase status, Resume here (+2 more)

### Community 299 - "Standard JSON Representation for Old English Texts (schema spec)"
Cohesion: 0.29
Nodes (7): Standard JSON Representation for Old English Texts (schema spec), Alfred's preface to Gregory's Pastoral Care (test fixture, prose+verse), Beowulf (Wyatt edition) test fixture text, Cædmon's Hymn narrative (Bede) test fixture, Solomon and Saturn dialogue sample lines test fixture, Solomon and Saturn dialogue test fixture, Beowulf opening lines test fixture (poetry)

### Community 303 - "models/__init__.py"
Cohesion: 0.11
Nodes (10): sample_doc(), test_tei_roundtrip_minimal_prose(), test_tei_roundtrip_minimal_verse_dialogue(), Line, Paragraph, Section, Sentence, TextMetadata (+2 more)

### Community 306 - "forms.py"
Cohesion: 0.06
Nodes (14): Task 5: Fixtures and input sets, main(), test_builder_folds_and_adds_variants(), test_contains_matches_medieval_spellings(), test_fold_and_variants(), test_packaged_latin_list(), test_latin_iter_lines_keeps_file_order(), test_split_segments_drops_dashes_and_empties() (+6 more)

## Ambiguous Edges - Review These
- `Configuration file format ambiguity` → `Configuration: Command Line Tool`  [AMBIGUOUS]
  doc/source/overview/configuration_cli.rst · relation: defines
- `Configuration file format ambiguity` → `Quickstart guide`  [AMBIGUOUS]
  doc/source/overview/quickstart.rst · relation: references
- `Output format default ambiguity` → `Configuration: Command Line Tool`  [AMBIGUOUS]
  doc/source/overview/configuration_cli.rst · relation: defines
- `PVS6 device configuration residue` → `Installation`  [AMBIGUOUS]
  doc/source/overview/installation.rst · relation: references
- `tfmate name residue` → `Frequently Asked Questions`  [AMBIGUOUS]
  doc/source/overview/faq.rst · relation: references
- `Configuration: Command Line Tool` → `directory-api-client template residue`  [AMBIGUOUS]
  doc/source/overview/configuration_cli.rst · relation: references
- `Installation` → `directory-api-client template residue`  [AMBIGUOUS]
  doc/source/overview/installation.rst · relation: references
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
- **193 isolated node(s):** `Beowulf (Wyatt 1894)`, `West-Saxon Gospel of Mark`, `bt_edit_log`, `wyrdcraeft diacritic`, `wyrdcraeft morphology` (+188 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 3347 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **85 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ParadigmClassMapper` connect `ParadigmClassMapper` to `test_wright_audit.py`, `test_build_runner_paths.py`, `generation/query.py`, `OENormalizer`, `sqlalchemy.py`, `test_lemma_morph_assignment.py`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Are the 60 inferred relationships involving `Word` (e.g. with `Decision` and `Decision`) actually correct?**
  _`Word` has 60 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Beowulf (Wyatt 1894)`, `West-Saxon Gospel of Mark`, `bt_edit_log` to the rest of the system?**
  _193 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `adj_forms.py` be split into smaller, more focused modules?**
  _Cohesion score 0.04924102184376157 - nodes in this community are weakly interconnected._
- **Why does `cli()` connect `cli` to `WeakVerbGenerator`, `MorphologyCatalogLoader`, `GeneratorSession`, `TestCLIGlobalOptions`, `TestCLISettings`, `ExportError`, `Path`, `AGENTS.md`, `TestCLISettingsCreate`, `Settings`, `runtime.py`, `Handoff: plan the g/c palatalization fix for mark-diacritics`, `Global Constraints`, `test_child_help_skips_database_gate`, `test_ocr_command_group_removed`, `test_cli_dictionary.py`, `cli.py`, `The Old English corpus is a canonical Obsidian vault`, `sys`, `test_cli_convert.py`, `upgrade_canonical_db`, `_ac_index`, `diacritics.py`, `settings.md`, `TestCLIErrorHandling`, `rules_v2.py`, `BTQueryService`, `test_cli.py`, `test_cli_diacritic.py`, `RawBlock`, `TestCLIVersion`, `test_cli_morphology.py`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Configuration file format ambiguity` and `Configuration: Command Line Tool`?**
  _Edge tagged AMBIGUOUS (relation: defines) - confidence is low._
- **What is the exact relationship between `Configuration file format ambiguity` and `Quickstart guide`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._