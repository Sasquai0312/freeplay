# P1AS-F diagnostic attribution

## Question

Can diagnostic presentation allocate, free, mutate the heap, or re-enter unsafely through native FLUSH/type-7?

## Answer

The presentation path used by this image does not enter the FLUSH method and does not enter type-7 begin. It enqueues `DISP_REFRESH` and paints through the type-9 `cfw_wave_render` → `cfw_genesis_render` → `text_f` path. That window performs no allocation, no deallocation, and no observed change to the free-list head or the sbrk end.

Type-7 begin remains an allocator-reaching function **if** a dirty type-7 widget is composed. On the Genesis screen, under every scenario in this phase, that function was not called. That is an emulator observation of this UI state, not a proof that type-7 is unreachable from compose on every screen.

## What is not claimed

- Allocator concurrency safety. A quiet window does not prove the allocator is safe against interrupts.
- That subtracting 1264 from the displayed free chunk authorizes an Audio Lab allocation.
- That toast is acceptable. Toast stays rejected.
- That every indirect compose target in the firmware was enumerated. The observed set is the set that ran.

## Causal split

| Event | Caused by the diagnostic? |
|---|---|
| One Genesis panel render and the numeric line | Yes. Same shape as any other `g->dirty` redraw. |
| Allocator calls during that render | No calls occurred. |
| FLUSH + `operator new` on Back | No. The same FLUSH and 10 mallocs occur when leaving Genesis with the diagnostic never armed. |
| `heap bad` after a misaligned free-list head | Yes, fail-closed capture. No allocator call. |
| `n17 f472 L48N` after shrinking chunk sizes to ≤48 | Yes, fits flag clears. No allocator call. |
