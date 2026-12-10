# Sample descriptor evidence

## `struct sample` (FreePlay)

Path: `cfw/src/slice.h` (planar int16 comment + fields).

Filled by `cfw_pool_sample` (`cfw/src/sliceview.c:75-90`):

1. Locate entry `PTR(pool, POOL_ENTRIES) + idx * POOL_ENTRY_SIZE`
2. Channel vector `[ENT_CH_BEGIN, ENT_CH_END)` → count `n`
3. `frames = U32(e, ENT_FRAMES)`
4. Reject if `n∉[1,2]`, `frames==0`, or `!b[0]`
5. `ch[0]=b[0]`; `ch[1]=b[1]` or duplicate mono
6. `rate = float at ENT_RATE`; `name = e+ENT_NAME`

## Emulator walk (when available)

`cfw/tests/vdev_export.py` `entry()` / `pcm()`:

- `pool = r32(r32(ctx+4)+0x418)`
- `e = r32(pool+4) + i*0x38`
- Channel ptrs from vector; frames at `e+0xc`; name at `e+0x14`
- `pcm(ptr,n) = mem_read(ptr, 2*n)` little-endian int16

This is the intended firmware-backed identity method. `vdev_export.py` already byte-compares pool PCM to exported/source slices when a patched image boots — strongest existing harness proof. **Not re-executed in A2A** — see `results/vdev_probe_status.txt` (PPF/unicorn missing).

## Calling convention notes

- `cfw_pool_sample` is CFW C; Thumb, returns `int` success.
- Stock importer `fw_import_files` at symbols (export comments) loads card WAV into these vectors — CFW does not decode WAV itself.

## Outstanding uncertainties

- Exact allocator for channel buffers (stock heap) — not required for read-only sequential access if pointers remain stable during analyze.
- Whether rate float is always exact integer Hz after import.
- Concurrent mutation while UI import runs.
