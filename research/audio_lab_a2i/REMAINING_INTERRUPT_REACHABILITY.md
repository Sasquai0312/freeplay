# A2I §6: remaining interrupt reachability

**Result: still PARTIAL.** The four A2H-partial sites (GPT1 vector 116; USB 128/129 class layer) were re-examined. No exact closure that excludes the allocator was obtained. All previously exact resolutions, including every eDMA path, are preserved. The device allocation gate stays **BLOCKED**.

## Inventory (unchanged counts)

| Quantity | A2H / A2I |
|---|---|
| First-level sites | 38: 34 exact no-allocator, **4 PARTIAL** |
| Exact allocator reach | none |
| Over-approximate allocator candidates | vectors **116, 128, 129** |

Evidence reused: `results/irq/` (A2H pins and inventory). Commands: see `results/README.md`.

## Open sites

| Site | Residual |
|---|---|
| Vector 116 (GPT1) | Callable at `0x200064c0` has no established writer; candidates reach the allocator |
| USB 128/129 | First-level targets exact; ~100 class-layer sites over-approximate, including the 74-candidate virtual call at `0x600c65a8` |

Emulator observations still show GPT1 unarmed and no USB IRQs raised; stock code enables USB IRQ during MIDI send (ISER3). Observed targets are not exhaustive.

## Restrictions observed

No interrupt masking, priority changes, or allocator patches.
