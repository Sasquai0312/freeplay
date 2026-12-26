# GNI-2A2 native font-pool integration qualification

Decision: `GNI2A2_FONT_POOL_INTEGRATION_SUPPORTED`

The existing font-pool mechanism accepted the Euclidean hit function. The function left the appended extension, kept its algorithm and Fill contract, and stayed unreachable when the extension was absent or invalid. A separate link-only test placed at least 48 KiB of additional text in the pool. `fill_to` and `CFW_EXT_MAX` were not raised. This is offline qualification. It is not hardware qualification, and it does not authorize persistent state.

## Baselines

- FreePlay 1.0.2: `217be18dfb44949393e92af7273e9fbc5234ea43`
- GNI-1 implementation: `c88877ebb45628052943fa775201d7c78f4c8e15`
- GNI-2A research: `b86f428da9c26a4850de6973fe44cfd7abfa1df4`
- Target: Polyend Play+ 1.3.0

Production firmware sources on the GNI-2A commit match the GNI-1 baseline. The published 1.0.2 build was not reproduced. The local clang 18 baseline is the comparison image.

## Reports

| Deliverable | File |
|---|---|
| Baseline provenance and reproducibility | `baseline.md` |
| Font-pool ownership and region map | `font_pool.md` |
| Controlled relocation | `relocation.md` |
| Link maps | `maps/baseline.link.map`, `maps/candidate.link.map` |
| Executable capacity comparison | `capacity.md` |
| Link-only capacity qualification | `capacity.md`, `logs/capacity.txt` |
| Font reconstruction and fallback | `fonts_fallback.md` |
| Runtime ownership assessment | `runtime.md` |
| Full regression evidence | `regression.md`, `logs/` |
| Remaining risks and GNI-2B scope | `risks.md` |

## What changed

Play+ `target.json` compiles `euclid.c` as a pool object. The Euclidean source, Fill source, undo path, audio path, and persistence layout are unchanged.

Stop for owner review. Do not start GNI-2B from this report.
