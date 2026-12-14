# Native reset mechanism qualification

## What the stock image and emulator support

| Mechanism | Supported? | What it does |
|---|---|---|
| Fresh emulator process + boot snapshot | Yes | Cold start. RAM zeroed by Unicorn. Stock `.bss` clear runs. `cfw_ram` starts clean unless seeded |
| `stage(..., keep_sd=True)` | Yes | New process, same card image. Still cold RAM unless seeded |
| A2H synthetic warm-reset model | Yes (established) | Seed `cfw_ram` (and optionally `fw_millis`) before stock startup. `.bss` clear still runs. Models gap-RAM survival |
| Stock `.bss` clear at `0x60030392` | Yes | Clears `fw_millis` and allocator heads. Does not touch `0x20002700` |
| `cfw_ram_check` | Yes | Only CFW reset detector. Conditions: `layout != CFW_RAM_LAYOUT` or `now < alive_ms` |
| NVIC AIRCR system reset | No | Not modeled as an authentic warm reset in this emulator |
| Physical rear-reset button | No | No hardware access in this phase |
| Redirect PC to a reset vector | Forbidden | Not used |

## Memory preservation under the synthetic model

| Region | After synthetic warm-reset seed + stock boot |
|---|---|
| Stock `.bss` including `fw_millis` and heap heads | Cleared by stock startup |
| `cfw_ram` gap | Retains seeded bytes until `cfw_ram_check` zeros them (detect) or leaves them (miss) |
| Heap arena bytes | New process defaults to zero unless the harness plants markers. Physical warm reset may leave prior bytes; that is a stronger retention case than the default emulator process |

## Boot code and allocator

Stock boot code runs in every fresh process. The allocator is rebuilt from cleared `.bss`. Extension initialization is `cfw_ram_check` on the first main-loop/input entry, not a separate CRT hook. There is no CFW `.bss`; CFW cannot keep a boot cookie in memory that stock reset clears, except by referencing a stock-cleared location such as `fw_millis`.

## Classification

Authentic warm reset is **unsupported** by the emulator (AUTH BLOCKED). The synthetic retained-`cfw_ram` model is the established offline stand-in used since A2H. Results from that model are labeled `synthetic_warm_reset` or `synthetic_retained_memory`, never as physical reset proof.
