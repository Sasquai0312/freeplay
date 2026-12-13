# Source validity contract

Five separate requirements. A pass on one does not satisfy the next.

## 1. Audio source and analysis configuration

A captured analysis belongs to the slot, phrase length, sensitivity percent, channel pointers, channel count, frame count, and tempo formula stored at `begin`. The tempo formula is `step_frames == rate * 15 / bpm` with bpm in 20..400 and a readable sample.

That contract does not include PCM bytes, a project id, or a generation counter. Those are not available from a verified native field.

## 2. Completed analysis

`vel[]` may be turned into preview events only while the phase is `GA_DONE` and the contract in (1) still holds, and the visit has not ended. The leave tick retires `GA_DONE` to `GA_CANCELLED`. A same-visit Generate of a still-bound `GA_DONE` is the reuse A2J-A kept.

Generate and Regenerate both enter through `generate_audio`. A failed contract starts a new analysis instead of reading `vel[]`.

## 3. Generated MIDI preview

The preview is the event list built from that analysis plus the root, velocity range, and gate at consume time. It is not an independent snapshot of the sample. `prev.valid`, `n_ev`, and `events[]` are the preview. Clearing `prev.valid` drops it. This phase does not redefine a preview as "the notes, whatever the sample becomes later."

## 4. Destination pattern

Unchanged from A2I. Apply requires the destination hash, the pattern id, the track, and the length captured with the preview. A pad edit or a pattern change fails that check on its own, whether or not the sample changed.

## 5. Native Apply

Apply still runs `preflight_apply` before any write. For Audio it still requires `genesis_audio_source_matches` on the session. That is the tuple of pointers, channel count, and frames. It does not re-read PCM. A preview whose tuple has moved is rejected. A preview whose PCM changed under a stable tuple is not rejected. That limit is stated here rather than papered over by calling the preview a snapshot.

## What would be a different product

A design that applied the preview after the sample bytes changed, on purpose, would be snapshot semantics: the notes are a frozen decision and the sample may move. That design is not implemented. It would need an owner decision, because it is the opposite of "do not apply a preview whose source binding is no longer valid" once content is part of the binding.

Re-analyzing inside Apply would also be a different product, and it would scan the sample on the UI thread. It was not implemented.
