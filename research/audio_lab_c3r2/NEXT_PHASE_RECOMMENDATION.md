# C3-R2 next phase recommendation

Decision: `C3R2_REPLACEMENT_CAPACITY_BLOCKED`

Immediate next action: stop for owner review of the alternative configurations in `ALTERNATIVE_PRODUCT_CONFIGURATIONS.md`.

The smallest linked replacement is the canonical PCM16 layout at 63,744 bytes. The permitted span is 63,488. The shortfall is 256 bytes. The general RIFF walk is 63,912 bytes, 424 bytes over. The restricted envelope is 63,892 bytes, 404 bytes over. Reapplying step-only `gc_keep` on the general walk saved 4 bytes (63,908) and does not close the gap.

No WAV layout is adopted. No Genesis lab is removed. No alternative edition is built. No companion application is implemented. No production reader, production replacement, flashable image, hardware run, allocator change, or reserve reduction is authorized by this result.

## Shortfall

| Candidate | Span | Shortfall against 63,488 |
|---|---:|---:|
| R7 canonical PCM16 | 63,744 | 256 |
| R7b restricted envelope | 63,892 | 404 |
| R6 general walk plus step-only keep | 63,908 | 420 |
| R5 general RIFF walk | 63,912 | 424 |

The adopted image remains the A2J-A baseline at 63,284 bytes, with 204 bytes of feature margin. Native PCM acquisition recovered only 4 bytes when it was removed on its own, because the step body is the shared rhythm engine. Pointer-identity checks recovered 108 bytes on their own. Together they recovered 156 bytes. The reader then adds 616 to 784 bytes on that subtracted base, depending on the format.

## What remains blocked

Resource feasibility does not resolve any of the following:

- Physical storage read completion
- Native DMA buffer lifetime
- File consistency during acquisition
- SD card removal
- Filesystem concurrency
- Native `FIL` allocation and cleanup concurrency
- Existing Audio Lab session allocation concurrency
- Empty allocator locks
- Vectors 116, 128, and 129
- Early warm reset
- Persistent pointer validity
- Millis rollover
- Long-uptime leakage
- Project transition invalidation
- Physical hardware readiness

P2 stays BLOCKED. A2J-S1, A2J-B, and A2J-C stay unauthorized. File-based acquisition stays proposed. `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED` stays in force. The 2,048-byte reserve stays in force.

## Preserved pull requests

Existing audio-lab research pull requests stay open and unmerged. This phase adds one research record on `cursor/audio-lab-c3r2-acquisition-replacement-3a35` and does not merge it.
