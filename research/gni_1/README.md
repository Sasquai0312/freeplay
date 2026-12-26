# GNI-1 Native FILL Integration Proof of Concept

Decision: **GNI1_EUCLIDEAN_NATIVE_FILL_PARTIAL**

Offline only. No installable firmware packaging, no hardware flash, no merge of `main`, no merge of PR #31.

## Baselines

| Item | Value |
|---|---|
| Upstream FreePlay | v1.0.2 |
| Upstream commit | `217be18dfb44949393e92af7273e9fbc5234ea43` |
| GNI-0 research commit | `30e77418c0e00b98e759fb433ebbbdbd8ee3fff0` |
| GNI-0 PR | #31, not merged |
| Target | Polyend Play+ 1.3.0 |
| Implementation branch | `cursor/gni-1-euclidean-native-fill-b3e1` |

The branch starts at the pinned upstream commit. GNI-0 evidence stays on `cursor/gni-0-upstream-audit-b3e1`.

## What was shown

The Genesis Euclidean placement can run as one additional FreePlay FILL type named Euclidean. Stock FILL types and the existing FreePlay fills keep their order. The Fill key, the existing second-row parameter, stock undo around the generator call, dirty flags, and pad refresh stay on the native Fill path.

PULSES is the one editable parameter. STEPS comes from the effective target. ROTATION stays 0.

## Why the decision is partial

- Qualification is the virtual Play+. No hardware run was made.
- The unmodified source build does not reproduce the published patch hash. The published patch, applied to the stock image, does.
- After a track is fully turned off, undoing the next Fill does not restore that all-off pattern. The same result was measured after Euclidean zero pulses and after turning every step off with the pads, including when the following fill was stock Bassline. One Euclidean apply, and successive fills that leave some steps on, do undo.
- The candidate extension image ends 64 bytes below the release `fill_to` ceiling of 143360 bytes.
- Rotation and an independent step length are not exposed.
- Both Play+ suite runs recorded the same 55 passes and the same two failures: `stream` on this host, and `menutree` because the stock menu fixture is absent from the 1.0.2 tree. Multi-track and noncontiguous cases wrote the native selection object rather than driving every selection from the pads.

## Evidence

| Deliverable | File |
|---|---|
| Upstream baseline | `baseline.md` |
| Link maps | `maps/baseline.link.map`, `maps/candidate.link.map` |
| Euclidean provenance | `provenance.md` |
| Integration source | `cfw/src/euclid.c`, `cfw/src/fill.c` |
| Selection and editing contract | `selection_contract.md` |
| Resource budget | `resources.md` |
| Executed tests | `tests.md`, `logs/` |
| Regression report | `regression.md` |
| Adapter architecture | `adapter.md` |
| Risks and GNI-2 scope | `risks.md` |
