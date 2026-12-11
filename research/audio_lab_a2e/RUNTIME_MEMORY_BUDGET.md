# Runtime memory budget (A2E-R)

All Audio Lab runtime state lives in **one** `fw_operator_new` block, allocated once per boot and
never freed. Stack use comes on top of whatever context calls `cfw_app_update`.

Heap block size follows from the layout measured on target (`a2e_layout`):
`size = 44 + 12·E + 44 + 4·C + 112`, where E is the event capacity and C is chunk frames (stereo
interleaved int16). The nano-malloc chunk is `((size + 3) & ~3) + 8`.

| Config | E | C | Context | Heap chunk | Stack (step) | Status |
|---|---:|---:|---:|---:|---:|---|
| **Minimum** | 16 | 64 | 648 B | 656 B | ≈ 280 B | Derived from the measured formula, **not executed** |
| **Practical (tested)** | 64 | 256 | **1992 B** | **2000 B** | **280 B** measured | Executed in authentic emulated firmware |
| **Maximum (design ceiling)** | 256 | 1024 | 7368 B | 7376 B | ≈ 280 B | Derived, **not executed**. Not recommended. |

Stack: the harness's deepest frame was 280 B below its call frame (`a2e_step` →
`a2d_session_step` → `alr_process`, measured instruction by instruction). A2D's `-fstack-usage`
numbers agree: `alr_process` 128 + `session_step` 32 + `step` / `reader` frames. The main-loop SP at
`cfw_app_update` was `0x2005ffc8`, which is 13668 B above the stack limit (`0x2005ca64`). Stack
does not depend on C or E, because the buffers live in the heap block.

## Context against what was observed (emulated, not device)

| Quantity | Value | Scope |
|---|---|---|
| Heap arena | 137216 B | Static, stock image |
| Free list after boot, import and Genesis | 57016 B, largest 54108 B | Emulated boot history |
| Practical block / largest free block | 2000 / 54108 B = **3.7 %** | Emulated |
| Genesis UI object | 3208 B (+8 header) | Emulated, matches G5C.3 / G6D |
| `cfw_ram` | 256 B, full, **unchanged** | Static |
| Main stack headroom at the cooperative slot | 13668 B (harness uses 280) | Emulated |

## Recommendation

Use the practical configuration. 256-frame chunks keep the per-slot cost bounded (see
`COOPERATIVE_EXECUTION_REPORT.md`). 64 events covers every fixture: the maximum seen was 17.

Reducing to E = 32 saves 384 B. Larger configurations buy nothing for rhythm analysis and widen the
fatal-OOM exposure, since out-of-memory after boot halts the device
(`NATIVE_ALLOCATOR_VALIDATION.md`).

Device free-heap margin is the open item. It can only be closed by a read-only free-list
observation on hardware, which needs owner approval in a future phase.
