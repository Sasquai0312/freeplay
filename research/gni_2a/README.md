# GNI-2A executable capacity and resource qualification

Decision: `GNI2A_RESOURCE_CAPACITY_PARTIAL`

The local GNI-1 candidate has 64 bytes left under the verified `fill_to` ceiling and 2987 bytes left in the cave. That is not enough for the remaining Genesis generators. The extension was not expanded. Unused font-pool flash inside the already patched stock image is large enough for the forecast, and a Genesis placement there is not qualified in this phase.

## Baselines

- FreePlay 1.0.2: `217be18dfb44949393e92af7273e9fbc5234ea43`
- GNI-1 candidate: `c88877ebb45628052943fa775201d7c78f4c8e15`
- Target: Polyend Play+ 1.3.0

This branch starts at the GNI-1 candidate. Firmware sources are unchanged. The published 1.0.2 patch was not reproduced by the local clang 17 or clang 18 builds.

## Reports

| Deliverable | File |
|---|---|
| Build reproducibility | `build_reproducibility.md` |
| Executable memory-region map | `memory_map.md` |
| Extension-region qualification | `extension_region.md` |
| Cave utilization | `cave.md` |
| Optimization comparison | `optimization.md` |
| Genesis resource forecast | `forecast.md` |
| Native undo investigation | `undo.md` |
| Runtime memory ownership | `runtime_memory.md` |
| Link maps | `maps/baseline.link.map`, `maps/candidate.link.map`, `maps/nojt.link.map` |
| Regression evidence | `regression.md`, `logs/` |
| GNI-2B strategy | `gni_2b_strategy.md` |

Offline research only. No generator was integrated. No firmware was packaged or flashed. GNI-2B needs separate owner authorization.
