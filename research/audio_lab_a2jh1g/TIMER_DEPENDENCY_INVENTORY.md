# Timer dependency inventory

No full millis-rollover investigation was executed in this phase.

| Dependency | Location | Behavior | Reset / rollover relevance |
|---|---|---|---|
| `cfw_ram_check`: `now < alive_ms` | `cfw/src/screen.c` | Treats backward time as reboot; zeros `cfw_ram` | Primary warm-reset detector. Also fires on unsigned millis wrap |
| `cfw_ram.alive_ms` stamp | same | Updated every check to `fw_millis` | Early miss when previous alive is below first-check time (~1951–1962 ms virtual) |
| `mod_live`: `fw_millis >= cfw_ram.alive_ms` | `screen.c` | Blocks interrupt Mod work until a check of this boot | Protects after a *detected* reset; does not fix early miss |
| `fw_millis` | stock `.bss` `0x200064c8` | Cleared on reset; increments in emulator/`vp.ms` | Wrap at 2³² ms ≈ 49.7 days continuous uptime (historical A2H/A2I) |
| Genesis redraw / arm timers | `genesis_ui.c` (`drawn_ms`, `arm_ms`, seed mix) | UI timing only | Not ownership guards |
| Screen dim / tap / USB confirm timers | `screen.c`, `tap.c`, `usbdisk.c` | Feature timers | Not Genesis session ownership |
| `cfw_usb.seen_ms` comment | `slice.h` | “time going back = a reset” | Separate USB path; not exercised here |

## Preserved separate requirements

- Millis rollover
- Long-uptime leakage (historical measurement used the larger PCM-era session; hybrid session is 84 bytes but the orphaning mechanism is unchanged)

Do not treat this phase as closing either item.
