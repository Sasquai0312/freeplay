# Root cause

The failure return in `generate_audio` reports a finished UI result without retiring the preview that the previous successful Generate published.

## Acquisition failure return

`genesis_audio_begin` calls `genesis_audio_load` and returns that phase. It does not return `GA_RUN`. `genesis_audio_load` returns `GA_DONE` only after a matching record is copied in. Every other return is `GA_CANCELLED` (the phase `genesis_audio_retire` leaves) or `GA_ERR_CHANGED` when the record parsed and the phrase, sensitivity, or tempo tenths did not match.

`generate_audio` treats any session that is missing or not `GA_DONE` as a failure. It sets `ST_ERR`, says `No memory`, `Record mismatch`, or `No record`, and returns `GEN_AUDIO_STARTED`.

## Where the snapshot is retired

`genesis_audio_load` calls `genesis_audio_retire` before it reads. A failed read or a rejected record leaves that retired phase. A config mismatch overwrites the phase with `GA_ERR_CHANGED` after the retire. The binding check at the top of `generate_audio` also retires a `GA_DONE` snapshot whose phrase, sensitivity, or tempo no longer matches, so the next call reloads. That retire is unchanged.

## Where preview generation is abandoned

`do_generate`, for Audio Lab:

```c
st = generate_audio(g, ctx, &buf);
if (st == GEN_AUDIO_STARTED)
    return GEN_MIDI_OK;
```

`GEN_AUDIO_STARTED` skips `genesis_midi_preview_build`. The function returns success to the button handler, so the handler does not take the generate-failure path that would otherwise refresh the screen from a new preview. The preview object from the previous visit stays as it was.

On this image that return is only the failed-acquisition return. A finished analysis falls through and pushes events. An in-progress `GA_RUN` is not produced by `genesis_audio_begin`.

## Who owns `prev.valid`

`prev.valid` lives in the Genesis preview inside `genesis_ui`. `genesis_midi_preview_build` sets it when it publishes events. `invalidate` clears it. A successful Apply clears it. The acquisition failure return did not call any of those.

## Existing invalidation

`invalidate` is already the preview and destination-binding retirement used by Back, by the phrase and sensitivity knobs, by a parameter change, and by widget exit's companion path:

```c
static void invalidate(struct genesis_ui *g)
{
    gen_evo_discard(&g->evo);
    g->prev.valid = 0;
    g->n_ev = 0;
    g->applied = 0;
    g->confirm_replace = 0;
    g->page = 0;
    g->dest_fp_hash = 0;
    if (g->st == ST_PREV || g->st == ST_CONFIRM)
        g->st = ST_CFG;
    g->dirty = 1;
}
```

It clears the pending replacement confirmation (`confirm_replace`) and the destination hash. It does not write the native pattern. It does not change `recovery`. It does not zero `events[]` or `prev.event_count`. It does not retire the audio snapshot; that is `genesis_audio_retire`.

Bottom calls Apply only from `ST_CONFIRM` when `confirm_replace` is set, or from `ST_PREV` when `prev.valid` and `n_ev` are set. The Apply preflight also rejects a preview whose `prev.valid` is clear or whose `n_ev` is 0. Render draws the Apply caption only for `ST_PREV` or `ST_CONFIRM` with `prev.valid`. After `invalidate`, leftover event bytes are not eligible.

## Smallest correction

Call the existing `invalidate` on the failure return, then set `ST_ERR` again. `invalidate` would turn `ST_PREV` or `ST_CONFIRM` into `ST_CFG`. The failure branches have already selected `ST_ERR`, and the visible status has to stay the failure status. Setting `ST_ERR` after the call keeps that. No second invalidation function was added. The success fall-through, the snapshot retire, Apply, the destination hash function, and the recovery early-return in the button handler are untouched. Generate while the recovery lock is set returns before `do_generate`, so this call does not run on that path and does not clear the lock.
