# Cross-target compatibility

Play RT (`play-1.6.0`) compiles shared `screen.c` but does **not** define `CFW_STARTUP_OWNERSHIP` and has **no** `cfw_reset_init` hook.

Preprocessor retains:

```c
if (cfw_ram.layout != CFW_RAM_LAYOUT || now < cfw_ram.alive_ms)
```

Source-level isolation established. Full Play RT rebuild not executed in this phase (stock Play RT input / Genesis prototype stack is Play+-centric); strongest available evidence is the `#ifndef` default 0 path plus target.json hook absence.

Claim: Play+ correction does not remove required reset detection from targets lacking H1G3 startup.
