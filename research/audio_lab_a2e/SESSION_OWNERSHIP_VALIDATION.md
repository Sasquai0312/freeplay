# Session ownership validation (A2E-R)

Gate M2 result: **PARTIAL**. The single persistent allocation and its reuse are validated in
authentic emulated firmware. Where the pointer lives in production is still a design, not code.

## Single persistent allocation

`a2e_new()` (`src/a2e_harness.c`) makes the only `fw_operator_new` call. Its context is one block:

| Offset | Field | Bytes |
|---|---|---|
| 0 | magic, event count, checksum, counters, bound range (11 words) | 44 |
| 44 | `alr_event events[64]` | 768 |
| 812 | `a2d_reader` | 44 |
| 856 | `int16 buf[256 × 2]` (one chunk, interleaved) | 1024 |
| 1880 | session storage (`a2d_session` is 104 B on Thumb, 112 B reserved) | 112 |
| | **total** (`a2e_layout(0)`, measured on target) | **1992** |

Lifecycle, exercised in this order on one allocation:

1. Full analyses of 6 fixtures.
2. Seven bounded-range analyses.
3. Invalidate (generation bump) mid-run, returning STALE −3, phase back to READY (1).
4. Cancel mid-run, returning CANCEL −2, phase back to READY.
5. Three further full analyses, all identical to the host.

Every bind re-initialises the reader and session in place (`a2d_session_init` / `begin`). No path
allocates. The allocation count over the whole experiment was 1.

Not tested: concurrent sessions (there is only one by design) and freeing (no verified
deallocator).

## Pointer storage

Constraint: `cfw_ram` (`0x20002700`, 256 B) is full, so it cannot hold a new pointer.

Established G6D pattern (`cfw/src/pages.c`): `cfw_ram.pages` already points to one heap
`struct pg`. Its fields `colors`, `mod`, `cc`, `slicer` and `genesis` each hold a lazily
allocated feature state, reached through accessors such as `cfw_pages_genesis(alloc)`.

A2E design: add `void *audio_lab;` to `struct pg`. That adds 4 B to a heap object, not to
`cfw_ram`. Add an accessor `cfw_pages_audio_lab(alloc)`, the same shape as `cfw_pages_genesis`,
which links at **24 B**. The production-shaped wrapper `a2e_lab_get(void **slot)`
(`src/a2e_prod_min.c`) takes that slot: if `*slot` holds a valid magic it reuses it, otherwise
it makes one allocation.

Status: **design only.** `pages.c` was not modified. Production CFW changes are out of scope, and
there is no linked capacity for them anyway (`LINKED_CAPACITY_RECHECK.md`). In the emulator
experiment, the harness pointer was held by the test driver, so storage through `struct pg` was not
exercised.

## Why PARTIAL

| Aspect | Status | Evidence scope |
|---|---|---|
| One allocation, constant across reuse and error paths | PASS | Emulated authentic firmware |
| In-place re-init, no cumulative allocation | PASS | Emulated authentic firmware |
| Pointer storage in a heap object reached through `cfw_ram.pages` | NOT_TESTED | Design only, 24 B accessor cost measured from the G6D map |
