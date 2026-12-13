# Session invalidation policy

A completed analysis is reusable only while its source binding and analysis configuration are still the ones captured at `begin`, and only while the visit that produced it has not ended.

## Rules that are now implemented

Leaving Genesis retires `GA_DONE` to `GA_CANCELLED` and clears `prev.valid` and `dest_fp_hash`. If the UI was still on the preview or the confirm screen, `st` returns to `CFG`. The session allocation stays. There is no malloc and no free on that path.

Changing the Audio sample slot, phrase length, or sensitivity retires `GA_DONE` and then uses the existing `invalidate()` so the preview cannot be applied.

`generate_audio` consumes `GA_DONE` only when all of the following hold: magic matches, `a->src == g->asrc`, `a->steps == g->len`, `a->pad == g->dens`, `genesis_audio_source_matches` passes, the sample still reads, tempo is inside 20–400, and `step_frames` still equals `rate * 15 / bpm`. Otherwise the phase becomes `GA_CANCELLED` and a new analysis starts.

Generate and Regenerate both go through `generate_audio`. They cannot build events from a retired or unbound `vel[]`.

Apply is unchanged. It still requires `prev.valid`, a matching event count, the destination track, the pattern id, the destination hash, and `genesis_audio_source_matches` for Audio. A failed preflight writes nothing.

## What “demonstrably valid” does not include

The pool tuple does not cover PCM bytes, a recreated entry that reuses the same pointers and frame count, or a project identity. Those cannot be made safe by another comparison of the same fields. The leave-tick drop is the conservative substitute: a result does not outlive the visit, even when the tuple would still match.

The leave tick is the verified observation point. It is not a proof that every native navigation runs it. Project load without that tick remains untested.

Clearing `st` or `lit` is not treated as cancellation of every native operation. The only cancel on the leave path is `genesis_audio_cancel` for `GA_RUN`, plus the logical `GA_DONE` → `GA_CANCELLED` store. Nothing is freed, and the allocator is not patched.

## Usability

A second visit, including one that opens the same sample with the same length and sensitivity, analyzes again. Changing slot, length, or sensitivity while the lab is open also analyzes again. A preview that is still on screen in the same visit can still be applied, and Apply still rejects a stale destination or a pool tuple that moved.

In-place PCM edits and ABA replacements stay invisible to Apply. That is the residual of having no content identity, not a permission to reuse a result across a leave.
