# EARLY_EXTENSION_ACCESS_RESULTS — A2J-H1G3

## Ordering

CFW clear completes before `__libc_init_array`, `cpsie`, `main`, audio IRQ enable paths, and first `cfw_ram_check`.

At first check after correction (`ms≈1951`): `layout=0`, `pages=0` — then check publishes `CFW_RAM_LAYOUT` and allocates fresh pages.

## Interrupt-side

| Evidence | Class | Result |
|---|---|---|
| `mod_live` after stub with prior `view.ext=1` | Controlled predicate | **false** (`layout==0`) |
| `cfw_reader_gain` / `cfw_tgt_note` | Static + predicate | Cannot become live until check stamps layout |
| Authentic IRQ preemption during Reset_Handler | Unsupported / masked by `cpsid` | Not claimed |

Layout is **not** published by the stub.

## Gates HG3-A10 / A11 / A12

**PASS** (synthetic + controlled predicate)
