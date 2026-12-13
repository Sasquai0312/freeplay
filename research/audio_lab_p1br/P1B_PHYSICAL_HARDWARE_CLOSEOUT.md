# P1B physical hardware closeout

Primary decision recorded from the owner: `P1B_HARDWARE_DIAGNOSTIC_PARTIAL`.

Recovery decision recorded from the owner: `P1B_FIRMWARE_ROLLBACK_VALIDATED`.

The owner explicitly authorized the restricted diagnostic hardware test. This document records that session. It does not authorize another installation.

## What was installed

The diagnostic firmware installed and displayed `1.3.0-FreePlay0.2h`.

That string is the frozen independent diagnostic image:

| Item | Value |
|---|---|
| P1AS-F commit | `05407efab93686f51e13ae9a761146a62c6e7b52` |
| P1B preflash review | `3633242bfc49bc21a705fb1155110662dd32e043` |
| Frozen C2-A Audio Lab | `cf73079b8c874903039c9542d7430ddce1dce9f3` |
| Container SHA-256 | `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` |
| Payload SHA-256 | `851dded86868448064679a26f60b0536f96786cc226e1af5bcd6242d89177c67` |
| Container size | 4,270,809 bytes |
| Extension | 61,436 bytes, margin 2,052, reserve 2,048 |

## Session results

| Check | Owner result |
|---|---|
| Normal boot | PASS |
| Display responsiveness | PASS |
| Control responsiveness | PASS |
| Genesis opening | PASS |
| First heap capture | PASS |
| Second heap capture | PASS |
| Diagnostic presentation | PASS |
| Diagnostic dismissal | FAIL |
| Genesis reopening | PASS |
| Diagnostic line clearance | FAIL |

Both physical readings were identical:

```
n13 f57036 L55272Y
```

The diagnostic line remained visible after closing and reopening Genesis. The device remained responsive. Further diagnostic testing was stopped.

The procedure in `research/audio_lab_p1b/OWNER_PREFLASH_PROCEDURE.md` section 9 requires Back until Genesis closes, then a new open on which the line is absent until the next Shift+Top. Dismissal and line clearance are the two owner FAIL marks for that sequence. Reopening itself succeeded.

## Rollback

The owner restored `1.3.0-FreePlay0.2g`.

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

Melody Lab stays UNCONFIRMED in the table above. The owner response for that row retained both PASS and FAIL at the time of the P1B-R closeout, so that table does not assign either result.

Rollback is owner-confirmed by the restored version string and the checks above. The rollback SD card hash output was not supplied. The card-file digest is not independently verified.

## Subsequent owner clarification

Appended after the P1B-R closeout. The table in the Rollback section is the original observation and is unchanged. Provenance: owner clarification accepted at the start of A2J-A, after commit `afdbe237a37d4a571b6c24dee870a6c4e4abb613`.

| Item | Clarified result |
|---|---|
| Melody Lab | PASS |
| Existing Genesis labs | 7/7 PASS |
| Unexpected post-rollback behavior | NONE |
| Restored firmware | `1.3.0-FreePlay0.2g` |
| Rollback SD card hash | NOT SUPPLIED |

The clarification supersedes the UNCONFIRMED Melody Lab row for recovery status. The card-file digest remains unverified.

## What this closeout does not claim

The two readings are observations of the independent diagnostic image under the restricted test conditions (empty project, transport stopped, Shift+Top on the config screen). They are not a measurement of Audio Lab heap availability, allocator concurrency, safe allocation, large projects, audio playback coexistence, or P2 readiness.

The lifecycle correction built later in this phase was not installed. Hardware has not retested it.
