# Evidence index and reading key

Start with [the decision](FINAL_DEPLOYMENT_RESIDUAL_ASSESSMENT.md), [the 36-row register](CONSOLIDATED_RESIDUAL_REGISTER.tsv) and [the authority matrix](DEPLOYMENT_DECISION_MATRIX.md). All historical files are in the research tree pinned by H5B commit `521c339dbc28e4ac5fc234515cf01f2c1e4e73c4`. Relative historical links resolve inside the repository. The standalone archive contains H6 reports only.

## Reading the classifications

A letter followed by two digits in an **evidence field** or in square brackets combines an evidence class with an artifact group. For example [C10] is the injected null observation and [V10] the stock branch associated with that same investigation. Risk IDs in the first column are separate. “Native” means linked instructions in an emulator. “Verified stock” identifies a stock path or behavior verified from the image or native trace, without asserting field frequency.

- **V** — Verified stock behavior
- **N** — Demonstrated native offline behavior
- **S** — Static source or disassembly evidence
- **C** — Controlled emulator observation
- **Y** — Synthetic retained-memory observation
- **O** — Historical physical observation
- **H** — Hypothetical exposure
- **I** — Inference
- **U** — Unresolved

In the register the evidence classes describe the factual basis or the specified gap. Unless an observation explicitly establishes it, the failure mechanism and consequence are conditional exposures [H], remaining uncertainty is [U], and origin, severity, likelihood, exposure change, recovery judgments, gate decisions and recommendations are assessment inferences [I] from the cited artifacts. Observations required for closure are prospective. Constraints, accepted decisions and authority levels come from the owner's H6 brief §§1–22. No external device claims are assumed.

## Artifact groups

**01 · H5B** — Frozen parent, builds and artifact identities. [BASELINE_PROVENANCE.md](../audio_lab_a2jh5b/BASELINE_PROVENANCE.md) · [manifest_check.tsv](../audio_lab_a2jh5b/manifest_check.tsv) · [final_checks.log](../audio_lab_a2jh5b/final_checks.log) · [inputs.sha256](../audio_lab_a2jh5b/inputs.sha256)

**02 · H5B** — All 119 gates, exact inherited rows and original predicates. [audit.py](../audio_lab_a2jh5b/audit.py) · [audit.log](../audio_lab_a2jh5b/audit.log) · [UPDATED_INTEGRATED_ACCEPTANCE_MATRIX.tsv](../audio_lab_a2jh5b/UPDATED_INTEGRATED_ACCEPTANCE_MATRIX.tsv) · [ASSERTION_EQUIVALENCE.tsv](../audio_lab_a2jh5b/ASSERTION_EQUIVALENCE.tsv)

**03 · H5B** — Native Mod path, producer and consumer, menu controls. [MOD_EXECUTION_RESULTS.md](../audio_lab_a2jh5b/MOD_EXECUTION_RESULTS.md) · [SYMBOL_PROVENANCE.md](../audio_lab_a2jh5b/SYMBOL_PROVENANCE.md) · [MOD_HARNESS_CONTRACT.md](../audio_lab_a2jh5b/MOD_HARNESS_CONTRACT.md) · [groups.patch](../audio_lab_a2jh5b/groups.patch) · [cc.patch](../audio_lab_a2jh5b/cc.patch) · [group5.log](../audio_lab_a2jh5b/group5.log) · [group7.log](../audio_lab_a2jh5b/group7.log) · [row6_negative.log](../audio_lab_a2jh5b/row6_negative.log) · [ownership.log](../audio_lab_a2jh5b/ownership.log)

**04 · H5B** — Production verification and incomplete duplicate. [RESOURCE_AND_VERIFIER_RESULTS.md](../audio_lab_a2jh5b/RESOURCE_AND_VERIFIER_RESULTS.md) · [build.log](../audio_lab_a2jh5b/build.log) · [emu_slice.log](../audio_lab_a2jh5b/emu_slice.log)

**05 · H5** — H4 functional coverage before H5A closure. [RETAINED_SEVEN_LAB_RESULTS.md](../audio_lab_a2jh5/RETAINED_SEVEN_LAB_RESULTS.md) · [HYBRID_AUDIO_LAB_RESULTS.md](../audio_lab_a2jh5/HYBRID_AUDIO_LAB_RESULTS.md) · [NATIVE_APPLY_AND_STALENESS_RESULTS.md](../audio_lab_a2jh5/NATIVE_APPLY_AND_STALENESS_RESULTS.md) · [FINAL_OFFLINE_ACCEPTANCE_REPORT.md](../audio_lab_a2jh5/FINAL_OFFLINE_ACCEPTANCE_REPORT.md)

**06 · H5A** — Gap closure, binding and replacement. [FINAL_OFFLINE_ACCEPTANCE_REPORT.md](../audio_lab_a2jh5a/FINAL_OFFLINE_ACCEPTANCE_REPORT.md) · [CONFIGURATION_BINDING_RESULTS.md](../audio_lab_a2jh5a/CONFIGURATION_BINDING_RESULTS.md) · [DESTINATION_IDENTITY_RESULTS.md](../audio_lab_a2jh5a/DESTINATION_IDENTITY_RESULTS.md) · [REPLACEMENT_REGION_RESULTS.md](../audio_lab_a2jh5a/REPLACEMENT_REGION_RESULTS.md)

**07 · H5A** — Restoration, lock and native project paths. [FAIL4_RESTORATION_EVIDENCE.md](../audio_lab_a2jh5a/FAIL4_RESTORATION_EVIDENCE.md) · [PROJECT_OPEN_SAVE_RESULTS.md](../audio_lab_a2jh5a/PROJECT_OPEN_SAVE_RESULTS.md)

**08 · H1A** — Snapshot reuse and historical failure controls. [REGENERATION_AND_FILE_ACCESS.md](../audio_lab_a2jh1a/REGENERATION_AND_FILE_ACCESS.md) · [RECOVERY_LOCK_RESULTS.md](../audio_lab_a2jh1a/RECOVERY_LOCK_RESULTS.md)

**09 · H1B** — Stale-preview defect and ineligibility. [ROOT_CAUSE_ANALYSIS.md](../audio_lab_a2jh1b/ROOT_CAUSE_ANALYSIS.md) · [STALE_APPLY_REJECTION.md](../audio_lab_a2jh1b/STALE_APPLY_REJECTION.md)

**10 · H1C** — Stock allocation chain and injected null with advancing clock. [CALL_CHAIN_AUDIT.md](../audio_lab_a2jh1c/CALL_CHAIN_AUDIT.md) · [FAILURE_PATH.md](../audio_lab_a2jh1c/FAILURE_PATH.md)

**11 · H1D** — First fit, conservative refusals, retry. [HEAP_INSPECTION_CONTRACT.md](../audio_lab_a2jh1d/HEAP_INSPECTION_CONTRACT.md) · [RECOVERABLE_REFUSAL_RESULTS.md](../audio_lab_a2jh1d/RECOVERABLE_REFUSAL_RESULTS.md)

**12 · H1E** — Shared metadata, locks and interval. [ALLOCATOR_OWNERSHIP_MAP.md](../audio_lab_a2jh1e/ALLOCATOR_OWNERSHIP_MAP.md) · [NATIVE_SERIALIZATION_CONTRACT.md](../audio_lab_a2jh1e/NATIVE_SERIALIZATION_CONTRACT.md) · [CHECK_TO_ALLOCATION_INTERVAL.md](../audio_lab_a2jh1e/CHECK_TO_ALLOCATION_INTERVAL.md)

**13 · H1E** — Vector edges, actual trace population, host callback and older diagnostic reading. [INTERRUPT_VECTOR_REACHABILITY.md](../audio_lab_a2jh1e/INTERRUPT_VECTOR_REACHABILITY.md) · [HEAP_INSPECTION_CONCURRENCY.md](../audio_lab_a2jh1e/HEAP_INSPECTION_CONCURRENCY.md) · [ALLOCATION_CONTEXT_TRACE.tsv](../audio_lab_a2jh1e/ALLOCATION_CONTEXT_TRACE.tsv) · [EVIDENCE_INDEX.md](../audio_lab_a2jh1e/EVIDENCE_INDEX.md)

**14 · H5A** — H4 refusal and retry controls. [HEAP_PREFLIGHT_REFUSAL_EVIDENCE.md](../audio_lab_a2jh5a/HEAP_PREFLIGHT_REFUSAL_EVIDENCE.md) · [SESSION_ALLOCATION_REFUSAL_EVIDENCE.md](../audio_lab_a2jh5a/SESSION_ALLOCATION_REFUSAL_EVIDENCE.md) · [RETURNING_CLOSE_FAILURE_EVIDENCE.md](../audio_lab_a2jh5a/RETURNING_CLOSE_FAILURE_EVIDENCE.md)

**15 · F0A** — Native return conventions, historical WAV buffer and stock waits. [NATIVE_FILE_WRAPPER_CONTRACT.md](../audio_lab_a2jf0a/NATIVE_FILE_WRAPPER_CONTRACT.md) · [FILE_HANDLE_LIFETIME.md](../audio_lab_a2jf0a/FILE_HANDLE_LIFETIME.md) · [BUFFER_COMPLETION_EVIDENCE.md](../audio_lab_a2jf0a/BUFFER_COMPLETION_EVIDENCE.md) · [DISK_READ_COMPLETION_AUDIT.md](../audio_lab_a2jf0a/DISK_READ_COMPLETION_AUDIT.md)

**16 · H1** — GAR1 format, integrity and identity limits. [RHYTHM_RECORD_CONTRACT.md](../audio_lab_a2jh1/RHYTHM_RECORD_CONTRACT.md)

**17 · H3** — Effective hybrid ordering and measured logical and disk destinations. [GAR_ACQUISITION_CALL_PATH.md](../audio_lab_a2jh3/GAR_ACQUISITION_CALL_PATH.md) · [STORAGE_DESTINATION_TRACE.tsv](../audio_lab_a2jh3/STORAGE_DESTINATION_TRACE.tsv) · [DMA_MEMORY_REGION_ASSESSMENT.md](../audio_lab_a2jh3/DMA_MEMORY_REGION_ASSESSMENT.md)

**18 · H3** — Static controller selection and cache paths. [DIRECT_AND_BOUNCE_PATHS.md](../audio_lab_a2jh3/DIRECT_AND_BOUNCE_PATHS.md) · [CACHE_MAINTENANCE_AUDIT.md](../audio_lab_a2jh3/CACHE_MAINTENANCE_AUDIT.md)

**19 · H3** — Producer gap, wait consumer, returning failures. [COMPLETION_EVENT_REACHABILITY.md](../audio_lab_a2jh3/COMPLETION_EVENT_REACHABILITY.md) · [SUCCESSFUL_TRANSFER_CONTRACT.md](../audio_lab_a2jh3/SUCCESSFUL_TRANSFER_CONTRACT.md) · [ERROR_AND_TIMEOUT_TERMINATION.md](../audio_lab_a2jh3/ERROR_AND_TIMEOUT_TERMINATION.md)

**20 · H3** — Media and writer uncertainties. [CARD_REMOVAL_AND_CONCURRENCY_RESIDUALS.md](../audio_lab_a2jh3/CARD_REMOVAL_AND_CONCURRENCY_RESIDUALS.md) · [ACCEPTANCE_GATE_MATRIX.md](../audio_lab_a2jh3/ACCEPTANCE_GATE_MATRIX.md)

**21 · H1F** — Open, cancel, leave and lock. [PROJECT_TRANSITION_REACHABILITY.md](../audio_lab_a2jh1f/PROJECT_TRANSITION_REACHABILITY.md) · [RECOVERY_AND_CONFIRMATION_LIFECYCLE.md](../audio_lab_a2jh1f/RECOVERY_AND_CONFIRMATION_LIFECYCLE.md)

**22 · H1F1** — Dirty Save init and unexecuted save question. [EXECUTION_CONTEXT_ASSESSMENT.md](../audio_lab_a2jh1f1/EXECUTION_CONTEXT_ASSESSMENT.md) · [GENESIS_LIFECYCLE_RELATIONSHIP.md](../audio_lab_a2jh1f1/GENESIS_LIFECYCLE_RELATIONSHIP.md)

**23 · H1G** — Retained early miss and synthetic limits. [NATIVE_RESET_MECHANISM.md](../audio_lab_a2jh1g/NATIVE_RESET_MECHANISM.md) · [PERSISTENT_POINTER_VALIDITY.md](../audio_lab_a2jh1g/PERSISTENT_POINTER_VALIDITY.md)

**24 · H1G1** — Rejected writable marker. [RESET_MARKER_OWNERSHIP_AUDIT.md](../audio_lab_a2jh1g1/RESET_MARKER_OWNERSHIP_AUDIT.md)

**25 · H1G2** — Boundary assumptions. [RESET_MECHANISM_COVERAGE.md](../audio_lab_a2jh1g2/RESET_MECHANISM_COVERAGE.md)

**26 · H1G3** — Guarded zero, CRT, fresh lifetime. [CFW_MEMORY_BOUNDARY_VALIDATION.md](../audio_lab_a2jh1g3/CFW_MEMORY_BOUNDARY_VALIDATION.md) · [ABI_AND_CONTINUATION_VALIDATION.md](../audio_lab_a2jh1g3/ABI_AND_CONTINUATION_VALIDATION.md) · [RECOVERY_STATE_ASSESSMENT.md](../audio_lab_a2jh1g3/RECOVERY_STATE_ASSESSMENT.md)

**27 · H1G3A** — Historical snapshot mismatch. [HARNESS_FAILURE_REPRODUCTION.md](../audio_lab_a2jh1g3a/HARNESS_FAILURE_REPRODUCTION.md) · [FIXTURE_RECOVERY.md](../audio_lab_a2jh1g3a/FIXTURE_RECOVERY.md)

**28 · H2** — Pre-fix abandonment and lost lock. [LONG_UPTIME_RESOURCE_ASSESSMENT.md](../audio_lab_a2jh2/LONG_UPTIME_RESOURCE_ASSESSMENT.md) · [RECOVERY_LOCK_LIFECYCLE.md](../audio_lab_a2jh2/RECOVERY_LOCK_LIFECYCLE.md) · [INTERRUPT_SIDE_BEHAVIOR.md](../audio_lab_a2jh2/INTERRUPT_SIDE_BEHAVIOR.md)

**29 · H2A** — Play+ ownership, Mod edge and fallback. [PERSISTENT_OWNER_CONTINUITY.md](../audio_lab_a2jh2a/PERSISTENT_OWNER_CONTINUITY.md) · [RECOVERY_LOCK_PRESERVATION.md](../audio_lab_a2jh2a/RECOVERY_LOCK_PRESERVATION.md) · [MOD_AND_TIMER_REGRESSION.md](../audio_lab_a2jh2a/MOD_AND_TIMER_REGRESSION.md) · [CROSS_TARGET_COMPATIBILITY.md](../audio_lab_a2jh2a/CROSS_TARGET_COMPATIBILITY.md) · [RESET_BYPASS_RESIDUAL.md](../audio_lab_a2jh2a/RESET_BYPASS_RESIDUAL.md)

**30 · H5** — Integrated startup/rollover and error isolation. [STARTUP_AND_ROLLOVER_RESULTS.md](../audio_lab_a2jh5/STARTUP_AND_ROLLOVER_RESULTS.md) · [ERROR_INPUT_ISOLATION_RESULTS.md](../audio_lab_a2jh5/ERROR_INPUT_ISOLATION_RESULTS.md) · [REMAINING_DEPLOYMENT_BLOCKERS.md](../audio_lab_a2jh5/REMAINING_DEPLOYMENT_BLOCKERS.md)

**31 · H4** — Encoder defect, correction and limits. [ERROR_INPUT_DEFECT_ASSESSMENT.md](../audio_lab_a2jh4/ERROR_INPUT_DEFECT_ASSESSMENT.md) · [RECOVERY_AND_RETRY_RESULTS.md](../audio_lab_a2jh4/RECOVERY_AND_RETRY_RESULTS.md) · [RESOURCE_MEASUREMENTS.md](../audio_lab_a2jh4/RESOURCE_MEASUREMENTS.md)

**32 · A** — Historical rollback only. [P1B_OWNER_CLARIFICATION.md](../audio_lab_a2ja/P1B_OWNER_CLARIFICATION.md)

**33 · H5A** — Original 118 passes and blocked Mod row. [UPDATED_INTEGRATED_ACCEPTANCE_MATRIX.tsv](../audio_lab_a2jh5a/UPDATED_INTEGRATED_ACCEPTANCE_MATRIX.tsv)

**34 · H5** — Manifest and accepted recipe. [EFFECTIVE_SOURCE_MANIFEST.tsv](../audio_lab_a2jh5/EFFECTIVE_SOURCE_MANIFEST.tsv) · [REPRODUCIBLE_BUILD.md](../audio_lab_a2jh5/REPRODUCIBLE_BUILD.md)

**35 · H5B** — Boot fixture and published checksums. [fixture.sha256](../audio_lab_a2jh5b/fixture.sha256) · [SHA256SUMS](../audio_lab_a2jh5b/SHA256SUMS) · [original.log](../audio_lab_a2jh5b/original.log)

**36 · H6** — H6 verification and boundaries. [BASELINE_PROVENANCE.md](../audio_lab_a2jh6/BASELINE_PROVENANCE.md) · [H5B_EVIDENCE_PRESERVATION.md](../audio_lab_a2jh6/H5B_EVIDENCE_PRESERVATION.md) · [RESOURCE_AND_BASELINE_INTEGRITY.md](../audio_lab_a2jh6/RESOURCE_AND_BASELINE_INTEGRITY.md)

**37 · H6** — Protection dependencies and authority. [OWNER_PROTECTION_PREREQUISITES.md](../audio_lab_a2jh6/OWNER_PROTECTION_PREREQUISITES.md) · [DEPLOYMENT_DECISION_MATRIX.md](../audio_lab_a2jh6/DEPLOYMENT_DECISION_MATRIX.md)

**38 · H6** — Observation requirements and limits. [DIAGNOSTIC_FEASIBILITY_ASSESSMENT.md](../audio_lab_a2jh6/DIAGNOSTIC_FEASIBILITY_ASSESSMENT.md) · [OFFLINE_INVESTIGATION_LIMITS.md](../audio_lab_a2jh6/OFFLINE_INVESTIGATION_LIMITS.md)

**39 · H6** — Local file digest comparison, no device evidence. [LOCAL_ARTIFACT_CHECKS.tsv](../audio_lab_a2jh6/LOCAL_ARTIFACT_CHECKS.tsv)

## Review audit

[Acceptance gates](ACCEPTANCE_GATE_MATRIX.md) cover the H6 assessment. [Exposure classification](STOCK_VS_GENESIS_EXPOSURE.md) defines categories and severity. [Evidence preservation](H5B_EVIDENCE_PRESERVATION.md) explains the public copy. [SHA256SUMS](SHA256SUMS) covers H6 deliverables except itself.
