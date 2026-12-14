# Why the 592-byte allocation does not return

Diagnosis result: `A2JH1C_NATIVE_FILE_ALLOCATION_NONRETURN_DIAGNOSED`

`operator new` does not return to `fw_file_open` when the 592-byte FIL allocation returns null after boot. The reason is the stock failure path behind the OOM flag, not a missing return in the file wrapper. This phase did not patch that path.

The injected nulls below skip `fw_malloc_r` when r1 is 592 and set r0 to 0. They are not organic heap exhaustion. `genesis_heap_fits` rejecting an oversized request remains the A2J-H1A direct-call result. It was not re-run here.

## Established observations, kept as recorded

| Observation | Class | This phase |
|---|---|---|
| `genesis_heap_fits` rejected an oversized request | Prior direct call | Not re-run. Not reclassified |
| An injected null for the 84-byte session produced a recoverable UI error, and a later Generate allocated the session and loaded the record | Prior actual UI | Not re-run. The session path calls `_malloc_r` after `genesis_heap_fits`. It does not call `operator new` |
| A direct oversized `operator new` did not return within 50 million emulated instructions | Prior `call_fn` | Not re-run. The PC printed after that harness restores registers is not a fault site |
| An injected null for the 592-byte allocation during Generate did not produce a completed file-open call | Prior actual UI | Reproduced on the A2J-H1B image. See the UI trace |
| Register values recorded after harness restoration are not reliable fault-site evidence | Method limit | This phase reads PC from a code hook before any restore |
| A successful allocation followed by a read or close failure was cleaned up | Prior execution | Not re-run. This phase's successful Generate did return |

## Static path

Evidence class: stock disassembly.

`operator new` calls `_malloc_r(NULL, size)`. On a non-null pointer it returns through `0x600ad672`. On null:

- If the flag byte is 0, `0x600ad67c` branches to that same epilogue and the function can return 0.
- If the flag byte is nonzero, it does not return. It calls `0x600ac580` with r1 counting from 0 through 159 (`cmp r4, #0xa0`), then `bl 0x600ac544`.
- `0x600ac544` is `adds r0, #4` / `b.w #0x600afdf0`. The link register of the `bl` at `0x600ad69c` stays `0x600ad6a0`.
- `0x600afdf0` calls `0x600afd74` until the bytes at object+0 and object+8 are both 0, then pops the stacked return address.
- `0x600ad6a0` is `b #0x600ad6a0`.

The word at `0x20004c98` on the booted snapshot was `0x20004d80`. The poll object is that pointer plus 4, `0x20004d84`. `0x600afd74` compares a tick, read through `0x600b1348`, with a threshold of 20000 and later 400. `0x600b1348` reads `DWT_CYCCNT` at `0xE0001004`.

`fw_file_open` stores the pointer and calls `f_open` only at `0x600aa8e6`, which is the instruction after `operator new`. That instruction is not on the failure path.

## Frozen clock

Evidence class: controlled `fw_file_open` on the reproduced image. `emu_start` does not advance the emulator's cycle counter and does not deliver SysTick. One injected 592-byte null.

| Result | Value |
|---|---|
| OOM flag | 1 |
| Null-return epilogue `0x600ad672` | 0 hits |
| Calls to `0x600ac580` | 160 |
| Entry to `0x600ac544` | 1 |
| Self-branch `0x600ad6a0` | not executed |
| `fw_file_open` continuation `0x600aa8e6` | not reached |
| PC when 50 million instructions ended | `0x600afe00` |
| Emulator stop reason | none |
| Wrapper FIL slot | 0 |

`0x600afe00` is the branch inside the poll that calls `0x600afd74` again while a status byte is nonzero. The poll's time threshold was not met because this run did not advance `DWT_CYCCNT`. That is an emulator-clock observation. It is not a separate firmware fault, and it is not classified as a crash, exception, reset, or infinite loop.

## Clock running

Evidence class: the same controlled call, through `vplay.run`, which advances `DWT_CYCCNT` and delivers SysTick.

| Result | Value |
|---|---|
| OOM flag | 1 |
| Injected 592-byte null | 1 |
| Poll iterations sampled | 32508, object `0x20004d84` |
| Status bytes for the first 30000 iterations | +0 was 0, +8 was 1 |
| Both bytes at the poll's return | 0 |
| Stacked return address | `0x600ad6a0` |
| Instructions until that return | 1,700,000 |
| Continuation `0x600aa8e6` | not reached |
| Further executions of `0x600ad6a0` | 8, and PC stayed on that instruction |
| Emulator exception | none. The stop string was set by the trace hook |

The branch-to-self is the instruction that executes when the poll returns. Eight executions left the PC on it. This phase does not call that a CPU halt, crash, exception, or reset. The emulator can still deliver SysTick from `vplay.run` while the PC remains on that instruction. The eight executions were a direct `emu_start` with no SysTick.

## Actual UI Generate

Evidence class: button presses on the reproduced image. The 592-byte null was injected once, at `fw_malloc_r`, for the click that had to reopen the record. The hook stopped the emulator on the first fetch of `0x600ad6a0`, before that instruction retired. That stop is the observation bound. It is not a firmware exception. `session.run_ms` then raised the hook's string.

A Generate while the snapshot was still `GA_DONE` and the tempo still matched did not call `fw_file_open`. `generate_audio` reuses that snapshot. The file is opened only after `genesis_audio_retire`.

The tempo word was then set to 110. That fails `audio_binding_ok`. The following Generate:

1. Retired the snapshot first. `genesis_audio_retire` sets the phase to `GA_CANCELLED` and clears the captured tempo, length, and velocities. The session object stays. This phase change is the retire, not a handler for the allocation failure.
2. Called `fw_file_open`. The link register was `0x6019a90a`, the return site of the call at `0x6019a906` in `a2jh1_read_rhythm`.
3. Took the open-time close once. Its link register was `0x600aa8de`.
4. Skipped `fw_malloc_r` for size `0x250`. The recorded link register was `0x600ad670`.
5. Did not reach `0x600aa8e6`. Did not free 592 bytes.
6. Was observed with PC `0x600ad6a0`.

After that stop the preview was still valid (`valid` 1, event count 7, UI state still `ST_PREV`). `invalidate` in the A2J-H1B image runs only after `generate_audio` returns. This click did not return, so that correction did not run. The destination hash and confirmation flag were unchanged.

The successful Generate before the injection did return: phase `GA_DONE`, preview valid, one open. That is the matching-snapshot path, not the failure path.
