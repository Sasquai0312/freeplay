# Heap inspection contract

`genesis_heap_fits` is the existing read-only walk. This phase did not change it. The question was whether a 592-byte payload is a request it can evaluate.

## What the size argument is

Stock `_malloc_r` at `0x60150bf4` computes the chunk request from the payload in r1:

```text
adds r5, r1, #3
bic  r5, r5, #3
adds r5, #8
cmp  r5, #0xc
movlo r5, #0xc
```

That is `max(12, ((n + 3) & ~3) + 8)`. A free chunk is accepted when its size word is at least that request (`subs` of the size minus the request, then `bmi` to the next chunk). The search is one contiguous chunk, first fit. It is not a sum of free bytes.

`genesis_heap_fits` uses the same expression without the 12-byte floor:

```c
u32 req = ((n + 3u) & ~3u) + 8u;
```

For `n = 592`, both sides produce 600. The 12-byte floor does not apply. The `+ 8` is the allocator header and the 8-byte return alignment already inside `_malloc_r`; it is not an extra FIL-sized header guessed from an earlier experiment.

## What a pass and a refusal mean

The walk returns 1 at the first in-range, aligned chunk whose size is at least the request. It returns 0 when the list ends, when a pointer is misaligned or outside `[fw_heap_lo, fw_heap_hi)`, when a size is below 12, not a multiple of 4, or extends past the arena, or after 1024 nodes. Those refusals are the existing invalid-metadata behavior. `_malloc_r` does not make the same checks. A refusal is the conservative result: Audio Lab does not call `fw_file_open`.

`sbrk` is not counted. The live cursor is the word at `0x2003b198`. After entering Audio Lab it was `0x2005ca4c`. The limit checked by `0x60171490` is `0x2005ca64`. Headroom was 24 bytes. A 600-byte request cannot be satisfied by `sbrk`. The word at `0x20039b58` was `0x2003b264`, which is the initial base, not the cursor.

## Live and directed calls

Evidence class: direct `call_fn` on the booted corrected image, after Audio Lab was open. The free-list head was restored after each directed case. `evidence/follow.json` contract object.

| Case | Result |
|---|---|
| Live list, 17 chunks, largest 54,108 | `genesis_heap_fits(592)` returned 1 |
| Head replaced by one in-range chunk of size 16, next null | returned 0 |
| Head replaced by the odd address `heap_lo + 1` | returned 0 |
| Head set to null | returned 0 |
| List restored | largest chunk 54,108 again |

The size-16 case is a contiguous-capacity refusal on heap metadata. It is not organic exhaustion and it was not left in place for a UI click. A corrupt list during a click could reach other `operator new` callers, so invalid metadata was not driven through the UI.

The existing function evaluates a 592-byte FIL payload. The correction uses it.
