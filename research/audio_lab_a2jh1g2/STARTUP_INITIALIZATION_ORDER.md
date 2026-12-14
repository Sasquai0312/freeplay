# STARTUP_INITIALIZATION_ORDER — A2J-H1G2

Evidence class: **actual synthetic startup instruction trace** on unchanged hybrid image
(`evidence/startup_boundary_trace.json`, PPF SHA-256 `3840fb65…`), plus static disassembly
(`evidence/reset_handler.disasm.txt`). Not a physical warm-reset validation.

## Ordered events

| # | Event | Address / locus | Trace notes (early-miss seed) |
|---|---|---|---|
| 1 | Native reset entry | `0x6003032c` `cpsid i` | `ms=0`; `cfw_layout=0xcf080100`; stale `pages=0x200489f0`; seeded `millis=4916` |
| 2 | Stack init | `msr msp` ← `0x20060000` | Before any CFW code |
| 3 | Early stock BL | `bl 0x600b73e0` | Under `cpsid` |
| 4 | Native `.data` restore | loops `0x60030350`.. | Tables `0x600302a0`..`0x600302dc` |
| 5 | Native `.bss` clearing | store loop `0x60030392` | `ms=1`; CFW region still retained; `fw_millis` cleared by this loop (observed `millis=0` by next hit) |
| 6 | Native allocator readiness | `.bss` includes heap heads | Allocator empty/rebuilt after clear; **no** CFW init |
| 7 | `__libc_init_array` BL | **`0x600303a0`** | `ms=3`; CFW still retained; `millis=0` |
| 8 | `__libc_init_array` body | `0x6015091c` | Static ctors; may install CFW function pointers; no `cfw_ram` read established |
| 9 | CPU interrupt unmask | `0x600303a4` `cpsie i` | After libc init returns |
| 10 | `main` | `bl 0x600ad708` at `0x600303a6` | |
| 11 | Extension code availability | Cave/ext mapped from boot | Callable once PC reaches patched callees; **safe use of `cfw_ram` still gated by ownership** |
| 12 | Audio IRQ enablement | `fw_audio_irq_on` `0x600b1114` (NVIC ISER store) | Many BLs from main-path code **after** `cpsie`; not from Reset_Handler |
| 13 | Earliest extension interrupt-side access | `cfw_reader_gain` / `cfw_tgt_note` via `mod_live` | Possible only after audio IRQ armed; `mod_live` requires `layout==LAYOUT`, `view.ext==1`, `fw_millis>=alive_ms` |
| 14 | First main-loop `cfw_ram_check` | `0x6018f910` | Trace: `ms=1951`; early miss → stamp at `0x6018f93e` (no zero); later `pages` became `0x2004bff0` |

## Where CFW init can sit without conflicting with stock

The interval **after** `.bss` clear completes and **before** `cpsie` / `main` — specifically the existing BL at `0x600303a0` — is the last stock gate every Reset_Handler path already executes while:

- MSP is valid,
- IRQs remain masked by `cpsid i` (instruction semantics; Unicorn PRIMASK reads were not trusted),
- `.bss` (including allocator heads and `fw_millis`) is cleared,
- no extension consumer has run,
- CFW RAM window remains accessible and still holds prior-lifetime bytes under warm retention.

Initializing `0x20002700`..`0x200027ff` at that BL (before calling `0x6015091c`) does not enlarge the stock `.bss` range and does not touch `0x20002800+`.

## Do not assume callable-early

`cfw_ram_check` itself is **not** safe to invoke merely because its address is mapped: it stamps `alive_ms` from `fw_millis` and is designed for main-loop/input context. A dedicated zero-only stub at the BL site is the boundary under evaluation, not a call into the full check from Reset_Handler beyond that contract.

## Gate HG2-03

**PASS** — ordering characterized from disassembly + synthetic trace.
