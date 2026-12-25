# CAP2B validation record

Date of runs: 2026-12-25. Host clang 18.1.3. Target `thumbv7em-none-eabihf`, Cortex-M7.

## Provenance

| Item | Result |
|---|---|
| Branch base | `6f93f0fa4a29cd3d30a3b6b7265aff173a4bbf1e` FreePlay 1.0.1 |
| Authorized CAP2B commit `b3b9ebdc` | not present on the remote |
| Original CAP1 commit `f3bb30b` | not present on the remote |
| Stock `PlayPlus_v1.3.0.ppf` | 4,098,017 bytes |
| Stock SHA-256 | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Production `cfw/` diff | none |
| Firmware `.ppf` committed | no |

## Reconstructed CAP1 host suite

The original 40 named tests are unavailable. `research/cap1/test_cap1.c` reruns the authorized assertions as a reconstructed suite.

- 40 named cases passed, plus callback-allocation, 20,000 generated operations, and all 128 in-block boundary offsets.
- Result line: `RESULT passes=48 fails=0 named=40`.
- Callback `malloc` count under `--wrap=malloc`: 0.
- 120 BPM published length: 352800 frames. Three-buffer PCM payload: 4,233,600 bytes.
- 137 BPM published length: 309022 frames.

This is not a rerun of the lost original suite.

## Embedded harness

The same session ran on the host and in Unicorn.

| Measurement | Value |
|---|---|
| Host digest | `8df29982` |
| ARM digest | `8df29982` |
| ARM return code | 0 |
| Published frames | 352800 |
| `sizeof(struct cap1)` host / ARM | 208 / 176 |
| CAP1 engine object text | 2246 bytes |
| Harness image text | 2960 bytes |
| `cap1_callback` text | 604 bytes |
| Session stack high water | 704 bytes |
| `cap1_callback` stack usage | 40 bytes |
| Channel pointer alignment | 4-byte aligned |
| Guard words after the session | intact |
| Undefined symbols in the ARM image | none |
| Callback allocation | none observed on the host wrap; the ARM image links no allocator |

The ARM image is an isolated harness. It is not linked into the Play+ firmware cave or extension.

## Reservation model

All reservation cases passed, including:

- fresh arena discovery
- bare `POOL_CAP` decrement breaks discovery
- admit, sample checksum unchanged, release restores capacity
- USB ring armed: refuse, samples unchanged
- patch heap present: admit and rollback
- full pool: refuse, layout unchanged

## Reader model

All reader-model cases passed. Stop and completion leave the pointer. Audition can reactivate a matching pointer. The adapter refuses new reads after retirement and acknowledges only after outstanding reads finish.

## Timing

See `timing.py` output recorded in `NATIVE.md`. Sample-accurate within-block bar offsets remain unproved.

## Not re-run

- Original CAP1 40/40 suite
- Production verifier and native emulator suites
- Wide streaming case that previously reported 365 missing source-frame requests
- `cfw_str_is` fixture

D6 and P2 remain BLOCKED.
