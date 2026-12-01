# G6C owner hardware checklist

Candidate version `1.3.0-FreePlay0.2g`. Confirm the size and SHA-256 in `07_candidate_manifest.md` before the card is written. The file that goes on the card is named `PlayPlus_FreePlay_01.ppf`. Keep the verified 0.2e image on hand.

External MIDI track, the one Genesis calls `MIDI ok`. A monitor that shows note-on, note-off, channel, and time. Start at pattern length 16.

1. Install and boot. The version string reads `1.3.0-FreePlay0.2g`.
2. Open Genesis. Lab+ reaches Melody, Euclid, Arp, Turing, Markov, Mutate, and Chords, then wraps to Melody. The opening click must not skip a lab.
3. Chords, preview I–V–vi–IV. The grid shows roots and short names. The track is still empty. Cancel. The track is still empty.
4. Apply. With the transport running, record simultaneous pitches for Major (id 3) and Minor (id 4) on root C4. Major on 0.2e was notes 60, 64, and 67 together. Record this image's own Apply. Do not copy the 0.2e list onto the other qualities.
5. Record one suspended chord and one seventh (Sus2 or Sus4, and Maj7, Min7, or Dom7). Record one extended quality the preset actually generates. Half-diminished is refused by design.
6. Each chord's notes start together and each of those notes has a note-off.
7. Stop the transport. Sounding notes release. Start on the next chord and confirm the previous chord does not stick.
8. Hold is one trigger per chord change. Step retriggers each step. Compare the note-off time with the gate.
9. Move the preset and confirm the roots change on the next Apply.
10. Repeat a chord Apply at length 32 and at length 64, including a step on the second page.
11. Melody Apply on an empty step writes one note. Existing FreePlay actions you use on this track (preview, cancel, length, Lab+) still behave as they did on 0.2e.
12. Mutate on a phrase that holds a locked chord other than None toasts `Has chords` and leaves the steps. Locked None may be edited.
13. If Apply toasts `Can't restore`, the steps were not written. Leave that phrase, or clear it with the Play's own step edit, and Apply somewhere else. Do not keep tapping Apply on it, and do not try to build a failed restore on purpose.
14. If Apply toasts `Pattern may differ`, stop. Power-cycle. If the phrase looks wrong after boot, roll back.
15. Switch labs several times, generate, cancel, and leave. Re-enter Genesis from the menu. The lab you left is still selected, and a recovery lock, if one was already set, is still set.

## Rollback

Install `PlayPlus_FreePlay_Genesis_v0_2_Alpha1_Optimized.ppf` as `PlayPlus_FreePlay_01.ppf`.

| Field | Value |
|---|---|
| Version | `1.3.0-FreePlay0.2e` |
| Size | 4,255,906 bytes |
| SHA-256 | `777461547a86d635c1c1d4bd7dafd01c4e406089cd2d53083a266768269bfdc0` |
| Tag | `genesis-v0.2-alpha1-optimized-owner-validated` at `7f40dcf` |

That image is the hardware-validated Alpha 1. This candidate does not replace it until the checklist above is accepted.
