# Persistent pointer validity

## Rule used here

An address that matches its pre-reset value is not proof that the same object remains valid. A matching magic is not proof of ownership if the allocator lifetime has been rebuilt.

## Cold start (HG1, HG12)

| Field | Observation |
|---|---|
| Session pointer | `0x20046648` after first Audio Lab allocation |
| Pages | `0x200489f0` |
| Heap head | Non-zero after ordinary boot allocations |
| Magics | `GA_MAGIC` / `GN_MAGIC` / `PG_MAGIC` match allocated objects |
| Preview | valid 1, hash `882377695`, phase DONE after Generate |

Ownership matches the current allocator lifetime.

## Detected synthetic warm reset (HG2, HG11)

| Field | At first check (`vp.ms≈1951`) |
|---|---|
| First writes | `layout`, `alive_ms`, and `pages` zeroed at PC `0x6018f932` |
| Pages after check | `0x0` |
| Later | Fresh `pages` allocation `0x2004bff0` during continued boot |

Detection clears owners before Genesis reuse. Prior heap objects are orphaned (never freed), not reused through `cfw_ram`.

## Early-miss synthetic warm reset (HG3–HG6, HG8)

Seed: `layout=0xcf080100`, `alive_ms=0x100`, `pages=0x200489f0` (a live pages pointer from a prior Lab session).

| Field | Observation |
|---|---|
| `fw_millis` | Cleared at `0x60030392` |
| First `cfw_ram` write | `alive_ms` only, PC `0x6018f93e`, value `0x780` |
| Layout zero | **Absent** |
| Pages cleared by check | **No** |
| Heap `.bss` | Rebuilt; free list is a new lifetime |
| Seeded pages pointer | Still the pre-reset owner at the moment the check returns |
| Shortly after (same `vp.ms`) | `pages` overwritten at `0x601922bc` with new object `0x2004bff0` |

The check therefore leaves a retained owner pointer into a prior allocator lifetime. That is the persistent-pointer defect. Whether a later `pages_get` overwrites the pointer without dereferencing it, or would reuse a still-valid-looking pages object in physically retained SRAM, the validity assumption that “warm reset always clears CFW owners before use” is false for the early window.

Planted `GN_MAGIC` / `GA_MAGIC` markers at the old UI/session addresses show that heap bytes can be made to look live while `cfw_ram.pages` still names them across the miss. Default Unicorn RAM is zero, so this planted case is synthetic retained-memory analysis, not proof that stock always leaves those bytes. Physical warm reset that retains SRAM is the stronger form of the same hazard.

## Leave without reset (HG9)

Session pointer stays `0x20046648` with `GA_MAGIC` and phase CANCELLED. Preview valid 0, hash 0. The pointer still names an object in the **current** allocator lifetime. Leave is not a reset.
