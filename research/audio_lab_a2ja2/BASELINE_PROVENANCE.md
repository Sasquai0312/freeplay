# A2J-A2 baseline provenance

Offline only. No flashable package, no hardware, no production merge.

## Frozen baselines, unchanged

| Baseline | Commit or digest |
|---|---|
| Frozen C2-A | `cf73079b8c874903039c9542d7430ddce1dce9f3` |
| P1B-R named commit `afdbe23` | `afdbe237a37d4a571b6c24dee870a6c4e4abb613` |
| A2J-A tip `b964341` | `b964341e8635642cece9f521f7dd39a164791278` |

A2J-A2 is branched from that A2J-A tip as `cursor/audio-lab-a2ja2-source-integrity-3a35`. The A2J-A decision `A2JA_SESSION_LIFECYCLE_PARTIAL` is accepted. A2J-B does not start. P2 stays blocked.

The A2J-A container used for these runs was reconstructed from its patch JSON and the stock HEX. SHA-256 `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c`, the same digest A2J-A recorded. Extension 63,284 bytes, margin 204, reserve 2,048. `verify.py` SHA-256 `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`.

No A2J-A2 correction was linked. The candidate under test is that A2J-A image. It is an emulator input, not an install candidate.

## Accepted A2J-A results, inside their offline scope

Leaving Genesis retires a finished-but-unconsumed analysis and invalidates the pending preview. Same-visit reuse of a still-bound analysis remains. Generate checks slot, length, sensitivity, the pool tuple, and the tempo formula. The session stays 1,256 bytes. Apply preflight is unchanged. Tested leaves did not allocate in the extension. Native Apply was 263/263, the emulator 43/43, scale and seed 44/44.

Those results are not a complete source identity and they are not a hardware safety claim.
