# A2I: destination staleness and source-to-preview binding

## Changes accepted

| Item | Mechanism | Capacity |
|---|---|---|
| Destination staleness | At preview, `hash_dest()` FNV-1a over every step's on, chord, note, vel, dur (and length). At Apply, recompute and compare to `dest_fp_hash`. Mismatch → `GEN_MIDI_ERR_BUSY` / "Stale preview", no writes | +212 B executable vs F6g; margin **+20 B** |
| Source-to-preview binding (Audio lab) | At Apply, `genesis_audio_source_matches(g->audio, ctx)` re-checks the pool entry against the identity captured in the session at `genesis_audio_begin`. Mismatch → same stale path | Included above (no extra UI fields) |

Occupancy-only `fp[]` remains for pad drawing compatibility; Apply no longer trusts it.

## Collision residual (destination hash)

FNV-1a over the destination region is **not** collision-free. Two different step-property sets of the same length could hash equal. Residual risk is accepted and disclosed:

- Probability is not quantified for adversarial inputs.
- Fail-closed on read errors (hash 0 refuses Apply).
- A full `gen_native_step[64]` snapshot was measured at **+372 B** executable (**−140 B** vs the 2 048 B reserve) and was **not** accepted.

## Tests

Harness: `tools/a2i_native_apply_vdev.py` / `tools/a2i_cases.py` on image F6i.

| Case | Expected after A2I |
|---|---|
| `stale_destination` | Unchanged: occupancy change → Stale preview |
| `stale_note_only` | **Now:** note-only edit → Stale preview, zero writes |
| `source_changed_after_preview` | **Now:** pool identity change → Stale preview, zero writes |
| Existing Apply cases | Still pass (readback / policies) |

## Not claimed

- Collision-free destination identity.
- A native generation counter (none invented).
- Device evidence.
