# Matched fixture provenance

## Rule (from A2J-H1G3A)

Every emulator snapshot must be generated using the exact firmware image with which it will be executed. Do not restore historical RAM/register state against a different executable layout. Do not modify SD fixtures after restore when that would invalidate filesystem-cache state.

## Workspace

| Item | Path / value |
|---|---|
| Work dir | `/tmp/a2jh2-work` |
| PPF | `PlayPlus_FreePlay_01.ppf` |
| PPF SHA-256 | `23637235314dbb9afc3a85c0ed563961c8a69c64fd64abe23f6f7076981f6766` |
| Snap | `proto.boot.snap` |
| Snap SHA-256 | `47d56ca0df8f810a4bf1726fca70a07ae4add02fdff604ccb33d24c465d37832` |
| SD image | `sd.img` |
| Symbol map | `link.map` from H1G3 corrected build |
| Helper | `research/audio_lab_a2jh1g3a/tools/make_matched_snap.py` |

## Snapshot creation procedure

1. Copy corrected PPF + `link.map` into a disposable work dir.
2. Seed `sd.img` from the H1F vplay card image.
3. Place GAR **before** staging: `ui.prepare_card(ui.gar('s64.gar'))`.
4. `stage.stage(ppf, None, proto.boot.snap, seconds=50, keep_sd=True)`.
5. Subsequent boots use that snap with **no** post-restore `prepare_card` (H1G3A cache rule).

This phase reused the already-matched H1G3A corrected snap (same PPF hash). Verified in `evidence/fixture_provenance.json`.

## GAR fixture

| Field | Value |
|---|---|
| On-card path | `/AudioLab/source.gar` |
| Size | 80 B |
| SHA-256 | `6c69fcdf0e750c5f7ca6a7c6beeedc8096a2017163d46ff680d81e92b1e3d158` |
| Source file | `/tmp/a2jh1a-gar/s64.gar` (identical digest) |

## Emulator configuration

- Target: Play+ 1.3.0 / `vplay`
- Virtual clock: `INSNS_PER_MS = 100_000`
- Stock millis: `fw_millis` at `0x200064c8` (u32), advanced by SysTick ISR 15
- Heap walk: free-list `0x20039B54`, sbrk start `0x20039B58`, end `0x2003B198`
- CFW RAM: `0x20002700..0x200027ff`

## Limitation

Matched-snap boots are post-`main` UI states. They already include a completed `cfw_reset_init` from the image that produced the snap. They do **not** re-execute Reset_Handler unless a separate reset model is used.
