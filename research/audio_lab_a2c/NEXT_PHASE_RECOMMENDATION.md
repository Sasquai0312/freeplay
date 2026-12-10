# Next-phase recommendation

## Direction

`CONTINUE_RESOURCE_ARCHITECTURE_RESEARCH`

## Preferred candidate focus

Compact **rhythm-only** native profile (Architecture C), optionally followed by a mutually exclusive bass profile (D/E) — not full A1 in-tip.

## Why not other directions

| Option | Why not now |
|---|---|
| `PROCEED_FULL_NATIVE_AUDIO_LAB` | A1 still fails R1 and R2 |
| `PROCEED_COMPACT_NATIVE_AUDIO_LAB` | Premature: R2 allocation and linked size unverified; would imply implementation authorization |
| `PIVOT_EXTERNAL_PROCESSING` | Premature abandonment of on-device path; keep as parallel fallback only |
| `SUSPEND_AUDIO_LAB_DEVELOPMENT` | Compact rhythm shows remaining promise |

## Evidence supporting CONTINUE

- Tip object budget can host rhythm (924 B) pending link proof  
- Heap session pattern exists but free capacity UNKNOWN  
- Modular A1 load unsupported  
- Acquisition and execution contexts still open from A2A/A2B  

## Suggested next restricted research (owner-approved)

1. Obtain ARM-capable link path **or** dry-build via authorized CFW toolchain (`link.py`) measuring rhythm-only object linked delta without UI/Apply  
2. Vdev/heap instrumentation: can `fw_operator_new(≥256)` succeed beside Genesis without collision?  
3. Offline Route A acquisition validation when PPF+unicorn available  
4. Cooperative pump timing study design (still no flash)

## Authorization

Does **not** authorize firmware deployment, production CFW changes, Apply, or hardware execution.
