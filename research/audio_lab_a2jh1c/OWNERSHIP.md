# File-object ownership

Question: is there a recoverable way to own the file object that does not change global allocator behavior?

## What the wrapper already owns

`a2jh1_read_rhythm` owns a 0x70-byte wrapper on its stack. `fw_file_open` always allocates the FIL itself:

```text
mov.w r0, #0x250
bl    0x600aab64
```

There is no stock argument for a caller-supplied FIL. Leaving `operator new` in place and handing it a preallocated block would require a different `fw_file_open`. That is an alternative file-open implementation. It was not authorized and was not written.

## What can return null

`operator new` has a null return. It is the epilogue at `0x600ad672`, taken only when `_malloc_r` returns null and the flag at `0x20004c94` is 0. After boot that flag is 1, and the only stock store sets it to 1. Returning null from every later `operator new` would mean changing that test or the branch at `0x600ad6a0`. Both are global allocator behavior. They were not authorized and were not changed.

The 84-byte session does not use this function. `genesis_audio_get` calls `genesis_heap_fits` and then `_malloc_r`. A null from that call returns to the UI. That is why the session injection was recoverable and the FIL injection is not. The two entries stay different.

## The refusal that stays outside the allocator

`fw_file_open` is called from `a2jh1_read_rhythm` with no preceding fit test. `genesis_heap_fits` already exists and uses the request size `((n + 3) & ~3) + 8`, the same formula A2F established for `_malloc_r`. A caller-side check of `genesis_heap_fits(592)` that returns 0 without calling `fw_file_open` would use the existing "No record" / `ST_ERR` path, including the A2J-H1B `invalidate` that runs when `generate_audio` returns.

That check would not modify `operator new`, `_malloc_r`, the OOM flag, or `fw_file_open`. It was not added. No candidate containing it was linked.

It would not cover the window between the check and the allocation. A2G already showed that an injected loss of the chunk in that window takes `operator new`'s failure path. A refusal only helps when the check itself fails. If the chunk disappears afterward, `operator new` still does not return.

`fw_file_read` does not allocate. `fw_file_close` frees 592 bytes only when the FIL pointer is non-null. Those are not a way around the failed allocation, because the pointer is stored only after `operator new` returns.
