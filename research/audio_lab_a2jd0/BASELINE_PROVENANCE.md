# A2J-D0 baseline provenance

Research only. No firmware was linked, no package was built, and no device was used.

## Frozen baselines, unchanged

| Baseline | Commit or digest |
|---|---|
| Frozen C2-A | `cf73079b8c874903039c9542d7430ddce1dce9f3` |
| A2J-A | `b964341e8635642cece9f521f7dd39a164791278` |
| A2J-A2 tip `f901a34` | `f901a3434f498f3a5b77fdc9124d9b34c014de89` |

A2J-D0 is `cursor/audio-lab-a2jd0-dependency-audit-3a35`, created from that A2J-A2 tip. The accepted decision is `A2JA2_SOURCE_INTEGRITY_PARTIAL`. A2J-B is not authorized. P2 stays blocked.

The A2J-A image cited by A2J-A2 is container SHA-256 `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c`. This phase did not reconstruct it. The digest is a recorded measurement, not a file in this tree.

## Resource baseline, recorded, not re-measured

| Item | Value | Where it was measured |
|---|---|---|
| Extension | 63,284 bytes | A2J-A link of that container |
| Feature margin | 204 bytes | 63,488 − 63,284. Ceiling is 65,536 − 2,048 |
| Reserve | 2,048 bytes | Unchanged production rule |
| Audio Lab session | 1,256 bytes | `struct genesis_audio` |
| Allocator chunk | 1,264 bytes | 1,256 aligned, plus the 8-byte nano-malloc header |

`verify.py` identity recorded with that image: `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`.

## How to confirm the tip

```
git rev-parse f901a34
git rev-parse HEAD
```

Both must print `f901a3434f498f3a5b77fdc9124d9b34c014de89` on the parent commit of this research branch before these documents were added.
