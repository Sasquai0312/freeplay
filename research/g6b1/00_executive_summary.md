# G6B.1 executive summary

Primary decision: `READY_FOR_CONTROLLED_ALPHA2_HARDWARE_TEST_RESTRICTED`.

Locked velocity 7600 is the sample-template halfword `0x1DB0` copied onto a MIDI step by a pad toggle. `getParam(0)` returns that raw halfword. The MIDI setter clamps it to 127, so the original value cannot be written back. Apply now rejects a destination that holds it, or any other locked note, velocity, or duration the setter cannot store, before the first native mutation. The toast is `Can't restore`. The recovery lock stays off, and Turing and Markov state are not published.

The restriction is the reason this is not an unrestricted hardware test. Mutation of a locked nonzero chord is still refused. Playback of this image's Chord Lab, of qualities other than the 0.2e Major check, and of note-off, is still for the owner checklist. The preferred 2,048-byte extension recovery was not reached. That miss does not block the checklist: 2,048 bytes of extension reserve remain, and the feature budget is 3,084.

| Item | Result |
|---|---|
| Version | `1.3.0-FreePlay0.2g` |
| Production image | 4,267,913 bytes, SHA-256 `6b4ce1aedb61f2cd5fe3dc7966bf7a044622ca01ff4d46950bf4cccc207c3af3` |
| Extension | 60,404 of 65,536. Free 5,132. 380 under G6B |
| Cave | 15,910 of 16,384. Free 474 |
| Static CFW RAM | 256 of 256 |
| UI object | 3,200 bytes |
| Verifier | PASS on the production image and the diagnostic image. Emulated tests 43/43. No changed bytes outside the cave and the hooks |
| Starting commit | `2b3dfe51d6b3b32b273402bcfcf4329044f23fbe` on `cursor/g6b-chord-progression-lab` |
| Firmware commit | `d91ce903edf6435f34df5f63b64073c5d399bb36` |

`NATIVE_MAJOR_CHORD_PLAYBACK_HARDWARE_VERIFIED` stays what the owner saw on 0.2e: root C4, native Major id 3, notes 60, 64, and 67 together. No hardware was flashed in this phase.
