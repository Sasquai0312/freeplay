# C3-R2 regression results

A successful link is not evidence that behavior or safety was preserved. The subtraction and reader images disable acquisition on purpose. That disabled path is separate from a regression in the other labs.

## What was executed this phase

| Check | Image | Result |
|---|---|---|
| Container reproduction | R0 | Pass. SHA-256 `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c`, matching the historical A2J-A image. The container was then shredded. |
| Production `check_code` | R5 | Fail. Two errors, zero of them `tbb`-related. Verifier file SHA-256 `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`. Command: `python3 research/audio_lab_c2s/tools/c2s_verify_static.py /tmp/c3r2-out-r5 /tmp/c3r2-wt-r5`. Started 7:22 PM and finished 7:33 PM America/Phoenix on December 13, 2026 (640 seconds). |
| `check_code` on R0, R2, R3, R4, R6, R7, R7b | — | Not tested. R0 was not re-verified because `verify.py` appends to the report and would change the reproduced digest. |
| Merged-object `tbb`/`tbh` scan | every linked image | 0. This is the object scan, not a rerun of `count_tbb.py`. |

R5 errors, both inside the reader-expanded functions:

```text
ERR 0x6019abd0: literal 0x17700 is not a known symbol
ERR 0x6019aee4: literal 0x1fffe is not a known symbol
```

`0x17700` is 96,000, the upper rate bound. `0x1fffe` is the compiler's mask for a 16-bit channel count multiplied by two. The production rule flags pool constants in `0x10000`–`0xFFFFF` as unresolved addresses. The verifier file was not modified.

## Suites not executed

| Suite | Status | Why |
|---|---|---|
| Emulator suite | NOT_TESTED | The static verifier's own note is that `emu_slice` hangs in this environment. It was not started. |
| Native Apply suite | NOT_TESTED | Reader and subtraction images are shredded measurement builds. Apply was not run on them. |
| Targeted staleness suite | NOT_TESTED | Destination-hash code was left in place and was not re-executed. |
| Scale and seed suite | NOT_TESTED | Those controls were not edited and were not re-executed. |
| Historical G5C-2 compatibility suite | NOT_TESTED | Not re-executed. |
| Eighth-lab adaptation | NOT_TESTED | No eighth-lab source was edited. |
| Allocation-failure tests | NOT_TESTED | Reader images request 1,368 bytes (`0x558`) where the historical check expects 1,256 (`0x4E8`). The images were not executed, so that new request is untested. |
| Recovery-lock tests | NOT_TESTED | The recovery check was left in `do_apply` and was not re-executed. |

## Historical A2J-A counts

These are prior results for the image R0 reproduced. They are not new executions.

| Suite | Historical result |
|---|---|
| `check_code` | 0 errors |
| Emulator | 43/43 |
| Native Apply | 263/263 |
| Hard staleness subset | 48 pass |
| G5C-2 | 81/84 |
| Eighth lab | 85/85 |
| Scale and seed | 44/44 |

## Intentionally disabled research behavior

On R2 through R7b, `c3r2_closed()` is a zero stack local. `genesis_audio_begin` and `genesis_audio_step` store `GA_ERR_READ` and return before any PCM load, native file call, preview publication, or Apply. An acquisition test on those images is expected to fail. That failure is the measurement guard. It is not a regression of Melody, drums, destination checks, or the recovery lock.

Those other labs were preserved by leaving their source on the adopted patch sequence. Their sections were not deleted. They were not re-run, so this phase does not claim a new functional pass for them.

## Production tree

The branch adds `research/audio_lab_c3r2/` only. The measurement bodies are copied into disposable worktrees by `c3r2_build.sh`. The adopted `genesis_audio.c` in the A2J-A tree is unchanged.
