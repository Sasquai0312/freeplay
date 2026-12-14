# RESET_MECHANISM_COVERAGE — A2J-H1G2

Candidate under discussion: CFW stub hooked at Reset_Handler BL `0x600303a0`.

| Mechanism | Reaches `0x600303a0`? | Evidence class | Notes |
|---|---|---|---|
| Cold boot | **Yes** (expected) | Static path + synthetic fresh boot model | Vector → Reset_Handler |
| Synthetic warm-reset startup (H1G seed model) | **Yes** | **Actual trace** this phase | Seeded retained `cfw_ram`; hit order includes `libc_init_bl` before check |
| Native firmware reset that vectors through Reset_Handler | **Yes** (expected) | Static | Same handler |
| AIRCR SYSRESETREQ | **Expected yes** if it takes the architectural reset → Reset_Handler | Static / not separately emulated here | Emulator does not provide a distinct AIRCR warm-reset fidelity claim |
| Physical rear-reset | **Unsupported as validated** | Unsupported in emulator | May hardware-reset into Reset_Handler on device; **not** classified as validated by synthetic traces |
| Other restarts that **bypass** Reset_Handler | **Not covered** | Limitation | Any soft path that re-enters `main` without this BL would not run the stub |

## Explicit non-claims

- Synthetic startup traces are **not** physical warm-reset validation.
- Authentic warm reset remains unsupported by the emulator (accepted finding).
- Coverage claims for Candidate B are: every boot that executes stock Reset_Handler through `0x600303a0`.

## Gate HG2-09

**PASS** — coverage documented with evidence-class distinctions; physical/AIRCR called out as unverified beyond Reset_Handler expectation.
