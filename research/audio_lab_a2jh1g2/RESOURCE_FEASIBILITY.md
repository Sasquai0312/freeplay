# RESOURCE_FEASIBILITY — A2J-H1G2

Baseline margin: **632 bytes**. Reserve **2,048 bytes** preserved. No candidate linked this phase — costs below are **estimates**, not measured linked sizes.

## Candidate B (BL wrap at `0x600303a0`)

| Cost element | Estimate | Notes |
|---|---|---|
| Startup patch footprint | **4 bytes** | Retarget one existing BL word (hook accounting, not span growth by itself beyond report) |
| Additional executable (stub) | **≈ 32–64 bytes** | Thumb zero loop over 256 B + tail/transfer to `0x6015091c`; literal for base address |
| Additional persistent storage | **0** | Uses existing CFW window only |
| Stack | **≤ 16–32 bytes** transient if a frame is used; tail form can be frame-less | MSP already valid |
| Native timing | **Negligible** at reset | 64 word stores + branch once per reset; before `main` |
| Allocator / IRQ policy | **0** | No allocator or masking changes |

Feature margin headroom after estimate: still hundreds of bytes before the 632-byte cap. Exact span delta requires an authorized measured link.

## Candidate A / C

Not resource-limited; rejected on architecture/verifier grounds.

## Peripheral fallback

Not selected; would still need a consumer site and likely not fit ownership without persistent pairing storage (H1G1 blocked).

## Gate HG2-10

**PASS** — estimated costs fit margin; reserve untouched; estimates distinguished from measured link.
