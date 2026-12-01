# G6A executive summary

Decision: `NATIVE_CHORD_PARAMETER_INTEGRATION_READY`

The Play+ does not store several MIDI notes on one step. A MIDI step stores one note, one velocity, one duration, and one chord type. The chord type is step parameter 10, a signed halfword at step offset 18, with the 21 stock names `None` through `Min 13th`.

The stock knob writes that field. `setParam` writes it and clamps it to 0..20. `getParam` reads it back. Writing the previous value restores it. Note, velocity, duration, the next step, and a sample track are left alone.

That is the integration path for a Chord Progression Lab. Genesis would choose a root and one of those 21 ids. The firmware, not Genesis, is what turns the id into sounding notes. This phase did not observe that expansion in the emulator: no interval table was found, and the virtual USB MIDI sender was not entered while the pattern played. After the phase, the owner checked one case on `1.3.0-FreePlay0.2e`: external MIDI, root C4 (note 60), chord id 3 (Major). The Play+ transmitted notes 60, 64, and 67 together. Supplemental decision: `NATIVE_MAJOR_CHORD_PLAYBACK_HARDWARE_VERIFIED`. The record is in `07_playback_evidence.md`. It is one quality and one root, note-on only.

Paths that do not fit the evidence:

- Several note records per step. The step is 42 bytes and has one note byte.
- A free voice count up to eight. Nothing in the step stores a second pitch.
- Shipping the portable `chords.c` interval engine into the firmware. The native id already names the chord. The portable object measures 1,376 bytes and stays unlinked.

G6B can add the halfword to the snapshot and write it through `setParam`. It should not add static RAM, a cave hook, or a second note slot.
