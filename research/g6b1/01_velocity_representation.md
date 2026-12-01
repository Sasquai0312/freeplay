# Velocity representation

Evidence is a boot of the frozen `1.3.0-FreePlay0.2e` image (`77746154…`, commit `7f40dcf`) plus the same accessors on the `1.3.0-FreePlay0.2g` diagnostic image. The probe is `vel_probe.py` against snapshot `boot02e.snap`. Track 8 is the external MIDI track. No step was written by poking bytes.

## What produces 7600

A pad toggle copies a step template chosen by the selector, starting at step byte 4. The step vtable word is not part of that copy.

On a fresh boot the selector flag at `sel+0x84` was 0, so the copy used the first template pointer (`sel+0x7c` = `0x20049b48`). That template is the sample-track body. Byte 4 of the template is `b0 1d`, which is the signed halfword 7600 (`0x1DB0`). After the toggle the MIDI step's vtable word is still `74 1d 00 20` (synth / MIDI). The body is the sample template.

The second template (`0x20049b78`) is the MIDI body. Its byte 4 is `64 00` (velocity 100) and its duration halfword is 60. Selecting the MIDI track, which the pattern-length knob does, makes later toggles store 100 and duration 60. Selecting a sample track again makes a MIDI-step toggle store 7600 once more. Both were observed on the 0.2g diagnostic image: a toggle before track selection stored 7600, and a toggle of step 63 after a 64-step length change stored 7600 again once the sample track was selected.

7600 is the sample volume default. `pages.c` documents the sample volume scale as 0..10000 with 7600 at 0 dB and 200 units per dB. The same halfword is what the MIDI velocity accessor returns. It is raw storage, not a scaled accessor result: `getParam(0)` returned 7600 while bytes 4–5 were `b0 1d`.

## Field width and the setter

The live descriptor for parameter 0 at `0x20001a58` is `03 00 00 00 00 00 00 00 00 00 7f 00 00 00 00 00`. Type 3, signed halfword, minimum 0, maximum 127, default 0. The offset table at `0x20035ca0` has 0 in slot 0, so the halfword sits at step byte 4.

`setParam(0, 7600)` on the MIDI step stored `7f 00` and `getParam` returned 127. `setParam(0, 100)` stored `64 00` and `getParam` returned 100. Values 0, 1, 100, and 127 round-trip on the 0.2g diagnostic image. The displayed MIDI velocity is the raw halfword when it is inside 0..127. There is no second conversion in the accessor.

The sample setter is a different function. On a sample step, `setParam(0, 5000)` stored `88 13` (`0x1388`) and `getParam` returned 5000. That setter was not used to repair a MIDI step.

## Lock

After the fresh toggle, lock bits 0 through 20 are set (`0x1fffff` in the 28-bit lock word at step bytes `0x26..0x29`, with the on-bit in the high bit of byte `0x29`). Velocity is bit 0, so the 7600 is locked. `getParam` returns the halfword because the lock is set.

Clearing the velocity lock makes `getParam(0)` return false. The reader records that as −1. A later `setParam(0, 100)` locks 100 again. That pair passed on the diagnostic image (cases V3).

A locked value and the unlocked sentinel are different. Unlocked is `getParam` false, stored in the snapshot as −1, and restored with clear-lock. Locked 7600 is a real halfword the MIDI setter will not write back.

Other locked fields on that same fresh toggle, read with `getParam`, include note (parameter 6) = 60, duration (parameter 1) = 0, parameter 4 = 16, parameter 11 = 32767, and parameter 15 = −1. Note, velocity, duration, and chord are the fields Apply rewrites. The others stay where the template left them.

## What was ruled out

7600 is not an unlocked sentinel. The lock bit is set, and the bytes are the template halfword.

It is not a fixed-point MIDI velocity that an existing accessor converts back to 0..127. The accessor returns 7600, and the setter clamps it to 127.

Copying the whole template back would also copy chance, repeat, and the other template fields the snapshot does not save. That was not done. Calling the sample setter on a MIDI step was not done. No direct store to the halfword was added.
