# H5-A16 execution

**64/64 original checks passed across seven isolated groups.** The inherited matrix contributes 118 passes. The single newly demonstrated gate is H5-A16. The original script still fails lookup without the test adaptation. No hardware conclusions follow.

| Group log | Original checks | Observed |
|---|---:|---|
| group1.log | 3/3 | One amber playhead per sample at x = 104, 146, 186, 226. Gone after playback. |
| group2.log | 9/9 | Envelope and Shift rows, values 40% and 25%, unchanged Shift geometry, playhead 155 → 194. |
| group3.log | 3/3 | Virtual PCM control minimum 2,046 (>200). Sustain at 30% met the 2–12% bounds in every required window. Release 50% gave 2,046 vs 2,046 early and 818 vs 7,984 late. |
| group4.log | 1/1 | Native settings write for Project had 260 bytes and Sustain 7. |
| group5.log | 37/37 | LFO, Matrix, mapping, LEDs, live and note-on targets, Back and panel exit. |
| group6.log | 4/4 | Static unmapped Filter, moving mapped Filter, LFO label and six distinct Reverb captures. |
| group7.log | 7/7 | Corrected MIDI route. First CC 74 → 77, other seven stable. Prophet-6 loaded, saved to User 3 and restored after TB-03. |

## Controls and discrepancies

- original.log reproduced KeyError after 2,300 million scheduled instructions, 23,000 virtual ms and SD reads/writes 115/78. No check executed. H5A recorded 80/78 for its own boot. The new fixture was generated locally and never mixed with H5A.
- initial_playhead.log recorded three successful checks before the sequential attempt was stopped to isolate groups. They were repeated in group 1 and counted once. Groups 2–6 ran with groups.patch. Groups 1 and 7 used groups.patch plus cc.patch. The extra patch only affects group 7. These were independent runs with fresh restores at the original boot boundaries. There was no single continuous 64-check invocation.
- row6_negative.log records all seven CC failures at the stale menu index. Scales was visible and the original CC array remained unchanged. In group7.log the root includes Genesis and Scales before MIDI. The corrected selection is required to show CC Mapping before navigation continues. All seven original predicates then pass.
- audit.py applies the two diffs, compares all 64 original check syntax trees, requires complete ordered PASS logs and verifies the unchanged parent rows. Run from the pinned repository with `python3 research/audio_lab_a2jh5b/audit.py`. H5A-specific status columns retain their historical BLOCKED values on H5-A16. Use the result column for H5B.

## Ownership and execution evidence

The separate reset control traced the verified allocation call at 0x601950b8, its return and publication at 0x601950e2. At virtual ms 1,965 the 920-byte request returned 0x2004a818 and was stored to slot 0x20048a9c. The end-of-boot path cfw_ram+0xfc → Pages+0xac yielded the same object with MOD1. The traced boot reproduced the complete snapshot SHA-256 in fixture.sha256. Its separate SD differed at 16 bytes, all within the pyfat volume serial and backup or directory creation/write times (one-based offsets and octal values in control_sd_diff.txt). The control card never backed a test restore. This evidence covers Mod acquisition in this boot only.

With playback stopped, LFO 1 depth changed from 100 to 70 and shape to 2. Switching back from LFO 2, the original 400 ms interval ran from 36,080 to 36,480 virtual ms. Two no-time reads agreed at 4,036. Eighteen tick calls produced 18 native index-zero writes. The final store and endpoint both read 4,294,947,320 as u32 (−19,976 as s32). No reader-block advance hit during this interval. During subsequent Matrix operation 128/128 raw loads agreed with their respective output words, covering both indices before scaling.

From idle instrumentation through exit the observer counted 530 tick-to-advance calls, 11,814 reader wrapper transfers, 4,219 block-to-advance calls and 72 note wrapper transfers. These are instruction counts at specific PCs, not unique notes or independent tests. For the controlled 1.6 Hz sine with 100% amounts, 40 samples at 30 ms intervals gave −9,932 to 9,997 for track 1 Filter and track 3 Pan. Both exceeded ±2,500 while the opposite track targets stayed zero. Unmapping restored zero. Five 2-second advances yielded three distinct Sample Start offsets (0, 31,439 and 43,985), meeting the minimum of three. Input actions, emulator audio scheduling, LED observation and controlled settings writes are distinct from real interrupts or physical audio.
