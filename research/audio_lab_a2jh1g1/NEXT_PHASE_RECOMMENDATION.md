# Next phase recommendation

Decision: `A2JH1G1_RESET_MARKER_OWNERSHIP_BLOCKED`

The early warm-reset miss was reproduced on the unchanged image. Every candidate for an independently resettable ownership marker fails the ownership bar: `fw_millis` and allocator heads are forbidden, named stock symbols are live, the `.bss` prelude at `0x20002800`..`0x20002815` is affirmatively used by stock, and gap RAM is not cleared by stock init. CFW cannot add `.bss`. No correction was implemented or linked.

Immediate next action: owner review of the marker-ownership blocker—either authorize a different class of reset-sensitive signal (for example a verified peripheral reset-status read with a full ownership audit), accept the early-miss residual in writing, or authorize broader stock-symbol research that can positively prove an unused cleared word. Do not start a millis-rollover investigation until that ownership question is resolved or explicitly deferred by the owner.

Stop for owner review.
