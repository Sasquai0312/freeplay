# Owner architectural decision

Recorded decision:

`AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED`

Accepted prior result:

`A2JD0_DEPENDENCY_AUDIT_COMPLETE`

The owner approves Architecture B, immutable analysis snapshots, as the intended Audio Lab product architecture. The approval is subject to later implementation and safety acceptance gates.

This approval changes the intended source-validity contract. It does not establish that the current implementation satisfies that contract. The current image still implements the live-bound contract from A2J-A: after `GA_DONE`, Generate and Apply re-read the pool tuple, and an in-place PCM edit is still consumed.

A2J-B remains unauthorized. P2 remains BLOCKED. This phase is offline research and specification only. No mechanism was adopted, and no firmware was changed.

The product statement to preserve:

Audio Lab is a transcription and musical-information extraction tool. A successfully completed analysis represents the audio observed during its acquisition interval and becomes an independent, immutable transcription snapshot. Generate and Regenerate may consume that snapshot without requiring the original PCM to remain unchanged. Apply consumes a valid snapshot-derived preview and remains subject to the existing destination-pattern protections. Editing the original PCM after successful analysis completion does not inherently invalidate the snapshot. That change must be explicit to the user. It must not disguise unsafe PCM acquisition, incomplete analysis, or native memory access.
