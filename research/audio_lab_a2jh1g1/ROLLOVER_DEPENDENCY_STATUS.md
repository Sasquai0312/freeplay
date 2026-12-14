# Rollover dependency status

No full millis-rollover or long-uptime investigation was performed.

| Mechanism | Current behavior | After this phase |
|---|---|---|
| `cfw_ram_check` | Zeros on layout mismatch or `now < alive_ms` | Unchanged |
| `cfw_ram.alive_ms` | Stamped every check | Unchanged |
| `mod_live` | Requires `fw_millis >= alive_ms` | Unchanged |
| Ownership marker | **Not established** | Still absent |
| Backward-time retirement | Still the wrap / long-alive detect path | Unchanged |

When `fw_millis` wraps through zero, `now < alive_ms` still forces a detect-path zero (historical A2H/A2I). That orphans CFW heap roots without freeing them. Hybrid session size is 84 bytes; the mechanism is unchanged. Millis rollover and long-uptime leakage remain separately tracked.
