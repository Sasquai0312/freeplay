# INITIALIZATION_BOUNDARY_CANDIDATES — A2J-H1G2

Evaluate only A / B / C as authorized. Writable-marker search is not repeated.

## A. Existing extension startup mechanism

**Rejected.**

- `cfw_ram_check` runs from `cfw_app_update` and input `activity()` only — after `main`, ~1951 ms virtual in the synthetic model.
- Interrupt-side hooks (`cfw_reader_gain`, `cfw_tgt_note`) can become reachable after `cpsie` + NVIC enable **without** calling `cfw_ram_check`.
- Static ctor hooks during `__libc_init_array` install pointers; they do not zero `cfw_ram`.
- No established FreePlay entry executes once per native startup **before** persistent state can be consumed under the early-miss predicate.

A late zero after an early consumer can observe stale `layout` / owners is contractually insufficient (brief §9).

## B. Verified stock startup initialization boundary

**Credible — preferred.**

| Field | Value |
|---|---|
| Exact instruction | `0x600303a0` — `bl #0x6015091c` (`20f1bcfa`) |
| Native purpose | Call `__libc_init_array` (C++/CRT static constructors) after memory init |
| Original semantics | Thumb BL; LR ← `0x600303a4`; transfer to `0x6015091c` |
| Proposed extension | Production `kind: bl` retarget to a CFW stub that zeros the 256-byte CFW window, then transfers to `0x6015091c` with LR still `0x600303a4` (tail / call-then-return equivalent to stock) |
| `expect` | `0x6015091c` |
| Register preservation | Stub must present the same observable ABI as `__libc_init_array` to Reset_Handler (no live values across the BL in stock; next ops are `cpsie` / `bl main`) |
| Stack | MSP already `0x20060000`; libc_init itself `push {r4,r5,r6,lr}` — stack available |
| Memory accessibility | CFW window in declared `ram`; adjacent `.bss` at `0x20002800` must not be written |
| Interrupt state | Still under Reset_Handler `cpsid i`; `cpsie` is the **next** instruction after return |
| Continuation | Return to `0x600303a4` exactly as stock |
| Effects on native init | `.data`/`.bss` already done; constructors still run; no allocator API call required |

Ordering vs consumers: zeros **before** `cpsie`, `main`, audio NVIC enable paths, and first `cfw_ram_check`. After zero, `layout != CFW_RAM_LAYOUT` so `mod_live` is false until a later check of this boot stamps ownership.

**Not implemented in this phase.**

## C. Existing native initialization operation

**Rejected as a production-compatible correction.**

- Enlarging the `.bss` clear table at `0x600302dc` (`dst=0x20002800`, `size=0x389e0`) to include `0x20002700` would require editing stock flash **outside** cave+hooks (table lives in Reset_Handler literal/data region).
- Production verify fails on unexpected changed bytes.
- Changing `dst` downward by 0x100 without shrinking size would also clear 0x100 bytes of what is currently the start of stock `.bss` ownership unless size/end are fully re-proven — brief forbids enlarging a clear range without establishing every affected byte.
- Merging CFW into stock `.bss` would also change ownership/semantics of a CFW-persistent window that is intentionally outside `.bss`.

## Contract checklist (Candidate B)

| Requirement | Assessment |
|---|---|
| CFW memory accessible at boundary | Yes — declared RAM window |
| Init 256 B without adjacent stock | Yes — explicit store loop limited to `0x20002700`..`0xff` |
| Before any extension consumer of obsolete state | Yes — before `cpsie` / IRQ hooks / `cfw_ram_check` |
| Every reset that reaches Reset_Handler | Yes for mechanisms that vector through this handler (see `RESET_MECHANISM_COVERAGE.md`) |
| Native startup preserved | Yes if stub tails to `0x6015091c` |
| No prior-lifetime heap deref/free in stub | Yes — zero only; no free |
| No additional persistent marker | Yes |
| No unrelated allocator behavior change | Yes |
| No broad interrupt masking change | Yes — relies on existing `cpsid` |

## Gate HG2-04

**PASS** — Candidate B identified with static + synthetic-trace evidence; A and C rejected.

## Gate HG2-05

**PASS** (feasibility) — proposal keeps sole persistent store inside existing CFW-owned 256 B; no new stock writable marker.
