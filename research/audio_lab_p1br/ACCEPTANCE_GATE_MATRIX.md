# Acceptance gate matrix

Primary decision: `P1BR_LIFECYCLE_CORRECTION_OFFLINE_VALIDATED`.

The correction was validated on the emulator against the frozen image's reproduced failure. It was not installed and it was not run on the device. Passing suite counts do not cover that hardware gap. The 14/14 activation count does not include a reopen.

| Gate | Result | Evidence |
|---|---|---|
| BR1 Physical hardware evidence recorded | PASS | `P1B_PHYSICAL_HARDWARE_CLOSEOUT.md`. Melody Lab stays UNCONFIRMED. The rollback card hash was not supplied and is not verified. |
| BR2 Native UI lifecycle understood | PASS | The type-9 widget is destroyed on leave. The `genesis_ui` object remains at `0x2004d670`. `diag_valid` lived on that object. |
| BR3 Emulator fidelity discrepancy identified | PASS | The 14/14 suite asserts `wmode != 7` and does not reopen Genesis. See `EMULATOR_FIDELITY_AUDIT.md`. |
| BR4 Physical failure reproduced offline | PASS | Frozen container `d2a869cb…`. Reopen painted `n17 f57048 L54108Y` with `diag_valid` still 1. While the view was closed the display log had no heap line. |
| BR5 Root-cause correction validated offline | PASS | Corrected container `e514569d…`, since deleted. Reopen left `diag_valid` 0 and did not paint the heap line. Recapture and `heap bad` still work. Hardware retest of this image: NOT_TESTED. |
| BR6 Diagnostic allocation safety preserved | PASS | Presentation malloc, new, delete, FLUSH, type-7, and `sniprintf` are all 0. Leave mallocs are 10, all stock LR. sbrk end stays `0x2005ca4c`. |
| BR7 Existing functionality preserved | PASS | Host probe ok. `check_code` 0. Emulator 43/43. Historical activation 14/14. G5C-2 84/84. Scale/seed 44/44. `verify.py` SHA-256 unchanged. |
| BR8 Executable reserve preserved | PASS | Extension 61,456. Margin 2,032. Reserve 2,048. Ceiling 63,488. |
| BR9 Audio Lab lifecycle implications assessed | PASS | `AUDIO_LAB_LIFECYCLE_IMPLICATIONS.md`. C2-A tree unchanged. No A2J implementation. |
| BR10 Recovery documentation updated | PASS | This phase's closeout records the owner-confirmed rollback to `1.3.0-FreePlay0.2g`, the functional checks, the UNCONFIRMED Melody Lab row, and the missing card-file digest. Historical P1B procedure files were not edited. |

BR4 records one display difference: after Back, the emulator log has no heap line until the next open, because the widget is destroyed. The failure the procedure checks, the line on the next open, is reproduced.

BR5's PASS is an offline result. The corrected firmware has no hardware result.
