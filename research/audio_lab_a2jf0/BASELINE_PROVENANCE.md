# A2J-F0 baseline provenance

## Accepted decisions

| Token | Meaning in this phase |
|---|---|
| `A2JS0C_PROJECT_LIFECYCLE_PARTIAL` | Accepted. Project load can replace sample bytes at a stable slot pointer. |
| `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED` | Preserved. Architecture B: an immutable analysis snapshot. This phase does not change it and does not approve an acquisition change. |

A2J-S1, A2J-B, A2J-C, and P2 stay unauthorized. P2 remains BLOCKED. No production source was modified.

## Frozen commits

| Baseline | Commit | Branch |
|---|---|---|
| Frozen C2-A | `cf73079b8c874903039c9542d7430ddce1dce9f3` | preserved, not rebuilt |
| A2J-A implementation | `b964341e8635642cece9f521f7dd39a164791278` | preserved |
| A2J-S0C | `d36b18af648ccefa0f29075de1436fb11a9cb490` | `cursor/audio-lab-a2js0c-project-lifecycle-3a35` |

This research branch is `cursor/audio-lab-a2jf0-file-acquisition-feasibility-3a35`, created from `d36b18a`. Pull requests #1, #2, and #3 were not modified.

## Frozen image

SHA-256 `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` is still absent locally. It was not relinked and no other image was substituted for it. Stock disassembly used `PlayPlus_v1.3.0.ppf` SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`, base `0x60030000`.

## Recorded native-acquisition findings

These come from A2J-S0 through A2J-S0C. They were not re-run.

- The outer SDRAM allocator (`0x600ab610`, reset `0x600ab63c`) is not responsible for individual sample placement.
- Native sample placement is `0x600ca5fc`. Verified callers: import `0x600ccc0a` and project install `0x600caa16`.
- The internal high-water cursor is the sample pool at `+0x14`.
- Delete Unused can rewind that cursor. The observed delete was a tail delete. Middle-sample relocation has static evidence (`0x600ca864`, `0x600c9eec`) and was not executed dynamically.
- A later import can reuse a PCM address the cursor previously released.
- Project load can overwrite sample bytes without changing the slot or the channel pointer. The outer allocator cursor stayed put.
- CPU write watches do not see every storage-mediated PCM write. Host `disk_read` writes in the emulator are invisible to `UC_HOOK_MEM_WRITE`.
- Native project transitions during an active Audio Lab acquisition remain untested. The frozen image has no Genesis, so that case was NOT_TESTED in S0C.

Native pointer acquisition is not claimed to be impossible. The lifetime and consistency guarantees it would need are still unresolved. A completed snapshot has to be a copy of the bytes, because a live pointer can keep its address while the bytes change.

## Resources carried forward

| Item | Value |
|---|---|
| Extension | 63,284 bytes |
| Remaining feature capacity | 204 bytes |
| Required executable reserve | 2,048 bytes |
| Persistent session | 1,256 bytes |
| Allocator chunk | 1,264 bytes |

## Commands

```text
git checkout -b cursor/audio-lab-a2jf0-file-acquisition-feasibility-3a35
# parent d36b18af648ccefa0f29075de1436fb11a9cb490
python3 cfw/tools/imgtool.py /tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf 0x60030000 dis <addr> +<len>
gcc -O2 -Wall -Wextra -I research/audio_lab_a2c/include \
  -o /tmp/a2jf0_stream \
  research/audio_lab_a2jf0/tools/a2jf0_stream.c \
  research/audio_lab_a2c/src/al_rhythm_min.c
```
