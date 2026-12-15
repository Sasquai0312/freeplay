# A2J-H5 final offline acceptance report

## Decision

**`A2JH5_INTEGRATED_OFFLINE_ACCEPTANCE_PARTIAL`**

## Frozen baseline

| Item | Value |
|---|---|
| H4 commit | `dd80db2d8fc34abb39b4d0d6ba02bed16dea3415` |
| PPF SHA-256 | `6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524` |
| Cave / outside | 15,930 B / 0 unexpected |
| `emu_slice` | 43/43 |

## What passed on this image (new integrated evidence)

- Seven Genesis labs with actual Generate depth (Mutate with source notes; Chords with native major).
- Hybrid Audio Lab reference path (`nev=7`, hash `882377695`) and Apply at 16/32/64.
- Destination staleness for note/vel/dur/activation; Fail-7 recovery lock.
- Error-state encoder isolation (`fw_in_encoder=0` while `ST_ERR`).
- Leave/retire/reentry; startup/rollover suite (H2A01–20) with H2A07 harness false-FAIL reconciled.
- Production verifier + resource gates unchanged.

## What blocks full offline acceptance

1. **Gamma/Delta Open and Save Project fixtures** unavailable (`a2js0c-vplay` SD not recovered) → H5-E06..E12 **BLOCKED**.
2. **Fail-4 exact restored-state** still **PARTIAL**.
3. **Explicit 592-byte FIL heap-preflight inject** still **PARTIAL** (not substituted with missing GAR).
4. **Mod harness** (`functions.tsv`) **BLOCKED**.

These are fixture/harness gaps, not demonstrated firmware regressions.

## Totals (merged matrix)

See `INTEGRATED_ACCEPTANCE_MATRIX.tsv` / `evidence/acceptance_merged.json`.

## Tokens

Accepted: `A2JH4_ERROR_INPUT_CORRECTION_OFFLINE_VALIDATED`.  
Preserved: H1G3, H2A, H3, allocator/reset/storage residuals, snapshot architecture approvals.
