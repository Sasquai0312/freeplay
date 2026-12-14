# Evidence index

| File | What it records |
|---|---|
| `evidence/core.json` | Live contract attempt on the first boot, HD1–HD3, HD7–HD12, musical edits. The contract object's headroom field in this file reads `0x20039b58`, which is the initial base, not the sbrk cursor |
| `evidence/follow.json` | Sbrk cursor `0x2005ca4c`, headroom 24, HD4 confirmation, phrase mismatch, stale Apply, Shift+Click |
| `evidence/len16.json` | 16-step Generate and Apply, exit, reentry |
| `evidence/len32.json` | 32-step Generate and Apply |
| `evidence/recovery.json` | Fail-4 end state, fail-7 lock, HD5 |
| `evidence/check_code.txt` | Production `check_code`, 0 errors |
| `PREFLIGHT_REGRESSION.tsv` | One row per scenario |

Tool: `tools/a2jh1d_ui.py`. It drives the A2J-H1B UI harness against the corrected image. `fits_reject` forces `genesis_heap_fits(592)` to return 0 and is labeled `injected` in the JSON.

The corrected container SHA-256 is `3840fb65d8532c4ae0740f0d2310cd7480b196f4bd584c5979b0e758e25e08cb`. It was shredded after the runs. `disk_read` is the emulator card fill. Pattern readback is not MIDI transmission. `emu_slice` was not started.
