# A2G §12: allocation race tests (offline, injected)

**All interleavings in this document are injected test conditions.** A Unicorn code hook modifies
synthetic heap metadata at a chosen instruction of the A2F or A2G session code. These are not
observations of native interrupts, and they do not prove that the firmware is free of races.

The allocator under test is the stock machine code (`_malloc_r`, `operator new` with its fatal branch,
`sbrk`, `__errno`), executed at its own addresses. The heap contents are synthetic. Test:
`tests/a2g_heap_check_unicorn.py`. Results: `results/heap_check/a2g_heap_check.txt`, 26/26.

## 1. Interleavings

| Injection point | What the hook does | A2F (`operator new`) | A2G (`_malloc_r`) |
|---|---|---|---|
| Before the check | Shrinks the only fitting chunk | Refused; no allocator call; no fatal | Refused; no allocator call; no fatal |
| Between the check returning 1 and the allocator call | Shrinks the fitting chunk (models an interrupt allocating) | **Fatal branch taken** (`0x600ad67e`) | `_malloc_r` returns NULL; `errno = 12`; `genesis_audio_get` returns NULL; the slot word stays 0; **no fatal** |
| Between the check and the allocator call | Grows the chunk (models an interrupt freeing) | Allocation succeeds | Allocation succeeds |
| During the check's list walk (A2G only), 200 seeds | One random write of 0, `0x80000010`, a pointer below the chunk, `0xDEADBEE0`, the arena end, or a self-pointer to the size or next word of a chunk, at one of 36 instruction offsets inside `genesis_heap_fits` | — | 193 cases (7 seeds drew an empty list and were skipped); the corruption fired in all 193; 127 allocated, 66 refused; **0 fatal, 0 emulator faults** |

## 2. What the tests show

- The A2F race is real in the model. If the heap changes between check and allocation, A2F reaches the
  fatal out-of-memory path. That is the A2F residual risk ("closed in the emulator, not proven").
- A2G removes the fatal outcome for this race. The allocation is nonfatal whatever happens in the
  window: the user sees "No memory", and the Audio Lab stays usable after a later retry.
- Corruption injected during the walk ends either in refusal or in a valid allocation.

## 3. What the tests do not show

- That native interrupts never allocate or free (see `INTERRUPT_CALL_TARGET_INVENTORY.md`: G2 is
  PARTIAL).
- That the heap survives an allocating interrupt that races *any* thread-mode allocator call. The
  allocator has no lock; that hazard is pre-existing and is outside Audio Lab's control.
- Anything about timing on the device.

No destructive heap-exhaustion test was run against the virtual device or hardware. Exhaustion exists
only as synthetic lists in an isolated instance.
