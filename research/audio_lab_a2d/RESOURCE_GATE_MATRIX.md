# A2D resource gate matrix

| Gate | Criterion | Result | Evidence |
|---|---|---|---|
| **E1 Target toolchain** | Compatible linker; ABI preserved | **PASS** | apt `lld` 18.1.3; dry-link via `link.py`; ABI unchanged |
| **E2 Executable placement** | Measured diagnostic integration fits + reserve | **PASS** | L4 Δ+2112; budget **100**; reserve 2048 intact |
| **M1 Runtime allocation** | Verified strategy for all state/buffers/stack | **PARTIAL** | Session design + sizeof; heap capacity UNKNOWN |
| **M2 Session ownership** | No cumulative alloc on reuse | **PARTIAL** | Host session reuse OK; native unproven |
| **A1 Audio acquisition** | Genuine firmware-backed identity/format/bounds | **BLOCKED** | Stock PPF missing; unicorn installed |
| **D1 Offline DSP** | Rhythm on genuine FW audio | **NOT_TESTED** | Depends on A1 |
| **C1 Cooperative execution** | Bounded work + evidenced context | **PARTIAL** | API yes; `cfw_app_update` unproven |
| **R1 Regression** | Frozen baselines unchanged | **PASS** | A2C frozen + rhythm/pitch repro; Genesis tests via freeze |

## Aggregate

Executable proof for compact rhythm diagnostic stack: **achieved**.  
Runtime memory + genuine acquisition: **not closed**.  
→ Primary `COMPACT_RHYTHM_RESOURCES_SUPPORTED` (not VALIDATED).
