# A2J-S0C baseline provenance

Research only. No firmware was linked, no flashable PPF was generated, and no historical result was regraded.

## Accepted inputs

| Item | Value |
|---|---|
| Accepted decision | `A2JS0B_ACQUISITION_CONSISTENCY_PARTIAL` |
| Preserved architecture | `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED` (Architecture B, immutable analysis snapshots) |
| A2J-A implementation | `b964341e8635642cece9f521f7dd39a164791278` |
| A2J-S0A | `85e506f16dd8e4cabd0bf17734c70565bafe1e3b` on `cursor/audio-lab-a2js0a-native-pcm-ownership-3a35` |
| A2J-S0B | `b37ec7658a650fbba1c1160bdac301e149f7da3a` on `cursor/audio-lab-a2js0b-acquisition-validation-3a35` |
| This branch | `cursor/audio-lab-a2js0c-project-lifecycle-3a35`, created from the S0B tip |
| Frozen Audio Lab image SHA-256 | `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` |
| Stock PPF used for native execution | `/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf` |
| Stock PPF SHA-256 | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Image base | `0x60030000` |

PRs #1 and #2 were not modified. A2J-S1, A2J-B, A2J-C, and P2 were not started.

## S0B findings recorded at their demonstrated scope

These are carried forward. They were not re-run and are not widened.

- The SDRAM bump allocator resets once during boot. Boot performs 58 observed allocations, all on the main thread.
- The final boot allocation begins at `0x804d900c` and reserves 28,466,804 bytes (`0x1b25e74`). The arena cursor finishes at `0x81ffee80`. Remaining capacity is `0x1180`.
- Native sample import does not call the bump. It writes PCM into that existing allocation.
- The S0B import wrote 512 bytes by CPU stores at `0x60150a52` and 3,584 bytes through the emulator SD read path. The 4,096-byte span matched the WAV payload.
- Observed playback left that span unchanged. Delete Unused of the only sample (slot 0) left the slot in place. File > Open Project reached the save question and did not load a project.
- The frozen Audio Lab image is not available locally. AV12 through AV15 stay unsupported.
- A stable outer cursor is not evidence that an individual sample is still the same bytes.

## What this phase executed

Stock Play+ 1.3.0 in the existing emulator, from the S0B boot snapshot `/tmp/a2js0b-vplay/stock.boot.snap`, on a disposable copy of that card at `/tmp/a2js0c-vplay/sd.img`. Owner project files were not modified. `/Projects/Beta` on that card is the disposable copy already present in S0B. `/Projects/Gamma` was created on that copy for this phase.

No Audio Lab code ran. The frozen image was not relinked.
