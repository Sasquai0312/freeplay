# R1 — Executable capacity reassessment

## Policy

Do not treat blank/erased flash, padding, or unreferenced addresses as available storage without evidence. Do not spend the 2048 B reserve to force a fit.

## Regions (Play+ / FreePlay CFW)

| Region | Address range | Size | Ownership | Purpose | R/W/X (evidenced) | Lifetime | Collision risk | Evidence |
|---|---|---:|---|---|---|---|---|---|
| Bootloader | `< 0x60030000` | — | Stock | Recovery/flash | X (boot) | Permanent | **Do not touch** | `target.json` recovery note; G0/G6 |
| Stock firmware image | `0x60030000`… before cave | Large | Stock | Product code | RX | Image | Hooks only at documented sites | build/verify docs |
| Code cave | stock cave window | 16 384 | CFW hooks | Branch islands | RX placed | Image | Free **474** @ G6D tip — too small for A1 | G6D exec summary |
| Extension (`CFW_EXT`) | `0x60190B00`…`0x601A0B00` | 65 536 | CFW feature code | Genesis + labs | RX via `link.py` | Image | Used **61 276**; free **4260**; reserve **2048** ⇒ feature budget **2212** | G6D; A2B map |
| Protected reserve | top of ext free | 2 048 | Policy | Headroom | — | Policy | Must keep | G6D / A2B |
| CFW RAM | `0x20002700`…`0x20002800` | 256 | FreePlay static | `cfw_ram` | RW | Boot-scoped | **Full** — not executable | symbols / G6D |
| Native sample/UI heap objects | via `fw_operator_new` | var | Stock+CFW | Menus/UI/state | RW | Until reboot (typical) | **Not executable** | `pages.c`, genesis_ui |

## Loader / packaging

- CFW packaging is static patch objects linked by `cfw/tools/link.py` into cave+extension; verifier forbids writable/`SHT_NOBITS` in patch images.
- No evidence of runtime code overlay, SD-executable load, or dynamic Thumb module loader in FreePlay CFW sources/docs reviewed for A2C.
- Alignment: `link.py` enforces section placement/alignment; padding is not a free pool.

## Existing hooks

Hooks remain at documented `target.json` addresses only. Branch range ±16 MiB (G5E). New features must link into extension under budget.

## Candidate placement for compact engines (projection)

| Artifact | Thumb `-Oz` `.text` (object) | vs 2212 feature budget |
|---|---:|---|
| A1 core | 5686 | Exceeds |
| A1 core+acq | 6546 | Exceeds |
| `al_rhythm_min` | **924** | Under (object only) |
| `al_pitch_min` | **1718** | Under (object only) |
| rhythm+pitch objects | 2642 | Exceeds as sum |

**Caveat:** Object text ≠ linked increment (GC, stubs, libm, alignment). Linked ELF still BLOCKED on this host.

## Verdict

No newly verified executable capacity beyond the known tip feature budget. Compact rhythm **may** fit that budget pending measured link; complete A1 does not.
