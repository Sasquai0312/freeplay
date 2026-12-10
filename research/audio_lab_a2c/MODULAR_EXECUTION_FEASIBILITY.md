# R3 — Modular execution feasibility

## Question

Can Play+ / FreePlay load an optional executable Audio Lab module only when needed?

## Investigated mechanisms

| Mechanism | Finding | Classification |
|---|---|---|
| Native module loader | No CFW/API evidence | UNSUPPORTED (scope) |
| Code overlays | No overlay manager in CFW tree | UNSUPPORTED (scope) |
| Executable external memory | `0x80000000` range appears in pointer validators; **not** evidenced as executable module space for CFW | UNKNOWN / not usable without proof |
| Dynamic code loading from SD | SD used for firmware `.ppf`, samples, export; readable file ≠ executable load | UNSUPPORTED (scope) |
| Firmware-managed RX region expand | Extension is statically linked at build; tip free is accounting leftover | STATIC only |
| Relocation at runtime | `link.py` applies relocs at **build** time | UNSUPPORTED runtime |
| I-cache sync for written code | No CFW path writes then executes new code | N/A / unsafe to invent |
| ABI | Thumb hard-float Cortex-M7 required — unchanged | Constraint |

## SD / packaging note

A readable WAV/MIDI/PPF on SD is **not** evidence that arbitrary Thumb blobs can be mapped executable.

## Safety

No loader implemented. No writes of executable code into unverified memory. No integrity bypass.

## Verdict

**UNSUPPORTED** within the investigated FreePlay/Play+ CFW scope. Optional “load Audio Lab from SD” is not an available architecture for A2C planning.
