# A2I §6: remaining interrupt reachability

**Result: still PARTIAL.** The four A2H-partial sites (GPT1 vector 116; USB 128/129 class layer) were re-examined. No exact closure that excludes the allocator was obtained. All previously exact resolutions, including every eDMA path, are preserved. The device allocation gate stays **BLOCKED**.

## Inventory (unchanged counts)

| Quantity | A2H / A2I |
|---|---|
| First-level sites | 38: 34 exact no-allocator, **4 PARTIAL** |
| Exact allocator reach | none |
| Over-approximate allocator candidates | vectors **116, 128, 129** |

Evidence reused: `results/irq/` (A2H pins and inventory). Commands: see `results/README.md`.

## Open sites (exact first-level residuals)

| Site | Vector | Mechanism | Target set | Residual |
|---|---|---|---|---|
| `0x600b1182` | **116** (handler `0x600b1168`) | `blx r3` ← `[[0x200064c0]+0xc]` | Not established (~80 over-approx virtual candidates; 71 alloc-reaching) | Holder written only at `0x600b11a2` (GPT1 arm); arm from GPIO2 vector-98. Writer of `0x20005df0` / callable object **not pinned**. Intentionally omitted from A2H pins. |
| `0x600c25aa` | **128/129** | `blx r3` ← `[handle+0x90]` | Exact `{0x600c5c85}` | First-level exact; **downstream** USB class layer over-approx |
| `0x600c256e` | **128/129** | `blx r3` ← `[[handle+0xc]+0x14]` | Exact `{0x600c1df5}` | Same: exact first level; downstream over-approx |
| `0x600c253c` | **128/129** | `blx r4` ← `[handle+0x94+12*ep]` | 11 literals (literal-complete) | Stack residual: callers store callback only on some loop paths. Downstream class layer over-approx |

USB allocator reach is only via over-approx downstream edges (witness through `0x600c44f6` → `0x600ac310` → `operator new`). Further static work if reopened: pin USB class callbacks at config list `0x200005f8`; virtual call `0x600c65a8` (~74 candidates); ~100 further field sites in `0x600bfc34`–`0x600c75fa`; pin vector-116 writer of `0x20005df0`.

Emulator observations still show GPT1 unarmed (`0x200064c0` / `0x20005df0` stayed 0 across Apply cases) and no USB IRQs raised on vdev; stock code enables USB IRQ during MIDI send (ISER3 bit for vector 129). Observed targets are not exhaustive. Pins: `research/audio_lab_a2h/results/irq/a2h_manual_resolutions.json`.

## Restrictions observed

No interrupt masking, priority changes, or allocator patches.
