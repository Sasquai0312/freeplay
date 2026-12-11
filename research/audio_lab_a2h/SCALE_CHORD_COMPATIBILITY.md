# A2H §9: native scale and chord compatibility

**Result: H5 PASS within the stated policy.** Every scale and chord combination tested is either written
exactly as previewed or refused before any pattern change:
- the written step values are confirmed by native readback;
- refusals are verified by a zero-change snapshot, no Apply entry and no native edit.

No combination produced a value the native step could not hold.

One policy finding is reported, not changed. **The Audio Lab does not refuse a trigger note outside the
native project scale, even with the native scale filter on.** That matches G6D's existing policy for
single-note output: only the Chord lab checks the native scale (`chord_preview_blocked` and the
generation path, both gated on `LAB_CHORD`; `genesis_ui.c`). It differs from the Chord lab, which shows
"Scale mismatch" and refuses. Whether the Audio Lab should refuse too is an owner decision. A refusal
would be new behaviour and would have to fit in the 232 B margin.

## 1. What the Audio Lab writes

Each detected onset becomes one MIDI-track step:
- note = the configured Root (one trigger note; the Audio Lab does not transcribe pitch);
- velocity clamped to V.min..V.max;
- duration from Gate %;
- **chord field = None with the lock bit (`0x80`)**, so the native chord engine never harmonises the
  trigger.

No native scale quantisation is applied by Genesis.

## 2. Cases (emulator, F6g, disposable project, MIDI track 9)

| Case | Project scale / filter | Destination chord state | Audio Root | Outcome | Readback |
|---|---|---|---|---|---|
| `scale_off` | Default (filter off) | Empty | C#4 (61) | Applied, 4 events | 61 on steps 2, 6, 10, 13; chord `0x80` |
| `scale_match` | Scale 1 on C, filter on | Empty | C4 (60), in scale per stock `fw_chord_in_scale` (60 → 1) | Applied | 60, as previewed |
| `scale_conflict` | Scale 1 on C, filter on | Empty | C#4 (61), out of scale (61 → 0) | **Finding:** applied without refusal and without transformation | 61 stored exactly |
| `chord_destination` | Default | Existing steps with chord ids 3, 7, 12 and 1, plus a latent chord id 9 on an off step | C4 | Replace confirmation, then applied | Every Audio Lab note has chord `0x80` (None, locked). The latent id inside the region is cleared to `0x80`. The trigger is not harmonised |
| `genesis_scale_ignored` | Genesis Scale set to 3 in the Melody lab (hidden in the Audio Lab) | — | C4 | Audio Lab events unchanged (4) | — |
| `invalid_destination` | — | Sample track 1 as destination | — | **Refused before analysis:** "Need MIDI track"; Bottom writes nothing | Zero changes |

In every applied case, the write audit shows only the destination track, only inside the confirmed
region, and only the note, velocity, duration and chord fields plus the step toggles. Evidence:
`results/apply/final/case_<name>.json` and `results/apply/final/a2h_native_apply_console.txt`.

## 3. Unsafe combinations and their rejection point

| Combination | Representable? | Handling |
|---|---|---|
| Destination is not a MIDI track | No | Refused before analysis ("Need MIDI track"); no write |
| Note outside 0..127 | Cannot occur: Root is bounded by the UI. A2G engine tests cover the event range | — |
| Velocity outside the native range | Clamped to V.min..V.max (1..127) before Apply | Readback equals the clamped value |
| Duration beyond the native step maximum | Converted with `min(3840, …)` before writing | Readback equals the converted value (oracle `native_of`) |
| Region past the destination length | Events are bounded by Phrase ≤ destination length. 128 steps are not offered ("native 128 unavailable", 8-lab suite) | — |
| Destination step with a chord id | Representable: the Audio Lab writes chord None with the lock | Verified (`chord_destination`) |
| Note out of the project scale, filter on | Representable exactly; not refused (finding §0) | Owner decision |

No microtiming is written. Every onset is quantised to a whole step; the native step has no offset field
that Apply uses.

## 4. Gate H5

**PASS** for representability and pre-write rejection (E, S). Open policy question for the owner: should
the Audio Lab refuse out-of-scale trigger notes when the native filter is on, like the Chord lab?
