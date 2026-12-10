# Audio Lab A2C — Resource Recovery (restricted research)

Primary decision: **`AUDIO_LAB_RESOURCE_RECOVERY_PARTIAL`**  
Direction: **`CONTINUE_RESOURCE_ARCHITECTURE_RESEARCH`**  
Branch: `cursor/audio-lab-a2c-resource-recovery`

## Reproduce

```bash
# Frozen A1/A2A + A2B measurements
make -C research/audio_lab_a2c frozen

# Minimal engines
make -C research/audio_lab_a2c test eval-rhythm eval-pitch thumb-size
```

Requires: `clang`, `python3`, host `size`. ARM `ld.lld` optional; absence blocks linked ELF (recorded).

## Deliverables

- `A2C_RESOURCE_RECOVERY_REPORT.md`
- `EXECUTABLE_CAPACITY_REASSESSMENT.md`
- `NATIVE_MEMORY_ALLOCATION_EVIDENCE.md`
- `MODULAR_EXECUTION_FEASIBILITY.md`
- `NATIVE_DSP_DISCOVERY.md`
- `MINIMAL_RHYTHM_ENGINE_REPORT.md`
- `MINIMAL_PITCH_ENGINE_REPORT.md`
- `INCREMENTAL_EXECUTION_DESIGN.md`
- `GENESIS_FOOTPRINT_RECOVERY.md`
- `EXTERNAL_PROCESSING_FALLBACK.md`
- `ARCHITECTURE_COMPARISON.md`
- `RESOURCE_GATE_MATRIX.md`
- `NEXT_PHASE_RECOMMENDATION.md`
- `EVIDENCE_INDEX.md`

Experimental sources under `include/`, `src/`, `tests/`, `tools/`, `fixtures/` (generated), `results/`.

## Safety

No flash, no production CFW changes, no Apply, no unverified alloc/exec.
