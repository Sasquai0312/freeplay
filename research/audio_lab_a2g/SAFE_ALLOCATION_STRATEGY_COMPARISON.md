# A2G §10: safe allocation strategies

**Selected: Strategy A.** The session is allocated with the stock newlib-nano allocator entry
`_malloc_r(_impure_ptr, 1256)`. This is the call `malloc(1256)` compiles to. It returns NULL with
ENOMEM on failure and has no fatal path. It runs only after the tightened fail-closed check
(`HEAP_CAPACITY_CHECK_AUDIT.md`). Native fatal allocation handling is untouched: `operator new` and its
fatal branch are unchanged and still used by every stock and G6D caller.

## A. Verified nonfatal native allocator: `_malloc_r` (selected)

| Item | Evidence |
|---|---|
| Entry | `_malloc_r` at `0x60150bf4` (Thumb `0x60150bf5`), newlib-nano. `operator new` (`0x600ad664`) is a wrapper: `mov r1,r0; movs r0,#0; bl _malloc_r; cbz r0, fatal`. So every stock `new` already runs this code (static). |
| ABI | AAPCS: `r0` = `struct _reent *`, `r1` = size, returns `r0`. The request is computed as `((n+3)&~3)+8` (minimum 12); a negative or overflowing request stores ENOMEM and returns NULL (`0x60150c06`–`0x60150c18`) (static). |
| Reent argument | `fw_impure_ptr` = `0x200015e8`, newlib `_impure_ptr` (literal `0x601509f8`, read by `free` `0x601509ec` and `__errno`), pointing at the reent block `0x200015ec`, a constant in this image. Stock newlib internals call `_malloc_r` with their real reent argument (for example `0x6017578a`, `0x60175b12`, `0x601544e4`, which checks NULL with `cbnz r0`, and the `_realloc_r` tail call at `0x60153af0`). `operator new` passes reent = NULL, which is irrelevant on success; on failure it stores errno at address 0 just before the fatal branch (static). |
| Failure | `errno = 12` through the reent, return NULL. No flag check and no loop (static). Executed as stock machine code in Unicorn: an injected heap change between check and allocation gives NULL, errno 12, no fatal branch (emulator, stock code). |
| Ownership | The returned chunk belongs to the caller. The session pointer is stored in `struct genesis_ui::audio`; the chunk is never freed (no deallocator call is made). `_malloc_r` and `operator new` share one heap, so the chunk is indistinguishable from a `new` allocation. |
| Synchronization | Same as every stock allocation: none. `__malloc_lock` is `bx lr` (static). |
| Race (check vs allocation) | A heap change inside the window gives NULL and "No memory", never fatal (`ALLOCATION_RACE_TEST_RESULTS.md`). |
| Memory overhead | Unchanged: one 1264 B chunk, at most once per power cycle; 0 B of CFW RAM. |
| Executable overhead | Total versus A2F: **+28 B** (63 228 → 63 256 B linked extension; remaining budget +232 B over the 2048 B reserve) (`LINKED_RESOURCE_RECHECK.md`). This includes the tightened check and the two new symbol entries. |
| Compatibility | All eight labs and all G6D features are unchanged. The 19 G6D `operator new` sites are untouched (link maps). |
| Remaining device uncertainty | Whether any native interrupt allocates. That is pre-existing and affects every stock allocation; A2G removes only the Audio Lab's fatal exposure to it. Real heap occupancy on owner projects. |

## B. Verified serialized check and allocation (not selected)

- **No native heap serialization exists.** The malloc lock hooks are empty (static).
- **Native critical sections are global.** The image has 73 `cpsid i`, 122 `msr primask`, 2
  `msr basepri`, and `ldrex`/`strex` sequences around peripheral and driver state (static scan). Using
  them around the check and `_malloc_r` would mask every interrupt for the length of an allocator call.
  That is broad interrupt masking, which §22 excludes.
- **Masking only the audio interrupt does not help.** The narrower stock pattern `fw_audio_irq_off/on`
  (used by Slice) masks the audio interrupt only. That interrupt does not reach the allocator even
  over-approximately, while the open paths (vector 116, USB, non-audio eDMA) would stay unmasked.

Overhead would be the masking calls (about 16 B). Without masking there is no serialization, so
Strategy B is not viable within scope.

## C. Initialization-time allocation (not selected)

The natural point is the Genesis UI allocation (`genesis_ui.c`: `fw_operator_new(sizeof *g)`,
3 212 B, on the first Genesis open).

- **Through `operator new`, or by embedding the session in `struct genesis_ui`.** The Genesis UI
  allocation grows to 4 468 B and stays fatal on failure. This *increases* the fatal exposure of every
  Genesis user, Audio Lab or not.
- **Through `_malloc_r` at the same moment.** Identical safety to A, at a different time.
- **Either way, users who never open the Audio Lab retain 1 264 B.**
- **The interrupt question is unchanged.** Allocating earlier does not remove the unresolved interrupt
  paths.

Rejected: no safety gain over A, and it adds unconditional retained memory.

## D. Existing owned workspace (not selected)

Genesis-owned buffers of a usable size exist inside `struct genesis_ui`:
- `events[MAX_EV]` (exact preview events for Apply);
- `evo_src[MAX_EV]` (Evolution Lab source, kept across lab switches);
- `prev` (preview).

Each is live in another lab's state, or is the very preview the Audio Lab writes. None is exclusively
owned while an analysis runs. Native audio buffers and undocumented memory are excluded by §22.
Rejected: exclusive ownership cannot be shown.

## Summary

| Strategy | Fatal on failure | Check-to-allocation race | Extra heap | Extra code | Viable within §22 |
|---|---|---|---|---|---|
| A2F baseline (`operator new` after an unsigned check) | **Yes** (and the check could pass on corrupt sizes) | Fatal if the heap shrinks | 1 264 B on use | — | — |
| **A: `_malloc_r` after the fail-closed check** | **No** | NULL, "No memory" | 1 264 B on use | +28 B | **Yes** |
| B: serialized | — | — | — | about 16 B | No (broad masking) |
| C: init-time | Yes via `new`; as A via `_malloc_r` | Same as A or the baseline | 1 264 B always | about 0 B | Yes, but worse than A |
| D: owned workspace | — | — | 0 | — | No (no exclusive owner) |
