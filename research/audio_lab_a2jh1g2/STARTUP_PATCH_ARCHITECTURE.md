# STARTUP_PATCH_ARCHITECTURE — A2J-H1G2

## Stock Reset_Handler (PlayPlus 1.3.0)

Entry `0x6003032c` (see `evidence/reset_handler.disasm.txt`):

1. `cpsid i` — mask IRQs.
2. `msr msp, #0x20060000` — stack ready.
3. GPR / system setup, then `bl 0x600b73e0`.
4. Native `.data` restore from table starting `0x600302a0`.
5. Native `.bss` clear loop at `0x60030392`; table entry at `0x600302dc` is `{dst=0x20002800, size=0x000389e0}` (ends `0x2003b1e0`). **Does not touch** `0x20002700`..`0x200027ff`.
6. **`bl 0x6015091c` (`__libc_init_array`) at `0x600303a0`**, encoding `20f1bcfa`.
7. `cpsie i` at `0x600303a4`.
8. `bl main` (`0x600ad708`) at `0x600303a6`.
9. Hang.

## FreePlay patch mechanisms (production)

`cfw/tools/build.py` / `verify.py` allow only:

- Cave / extension executable placement.
- Fixed fill regions declared in `target.json`.
- Hook words (pointer / vtable replacements with `expect`).
- **`kind: bl`** retargets: one stock Thumb `bl` word replaced after verifying stock callee == `expect`.

No other stock-flash edit class is production-supported. Stray changed bytes fail verify.

PlayPlus 1.3.0 already uses `kind: bl` for `cfw_reader_gain` and `cfw_tgt_note` (audio-path wrappers). There is **no** existing hook of `0x600303a0`.

## Extension entry points today

| Path | When | Touches `cfw_ram` |
|---|---|---|
| `cfw_app_update` → `cfw_ram_check` | Main loop after `main` | Yes (check) |
| Input `activity()` → `cfw_ram_check` | First pad/button/knob/… after listeners live | Yes (check) |
| `cfw_reader_gain` / `cfw_tgt_note` | Audio IRQ path after NVIC enable | Via `mod_live` only (no check) |
| Static ctor literal-pool hooks | During `__libc_init_array` | Install CFW *pointers*; do not read `cfw_ram` |

There is **no** existing once-per-startup CFW entry that zeros `cfw_ram` before consumers.

## Target memory permissions

`cfw/targets/playplus-1.3.0/target.json` `ram` lists the CFW window starting `0x20002700` (256-byte owned region). Linker (`cfw/tools/link.py`) rejects writable/bss sections in the extension. CFW may write only that declared window at runtime.

## Prefer reuse

The established production mechanism that can run CFW code exactly once on every path through `Reset_Handler`, after `.bss` clear and before `cpsie` / `main`, is a **`kind: bl` wrap of `0x600303a0`**. That reuses the same class already shipping for gain/note hooks; it does not require a new patch kind, cave-outside edit, or `.bss` table rewrite.

## Gate HG2-02

**PASS** — stock startup, FreePlay hooks, RAM permissions, and verifier allowlist characterized; preferred reuse is existing `kind: bl`.
