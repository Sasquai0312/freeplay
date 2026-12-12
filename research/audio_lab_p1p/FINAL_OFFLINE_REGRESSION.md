# Final offline regression

Every suite below loaded the packaged candidate, or loaded the in-memory reconstruction after that reconstruction was shown to be the same HEX text as the packaged file.

Candidate: `PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf`  
Container SHA-256: `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100`  
`verify.py` SHA-256: `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`

## Production verifier

`check_code` on the packaged file, using the present-image `link.map` and the injected worktree symbols. **0 errors.** Log: `results/check_code.txt`. The verifier source was not modified.

## Emulator and Genesis suites (packaged file path)

| Suite | Command target | Result |
|---|---|---|
| emu_slice | packaged PPF + worktree `target.json` | **43/43** (`results/emu_slice.txt`) |
| G5C-2 | packaged PPF (`link.map` beside it) | **84/84**, FAIL 0 (`results/genesis_emu/g5c2.log`) |
| Scale/seed | packaged PPF | **44/44** (`results/genesis_emu/scale.log`) |
| Firmware activation | packaged PPF, Shift+Top through the UI | **14/14** (`results/activation/activation.json`) |
| Host probe | unchanged C sources | PASS (`results/host_probe.txt`) |

Activation line: `n17 f57048 L54108Y`. Capture-phase malloc from an extension link register: none. Repeat stayed valid. Top without Shift cycled the lab. Back left Genesis (`wmode` 0).

## FLUSH attribution (same bytes)

`research/audio_lab_p1asf/tools/p1asf_flush_audit.py` reconstructs the frozen container and aborts if the hash is not `d2a869cb…`. `results/payload_identity.json` shows that container equals the packaged file. Scenario counts match the P1AS-F audit: paint paths malloc 0, FLUSH 0, type-7 begin 0; dismissal mallocs 10 and enters FLUSH once.

| Scenario | FLUSH | type-7 begin | `_malloc_r` | Line |
|---|---:|---:|---:|---|
| Idle | 0 | 0 | 0 | (none) |
| Ordinary redraw | 0 | 0 | 0 | (none) |
| Capture / present | 0 | 0 | 0 | `n17 f57048 L54108Y` |
| Dismiss after the line | 1 | 0 | 10 | line was shown, then leave |
| Invalid free-list head `0x1` | 0 | 0 | 0 | `heap bad` (status 1) |
| Head chunk size word set to 16 | 0 | 0 | 0 | `n17 f57052 L54108Y` |

The head-only shrink does not change the largest chunk. That is the same result as the P1AS-F audit. It is not the insufficient-chunk case.

## Malformed heap and undiagnosed leave

`research/audio_lab_p1p/tools/p1p_repeat_malformed.py` on the same reconstructed image (`results/malformed_and_leave.json`):

| Case | Result |
|---|---|
| Back with the diagnostic never armed | `_malloc_r` **10**, FLUSH **1**, type-7 **0**, `cfw_genesis_render` **0**, `wmode` **0**, free-list head `0x20042fe0` |
| Dismiss after the diagnostic line (FLUSH audit) | `_malloc_r` **10**, FLUSH **1**, type-7 **0**, free-list head `0x20042fe0` |
| Every free chunk of size ≥ 64 rewritten to 32, then Shift+Top | status 0, count 17, total 472, largest 48, fits 0, line **`n17 f472 L48N`**. malloc 0, FLUSH 0, type-7 0, render 1 |

Leaving Genesis allocates the same way whether or not the diagnostic was armed. Those allocations are ordinary UI restoration. Diagnostic paint does not allocate. Free-list head and sbrk end stay `0x2004541c` and `0x2005ca4c` across paint.

## Type-9 path

No render source changed in this phase. The packaged container hash equals the frozen image, whose Genesis widget remains stock type-9 (`vtable 0x600770fc`) with `cfw_wave_render` (`0x6018d19d`) jumping to `cfw_genesis_render` (`0x6019cffd`). The FLUSH audit observed that render on paint and did not observe type-7 begin.

## What this does not show

- Allocator concurrency safety. A quiet interval with no malloc during paint is not that proof.
- The heap of the full Audio Lab firmware. This image does not contain Audio Lab.
- Transport-playing presentation. Still not run.
- A future 1264-byte allocation. `Y` and `N` are observations of the current free list.
