# Check-to-allocation interval

The C source calls `genesis_heap_fits` and then `fw_file_open`. The linked image does not make that pair atomic.

```text
6019a904 mov.w r0, #0x250
6019a908 bl    genesis_heap_fits     ; returns to 0x6019a90c
6019a90c cmp   r0, #0
6019a90e beq   <refusal, no open>
6019a910 add   r0, sp, #0x94          ; wrapper
6019a912 ldr   r1, [pc, #0x168]       ; path
6019a914 movs  r2, #1
6019a916 bl    fw_file_open           ; 0x600aa8d0
```

`fw_file_open` does more work before `operator new`:

```text
600aa8d0 push  {r4, r5, r6, lr}
600aa8d2 sub   sp, #8
600aa8da bl    0x600aa894             ; release any FIL already in the wrapper
600aa8de mov.w r0, #0x250
600aa8e2 bl    operator new           ; returns to 0x600aa8e6
600aa8ee bl    0x600be558             ; filesystem open, after the allocation
```

`0x600aa894` loads `[wrapper+0x68]`. On the zeroed Audio Lab wrapper that pointer is null, so the sized delete is skipped (`cbz`). The call is still in the interval. The trace of a successful acquire recorded two `file_close` entries and one `file_open` for one 592-byte `operator new`, which matches this prologue plus the later close.

`operator new` then calls `_malloc_r` and only then mutates the free list. The filesystem open is after the chunk exists. A mask held across `fw_file_open` would therefore include the filesystem call. A mask that ends when `genesis_heap_fits` returns leaves the instructions above, including `0x600aa894` and `operator new`, outside it.

HE3 recorded this order and nothing else between the 592-byte check and the allocation: `fits(0x250)` with link `0x6019a90c`, then `new(0x250)` with link `0x600aa8e6`, then `malloc(0x250)` with link `0x600ad670`, then `free(0x250)`. IPSR was 0 throughout. The emulator runs other work between millisecond chunks, not between these instructions.

The passing check is not the allocation. The chunk can be taken after `0x6019a90c` and before `_malloc_r` commits a split. If that happens, `operator new` takes the stock nonreturning path. A2J-H1D already recorded that path. This phase did not repeat it.
