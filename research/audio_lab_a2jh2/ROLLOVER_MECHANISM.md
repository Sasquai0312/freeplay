# Counter rollover mechanism qualification

## Stock counter

| Property | Value |
|---|---|
| Storage | `fw_millis` @ `0x200064c8` (Play+ `.bss`) |
| Width | unsigned 32-bit |
| Increment | Stock SysTick handler |
| Cleared at boot | Yes (`.bss` clear before `cfw_reset_init`) |
| Wrap period | \(2^{32}\) ms ≈ 49.7 days continuous uptime |

## Emulator relationship

`vplay` advances a virtual millisecond clock at 100 000 instructions per ms and fires SysTick. Firmware RAM `fw_millis` is what `cfw_ram_check` / `mod_live` read. Emulator host `vp.ms` is a separate host tick count.

Observed: `run_ms(100)` advances both host and firmware counters in lockstep under ordinary idle.

## Methods distinguished

| Method | Used here? | Classification |
|---|---|---|
| Near-wrap seed (`0xFFFFFFFF-1500`) + `run_ms(4000)` | **Primary** | Controlled advancement across boundary via stock SysTick |
| Forward jump to `0x80000000` | Control (H2-15) | No wrap; ownership retained |
| Direct `fw_millis` poke to a small value | Interrupt probe only | Synthetic backward-time; same detector path as wrap |
| Natural full \(2^{32}\) advancement | **Not used** | Impractical offline |
| Emulator process restart | Not used as wrap | New process / not same allocator lifetime |
| Genuine 49-day hardware uptime | **Not claimed** | Offline controlled manipulation only |

## Detector path

```c
if (cfw_ram.layout != CFW_RAM_LAYOUT || now < cfw_ram.alive_ms) { zero cfw_ram; layout = CFW_RAM_LAYOUT; }
cfw_ram.alive_ms = now;
```

Unsigned wrap makes `now` small while `alive_ms` remains large → identical branch to warm-reset detection historically. H1G3 `cfw_reset_init` zeros `cfw_ram` at Reset_Handler **without** publishing layout, so authentic startup through that boundary no longer depends on the time comparison for first ownership establishment.

## Evidence

`evidence/rollover_mechanism.json`, scenario H2-15 forward control, matrix wraps in `evidence/H2-*.json`.
