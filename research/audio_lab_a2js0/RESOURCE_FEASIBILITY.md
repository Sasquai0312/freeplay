# Resource feasibility

No firmware was linked. No capacity was recovered. The 2,048-byte reserve and the production verifier are unchanged.

## Measured, from the A2J-A image

| Item | Value |
|---|---|
| Extension | 63,284 bytes |
| Feature margin | 204 bytes |
| Reserve | 2,048 bytes |
| Session | 1,256 bytes |
| Allocator chunk | 1,264 bytes |
| Image SHA-256 | `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` |

The Thumb layout check in this phase also reports `sizeof(struct genesis_audio) == 1256`. That check is not a new image.

## Snapshot state inside the existing session

`vel[64]` is already the transcription. Captured `src`, `steps`, `pad`, and `step_frames` are already scalars. A publication flag is one byte of state that can live in the existing session or the existing UI object. This phase does not assign it and does not grow the session. No additional heap block is required for the snapshot itself. There is no persistent snapshot store in the first release.

Logical retirement of `ch0` and `ch1` is a pair of stores at the publication, cancel, and failure boundaries. It is not a new allocation.

## Executable size, estimated and not measured

The post-completion pool re-reads sit in `audio_binding_ok` and in the Apply preflight's `genesis_audio_source_matches`. Retiring those calls would remove the instructions that exist only for live source-content identity. The byte count was not measured, because measuring it means linking an image. This phase does not claim that the retirement fits in 204 bytes, and it does not claim that it does not.

A later implementation that adds the publication flag, the invalidation stores, and the user-visible copy has to be linked and counted against 63,284 + 204 before it can be accepted. If that link exceeds the margin, the next capacity step is a measured recovery, not a guess from this document.

The 204-byte margin is not a reason to weaken `verify.py` or to spend the reserve.
