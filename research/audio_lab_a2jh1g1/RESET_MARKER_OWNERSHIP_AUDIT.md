# Reset marker ownership audit

## Requirement

A marker independent of `fw_millis` that stock initialization clears, that CFW may legally read and write, that is aligned, outside allocator metadata, free of conflicting native ownership, stable in ordinary operation, and usable from main-loop and interrupt-side checks.

## Memory map (Play+)

| Region | Range | Reset behavior |
|---|---|---|
| DTCM `.data` | `0x20000000`..`0x200022E7` | Restored from flash |
| Uninit gap | `0x200022E8`..`0x200027FF` | Survives warm reset |
| CFW window | `0x20002700`..`0x200027FF` (256 B) | Survives; only CFW-writable RAM in `target.json` |
| Stock `.bss` | from `0x20002800` | Cleared at PC `0x60030392` |

CFW has no `.bss`. The linker rejects writable CFW sections (`cfw/tools/link.py`). Writable CFW RAM is only `["0x20002700","0x20002800"]`.

## Candidates

| Candidate | Cleared by stock init? | Ownership evidence | Usable? |
|---|---|---|---|
| `fw_millis` `0x200064c8` | Yes | Live SysTick counter; hard-forbidden | No |
| Allocator heads `0x20039b54` / `58` / `0x2003b198` | Yes | Stock allocator metadata; hard-forbidden as marker storage | No |
| `fw_eve_wp` `0x20002816` | Yes | Live EVE CMD pointer | No |
| `fw_audio_out` `0x2000281c` | Yes | Live audio DMA buffer | No |
| `fw_edit_lock_depth` (stock) | Yes | Live nesting counter used by CFW | No |
| `.bss` prelude `0x20002800`..`0x20002815` | Yes | **Live stock.** Emulator: repeated reads/writes from `0x600a95xx`; 14 literal refs in stock text. Clear writes also from `0x60030392` and further stores from `0x600a927a`–`0x600a935c` | No |
| Gap below `cfw_ram` `0x200022E8`..`0x200026FF` | **No** | Same survival as `cfw_ram`; not in `target.json` ram | No |
| Bytes inside `cfw_ram` | **No** (not independently) | CFW-owned; cannot be the cleared partner | No as partner |
| Peripheral reset status | Not the `.bss` clear | Unverified on this product for CFW use | No for this phase |

Evidence for the prelude: `evidence/bss_prelude_access.json`, `evidence/bss_prelude_literals.json`. Silence in a short trace would not have been enough; here the region is affirmatively owned by stock.

## Conclusion

**No safe independently resettable ownership marker is established.**

Stopping condition B applies. Correction is not implemented or linked.

Decision token: `A2JH1G1_RESET_MARKER_OWNERSHIP_BLOCKED`.
