# GAR1 rhythm record contract

The record is the H0 GAR1 layout with three tighter rules. All 80 bytes are untrusted. The record holds no native address, no destination pointer, and no recovery state.

## Layout

Little-endian. Total length 80.

| Offset | Width | Field | Accepted value |
|---:|---:|---|---|
| 0 | u32 | Magic | `0x31524147` (`GAR1`) |
| 4 | u16 | Version | 1 |
| 6 | u16 | Phrase length | 1..64, and equal to the requested length |
| 8 | u8 | Sensitivity | 0..100, and equal to the requested percent |
| 9 | u8 | Flags | 0 |
| 10 | u16 | Tempo | Tenths of a BPM, 200..4000, and equal to the requested tenths |
| 12 | u8[64] | Velocity | 0 or 1..127. Index `>=` phrase length must be 0 |
| 76 | u32 | FNV-1a | Hash of the first 76 bytes |

FNV-1a uses offset basis `2166136261` and prime `16777619`. The checksum detects a flipped byte. It is not authentication. A checksum that matches an illegal structure is still rejected. Phrase length 0 with a recomputed hash fails. Velocity 200 with a recomputed hash fails. A nonzero byte past the phrase length fails.

## What changed from the H0 checker

The H0 checker accepted any velocity byte and did not require the unused tail to be zero. This prototype rejects velocity above 127 and rejects a nonzero tail. The prototype also compares phrase length, sensitivity, and tempo tenths with the caller's request and does not publish on a mismatch. The path used by the loader is `/AudioLab/source.gar`. That path is a prototype choice, not a product requirement. H0's measurement model used `/AudioLab/rhythm.bin` and returned before calling the file wrappers.

## Semantic bounds

A field can be inside its numeric range and still be the wrong analysis. Sensitivity 15, 55, and 95 produced the same seven-step grid on `/tmp/a2e-fixtures/a2e_rhy_clean.wav`. The record still stores the percent that was requested, and the loader refuses a different percent. Tempo 120.0 versus 90.0 changed that grid, so tempo is part of the identity. Phrase length is the Genesis length, 1..64, which is the same ceiling as `MAX_DEST`.

Zero inside the phrase is a rest. The first onset that lands on a step wins. The engine's MIDI note is not stored. Preview uses the local root.

## Rounding

The UI passes BPM and sensitivity as floats. `genesis_audio_begin` converts them with `(u32)(bpm * 10.0f + 0.5f)` and `(u32)(sens * 100.0f + 0.5f)` and then calls `genesis_audio_load`. The emulator calls `genesis_audio_load` with the integers directly. The float conversion is in the linked image and was not given a separate float-ABI call.

## Who checks it

`a2jh1_check_rhythm` in `src/snapshot_load.c` is the checker. The host exporter and the device loader both use it. The device copies velocities into the session only after the native close returns 1 and the requested length, percent, and tempo tenths match.
