# Allocation failure

No allocator code was changed. The null returns are harness injections at the callee entry: the body is skipped and `r0` is set to 0. That is not organic heap exhaustion. `fw_malloc_r(reent, size)` takes the size in `r1`. An earlier attempt matched `r0` and therefore never fired; that attempt is `evidence/alloc_r0_attempt.json` and is not a malloc-null result.

## A. `genesis_heap_fits`

`call_fn(genesis_heap_fits, 0x10000000)` returned 0. This is a direct call, not a Generate click. An oversized request is rejected before `fw_malloc_r`.

## B. `fw_malloc_r` returns null for the session

The injection matched size 84. The caller link register was `0x6019a7d8`, inside `genesis_audio_get`.

Generate did not open the file. The audio pointer stayed 0. No preview was built. The UI state was Error. The process did not stop. The next Generate, with the injection disarmed, allocated the session, opened the record, and published the reference preview.

## C. `operator new` does not return

Two observations:

1. `call_fn(operator new, 0x10000000)` did not reach its return address within 50 million instructions. `r0` at the stop was `0x20004d84`. The harness then restored the registers it had saved. That `r0` is not a completed allocation result, and the program counter printed with the stop message is the restored caller, not a fault site.

2. During a Generate that had to reopen the file, `fw_malloc_r` was forced to return null for the 592-byte request. The caller was `0x600ad670`, in the stock allocator region that also contains `operator new` (`0x600aab64`). The UI window (700 ms) ended with `fw_file_open` entered, one internal close, no record read, and no free of a 592-byte object. The snapshot had already been retired because the tempo no longer matched. The previous preview was still valid because the click had not returned. The UI did not reach the error state.

`operator new` was not patched. A null return was not invented by changing its body. The observed behavior is that the failure path does not return to the caller. That remains a deployment blocker.

## D. File allocation succeeds, then read or close fails

These are the acquisition failures in `FAILED_LOAD_PREVIEW_INVALIDATION.md`. Each completed attempt allocated 592 bytes and freed 592 bytes. A forced bad read and a forced bad close both left `GA_CANCELLED`, freed the FIL, and did not write the destination. They also left the previous preview marked valid, which is the preview residual, not a leaked FIL.
