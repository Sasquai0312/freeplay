# A2J-H2 baseline provenance

## Decision tokens accepted / preserved

- Accepted: `A2JH1G3A_STARTUP_FUNCTIONAL_REGRESSION_PARTIAL`
- Preserved: `A2JH1G3_STARTUP_OWNERSHIP_CORRECTION_OFFLINE_VALIDATED`
- Preserved: `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED`
- Preserved: `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED`
- Preserved: `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED`
- P2 remains **BLOCKED**. No firmware correction authorized in this phase.

## Git commits

| Label | Commit |
|---|---|
| A2J-H1D | `392251e36e8d17dd97da2b5156f43aac0cfd2d1e` |
| A2J-H1G3 | `5434e7608f31439552f6f8cbf1576fe793002483` |
| A2J-H1G3A | `736b174821b246c94720cd7f69e74cff16d80066` |
| This branch tip | see git log on `cursor/audio-lab-a2jh2-millis-rollover-lifecycle-3a35` |

Branch created from H1G3A. Existing research PRs preserved without merging.

## Corrected firmware container

| Field | Value |
|---|---|
| Path | `/tmp/a2jh2-work/PlayPlus_FreePlay_01.ppf` (copy of H1G3 corrected build) |
| SHA-256 | `23637235314dbb9afc3a85c0ed563961c8a69c64fd64abe23f6f7076981f6766` |
| Match | **PASS** (byte-identical to authorized corrected container) |
| `cfw_reset_init` | `0x6018f951` (map) / cave `0x6018f950` |
| Hook | Reset_Handler BL `@0x600303a0` → `cfw_reset_init` |

## Resource baseline (unchanged; not re-linked)

| Quantity | Value |
|---|---|
| Extension span | 62,856 B |
| Max extension span | 63,488 B |
| Feature margin | 632 B |
| Executable cave usage | 15,938 B |
| Remaining cave | 446 B |
| Protected reserve | 2,048 B |
| Persistent CFW region | 256 B |
| Audio Lab session (payload) | 84 B |
| Startup wrapper | 28 B |
| Native FIL payload / chunk | 592 / 600 B |

## Scope

Bounded offline research only. No corrective linking. Disposable emulator state. Firmware-matched snapshots required (H1G3A rule).
