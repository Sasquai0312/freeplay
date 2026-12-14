# EARLY_EXTENSION_ACCESS_AUDIT — A2J-H1G2

## Main-loop / input

`cfw_ram_check` (`cfw/src/screen.c`) zeros when `layout != CFW_RAM_LAYOUT || now < alive_ms`, then always stamps `alive_ms = now`. Callers: `cfw_app_update`, `activity()` (all input vtable wrappers).

Synthetic early-miss trace (this phase): first check at `0x6018f910`, `ms≈1951`, took stamp path `0x6018f93e` (no zero) while `pages` still named a prior-lifetime object — confirming the H1G defect against which a startup zero is aimed.

## Interrupt-side

| Consumer | Gate | Notes |
|---|---|---|
| `mod_live` | `layout == LAYOUT && view.ext == 1 && fw_millis >= alive_ms` | Used by audio wrappers |
| `cfw_reader_gain` | `mod_live` after stock gain | `kind: bl` at PlayPlus `0x60112e3e` / `0x60113126` |
| `cfw_tgt_note` | `mod_live` after stock get | `kind: bl` at PlayPlus note-on sites |
| Other Mod / pages paths | Typically behind `cfw_ext_ok()` / ticks after check | Not earlier than audio wrappers for raw `cfw_ram` layout |

Comment in `screen.c` explicitly warns voice-layer hooks can run during boot before the main loop has checked `cfw_ram`.

## Publication ordering if Candidate B zeros at `0x600303a0`

1. Stub stores zeros across the CFW window (including `layout`, `alive_ms`, `view`, heap roots).
2. `__libc_init_array` runs (pointer install only for CFW).
3. `cpsie i`.
4. Later: audio may enable; `mod_live` sees `layout != LAYOUT` → **rejects** stale Mod work.
5. First `cfw_ram_check` sees mismatched layout → runs existing zero+stamp path (idempotent) and publishes current-lifetime ownership via `layout` + `alive_ms`.

No separate memory barrier beyond ordinary Thumb stores is assumed on this single-core Cortex-M path under `cpsid`; stores complete before `cpsie` by program order.

## Insufficient alternative

Zeroing only inside the first `cfw_ram_check` leaves the early-miss window and any pre-check IRQ path that could observe retained `layout` (with `view.ext==1` and `millis >= alive_ms`) unaddressed. Startup boundary zero closes that window for Reset_Handler-covered resets.

## Gate HG2-06

**PASS** — earliest extension access paths audited.

## Gate HG2-07

**PASS** — interrupt-side `mod_live` rejects after startup zero; ordering documented.

## Gate HG2-08

**PASS** — Candidate B continuation is stock return to `cpsie` / `main`; stub must not alter LR contract.
