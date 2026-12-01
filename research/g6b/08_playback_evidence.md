# Playback evidence

| Layer | G6B classification |
|---|---|
| Native storage | Verified. Parameter 10 halfword, ids 0..20, lock bit 10. |
| Native editing | Verified. `setParam` / `getParam` / clear-lock, including while the step is off. |
| Native readback | Verified. Apply compares on, note, velocity, duration, lock, and id before commit. |
| Transaction restoration | Verified for fields `setParam` can store. Stock toggle velocity 7600 is the exception in `03_parameter_lock_contract.md`. |
| Static playback | Not re-tested in G6B. G6A showed the flush at `0x6010afd4` loads the type-3 halfword only when the lock bit is set. No interval table `00 04 07` was found in the stock image. |
| Virtual MIDI dispatch | Not observed. G6A did not enter `usb_midi_tx` at `0x600c6688` while the transport ran. G6B did not repeat that probe. |
| Physical MIDI playback | One owner case on the frozen `1.3.0-FreePlay0.2e` image, not on the 0.2f candidate. External MIDI, root C4 (note 60), Major (id 3): notes 60, 64, and 67 together. PASS. Decision `NATIVE_MAJOR_CHORD_PLAYBACK_HARDWARE_VERIFIED`. The 0.2f Chord Lab was not installed. |

The native root-plus-identifier path now has physical note-on evidence for that one major triad. The same report leaves these unmeasured: every other stock quality, how many voices the machine will sound, note-off, transport stop, and playback after a Chord Lab Apply. The owner plan in `12_owner_hardware_test_plan.md` is still the check for the 0.2f candidate. A stored id is a verified voicing only for Major on root 60.
