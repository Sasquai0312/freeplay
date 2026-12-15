# Target-scope audit

| Target | Compiles `screen.c` | `cfw_reset_init` hook | `CFW_STARTUP_OWNERSHIP` |
|---|---|---|---|
| `playplus-1.3.0` | yes | yes `@0x600303a0` | **1** (this phase) |
| `play-1.6.0` (RT1062) | yes | **no** | undefined → 0 |
| `play-1.6.0-k66` | yes (via sources) | **no** | undefined → 0 |

## Isolation mechanism

Smallest existing pattern: `#define` in `target.h` + `#if` in shared `screen.c`.

```c
#ifndef CFW_STARTUP_OWNERSHIP
#define CFW_STARTUP_OWNERSHIP 0
#endif
#if CFW_STARTUP_OWNERSHIP
    if (cfw_ram.layout != CFW_RAM_LAYOUT)
#else
    if (cfw_ram.layout != CFW_RAM_LAYOUT || now < cfw_ram.alive_ms)
#endif
```

Play RT retains the historical backward-time ownership fallback. No unrelated cross-target edits.
