# Alternatives, not implemented

No alternative below was linked. None is authorized by this phase.

## A. Stay on the main loop

The main loop already serializes thread-mode callers. It does not address an allocating exception. Using it changes nothing.

## B. Use a stock lock that already works

The stock hooks are empty. There is no second heap lock to call. `fw_audio_irq_off` clears only the audio IRQ.

## C. Keep a FIL buffer inside the Audio Lab session

`fw_file_open` always executes `operator new(592)` itself. A buffer owned by the session is not consulted. Avoiding that call means not using `fw_file_open`, which is a different acquisition path and is outside this phase.

## D. Narrow the file contract again

The H1D preflight already refuses the open when the walk returns 0. It does not hold the chunk. Tightening the size check does not close the gap after `0x6019a90c`, and it does not make `_malloc_r` reentrant.

## E. A later allocator change, separately authorized

The change that matches the empty hooks is to replace the `bx lr` tails at `0x601509e4` and `0x601509e8` with a PRIMASK critical section around `_malloc_r` and `_free_r` only. That would address cases C and D for every caller, not only Audio Lab. It would not, by itself, close case B: the check still returns before `fw_file_open` runs `0x600aa894` and `operator new`. Closing B as well means the same mask must also cover from the start of `genesis_heap_fits` until `operator new` returns, and must drop before `0x600be558` (`f_open`). That boundary is inside `fw_file_open`, so it is not an Audio Lab-only edit.

Holding PRIMASK across `fw_file_open` would include the filesystem open. That is the broad mask this phase does not recommend. It would defer audio, USB, and timers for the length of the open.

Estimated cost, not linked: the two tails are two bytes each in the stock image. A real section is on the order of a few dozen instructions if it is placed in the extension and the stock sites branch to it. That cost is unmeasured until a later link. The current margin is 632 bytes, so a small extension thunk would fit the span if the owner authorizes the stock patch and the link. Runtime cost is the masked window of one allocation, not a permanent buffer. It does not add a persistent allocation. It does not make a passing `genesis_heap_fits` a reservation unless case B is included in the same window.

Increasing free space does not close any of the four cases.
