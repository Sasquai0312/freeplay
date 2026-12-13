# Evidence reconciliation

This phase re-reads prior records. It does not re-run the suites and it does not rebuild firmware. A fact below is established only inside the scope that phase already claimed.

## Established facts used here

| Topic | Fact | Source |
|---|---|---|
| PCM location | Stock import places planar int16 channel buffers in SDRAM (`0x80xxxxxx`). Route A reads them through the pool entry. | A2E `ROUTE_A_PCM_VALIDATION.md` |
| Session object | One 1,256-byte object, chunk 1,264, allocated once through `_malloc_r` after `genesis_heap_fits`. Never freed by Audio Lab. | A2F `SESSION_OWNERSHIP_REPORT.md`, A2G |
| Execution | `genesis_audio_step` runs from `cfw_genesis_tick` on the main loop, at most 4 chunks of 256 frames. It does not run from an audio callback. | A2F; `genesis_audio.c` |
| Allocator locks | `__malloc_lock` / `__malloc_unlock` are `bx lr`. OOM after boot is fatal for `operator new`. Audio Lab uses `_malloc_r`, which returns NULL. | A2E, A2F, A2G |
| Interrupt reach | No exact edge from an interrupt to the allocator. Vectors 116, 128, and 129 stay over-approximate. Device allocation gate stays blocked. | A2G, A2H, A2I |
| Apply binding | Apply re-reads the pool tuple (pointers, channel count, frames) and the destination hash. It does not compare PCM bytes. | A2I hardening patch |
| Leave | Leaving Genesis cancels `GA_RUN` and retires an unconsumed `GA_DONE`. The session object stays. | A2J-A |
| In-place PCM | A one-word synthetic PCM change is consumed from `GA_DONE` and still Applies. | A2J-A2 SI2, SI3, SI4, SI8 |
| Tuple change | A synthetic frame-count change forces a new analysis. | A2J-A2 SI1 |
| Rate | A synthetic rate change fails the consume-path tempo formula and is invisible to Apply. | A2J-A2 SI6 |
| Replacement | Delete Unused plus re-import moved slot 17 to 19 and changed the channel pointer. `aba` was false. The new analysis matched the new PCM (7 events). | A2J-A2 `identity_aba` 9/9 |
| Native revision | No sample counter, pool counter, project generation, or destructive-edit callback was adopted. | A2J-A2 revision audit |
| Fingerprint | A PCM scan was refused because the channel pointer is not safe to chase. The 204-byte margin was not the reason. | A2J-A2 candidates |
| Active cancel | SI10 read `GA_RUN` before Back. Back stored `CANCELLED` while the view stayed Genesis. Channel pointers stayed stored. Extension allocations on that leave: 0. | A2J-A2 |
| Project load | A load that skips the leave tick was not executed. | A2J-A2 SL5, SI5 |
| Diagnostic heap | On the diagnostic image only: emulator `n17 f57048 L54108Y`, hardware `n13 f57036 L55272Y`, both fit a 1,264-byte chunk. | P1B-R `PHYSICAL_EMULATOR_HEAP_COMPARISON.md` at `afdbe237a37d4a571b6c24dee870a6c4e4abb613` |
| Warm reset | `cfw_ram` survives a warm reset. An early reset can leave stale heap pointers. A millis wrap zeroes `cfw_ram` and leaks the old objects. Cold boot clears `.bss`. | A2H rollover report, A2I |

## Assumptions that later evidence narrowed

| Earlier statement | Later bound |
|---|---|
| A2I: a project switch leaves Genesis, so analysis is cancelled. | A2J-A2: no project-load gesture was executed. Cancellation is measured for Back and for view teardown, not for a load that keeps the view open. |
| A2E invalidation used a generation bump in the harness. | That bump is not a stock counter. A2J-A2 found no native generation to adopt. |
| Emulator largest free chunk 54,108 after an A2E boot. | P1B-R hardware on a different image reported 55,272 and 13 chunks. Fit for 1,264 was Y in both. The shapes are not the same heap. |
| A2E exercised one 1,992-byte allocation. | The production session is 1,256 bytes. The A2E size is not the current object. |

## Contradictions that are environment, not firmware

The A2J-A2 full Apply log is 257/258 because that run’s `sd.img` had no `/Samples/a2h_multi.wav`. The same case on the card that holds the fixtures is 9/9. Those totals stay separate. Neither one is a new 263/263.

Melody Lab was UNCONFIRMED in the original P1B-R table and PASS in the later owner clarification. The original table was kept. The clarification is the recovery status. The rollback card hash was not supplied.

## What this phase does not promote

Quiet emulator traces do not prove interrupt-free allocation. A stored channel pointer does not prove a later load of that address. Hardware heap numbers from the diagnostic image do not prove Audio Lab’s heap on a playing project. Cancellation of the stepper does not prove a stock voice released the SDRAM buffer.
