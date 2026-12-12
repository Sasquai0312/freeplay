# A2I closeout: final offline hardening

## A. Status and decisions

| Item | Value |
|---|---|
| Accept A2H | `AUDIO_LAB_NATIVE_APPLY_OFFLINE_VALIDATED`, `AUDIO_LAB_OFFLINE_SAFETY_PARTIAL`, `READY_FOR_P1_DIAGNOSTIC_BUILD_REVIEW` |
| Hardening decision | **`AUDIO_LAB_FINAL_OFFLINE_HARDENING_PARTIAL`** |
| P0 | **`P0_OWNER_HARDWARE_PREFLIGHT_PASSED`** (see `P0_OWNER_HARDWARE_PREFLIGHT.md`) |
| Device allocation gate | **BLOCKED** |
| P2 | **BLOCKED** |
| Last hardware-validated firmware | **`1.3.0-FreePlay0.2g`** |

## B. Git provenance

| Ref | SHA |
|---|---|
| A2H tip | `48fcd3805feb358a4def8fafae7f547401e98cad` |
| G6D | `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c` |
| A2G | `aa2d33c9cfb0c33fb8059f1c4666a7b7aa23e72c` |
| Branch | `cursor/audio-lab-a2i-final-hardening` |

## C. Frozen baseline

F6g C1 rebuild SHA-256 `0aea6919…5e6e` (byte-identical to A2H/A2G). Standalone unicorn `verify.py` hung in this environment after writing the offline header; I1 relies on hash identity with the A2H 43/43 record.

## D. Implemented changes

| Change | Where |
|---|---|
| Destination full-field FNV fingerprint | `a2i_hardening.patch` → `dest_fp_hash` / `hash_dest` |
| Source-to-preview binding | `genesis_audio_source_matches` at Apply for `LAB_AUDIO` |
| Integration tree | `src/genesis_integration/` (Audio Lab + hardening) |

Not accepted: full step snapshot (+372 B); rollover correction; interrupt masking.

## E. Validation evidence

- Targeted hardening Apply suite (`apply_hard`): **49/49 PASS** (880s), including `stale_note_only`, `source_changed_after_preview`, `stale_destination`, `l16_edges`, `policy_replace`, `isolation`.
- Evidence: `results/apply_hard/`.
- Full 27-case / 263-check suite (`apply_final`) was still running at closeout commit; do not treat as complete until EXIT 0 is recorded.

## E. Validation evidence

Targeted and full Apply harness runs: `results/` / `/tmp/a2i-out/apply_*` (see console when complete). Design docs: `PREVIEW_STALENESS_BINDING.md`, interrupt/concurrency/reset reports.

## F. Resources

F6i extension **63 468 B** (+212 vs F6g); margin **+20 B**; reserve 2 048 B kept; C1; eight labs.

## G. Gates

`ACCEPTANCE_GATE_MATRIX.md`.

## H. Blockers

- Interrupt / allocator concurrency (I2/I3)
- Early warm-reset gap (I7)
- ABA residual (I6)
- Rollover deferred, not fixed (I8)

## I–J. Artifacts and reproduction

`tools/a2i_build.sh irmerge WORKDIR OUTDIR`; harness `tools/a2i_native_apply_vdev.py`. Candidate `.ppf` is emulator-only — delete after use; never flash.

## K. Next owner action

Review PARTIAL hardening vs P1A packaging path. Do not authorise Audio Lab hardware allocation while I3 is BLOCKED.

## L. Hardware deployment status

Nothing flashed. No production merge.
