# Failure and cleanup

A failed acquisition does not leave phase `GA_DONE` and does not leave the previous velocity grid. The loader retires first. The emulator observed that on every rejected file in `NATIVE_TRANSFER_TRACE.tsv`.

## File results

All of these are controlled native invocation on a disposable card, with `disk_read` replaced by the emulator fill. None of them are physical SD reads.

| Case | File | Phase after the call | FIL 592-byte free in the same window |
|---|---|---|---|
| HJ1 valid | 80-byte clean record | `GA_DONE` | yes, two frees |
| HJ2 missing | directory entry marked deleted | `GA_CANCELLED` | yes |
| HJ3 truncated | 40 bytes | `GA_CANCELLED` | yes |
| HJ4 trailing | 81 bytes | `GA_CANCELLED` | yes |
| HJ5 bad magic | first byte flipped | `GA_CANCELLED` | yes |
| HJ6 version | version 2, hash recomputed | `GA_CANCELLED` | yes |
| HJ7 phrase length | length 0, hash recomputed | `GA_CANCELLED` | yes |
| HJ8 numeric | velocity 200, hash recomputed | `GA_CANCELLED` | yes |
| HJ9 checksum | hash byte flipped | `GA_CANCELLED` | yes |
| HJ10 bad structure | length 0 with a matching hash | `GA_CANCELLED` | yes |
| HJ16 after a good snapshot | bad magic | `GA_CANCELLED`, grid empty | yes |

The extra one-byte read is how trailing data is rejected. A short first read is how truncation is rejected. The checker rejects magic, version, length, flags, tempo range, velocity range, a nonzero tail, and the hash.

## Close does not have to succeed

HJ12 armed a hook on `f_close` (`0x600bef04`). The first call, which open makes on a zeroed wrapper, ran the real function. The second call set the return to 9 and skipped the body. `fw_file_close` still freed the 592-byte block and the loader saw a close result other than 1. Phase stayed `GA_CANCELLED`. This is a controlled injection, not a firmware close error observed on hardware.

## Disk read error

HJ11 made the next eight `disk_read` calls return 4. The load did not publish. The 592-byte block allocated in that window was freed. This is the same injection class A2J-F0A used. It is not a media error from the card.

## Allocation

HJ13 called `genesis_heap_fits(0x10000000)` through `call_fn`. It returned 0. `genesis_audio_get` uses that check before `fw_malloc_r` and returns null when the check fails. The null return of `fw_malloc_r` was not forced. The allocator was not patched.

HJ14, failure of `operator new` inside `fw_file_open`, was not injected. A2J-F0A's static note says a null FIL makes `f_open` return 9, the wrapper does not free, and open returns 0. That note is not a new execution. If `operator new` terminates on failure, that remains a blocker. It was not masked.

## What cleanup does not cover

The read destination is the stack slot inside `genesis_audio_load` (`sub sp, #0x104`). The emulator's hook writes the sector and FatFs copies into the caller buffer before `fw_file_read` returns. The prototype uses the buffer only after that return. That does not establish physical DMA completion into a stack buffer, and it does not establish that a later interrupt can still be writing the buffer. The stack slot is not treated as a DMA-safe destination.

Native close is not assumed. The publish path requires the wrapper's return value to be 1. An in-flight `disk_read` is not cancelled by close. This prototype does not use cooperative stepping, so there is no cancel window during the read. A Back press during the synchronous call was not exercised.

Session allocation uses `fw_malloc_r` after `genesis_heap_fits`. The session is not allocated with `operator new`. The FIL is allocated inside `fw_file_open` with `operator new` of 592 bytes. The caller does not free the FIL. The wrapper does, on the paths this run observed.
