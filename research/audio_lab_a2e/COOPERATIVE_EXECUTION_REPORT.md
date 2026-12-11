# Cooperative execution (A2E-R)

Gate C1 result: **PARTIAL**. The cooperative slot is real and modelled. Bounded work per slot is
measured in instructions. Device timing and coexistence with live audio rendering are not
established.

## Does the virtual device model `cfw_app_update`?

**Yes.** G6D installs `cfw_app_update` in place of app vtable slot 1 (`fw_app_update` `0x600c84f5`,
"called once per main-loop pass", `cfw/src/screen.c:207`). The emulator runs the authentic stock
main loop, so the hook is reached through real code.

An observe-only hook at the linked address (from the G6D `link.map`) counted **6622 calls in 500
emulated ms**. That rate (13244 per second) is a property of the emulator's time model, at one
SysTick per 100000 instructions, and is **not** a device rate.

## How the analysis was scheduled

The harness ran **only** inside `cfw_app_update`:

1. The emulator stops at the hook's entry, which is a function-call boundary in the main loop.
2. One harness call runs on the main-loop stack.
3. Execution resumes.

No harness code ran from an interrupt, from the audio callback, or from the input handler. The
audio render callback was not enabled in this experiment. Each analysis was a chain of slots:
bind, then N × `a2e_step(ctx, 4)`, then results read back.

| Case | Slots |
|---|---:|
| 2 s mono or stereo | 87 |
| 0.45–0.9 s | 14–40 |

## Bounded work per slot

| Quantity | Value | Scope |
|---|---|---|
| Instructions per `a2e_step(ctx, 4)` | 55065 | Emulated, instruction by instruction over the harness range |
| Instructions per 256-frame chunk | 13766 (≈ 54 per frame) | Emulated |
| Stack depth | 280 B | Emulated |
| Audio covered per slot | 1024 frames = 23.2 ms at 44.1 kHz | Arithmetic |

Indicative device cost, **not measured**: at 600 MHz and 1–2 cycles per instruction, one slot would
be about 92–184 µs. A 2-second sample in 87 slots would then total about 8–16 ms of CPU time spread
across 87 main-loop passes.

This ignores cache and SDRAM wait states. PCM is read from SDRAM; the emulator models none of
that. Treat it as an order-of-magnitude bound, not a timing claim.

The chunks-per-slot value is the tuning knob for UI latency. It does not change results, because
analysis is chunk-size independent by construction and verified bit-exact against the host.

## Why PARTIAL

- Device main-loop rate and per-slot latency budget are unknown. No hardware was used.
- Interaction with the live audio callback and sequencer was not exercised.
- The emulator called the harness from the hook's entry. A production build would call it from
  inside `cfw_app_update` itself. That is the same context but untested code, and it cannot be
  linked within current capacity (`LINKED_CAPACITY_RECHECK.md`).
