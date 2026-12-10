# R2 — Native runtime memory allocation evidence

## Verified / evidenced regions

| Region | Range / size | Owner | Notes |
|---|---|---|---|
| `cfw_ram` | `0x20002700`, 256 B | FreePlay | Full; not A1/A2C scratch |
| `fw_audio_out` | `0x2000281c` stereo DMA | Stock | **Forbidden** PCM source |
| Sample pool PCM | stock heap/external | Stock importer | Read-only analysis source (A2A) |
| Genesis UI object | ~3208 B | Genesis via `fw_operator_new` | Session UI state pattern |
| Pointer validity windows (`pg_valid` / sliceview) | `0x20000000–0x20080000`, `0x20200000–0x20300000`, `0x80000000–0x82000000` (+ code `0x60000000–0x61000000` in sliceview) | Stock | Address **accept** checks, not free-space meters |

Evidence: `cfw/src/pages.c` `pg_valid`; `sliceview.c`; G5C/G6D resource docs; A2B `RUNTIME_MEMORY_MAP.md`.

## Allocator

- **`fw_operator_new(u32 size)`** @ Play+ symbol `0x600aab65` / `0x600aab64` (G5C.3): used for menus, slicer, pages, Genesis UI.
- **No general `fw_free` / `operator delete`** for these objects in FreePlay CFW (widget-specific `fw_w9_delete` only). Lifetime model is **allocate once per boot/session**, retain until reboot.
- Remaining heap capacity: **UNKNOWN** (not a firmware symbol; G5C.3 explicitly unmeasured).

## Strategy evaluation

| ID | Strategy | Capacity | Lifetime | Ownership | Concurrent users | Align | Failure | Release | Uncertainties | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| A | Verified native temporary alloc | UNKNOWN | Would need free | Unclear | UI/audio/unknown | UNKNOWN | null? | **No free API** | Leak if used as temp | **UNSUPPORTED** for temporary A1 scratch |
| B | Dedicated Audio Lab static in `cfw_ram` | 0 free of 256 | Boot | CFW | All CFW | — | N/A | N/A | Would break layout assert | **UNSUPPORTED** |
| C | Reusable workspace w/ exclusive ownership | UNKNOWN | Exclusive unproven | — | Transport/UI | — | — | — | Stopped transport ≠ free RAM | **UNSUPPORTED** without proof |
| D | Caller-provided scratch (API) | Caller-sized | Caller | Caller | N/A | Caller | ERR | Caller | Needs real buffer on device | **SUPPORTED as API**; device buffer still missing |
| E | Bounded architecture (compact engines) | Rhythm state **80 B**; pitch state **2144 B**; event buffers caller-owned | Session | Lab object candidate | Must not share with Apply | natural | capacity errs | reboot / leave lab | Heap free UNKNOWN; stack UNKNOWN | **PARTIAL** — sizes fit patterns; placement unverified |

## Do-nots preserved

- Do not call unverified allocators for scratch.
- Do not appropriate sample buffers.
- Do not assume stopped transport frees memory.
- Do not reinterpret `cfw_ram` 256 B as total physical RAM.

## Implications

A1’s 41 280 B scratch still has **no verified home**. Compact rhythm’s ~80 B (+ small event array) is in the same size class as existing menu objects and is the only candidate that could plausibly use strategy E via `fw_operator_new` — still requiring a future measured heap/vdev proof before VALIDATED.
