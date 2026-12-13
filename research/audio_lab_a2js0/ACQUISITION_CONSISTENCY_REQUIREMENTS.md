# Acquisition consistency requirements

## Valid captured transcription

A valid captured transcription is the `vel[64]` produced by one `GA_RUN` in which every PCM load observed one stable mapped buffer: the frames named at `begin` stayed allocated through the last load, and no store changed those frames between the first load and the last. The result is then published at the `GA_DONE` boundary in `CANCELLATION_AND_PUBLICATION_ORDERING.md`.

A run that mixed two contents is not a valid snapshot, even if `step` returned `GA_DONE`.

## Can the current analysis observe mixed content?

Yes, if a store hits the frames between chunks. `same_source` runs before each chunk and compares pointers and counts. A store that leaves those words alone is invisible. The chunks are separate calls to `alr_process`. Energy from chunk N and chunk N+1 is accumulated into the same `alr_state`. Mixed frames become one `vel[]`, and the tick will publish that `vel[]` when `pos` reaches `limit`.

Inside one chunk the loads are a straight loop of `ch0[pos + i]`. An IRQ store during that loop can also mix bytes inside the chunk. `step` does not hold `cfw_edit_lock`, so the audio IRQ is not excluded.

No such store was executed in this phase. The structural fact is that the current code has no detection for it.

## Mechanisms that would be sufficient

None of these is adopted.

| Mechanism | What would have to be shown | Status |
|---|---|---|
| Verified native ownership | The pool or a documented holder keeps the frames allocated for the whole interval, and release cannot run until Audio Lab has finished or cancelled | Not shown. The voice aliases the address. The free path is untraced |
| Verified exclusion of mutation | No stock or CFW path stores into those frames during the interval, including the audio IRQ | Not shown. CFW itself does not store PCM. The stock sample block was not disassembled again |
| Verified project and sample ordering | Import, delete, and project load cannot run between `begin` and the last load | Partial. The `ST_RUN` input swallow covers the stock input hooks. It does not cover a path that is not one of those hooks, and it does not cover a voice that started earlier |
| Existing native read-only access | A stock API that pins the sample read-only for a caller | None found in the Audio Lab or CFW sources used here |
| Restricted acquisition workflow | An enforceable window in which the only PCM reader is Audio Lab and no writer is reachable | The input swallow is a piece of that window. It is not the whole window while the voice can run |

## Decision inside this phase

No mechanism here establishes both memory lifetime and content consistency. The acquisition blocker stays. The product contract may still say what a snapshot means. It must not be implemented on the current read.
