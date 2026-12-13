# P1B owner clarification

The original rollback observation stays in the P1B-R recovery record. This file quotes it and appends the later owner clarification. The P1B-R branch itself was updated the same way in `dfae653843dd65f8939886c6f4318dd3752b132e` on `cursor/audio-lab-p1br-lifecycle-fidelity-3a35`, after `afdbe237a37d4a571b6c24dee870a6c4e4abb613`. A2J-A is not that branch, so the clarification is recorded here as well.

## Original observation

From `research/audio_lab_p1br/P1B_PHYSICAL_HARDWARE_CLOSEOUT.md` at the P1B-R closeout. The owner restored `1.3.0-FreePlay0.2g`.

| Post-rollback check | Owner result |
|---|---|
| Normal boot | PASS |
| Display and controls | PASS |
| Genesis opening | PASS |
| Euclidean Lab | PASS |
| Arpeggiator | PASS |
| Turing Machine | PASS |
| Markov Lab | PASS |
| Mutation Lab | PASS |
| Chord Progression Lab | PASS |
| Melody Lab | UNCONFIRMED |
| Sample playback | PASS |
| Internal synthesis | PASS |
| External MIDI | PASS |
| Unexpected behavior | NONE |

The closeout text with that table: Melody Lab stays UNCONFIRMED. The owner response for that row retained both PASS and FAIL at the time of the P1B-R closeout, so that table does not assign either result. Rollback is owner-confirmed by the restored version string and the checks above. The rollback SD card hash output was not supplied. The card-file digest is not independently verified.

## Subsequent owner clarification

Appended after the P1B-R closeout. The original table is unchanged. Provenance: owner clarification accepted at the start of A2J-A, after commit `afdbe237a37d4a571b6c24dee870a6c4e4abb613`.

| Item | Clarified result |
|---|---|
| Melody Lab | PASS |
| Existing Genesis labs | 7/7 PASS |
| Unexpected post-rollback behavior | NONE |
| Restored firmware | `1.3.0-FreePlay0.2g` |
| Rollback SD card hash | NOT SUPPLIED |

The clarification supersedes the UNCONFIRMED Melody Lab row for recovery status. The card-file digest remains unverified.
